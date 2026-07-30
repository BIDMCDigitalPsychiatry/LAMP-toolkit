"""
Activities test fixtures with known expected values.

These fixtures provide survey and cognitive game data with manually
calculated expected outcomes for testing.

Survey Data Schema:
    - timestamp: Event timestamp (ms)
    - survey: Survey name
    - item: Question text
    - value: Response value
    - duration: Time spent on question (ms)

Game Data Schema:
    - timestamp: Event timestamp (ms)
    - duration: Total game duration (ms)
    - activity: Activity ID
    - static_data: Summary data (score, attempts, etc.)
    - temporal_slices: List of individual attempts
"""

from typing import List, Dict, Any

import pandas as pd

# Constants
MS_IN_SECOND = 1000
MS_IN_MINUTE = 60 * MS_IN_SECOND

# Base timestamp
BASE_TIMESTAMP = 1700028000000  # 2023-11-15 08:00:00 UTC


# ============================================================================
# SURVEY FIXTURES
# ============================================================================


def create_phq9_responses() -> pd.DataFrame:
    """
    Create PHQ-9 survey responses for testing.

    PHQ-9 is a 9-item depression screening tool.
    Each item is scored 0-3 (Not at all, Several days, More than half, Nearly every day).

    Responses:
    - Q1 (little interest): "Several days" = 1
    - Q2 (feeling down): "More than half the days" = 2
    - Q3 (trouble sleeping): "Not at all" = 0
    - Q4 (feeling tired): "Several days" = 1
    - Q5 (poor appetite): "Not at all" = 0
    - Q6 (feeling bad about yourself): "Several days" = 1
    - Q7 (trouble concentrating): "More than half the days" = 2
    - Q8 (moving slowly/fidgety): "Not at all" = 0
    - Q9 (thoughts of self-harm): "Not at all" = 0

    Expected PHQ-9 total: 1+2+0+1+0+1+2+0+0 = 7 (Mild depression)
    """
    responses = [
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Little interest or pleasure in doing things",
            "value": "Several days",
            "duration": 3000,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Feeling down, depressed, or hopeless",
            "value": "More than half the days",
            "duration": 2500,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Trouble falling or staying asleep, or sleeping too much",
            "value": "Not at all",
            "duration": 2000,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Feeling tired or having little energy",
            "value": "Several days",
            "duration": 2200,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Poor appetite or overeating",
            "value": "Not at all",
            "duration": 1800,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Feeling bad about yourself",
            "value": "Several days",
            "duration": 2100,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Trouble concentrating on things",
            "value": "More than half the days",
            "duration": 2400,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Moving or speaking slowly or being fidgety",
            "value": "Not at all",
            "duration": 1900,
        },
        {
            "timestamp": BASE_TIMESTAMP,
            "survey": "PHQ-9",
            "item": "Thoughts of self-harm",
            "value": "Not at all",
            "duration": 1500,
        },
    ]
    return pd.DataFrame(responses)


def create_gad7_responses() -> pd.DataFrame:
    """
    Create GAD-7 survey responses for testing.

    GAD-7 is a 7-item anxiety screening tool.
    Each item is scored 0-3.

    Responses (total = 10, Moderate anxiety):
    - Q1: 2
    - Q2: 1
    - Q3: 2
    - Q4: 1
    - Q5: 1
    - Q6: 2
    - Q7: 1
    """
    responses = [
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_MINUTE,
            "survey": "GAD-7",
            "item": "Feeling nervous, anxious, or on edge",
            "value": "More than half the days",
            "duration": 2500,
        },
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_MINUTE,
            "survey": "GAD-7",
            "item": "Not being able to stop or control worrying",
            "value": "Several days",
            "duration": 2200,
        },
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_MINUTE,
            "survey": "GAD-7",
            "item": "Worrying too much about different things",
            "value": "More than half the days",
            "duration": 2100,
        },
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_MINUTE,
            "survey": "GAD-7",
            "item": "Trouble relaxing",
            "value": "Several days",
            "duration": 1900,
        },
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_MINUTE,
            "survey": "GAD-7",
            "item": "Being so restless that it is hard to sit still",
            "value": "Several days",
            "duration": 2000,
        },
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_MINUTE,
            "survey": "GAD-7",
            "item": "Becoming easily annoyed or irritable",
            "value": "More than half the days",
            "duration": 2300,
        },
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_MINUTE,
            "survey": "GAD-7",
            "item": "Feeling afraid as if something awful might happen",
            "value": "Several days",
            "duration": 2400,
        },
    ]
    return pd.DataFrame(responses)


