"""
Pre-built clinical assessment scales.

Available scales:
- PHQ-9: Patient Health Questionnaire (depression)
- GAD-7: Generalized Anxiety Disorder scale
- PSQI: Pittsburgh Sleep Quality Index
"""

from lamp_toolkit.features.activities.surveys.scales.clinical_scales import (
    # Scoring dictionaries
    PHQ9_SCORING_DICT,
    GAD7_SCORING_DICT,
    PHQ9_GAD7_SCORING_DICT,
    PSQI_SCORING_DICT,
    SCORING_DICT_REGISTRY,
    # Question lists
    PHQ9_QUESTIONS,
    GAD7_QUESTIONS,
    # Value maps
    PHQ9_VALUE_MAP,
    GAD7_VALUE_MAP,
    PSQI_QUALITY_MAP,
    # Registry functions
    get_scoring_dict,
    list_available_scoring_dicts,
    # Custom scoring
    create_custom_scoring_dict,
    combine_scoring_dicts,
    # Severity interpretation
    get_severity_category_phq9,
    get_severity_category_gad7,
    interpret_phq9_score,
    interpret_gad7_score,
)

__all__ = [
    # Scoring dictionaries
    "PHQ9_SCORING_DICT",
    "GAD7_SCORING_DICT",
    "PHQ9_GAD7_SCORING_DICT",
    "PSQI_SCORING_DICT",
    "SCORING_DICT_REGISTRY",
    # Question lists
    "PHQ9_QUESTIONS",
    "GAD7_QUESTIONS",
    # Value maps
    "PHQ9_VALUE_MAP",
    "GAD7_VALUE_MAP",
    "PSQI_QUALITY_MAP",
    # Registry functions
    "get_scoring_dict",
    "list_available_scoring_dicts",
    # Custom scoring
    "create_custom_scoring_dict",
    "combine_scoring_dicts",
    # Severity interpretation
    "get_severity_category_phq9",
    "get_severity_category_gad7",
    "interpret_phq9_score",
    "interpret_gad7_score",
]
