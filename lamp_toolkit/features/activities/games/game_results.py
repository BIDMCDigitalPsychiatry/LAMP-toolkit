"""
Game results aggregation.

Provides average metrics for cognitive game sessions.
"""

from typing import Any, Dict, List, Optional


def game_results(
    game_scores: List[Dict[str, Any]],
) -> Optional[float]:
    """
    Calculate average game metric across all levels/sessions.

    The metric averaged depends on the game type:
    - Jewels A/B, Spatial Span, Digit Span, Cats and Dogs: avg_tap_time
    - Pop the Bubbles: avg_NO_go_perc_correct
    - Balloon Risk: avg_pumps

    Parameters
    ----------
    game_scores : list
        List of score dicts from game_level_scores(), with keys like:
        - start, end, level
        - avg_tap_time (most games)
        - avg_NO_go_perc_correct (pop_the_bubbles)
        - avg_pumps (balloon_risk)

    Returns
    -------
    float or None
        Average metric value, or None if no data.
    """
    if not game_scores:
        return None

    # Determine which metric to average based on available keys
    if len(game_scores) == 0:
        return None

    first_score = game_scores[0]

    if "avg_tap_time" in first_score:
        values = [s["avg_tap_time"] for s in game_scores if s.get("avg_tap_time") is not None]
    elif "avg_NO_go_perc_correct" in first_score:
        values = [
            s["avg_NO_go_perc_correct"]
            for s in game_scores
            if s.get("avg_NO_go_perc_correct") is not None
        ]
    elif "avg_pumps" in first_score:
        values = [s["avg_pumps"] for s in game_scores if s.get("avg_pumps") is not None]
    else:
        return None

    if not values:
        return None

    return sum(values) / len(values)
