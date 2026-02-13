"""
Source normalization utilities.

Handles normalization of data source identifiers from various providers
(HealthKit, Fitbit, Garmin, SensorKit, etc.) into consistent short names.
"""

import re
from typing import Optional, Dict, List

# Known short source names (already normalized, pass through as-is)
KNOWN_SHORT_SOURCES = {
    # LAMP internal sources (from fetchers)
    'native',      # Native phone sensors (GPS, accelerometer, pedometer, etc.)
    'telephony',   # Direct telephony logs
    'sensorkit',   # SensorKit aggregated data (iOS)
    'sms',         # Direct SMS logs
    # Wearable vendors
    'apple_watch',
    'apple_phone',
    'apple_health',
    'fitbit',
    'garmin',
    'oura',
    'withings',
    'samsung_health',
    'google_fit',
    'xiaomi',
    'mi_fit',
    'huawei_health',
}

# Regex patterns for source normalization
# Order matters - more specific patterns should come first
SOURCE_PATTERNS: List[tuple] = [
    # Apple HealthKit with device type
    (r"com\.apple\.health\.[\w-]*watch[\w-]*", "apple_watch"),
    (r"com\.apple\.health\.[\w-]*phone[\w-]*", "apple_phone"),
    (r"com\.apple\.health\.[A-F0-9-]{36}", "apple_health"),  # UUID pattern
    (r"com\.apple\.health", "apple_health"),

    # Apple SensorKit
    (r"com\.apple\.sensorkit", "sensorkit"),

    # Fitbit
    (r"com\.fitbit\.[\w.-]*", "fitbit"),
    (r"fitbit", "fitbit"),

    # Garmin
    (r"com\.garmin\.[\w.-]*", "garmin"),
    (r"garmin", "garmin"),

    # Oura
    (r"com\.ouraring\.[\w.-]*", "oura"),
    (r"oura", "oura"),

    # Withings
    (r"com\.withings\.[\w.-]*", "withings"),

    # Samsung Health
    (r"com\.samsung\.health[\w.-]*", "samsung_health"),
    (r"com\.sec\.android\.app\.shealth", "samsung_health"),

    # Google Fit
    (r"com\.google\.android\.gms\.fitness", "google_fit"),
    (r"com\.google\.android\.apps\.fitness", "google_fit"),

    # Xiaomi/Mi Fit
    (r"com\.xiaomi\.[\w.-]*", "xiaomi"),
    (r"com\.mi\.[\w.-]*", "mi_fit"),

    # Huawei Health
    (r"com\.huawei\.health[\w.-]*", "huawei_health"),

    # Generic Android
    (r"com\.google\.android[\w.-]*", "android"),

    # LAMP internal
    (r"lamp\.[\w.-]+", "lamp"),
]

# Compiled regex patterns for performance
_COMPILED_PATTERNS = [(re.compile(pattern, re.IGNORECASE), name)
                       for pattern, name in SOURCE_PATTERNS]


def normalize_source(source: Optional[str]) -> str:
    """
    Normalize a source identifier to a short, consistent name.

    Parameters
    ----------
    source : str or None
        Raw source identifier (e.g., 'com.apple.health.D18D557D-80BF-4452-B602-F45131C464C4')
        or already-normalized short name (e.g., 'telephony', 'sensorkit')

    Returns
    -------
    str
        Normalized source name (e.g., 'apple_health')
        Returns 'unknown' if source is None or doesn't match any pattern.

    Examples
    --------
    >>> normalize_source('com.apple.health.watch')
    'apple_watch'
    >>> normalize_source('com.apple.health.D18D557D-80BF-4452-B602-F45131C464C4')
    'apple_health'
    >>> normalize_source('com.fitbit.FitbitMobileSdk')
    'fitbit'
    >>> normalize_source('telephony')  # Already normalized
    'telephony'
    >>> normalize_source('sensorkit')  # Already normalized
    'sensorkit'
    >>> normalize_source(None)
    'unknown'
    """
    if source is None:
        return "unknown"

    source_str = str(source).strip()
    if not source_str:
        return "unknown"

    # Check if already a known short source name
    if source_str in KNOWN_SHORT_SOURCES:
        return source_str

    # Try regex patterns
    for pattern, name in _COMPILED_PATTERNS:
        if pattern.search(source_str):
            return name

    # If no pattern matches, try to extract a meaningful short name
    # e.g., "com.example.app" -> "example"
    parts = source_str.split(".")
    if len(parts) >= 2:
        # Skip 'com', 'org', etc. and take the next meaningful part
        for part in parts[1:]:
            if part and len(part) > 2 and not re.match(r'^[A-F0-9-]{8,}$', part):
                return part.lower().replace("-", "_")

    return "unknown"


