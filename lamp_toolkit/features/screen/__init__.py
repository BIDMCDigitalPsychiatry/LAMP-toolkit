"""
Screen and device usage features.

Features:
- screen_active: Active screen periods (primary)
- screen_duration: Total screen-on time
- screen_unlocks: Number of screen unlocks
- screen_unlock_duration: Average unlock session length
- screen_wakes: Number of screen wakes
- inactive_duration: Device inactive time
"""

from lamp_toolkit.features.screen.screen_active import screen_active
from lamp_toolkit.features.screen.screen_duration import screen_duration
from lamp_toolkit.features.screen.screen_unlocks import screen_unlocks
from lamp_toolkit.features.screen.screen_unlock_duration import screen_unlock_duration
from lamp_toolkit.features.screen.screen_wakes import screen_wakes
from lamp_toolkit.features.screen.inactive_duration import inactive_duration

__all__ = [
    "screen_active",
    "screen_duration",
    "screen_unlocks",
    "screen_unlock_duration",
    "screen_wakes",
    "inactive_duration",
]
