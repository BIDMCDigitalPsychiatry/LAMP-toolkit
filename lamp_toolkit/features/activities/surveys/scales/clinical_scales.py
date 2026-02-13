"""
Pre-built clinical assessment scoring dictionaries.

Provides scoring dictionaries for common clinical assessments:
- PHQ-9 (Patient Health Questionnaire - Depression)
- GAD-7 (Generalized Anxiety Disorder)
- PSQI (Pittsburgh Sleep Quality Index)

These dictionaries can be used with the survey_score() function.
"""

from typing import Dict, List, Optional


# ============================================================================
# PHQ-9 (Patient Health Questionnaire - Depression)
# ============================================================================

PHQ9_QUESTIONS = [
    "Over the past week, I have felt little interest or pleasure in doing things.",
    "Over the past week, I have felt down, depressed, or hopeless.",
    "Over the past week, I have had trouble falling asleep, starting asleep, or sleeping too much.",
    "Over the past week, I have felt tired or have had little energy.",
    "Over the past week, I have experienced poor appetite or overeating.",
    "Over the past week, I have felt bad about myself, or that I am a failure or have let down myself or my family.",
    "Over the past week, I have had trouble concentrating on things such as reading the newspaper or watching television.",
    "Over the past week, I have found myself moving or speaking so slowly that other people could have noticed. Or the opposite - being so fidgety or restless that I have been moving around a lot more than usual.",
    "Over the past week, I have had thoughts that I would be better off dead, or thoughts of hurting myself.",
]

# Standard PHQ-9 response mapping
PHQ9_VALUE_MAP = {
    "Not at all": 0,
    "Several days": 1,
    "More than half the days": 2,
    "Nearly every day": 3
}

# PHQ-9 Scoring Dictionary
PHQ9_SCORING_DICT = {
    "category_list": ["PHQ-9"],
    "questions": {q: {"category": "PHQ-9", "scoring": "value_map"} for q in PHQ9_QUESTIONS},
    "value_map": PHQ9_VALUE_MAP
}


# ============================================================================
# GAD-7 (Generalized Anxiety Disorder)
# ============================================================================

GAD7_QUESTIONS = [
    "Over the past week, I have felt nervous, anxious, or on edge.",
    "Over the past week, I have not been able to stop or control worrying.",
    "Over the past week, I have been worrying too much about different things.",
    "Over the past week, I have had trouble relaxing.",
    "Over the past week, I have felt so restless that it's hard to sit still.",
    "Over the past week, I have felt myself becoming easily annoyed or irritable.",
    "Over the past week, I have felt afraid as if something awful might happen.",
]

GAD7_VALUE_MAP = {
    "Not at all": 0,
    "Several days": 1,
    "More than half the days": 2,
    "Nearly every day": 3
}

GAD7_SCORING_DICT = {
    "category_list": ["GAD-7"],
    "questions": {q: {"category": "GAD-7", "scoring": "value_map"} for q in GAD7_QUESTIONS},
    "value_map": GAD7_VALUE_MAP
}


# ============================================================================
# Combined PHQ-9 + GAD-7
# ============================================================================

PHQ9_GAD7_SCORING_DICT = {
    "category_list": ["PHQ-9", "GAD-7"],
    "questions": {
        **{q: {"category": "PHQ-9", "scoring": "value_map"} for q in PHQ9_QUESTIONS},
        **{q: {"category": "GAD-7", "scoring": "value_map"} for q in GAD7_QUESTIONS}
    },
    "value_map": {**PHQ9_VALUE_MAP, **GAD7_VALUE_MAP}
}


# ============================================================================
# PSQI (Pittsburgh Sleep Quality Index) - Simplified
# ============================================================================

PSQI_QUALITY_QUESTIONS = [
    "During the past month, how would you rate your sleep quality overall?"
]

PSQI_QUALITY_MAP = {
    "Very good": 0,
    "Fairly good": 1,
    "Fairly bad": 2,
    "Very bad": 3
}

PSQI_SCORING_DICT = {
    "category_list": ["PSQI"],
    "questions": {
        q: {"category": "PSQI", "scoring": "value_map"}
        for q in PSQI_QUALITY_QUESTIONS
    },
    "value_map": PSQI_QUALITY_MAP
}


# ============================================================================
# SCORING DICTIONARY REGISTRY
# ============================================================================

SCORING_DICT_REGISTRY = {
    "PHQ-9": PHQ9_SCORING_DICT,
    "GAD-7": GAD7_SCORING_DICT,
    "PHQ-9 + GAD-7": PHQ9_GAD7_SCORING_DICT,
    "PSQI": PSQI_SCORING_DICT,
}