def create_no_survey_responses() -> pd.DataFrame:
    """Create empty survey data."""
    return pd.DataFrame(columns=["timestamp", "survey", "item", "value", "duration"])


# PHQ-9 scoring dictionary
PHQ9_SCORING_DICT = {
    "category_list": ["depression"],
    "questions": {
        "Little interest or pleasure in doing things": {
            "category": "depression",
            "scoring": "phq_scale",
        },
        "Feeling down, depressed, or hopeless": {"category": "depression", "scoring": "phq_scale"},
        "Trouble falling or staying asleep, or sleeping too much": {
            "category": "depression",
            "scoring": "phq_scale",
        },
        "Feeling tired or having little energy": {"category": "depression", "scoring": "phq_scale"},
        "Poor appetite or overeating": {"category": "depression", "scoring": "phq_scale"},
        "Feeling bad about yourself": {"category": "depression", "scoring": "phq_scale"},
        "Trouble concentrating on things": {"category": "depression", "scoring": "phq_scale"},
        "Moving or speaking slowly or being fidgety": {
            "category": "depression",
            "scoring": "phq_scale",
        },
        "Thoughts of self-harm": {"category": "depression", "scoring": "phq_scale"},
    },
    "phq_scale": {
        "Not at all": 0,
        "Several days": 1,
        "More than half the days": 2,
        "Nearly every day": 3,
    },
}

GAD7_SCORING_DICT = {
    "category_list": ["anxiety"],
    "questions": {
        "Feeling nervous, anxious, or on edge": {"category": "anxiety", "scoring": "gad_scale"},
        "Not being able to stop or control worrying": {
            "category": "anxiety",
            "scoring": "gad_scale",
        },
        "Worrying too much about different things": {"category": "anxiety", "scoring": "gad_scale"},
        "Trouble relaxing": {"category": "anxiety", "scoring": "gad_scale"},
        "Being so restless that it is hard to sit still": {
            "category": "anxiety",
            "scoring": "gad_scale",
        },
        "Becoming easily annoyed or irritable": {"category": "anxiety", "scoring": "gad_scale"},
        "Feeling afraid as if something awful might happen": {
            "category": "anxiety",
            "scoring": "gad_scale",
        },
    },
    "gad_scale": {
        "Not at all": 0,
        "Several days": 1,
        "More than half the days": 2,
        "Nearly every day": 3,
    },
}


# ============================================================================
# GAME FIXTURES
# ============================================================================


