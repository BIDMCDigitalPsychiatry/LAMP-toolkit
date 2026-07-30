"""
Survey scoring functionality.

Provides generic survey scoring using customizable scoring dictionaries.
"""

from typing import Dict, Any, Optional

import pandas as pd


def survey_score(
    survey_data: pd.DataFrame,
    scoring_dict: Dict[str, Any],
) -> Dict[str, int]:
    """
    Calculate survey scores from response data.

    Parameters
    ----------
    survey_data : pd.DataFrame
        Survey response data with columns: timestamp, survey, item, value, duration.
        The 'item' column contains question text.
        The 'value' column contains response values.
    scoring_dict : dict
        Scoring configuration dictionary with:
        - "category_list": List of category names to score
        - "questions": Dict mapping question text to {category, scoring}
        - Additional dicts for value mappings (e.g., "phq_scale")

        Example:
        {
            "category_list": ["depression"],
            "questions": {
                "Question text": {"category": "depression", "scoring": "phq_scale"}
            },
            "phq_scale": {"Not at all": 0, "Several days": 1, ...}
        }

    Returns
    -------
    dict
        Dictionary mapping category names to total scores.
        Empty dict if no data or no matching questions.
    """
    if survey_data.empty:
        return {}

    if "item" not in survey_data.columns or "value" not in survey_data.columns:
        return {}

    # Initialize scores for each category
    scores = {cat: 0 for cat in scoring_dict.get("category_list", [])}
    questions_config = scoring_dict.get("questions", {})

    # Score each response
    for _, row in survey_data.iterrows():
        item = row.get("item")
        value = row.get("value")

        if item not in questions_config:
            continue

        question_info = questions_config[item]
        category = question_info.get("category")
        scoring_type = question_info.get("scoring")

        if category not in scores:
            continue

        # Calculate score for this response
        item_score = _score_response(value, scoring_type, scoring_dict)
        if item_score is not None:
            scores[category] += item_score

    # Remove categories with no responses
    scores = {
        k: v for k, v in scores.items() if v > 0 or _has_responses(survey_data, questions_config, k)
    }

    return scores


def _score_response(
    value: Any,
    scoring_type: str,
    scoring_dict: Dict[str, Any],
) -> Optional[int]:
    """
    Score an individual response.

    Parameters
    ----------
    value : Any
        The response value.
    scoring_type : str
        Type of scoring: "value", "boolean", "raw", or a mapping key.
    scoring_dict : dict
        The full scoring configuration.

    Returns
    -------
    int or None
        The numeric score, or None if scoring fails.
    """
    if value is None:
        return None

    if scoring_type == "value":
        try:
            return int(value)
        except (ValueError, TypeError):
            return None

    if scoring_type == "boolean":
        return 1 if value == "Yes" else 0

    if scoring_type == "raw":
        return value

    # Look up in a mapping dictionary
    if scoring_type in scoring_dict:
        mapping = scoring_dict[scoring_type]
        if value in mapping:
            return mapping[value]
        return None

    return None


def _has_responses(
    survey_data: pd.DataFrame,
    questions_config: Dict[str, Any],
    category: str,
) -> bool:
    """Check if any responses exist for a category."""
    for _, row in survey_data.iterrows():
        item = row.get("item")
        if item in questions_config:
            if questions_config[item].get("category") == category:
                return True
    return False
