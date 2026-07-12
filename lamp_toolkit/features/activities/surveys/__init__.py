"""
Survey extraction and scoring.

Modules:
- extraction: Raw survey response extraction
- scoring: Generic survey scoring framework
- scales: Pre-built clinical scales (PHQ-9, GAD-7, PSQI, etc.)
- survey_results: Average scores for categories/questions
"""

from lamp_toolkit.features.activities.surveys.extraction import (
    deduplicate_survey_events,
    extract_survey_responses,
    fetch_survey_responses,
    flatten_survey_events,
)
from lamp_toolkit.features.activities.surveys.scoring import survey_score
from lamp_toolkit.features.activities.surveys.survey_results import survey_results

# Re-export clinical scales for convenience
from lamp_toolkit.features.activities.surveys.scales import (
    PHQ9_SCORING_DICT,
    GAD7_SCORING_DICT,
    PHQ9_GAD7_SCORING_DICT,
    PSQI_SCORING_DICT,
    get_scoring_dict,
    list_available_scoring_dicts,
    create_custom_scoring_dict,
    combine_scoring_dicts,
    get_severity_category_phq9,
    get_severity_category_gad7,
    interpret_phq9_score,
    interpret_gad7_score,
)

__all__ = [
    "survey_score",
    "survey_results",
    # Extraction
    "deduplicate_survey_events",
    "extract_survey_responses",
    "fetch_survey_responses",
    "flatten_survey_events",
    # Clinical scales
    "PHQ9_SCORING_DICT",
    "GAD7_SCORING_DICT",
    "PHQ9_GAD7_SCORING_DICT",
    "PSQI_SCORING_DICT",
    "get_scoring_dict",
    "list_available_scoring_dicts",
    "create_custom_scoring_dict",
    "combine_scoring_dicts",
    # Severity interpretation
    "get_severity_category_phq9",
    "get_severity_category_gad7",
    "interpret_phq9_score",
    "interpret_gad7_score",
]