def create_jewels_a_game() -> pd.DataFrame:
    """
    Create Jewels A game data for testing.

    Game session with 2 levels:
    - Level 1: 4 attempts, 3 correct (75%), avg tap time = 500ms
    - Level 2: 5 attempts, 4 correct (80%), avg tap time = 400ms

    Expected:
    - Level 1: perc_correct = 0.75, avg_tap_time = 500, jewels_collected = 3
    - Level 2: perc_correct = 0.80, avg_tap_time = 400, jewels_collected = 4
    """
    game_data = [
        {
            "timestamp": BASE_TIMESTAMP,
            "duration": 10000,
            "activity": "jewels_a_test",
            "static_data": {
                "point": 1,
                "score": 175,
                "total_attempts": 9,
                "total_bonus_collected": 0,
                "total_jewels_collected": 7,
            },
            "temporal_slices": [
                # Level 1: 4 attempts, 3 correct
                {"duration": 500, "item": 1, "level": 1, "status": True, "value": None},
                {"duration": 500, "item": 2, "level": 1, "status": True, "value": None},
                {"duration": 500, "item": 3, "level": 1, "status": False, "value": None},
                {"duration": 500, "item": 4, "level": 1, "status": True, "value": None},
                # Level 2: 5 attempts, 4 correct
                {"duration": 400, "item": 1, "level": 2, "status": True, "value": None},
                {"duration": 400, "item": 2, "level": 2, "status": True, "value": None},
                {"duration": 400, "item": 3, "level": 2, "status": True, "value": None},
                {"duration": 400, "item": 4, "level": 2, "status": False, "value": None},
                {"duration": 400, "item": 5, "level": 2, "status": True, "value": None},
            ],
        }
    ]
    return pd.DataFrame(game_data)


def create_spatial_span_game() -> pd.DataFrame:
    """
    Create Spatial Span game data for testing.

    Game session with 3 levels:
    - Level 1 (sequence length 3): 100% correct
    - Level 2 (sequence length 4): 75% correct
    - Level 3 (sequence length 5): 60% correct
    """
    game_data = [
        {
            "timestamp": BASE_TIMESTAMP,
            "duration": 15000,
            "activity": "spatial_span_test",
            "static_data": {"score": 100},
            "temporal_slices": [
                # Level 1: 3 attempts, 3 correct
                {"duration": 600, "item": 1, "level": 1, "status": True, "value": None},
                {"duration": 550, "item": 2, "level": 1, "status": True, "value": None},
                {"duration": 580, "item": 3, "level": 1, "status": True, "value": None},
                # Level 2: 4 attempts, 3 correct
                {"duration": 700, "item": 1, "level": 2, "status": True, "value": None},
                {"duration": 650, "item": 2, "level": 2, "status": True, "value": None},
                {"duration": 680, "item": 3, "level": 2, "status": False, "value": None},
                {"duration": 690, "item": 4, "level": 2, "status": True, "value": None},
                # Level 3: 5 attempts, 3 correct
                {"duration": 800, "item": 1, "level": 3, "status": True, "value": None},
                {"duration": 750, "item": 2, "level": 3, "status": False, "value": None},
                {"duration": 780, "item": 3, "level": 3, "status": True, "value": None},
                {"duration": 820, "item": 4, "level": 3, "status": False, "value": None},
                {"duration": 790, "item": 5, "level": 3, "status": True, "value": None},
            ],
        }
    ]
    return pd.DataFrame(game_data)


def create_no_game_data() -> pd.DataFrame:
    """Create empty game data."""
    return pd.DataFrame(
        columns=["timestamp", "duration", "activity", "static_data", "temporal_slices"]
    )


# Expected values for tests
EXPECTED_PHQ9 = {
    "total_score": 7,  # 1+2+0+1+0+1+2+0+0 = 7
    "severity": "Mild",  # 5-9 = Mild depression
}

EXPECTED_GAD7 = {
    "total_score": 10,  # 2+1+2+1+1+2+1 = 10
    "severity": "Moderate",  # 10-14 = Moderate anxiety
}

EXPECTED_JEWELS_A = {
    "level_1": {
        "perc_correct": 0.75,  # 3/4
        "avg_tap_time": 500.0,
        "jewels_collected": 3,
    },
    "level_2": {
        "perc_correct": 0.80,  # 4/5
        "avg_tap_time": 400.0,
        "jewels_collected": 4,
    },
}

EXPECTED_SPATIAL_SPAN = {
    "level_1": {
        "perc_correct": 1.0,  # 3/3
    },
    "level_2": {
        "perc_correct": 0.75,  # 3/4
    },
    "level_3": {
        "perc_correct": 0.6,  # 3/5
    },
}