def get_scoring_dict(name: str) -> Optional[Dict]:
    """
    Get a pre-built scoring dictionary by name.

    Parameters
    ----------
    name : str
        Name of scoring dictionary
        Options: "PHQ-9", "GAD-7", "PHQ-9 + GAD-7", "PSQI"

    Returns
    -------
    dict or None
        Scoring dictionary if found, None otherwise
    """
    return SCORING_DICT_REGISTRY.get(name)


def list_available_scoring_dicts() -> List[str]:
    """
    List all available pre-built scoring dictionaries.

    Returns
    -------
    list of str
        Names of available scoring dictionaries
    """
    return list(SCORING_DICT_REGISTRY.keys())


# ============================================================================
# CUSTOM SCORING DICTIONARY BUILDER
# ============================================================================

def create_custom_scoring_dict(
    category_name: str,
    questions: List[str],
    value_map: Dict[str, int],
    scoring_type: str = "value_map"
) -> Dict:
    """
    Create a custom scoring dictionary for a survey.

    Parameters
    ----------
    category_name : str
        Name of the survey/category (e.g., "PHQ-9", "Custom Scale")
    questions : list of str
        List of question text strings
    value_map : dict
        Mapping from response text to numeric score
    scoring_type : str, default="value_map"
        Scoring method ("value_map" is most common)

    Returns
    -------
    dict
        Scoring dictionary for use with survey_score()
    """
    return {
        "category_list": [category_name],
        "questions": {
            q: {"category": category_name, "scoring": scoring_type}
            for q in questions
        },
        "value_map": value_map
    }


def combine_scoring_dicts(*scoring_dicts: Dict) -> Dict:
    """
    Combine multiple scoring dictionaries into one.

    Parameters
    ----------
    *scoring_dicts : dict
        Variable number of scoring dictionaries to combine

    Returns
    -------
    dict
        Combined scoring dictionary
    """
    combined = {
        "category_list": [],
        "questions": {},
        "value_map": {}
    }

    for sd in scoring_dicts:
        combined["category_list"].extend(sd.get("category_list", []))
        combined["questions"].update(sd.get("questions", {}))
        combined["value_map"].update(sd.get("value_map", {}))

    return combined


# ============================================================================
# SEVERITY INTERPRETATION
# ============================================================================

def get_severity_category_phq9(score: float) -> str:
    """
    Get PHQ-9 severity category from total score.

    Parameters
    ----------
    score : float
        Total PHQ-9 score (0-27)

    Returns
    -------
    str
        Severity category
    """
    if score < 5:
        return "None-Minimal"
    elif score < 10:
        return "Mild"
    elif score < 15:
        return "Moderate"
    elif score < 20:
        return "Moderately Severe"
    else:
        return "Severe"


def get_severity_category_gad7(score: float) -> str:
    """
    Get GAD-7 severity category from total score.

    Parameters
    ----------
    score : float
        Total GAD-7 score (0-21)

    Returns
    -------
    str
        Severity category
    """
    if score < 5:
        return "Minimal"
    elif score < 10:
        return "Mild"
    elif score < 15:
        return "Moderate"
    else:
        return "Severe"


def interpret_phq9_score(score: float) -> Dict:
    """
    Interpret PHQ-9 score with severity and clinical notes.

    Parameters
    ----------
    score : float
        Total PHQ-9 score

    Returns
    -------
    dict
        Interpretation with severity, description, and clinical notes
    """
    severity = get_severity_category_phq9(score)

    descriptions = {
        "None-Minimal": "Little to no depression symptoms",
        "Mild": "Mild depression symptoms",
        "Moderate": "Moderate depression symptoms",
        "Moderately Severe": "Moderately severe depression symptoms",
        "Severe": "Severe depression symptoms"
    }

    clinical_notes = {
        "None-Minimal": "No treatment indicated",
        "Mild": "Watchful waiting; repeat PHQ-9 at follow-up",
        "Moderate": "Consider treatment: counseling, follow-up and/or pharmacotherapy",
        "Moderately Severe": "Active treatment with pharmacotherapy and/or psychotherapy",
        "Severe": "Immediate initiation of pharmacotherapy and/or psychotherapy; consider specialty mental health referral"
    }

    return {
        "score": score,
        "severity": severity,
        "description": descriptions[severity],
        "clinical_note": clinical_notes[severity]
    }


def interpret_gad7_score(score: float) -> Dict:
    """
    Interpret GAD-7 score with severity and description.

    Parameters
    ----------
    score : float
        Total GAD-7 score

    Returns
    -------
    dict
        Interpretation with severity and description
    """
    severity = get_severity_category_gad7(score)

    descriptions = {
        "Minimal": "Minimal anxiety symptoms",
        "Mild": "Mild anxiety symptoms",
        "Moderate": "Moderate anxiety symptoms",
        "Severe": "Severe anxiety symptoms"
    }

    return {
        "score": score,
        "severity": severity,
        "description": descriptions[severity]
    }
