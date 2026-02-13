"""
Cognitive game scoring functionality.

Provides scoring for LAMP cognitive assessment games.
"""

from typing import List, Dict, Any, Literal

import numpy as np
import pandas as pd


# List of supported games
SUPPORTED_GAMES = [
    "jewels_a",
    "jewels_b",
    "spatial_span",
    "digit_span",
    "balloon_risk",
    "cats_and_dogs",
    "pop_the_bubbles",
]


def game_level_scores(
    game_data: pd.DataFrame,
    game_name: str,
) -> List[Dict[str, Any]]:
    """
    Calculate level-by-level scores for cognitive games.

    Parameters
    ----------
    game_data : pd.DataFrame
        Game session data with columns:
        - timestamp: Session start time (ms)
        - duration: Total session duration (ms)
        - activity: Activity identifier
        - static_data: Summary data dict
        - temporal_slices: List of attempt dicts with:
            - duration: Attempt duration (ms)
            - item: Item number
            - level: Level number
            - status: Success (True/False)
            - value: Additional data
    game_name : str
        Name of the game. One of: jewels_a, jewels_b, spatial_span,
        digit_span, balloon_risk, cats_and_dogs, pop_the_bubbles.

    Returns
    -------
    list
        List of dicts, one per level, with:
        - start: Session start timestamp
        - end: Level end timestamp
        - level: Level number
        - perc_correct: Percentage of correct attempts (0.0-1.0)
        - avg_tap_time: Average response time (ms)
        - jewels_collected: (jewels games only) Count of correct attempts
    """
    if game_data.empty:
        return []

    if "temporal_slices" not in game_data.columns:
        return []

    results = []

    for idx in range(len(game_data)):
        row = game_data.iloc[idx]
        temporal_slices = row.get("temporal_slices", [])

        if not temporal_slices or len(temporal_slices) == 0:
            continue

        # Convert to DataFrame
        game_df = pd.DataFrame(temporal_slices)

        # Handle column naming variations
        if "status" not in game_df.columns and "type" in game_df.columns:
            game_df = game_df.rename(columns={"type": "status"})

        if "level" not in game_df.columns or "status" not in game_df.columns:
            continue

        timestamp = row.get("timestamp", 0)

        # Calculate scores for each level
        for level in np.unique(game_df["level"]):
            level_df = game_df[game_df["level"] == level]

            if len(level_df) == 0:
                continue

            # Calculate metrics
            level_duration = level_df["duration"].sum()
            positive_durations = level_df[level_df["duration"] > 0]["duration"]
            avg_tap_time = positive_durations.mean() if len(positive_durations) > 0 else 0

            # Calculate percentage correct
            perc_correct = level_df["status"].mean()

            level_result = {
                "start": timestamp,
                "end": timestamp + level_duration,
                "level": level,
                "avg_tap_time": avg_tap_time,
                "perc_correct": perc_correct,
            }

            # Add jewels-specific metrics
            if game_name in ["jewels_a", "jewels_b"]:
                level_result["jewels_collected"] = int(level_df["status"].sum())

            results.append(level_result)

    return results