def get_unique_sources(sources: List[Optional[str]]) -> Dict[str, str]:
    """
    Get mapping of raw sources to normalized names for a list of sources.

    Parameters
    ----------
    sources : list of str
        List of raw source identifiers

    Returns
    -------
    dict
        Mapping of raw source -> normalized name

    Examples
    --------
    >>> sources = ['com.apple.health.watch', 'com.fitbit.sdk', None]
    >>> get_unique_sources(sources)
    {'com.apple.health.watch': 'apple_watch', 'com.fitbit.sdk': 'fitbit', None: 'unknown'}
    """
    unique = set(sources)
    return {src: normalize_source(src) for src in unique}


def has_multiple_sources(sources: List[Optional[str]]) -> bool:
    """
    Check if there are multiple distinct sources (after normalization).

    Parameters
    ----------
    sources : list of str
        List of raw source identifiers

    Returns
    -------
    bool
        True if there are multiple distinct normalized sources
    """
    normalized = set(normalize_source(s) for s in sources)
    # Remove 'unknown' from consideration
    normalized.discard("unknown")
    return len(normalized) > 1


# LAMP sensor origins that represent different data collection methods
# This maps LAMP sensor origins to meaningful source names
LAMP_ORIGINS = {
    # Communication - LAMP direct vs SensorKit
    "telephony": {
        "lamp.telephony": "telephony",      # Direct call logs (individual events)
    },
    "sms": {
        "lamp.sms": "sms",                  # Direct SMS logs (individual events)
    },
    "sensorkit_calls": {
        "lamp.device_usage": "sensorkit",   # SensorKit aggregated call stats (iOS)
    },
    "sensorkit_messages": {
        "lamp.messages_usage": "sensorkit", # SensorKit aggregated message stats (iOS)
    },

    # Screen - LAMP direct vs SensorKit
    # Note: lamp.device_state and lamp.screen_state are the same (individual events)
    # lamp.device_usage contains SensorKit aggregated screen stats
    "screen_events": {
        "lamp.device_state": "lamp",        # Individual screen state events
        "lamp.screen_state": "lamp",        # Same as device_state
    },
    "screen_usage": {
        "lamp.device_usage": "sensorkit",   # SensorKit aggregated (totalScreenWakes, etc.)
    },

    # Health data - source comes from HealthKit metadata
    "steps": {
        "lamp.steps": "healthkit",
    },
    "heart_rate": {
        "lamp.heart_rate": "healthkit",
    },
    "sleep": {
        "lamp.sleep": "healthkit",
    },
}


def get_origin_name(origin: str) -> str:
    """
    Get a short name for a LAMP sensor origin.

    Parameters
    ----------
    origin : str
        LAMP sensor origin (e.g., 'lamp.telephony')

    Returns
    -------
    str
        Short name for the origin
    """
    for category, origins in LAMP_ORIGINS.items():
        if origin in origins:
            return origins[origin]

    # Default: strip 'lamp.' prefix
    if origin.startswith("lamp."):
        return origin[5:].replace(".", "_")
    return origin.replace(".", "_")
