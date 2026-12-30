"""Reads every region once and writes the answers as static files for GitHub Pages."""
import asyncio
import json
import logging
from pathlib import Path

from ua_outages.http import new_session

from collector import REGIONS, read, to_json


async def publish(session, folder, region, operator_id):
    try:
        data = to_json(await asyncio.wait_for(read(session, operator_id), 90))
    except Exception as ex:  # no file = the backend takes its spare for this region
        logging.warning("%s was not read: %s", region, type(ex).__name__)
        return False
    (folder / region).write_text(json.dumps(data), encoding="utf-8")
    return True


async def main(folder=Path("site")):
    folder.mkdir(exist_ok=True)
    async with new_session() as session:
        results = await asyncio.gather(*(publish(session, folder, r, o) for r, o in REGIONS.items()))
    logging.info("%d of %d regions published", sum(results), len(results))
    if not any(results):
        raise SystemExit("Nothing was read, the published files are left as they are")
    (folder / "health.html").write_text("ok", encoding="utf-8")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
