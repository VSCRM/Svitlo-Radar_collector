"""Reads the operators' pages, pictures and Telegram channels and serves them as JSON for the backend."""

import asyncio
import logging
import os
import re
import time

from aiohttp import web
from ua_outages import EMERGENCY, Fetcher, now_kyiv, operator
from ua_outages.http import new_session
from ua_outages.providers.base import Kind

# Our region code -> operator id in the library
REGIONS = {
    "lviv": "lviv-oe",
    "cherkasy": "cherkasy-oe",
    "kharkiv": "kharkiv-oe",
    "zaporizhia": "zaporizhzhia-oe",
    "poltava": "poltava-oe",
    "zhytomyr": "zhytomyr-oe",
    "rivne": "rivne-oe",
    "chernivtsi": "chernivtsi-oe",
    "odessa": "dtek-oem",
    "volyn": "volyn-oe",
    "zakarpattia": "zakarpattia-oe",
    "sumy": "sumy-oe",
    "khmelnytskyi": "khmelnytskyi-oe",
    "kirovohrad": "kirovohrad-oe",
    "chernihiv": "chernihiv-oe",
}

QUEUE = re.compile(r"\d{1,2}(\.\d)?")
REFRESH = 300
MAX_AGE = 1800  # older than this is not served, so the backend takes its spare
EMERGENCY_NOTICE = "Emergency outages are in effect, the schedule does not apply"


def to_json(schedules):
    days, updated, notice = {}, None, None
    for day, schedule in schedules.items():
        queues = {
            group: [
                {"start": o.start.isoformat(), "end": o.end.isoformat(), "possible": o.possible}
                for o in outages
            ]
            for group, outages in schedule.groups.items()
            if QUEUE.fullmatch(group)
        }
        if queues:
            days[day.isoformat()] = queues
        if schedule.updated_at and (updated is None or schedule.updated_at > updated):
            updated = schedule.updated_at
        if EMERGENCY in schedule.notes:
            notice = EMERGENCY_NOTICE
    return {"updatedAt": updated.isoformat() if updated else None, "notice": notice, "days": days}


async def read(session, operator_id):
    """The first of the operator's own sources that has today, else the first that answered."""
    answered, error = None, None
    for source in operator(operator_id).sources:
        if source.kind == Kind.MIRROR:
            continue  # the backend has its own spare
        try:
            now = now_kyiv()
            schedules = await source.fetch(Fetcher(session, source.hosts), now)
        except Exception as ex:  # one broken source must not stop the others
            error = ex
            continue
        if now.date() in schedules:
            return schedules
        answered = schedules if answered is None else answered
    if answered is None:
        raise error or RuntimeError("no source")
    return answered


async def keep_fresh(app, region, operator_id):
    while True:
        try:
            app["cache"][region] = (time.monotonic(), to_json(await read(app["session"], operator_id)))
        except Exception as ex:
            logging.warning("%s was not read: %s", region, type(ex).__name__)
        await asyncio.sleep(REFRESH)


async def schedule(request):
    region = request.match_info["region"]
    if region not in REGIONS:
        raise web.HTTPNotFound()
    entry = request.app["cache"].get(region)
    if entry is None or time.monotonic() - entry[0] > MAX_AGE:
        raise web.HTTPServiceUnavailable()
    return web.json_response(entry[1])


async def health(request):
    return web.Response(text="ok")


async def background(app):
    url = os.environ.get("RENDER_EXTERNAL_URL")
    if url:
        logging.info("Set this in the backend environment: COLLECTOR_URL=%s", url)
    app["session"] = new_session()
    tasks = [asyncio.create_task(keep_fresh(app, r, o)) for r, o in REGIONS.items()]
    yield
    for task in tasks:
        task.cancel()
    await app["session"].close()


def create_app():
    app = web.Application()
    app["cache"] = {}
    app.router.add_get("/health", health)
    app.router.add_get("/{region}", schedule)
    app.cleanup_ctx.append(background)
    return app


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    web.run_app(create_app(), port=int(os.environ.get("PORT", "8090")))
