"""
Feature extraction modules organized by domain.

Submodules:
- location: GPS/mobility features (hometime, entropy, trips, etc.)
- screen: Screen usage features (screen_duration, unlocks, etc.)
- communication: Call/SMS features (call_number, text_degree, etc.)
- health: Health features (step_count, sleep_duration, etc.)
- motion: Accelerometer/motion features (acc_jerk, etc.)
- device: Device-level features (app_time, data_quality, etc.)
- activities: Survey and game features

Registry:
- register_feature: Decorator to register features with metadata
- get_feature: Get feature metadata by name
- list_features: List all registered features
"""

from lamp_toolkit.features import (
    activities,
    communication,
    device,
    health,
    location,
    motion,
    screen,
)
from lamp_toolkit.features.registry import (
    FEATURE_REGISTRY,
    FeatureMetadata,
    feature_summary,
    get_feature,
    get_features_by_data_source,
    list_categories,
    list_features,
    register_feature,
)

__all__ = [
    # Submodules
    "location",
    "screen",
    "communication",
    "health",
    "motion",
    "device",
    "activities",
    # Registry
    "register_feature",
    "get_feature",
    "list_features",
    "list_categories",
    "get_features_by_data_source",
    "feature_summary",
    "FEATURE_REGISTRY",
    "FeatureMetadata",
]
