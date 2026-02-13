"""
Cognitive game metrics.

Supported games:
- Jewels A/B
- Digit Span
- Spatial Span
- Trails B
- Balloon Risk
- Cats and Dogs
- Pop the Bubbles
"""

from lamp_toolkit.features.activities.games.game_scores import game_level_scores
from lamp_toolkit.features.activities.games.game_results import game_results
from lamp_toolkit.features.activities.games.game_performance import (
    detect_game_type,
    calculate_game_performance_metrics,
    aggregate_game_scores_by_date,
    extract_game_scores_wide,
    count_game_completions,
)

__all__ = [
    "game_level_scores",
    "game_results",
    "detect_game_type",
    "calculate_game_performance_metrics",
    "aggregate_game_scores_by_date",
    "extract_game_scores_wide",
    "count_game_completions",
]
