"""
Feature registry: one entry per compared feature.

cortex / toolkit values are dotted callable paths, resolved lazily.
Both sides are invoked in participant-id mode with identical
(id, start, end, resolution) so the mocked LAMP layer serves both.

tolerance: {"kind": "exact" | "rel" | "abs", "value": float}
extra_*: additional kwargs a side needs.
"""

MS_IN_DAY = 86_400_000

REGISTRY = {
    # location ------------------------------------------------------------
    "hometime": {
        "cortex": "cortex.secondary.hometime.hometime",
        "toolkit": "lamp_toolkit.features.location.hometime.hometime",
        "tolerance": {"kind": "rel", "value": 0.01},
    },
    "entropy": {
        "cortex": "cortex.secondary.entropy.entropy",
        "toolkit": "lamp_toolkit.features.location.entropy.entropy",
        "tolerance": {"kind": "abs", "value": 1e-6},
    },
    "trip_distance": {
        "cortex": "cortex.secondary.trip_distance.trip_distance",
        "toolkit": "lamp_toolkit.features.location.trip_distance.trip_distance",
        "tolerance": {"kind": "rel", "value": 0.01},
        "note": "cortex has a known wrong-return-key bug in one branch",
    },
    "trip_duration": {
        "cortex": "cortex.secondary.trip_duration.trip_duration",
        "toolkit": "lamp_toolkit.features.location.trip_duration.trip_duration",
        "tolerance": {"kind": "rel", "value": 0.01},
    },
    # screen --------------------------------------------------------------
    "screen_duration": {
        "cortex": "cortex.secondary.screen_duration.screen_duration",
        "toolkit": "lamp_toolkit.features.screen.screen_duration.screen_duration",
        "tolerance": {"kind": "exact"},
    },
    "screen_unlocks": {
        "cortex": "cortex.secondary.screen_unlocks.screen_unlocks",
        "toolkit": "lamp_toolkit.features.screen.screen_unlocks.screen_unlocks",
        "tolerance": {"kind": "exact"},
    },
    "screen_wakes": {
        "cortex": "cortex.secondary.screen_wakes.screen_wakes",
        "toolkit": "lamp_toolkit.features.screen.screen_wakes.screen_wakes",
        "tolerance": {"kind": "exact"},
    },
    "screen_unlock_duration": {
        "cortex": "cortex.secondary.screen_unlock_duration.screen_unlock_duration",
        "toolkit": "lamp_toolkit.features.screen.screen_unlock_duration.screen_unlock_duration",
        "tolerance": {"kind": "exact"},
    },
    "inactive_duration": {
        "cortex": "cortex.secondary.inactive_duration.inactive_duration",
        "toolkit": "lamp_toolkit.features.screen.inactive_duration.inactive_duration",
        "tolerance": {"kind": "rel", "value": 0.01},
    },
    # communication --------------------------------------------------------
    "call_number": {
        "cortex": "cortex.secondary.call_number.call_number",
        "toolkit": "lamp_toolkit.features.communication.call_number.call_number",
        "tolerance": {"kind": "exact"},
    },
    "call_duration": {
        "cortex": "cortex.secondary.call_duration.call_duration",
        "toolkit": "lamp_toolkit.features.communication.call_duration.call_duration",
        "tolerance": {"kind": "exact"},
    },
    "call_degree": {
        "cortex": "cortex.secondary.call_degree.call_degree",
        "toolkit": "lamp_toolkit.features.communication.call_degree.call_degree",
        "tolerance": {"kind": "exact"},
    },
    "text_number": {
        "cortex": "cortex.secondary.text_number.text_number",
        "toolkit": "lamp_toolkit.features.communication.text_number.text_number",
        "tolerance": {"kind": "exact"},
    },
    "text_degree": {
        "cortex": "cortex.secondary.text_degree.text_degree",
        "toolkit": "lamp_toolkit.features.communication.text_degree.text_degree",
        "tolerance": {"kind": "exact"},
    },
    # health / device ------------------------------------------------------
    "step_count": {
        "cortex": "cortex.secondary.step_count.step_count",
        "toolkit": "lamp_toolkit.features.health.step_count.step_count",
        "tolerance": {"kind": "exact"},
        "note": "cortex queries lamp.analytics at runtime for app-version quirks",
    },
    "battery_level": {
        "cortex": "cortex.secondary.battery_level.battery_level",
        "toolkit": "lamp_toolkit.features.health.battery_level.battery_level",
        "tolerance": {"kind": "abs", "value": 1e-9},
    },
    "sleep_duration": {
        "cortex": "cortex.secondary.healthkit_sleep_duration.healthkit_sleep_duration",
        "toolkit": "lamp_toolkit.features.health.sleep_duration.sleep_duration",
        "tolerance": {"kind": "exact"},
    },
    "nearby_device_count": {
        "cortex": "cortex.secondary.nearby_device_count.nearby_device_count",
        "toolkit": "lamp_toolkit.features.device.nearby_device_count.nearby_device_count",
        "tolerance": {"kind": "exact"},
    },
    "data_quality": {
        "cortex": "cortex.secondary.data_quality.data_quality",
        "toolkit": "lamp_toolkit.features.device.data_quality.data_quality",
        "tolerance": {"kind": "abs", "value": 1e-6},
        "extra_cortex": {"feature": "gps"},
        "extra_toolkit": {"feature": "gps"},
    },
}


def resolve(path):
    module_path, _, attr = path.rpartition(".")
    import importlib

    return getattr(importlib.import_module(module_path), attr)
