from ua_outages import EMERGENCY, KYIV, DaySchedule, Outage, operator
from datetime import date, datetime

from collector import REGIONS, to_json


def test_every_region_has_its_own_source():
    for operator_id in REGIONS.values():
        assert operator(operator_id).sources


def test_converts_schedule_to_json():
    day = date(2026, 12, 30)
    outage = Outage(datetime(2026, 12, 30, 8, tzinfo=KYIV), datetime(2026, 12, 30, 10, tzinfo=KYIV))
    result = to_json({day: DaySchedule(day, groups={"1.1": (outage,), "1.1#x": ()}, notes=(EMERGENCY,))})

    assert result["days"] == {"2026-12-30": {"1.1": [
        {"start": "2026-12-30T08:00:00+02:00", "end": "2026-12-30T10:00:00+02:00", "possible": False}]}}
    assert result["notice"]
