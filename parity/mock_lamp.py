"""
Mock LAMP API layer for offline parity runs.

Replaces the SDK's read singletons so BOTH libraries (cortex's decorator
fetchers and toolkit's data_fetchers) are served from local JSON files.
Server-write calls are recorded, never executed.

Faithful to the server behaviors cortex depends on (verified against
cortex/feature_types.py):
- responses are ``{"data": [...]}``, sorted newest-first
- ``_from`` is an inclusive lower bound; ``to`` is treated as an EXCLUSIVE
  upper bound (cortex paginates by re-querying with ``to=<oldest seen>``;
  an inclusive bound would loop forever)
- ``_limit`` caps each page (server max 10000)
- ``origin`` filters sensor events by sensor name

Install AFTER importing cortex (cortex calls LAMP.connect() at import,
which rebuilds the singletons the mock overwrites).
"""

import json
from pathlib import Path


class DataStore:
    """Per-participant JSON files: activities / activity_events / sensor_events."""

    def __init__(self, root):
        self.root = Path(root)
        self._cache = {}

    def participants(self):
        return sorted(p.name for p in self.root.iterdir() if p.is_dir())

    def _load(self, participant, name):
        key = (participant, name)
        if key not in self._cache:
            path = self.root / participant / f"{name}.json"
            self._cache[key] = json.loads(path.read_text()) if path.exists() else []
        return self._cache[key]

    def activities(self, participant):
        return self._load(participant, "activities")

    def activity_events(self, participant):
        return self._load(participant, "activity_events")

    def sensor_events(self, participant, origin=None):
        events = self._load(participant, "sensor_events")
        if origin is not None:
            events = [e for e in events if e.get("sensor") == origin]
        return events


def _window(events, _from=None, to=None, _limit=None):
    """Apply server query semantics: bounds, newest-first sort, page cap.

    `_limit` of None or 0 means "no cap" (toolkit's fetchers pass _limit=0
    for unlimited; the real server treats 0 as no explicit limit)."""
    out = [e for e in events
           if (_from is None or e["timestamp"] >= _from)
           and (to is None or e["timestamp"] < to)]
    out.sort(key=lambda e: e["timestamp"], reverse=True)
    if _limit:
        out = out[: int(_limit)]
    return out


class MockRecorder:
    """Captures attempted server writes so the report can surface them."""

    def __init__(self):
        self.set_attachment_calls = []

    def set_attachment(self, participant, target, attachment_key=None, body=None, **kw):
        self.set_attachment_calls.append(
            {"participant": participant, "key": attachment_key})
        return {}


def install(data_dir):
    """Patch the LAMP singletons to serve from `data_dir`. Returns (store, recorder)."""
    import LAMP

    store = DataStore(data_dir)
    recorder = MockRecorder()

    def sensor_events(participant_id, origin=None, _from=None, to=None,
                      _limit=None, **kw):
        events = store.sensor_events(participant_id, origin=origin)
        return {"data": _window(events, _from, to, _limit)}

    def activity_events(participant_id, _from=None, to=None, _limit=None, **kw):
        events = store.activity_events(participant_id)
        return {"data": _window(events, _from, to, _limit)}

    def activities(participant_id, **kw):
        return {"data": store.activities(participant_id)}

    def get_attachment(*args, **kw):
        # Mimic "no such attachment" — cortex catches ApiException where it cares.
        raise LAMP.ApiException(status=404, reason="mocked: no attachments offline")

    def apply_patches():
        LAMP.SensorEvent.all_by_participant = sensor_events
        LAMP.ActivityEvent.all_by_participant = activity_events
        LAMP.Activity.all_by_participant = activities
        LAMP.Type.set_attachment = recorder.set_attachment
        LAMP.Type.get_attachment = get_attachment

    apply_patches()

    # Some cortex features (data_quality, step_count) call LAMP.connect()
    # inside their function bodies, which rebuilds the singletons and would
    # wipe the patches mid-run. Neutralize connect and re-apply.
    def connect_noop(*args, **kwargs):
        apply_patches()
    LAMP.connect = connect_noop

    # Belt and braces: kill the underlying HTTP layer so any unpatched code
    # path fails loudly instead of attempting the network.
    try:
        from LAMP import rest as _rest

        def _no_network(*args, **kwargs):
            raise RuntimeError(
                "parity harness: network access blocked — an unmocked LAMP "
                "call path was hit; report this in DIVERGENCES.md")
        _rest.RESTClientObject.request = _no_network
    except Exception:
        pass

    return store, recorder
