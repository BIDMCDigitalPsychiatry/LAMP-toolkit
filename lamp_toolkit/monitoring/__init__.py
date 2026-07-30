"""
Operational monitoring utilities.

Modules:
- engagement: Track participant engagement
- geographic: GPS boundary validation
- data_quality: Sensor data quality metrics
"""

from lamp_toolkit.monitoring.data_quality import (
    calculate_accelerometer_dq,
    calculate_days_since_dq_threshold,
    calculate_gps_dq,
    calculate_gps_dq_past_24h,
    generate_dq_summary,
    get_sensor_availability,
    gps_dq,
)
from lamp_toolkit.monitoring.engagement import (
    calculate_days_since_last_activity,
    calculate_days_since_last_login,
    calculate_engagement_score,
    get_engagement_timeline,
    get_login_frequency,
    identify_disengaged,
)
from lamp_toolkit.monitoring.geographic import (
    BOUNDARIES,
    calculate_gps_mobility_range,
    detect_gps_outliers,
    get_gps_coordinate_range,
    validate_gps_in_bounds,
)

__all__ = [
    # engagement
    "calculate_days_since_last_login",
    "get_login_frequency",
    "calculate_days_since_last_activity",
    "get_engagement_timeline",
    "calculate_engagement_score",
    "identify_disengaged",
    # geographic
    "BOUNDARIES",
    "validate_gps_in_bounds",
    "get_gps_coordinate_range",
    "detect_gps_outliers",
    "calculate_gps_mobility_range",
    # data_quality
    "gps_dq",
    "calculate_gps_dq",
    "calculate_gps_dq_past_24h",
    "calculate_days_since_dq_threshold",
    "calculate_accelerometer_dq",
    "get_sensor_availability",
    "generate_dq_summary",
]
