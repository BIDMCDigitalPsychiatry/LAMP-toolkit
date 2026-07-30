"""
Survey results aggregation.

Provides average scores for survey categories or questions.
"""

from typing import Any, Dict, List, Optional

import pandas as pd


def survey_results(
    survey_scores: List[Dict[str, Any]],
    question_or_category: str,
) -> Optional[float]:
    """
    Calculate average score for a survey category or question.

    Parameters
    ----------
    survey_scores : list
        List of score dicts from survey_score(), with keys:
        - start: Start timestamp
        - end: End timestamp
        - category: Category name
        - question: Question or category name
        - score: Numeric score
    question_or_category : str
        The category or question to aggregate scores for.

    Returns
    -------
    float or None
        Average score for the category/question, or None if no data.
    """
    if not survey_scores:
        return None

    scores_df = pd.DataFrame(survey_scores)

    if scores_df.empty or "question" not in scores_df.columns:
        return None

    filtered = scores_df[scores_df["question"] == question_or_category]

    if filtered.empty:
        return None

    return float(filtered["score"].mean())
