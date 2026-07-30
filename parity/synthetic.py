"""
Generate the synthetic parity data store from toolkit's own test fixtures.

Each fixture DataFrame row becomes a sensor event record:
    {"timestamp": <ms>, "sensor": "<origin>", "data": {<all other columns>}}

Participants:
    synthetic-clean : one well-behaved day per sensor + surveys
    synthetic-empty : no events (edge case)

Usage:  python -m parity.synthetic          (writes parity/data/synthetic/)
"""

import importlib
import json
import math
from pathlib import Path

OUT = Path(__file__).parent / "data" / "synthetic"

# fixture module -> [(candidate generator names, sensor origin)]
FIXTURE_MAP = [
    ("tests.fixtures.location_fixtures", [(["create_one_day_pattern"], "lamp.gps")]),
    (
        "tests.fixtures.screen_fixtures",
        [
            (["create_typical_day_screen"], "lamp.device_state"),
            (["create_typical_device_usage"], "com.apple.sensorkit.device_usage"),
        ],
    ),
    (
        "tests.fixtures.communication_fixtures",
        [
            (["create_typical_day_calls"], "lamp.telephony"),
            (["create_typical_day_messages"], "lamp.messages_usage"),
        ],
    ),
    (
        "tests.fixtures.health_motion_fixtures",
        [
            (["create_typical_day_steps"], "lamp.steps"),
            (["create_typical_night_sleep"], "lamp.sleep"),
            (["create_typical_day_battery"], "lamp.device_state"),
            (["create_simple_accelerometer", "create_varied_accelerometer"], "lamp.accelerometer"),
        ],
    ),
    ("tests.fixtures.device_fixtures", [(["create_typical_nearby_devices"], "lamp.nearby_device")]),
    ("tests.fixtures.heart_rate_fixtures", [(["create_simple_heart_rate"], "lamp.heart_rate")]),
]

SURVEY_ACTIVITIES = [
    {"id": "parity_survey_001", "name": "Parity Mood Survey", "spec": "lamp.survey"},
]

SURVEY_EVENTS = [
    {
        "timestamp": 1_700_030_000_000,
        "activity": "parity_survey_001",
        "duration": 120_000,
        "temporal_slices": [
            {"item": "I felt happy today", "value": "Agree", "duration": 5000},
            {"item": "I felt anxious today", "value": "Disagree", "duration": 3000},
        ],
    },
    # exact-duplicate slices with shorter duration: exercises the dedup rule
    {
        "timestamp": 1_700_030_100_000,
        "activity": "parity_survey_001",
        "duration": 60_000,
        "temporal_slices": [
            {"item": "I felt happy today", "value": "Agree", "duration": 5000},
            {"item": "I felt anxious today", "value": "Disagree", "duration": 3000},
        ],
    },
]


def _jsonable(value):
    if isinstance(value, float) and math.isnan(value):
        return None
    if hasattr(value, "item"):  # numpy scalars
        return value.item()
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    return value


def df_to_events(df, origin):
    events = []
    for rec in df.to_dict("records"):
        ts = int(rec.pop("timestamp"))
        data = {k: _jsonable(v) for k, v in rec.items()}
        events.append({"timestamp": ts, "sensor": origin, "data": data})
    return events


def find_generator(module, candidates):
    for name in candidates:
        fn = getattr(module, name, None)
        if callable(fn):
            return fn, name
    # fallback: any create_* returning a DataFrame with a timestamp column
    for name in dir(module):
        if name.startswith("create_"):
            return getattr(module, name), name
    return None, None


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    sensor_events, notes = [], []
    for module_path, wants in FIXTURE_MAP:
        try:
            module = importlib.import_module(module_path)
        except Exception as e:
            notes.append(f"SKIP {module_path}: import failed ({e})")
            continue
        for candidates, origin in wants:
            fn, used = find_generator(module, candidates)
            if fn is None:
                notes.append(f"SKIP {origin}: no generator in {module_path}")
                continue
            try:
                df = fn()
                events = df_to_events(df, origin)
                sensor_events.extend(events)
                notes.append(f"OK   {origin}: {len(events)} events via {used}")
            except Exception as e:
                notes.append(f"SKIP {origin}: {used} failed ({type(e).__name__}: {e})")

    clean = OUT / "synthetic-clean"
    clean.mkdir(exist_ok=True)
    (clean / "sensor_events.json").write_text(json.dumps(sensor_events, indent=1))
    (clean / "activities.json").write_text(json.dumps(SURVEY_ACTIVITIES, indent=1))
    (clean / "activity_events.json").write_text(json.dumps(SURVEY_EVENTS, indent=1))

    empty = OUT / "synthetic-empty"
    empty.mkdir(exist_ok=True)
    for f in ("sensor_events", "activities", "activity_events"):
        (empty / f"{f}.json").write_text("[]")

    (OUT / "GENERATION_NOTES.txt").write_text("\n".join(notes) + "\n")
    print("\n".join(notes))
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
