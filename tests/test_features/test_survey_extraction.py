"""Tests for survey response extraction (dedup + flatten pipeline)."""

import pandas as pd
import pytest

from lamp_toolkit.features.activities.surveys import (
    deduplicate_survey_events,
    extract_survey_responses,
    flatten_survey_events,
    survey_score,
)
from lamp_toolkit.features.activities.surveys.extraction import RESPONSE_COLUMNS

BASE_TS = 1700000000000

SLICES_A = [
    {"item": "I felt happy today", "value": "Agree", "duration": 5000},
    {"item": "I felt anxious today", "value": "Disagree", "duration": 3000},
]
SLICES_B = [
    {"item": "I felt happy today", "value": "Strongly Agree", "duration": 4000},
]


def make_event(timestamp=BASE_TS, activity="survey_001", duration=120000, slices=None):
    return {
        "timestamp": timestamp,
        "activity": activity,
        "duration": duration,
        "temporal_slices": SLICES_A if slices is None else slices,
    }


class TestDeduplicateSurveyEvents:
    def test_no_duplicates_pass_through(self):
        events = [make_event(), make_event(timestamp=BASE_TS + 1000, slices=SLICES_B)]
        assert deduplicate_survey_events(events) == events

    def test_duplicate_keeps_longer_duration(self):
        short = make_event(duration=1000)
        long = make_event(duration=9000)
        assert deduplicate_survey_events([short, long]) == [long]
        # order-independent: longer survives either way
        assert deduplicate_survey_events([long, short]) == [long]

    def test_tie_keeps_first_seen(self):
        first = make_event(duration=5000, timestamp=BASE_TS)
        second = make_event(duration=5000, timestamp=BASE_TS + 500)
        assert deduplicate_survey_events([first, second]) == [first]

    def test_different_slices_are_not_duplicates(self):
        a = make_event(slices=SLICES_A)
        b = make_event(slices=SLICES_B)
        assert deduplicate_survey_events([a, b]) == [a, b]

    def test_empty_input(self):
        assert deduplicate_survey_events([]) == []


class TestFlattenSurveyEvents:
    def test_one_row_per_question(self):
        df = flatten_survey_events([make_event()])
        assert len(df) == 2
        assert list(df["item"]) == ["I felt happy today", "I felt anxious today"]
        assert list(df["value"]) == ["Agree", "Disagree"]
        assert (df["timestamp"] == BASE_TS).all()

    def test_survey_name_mapping_and_filter(self):
        events = [
            make_event(activity="survey_001"),
            make_event(activity="not_a_survey", slices=SLICES_B),
        ]
        df = flatten_survey_events(events, survey_names={"survey_001": "Daily Mood"})
        # unmapped activity filtered out; mapped one renamed
        assert set(df["survey"]) == {"Daily Mood"}
        assert len(df) == 2

    def test_without_mapping_uses_activity_id(self):
        df = flatten_survey_events([make_event(activity="survey_001")])
        assert set(df["survey"]) == {"survey_001"}

    def test_empty_slices_skipped(self):
        events = [make_event(slices=[]), make_event(slices=SLICES_B)]
        df = flatten_survey_events(events)
        assert len(df) == 1
        assert df.iloc[0]["value"] == "Strongly Agree"

    def test_empty_input_has_expected_columns(self):
        df = flatten_survey_events([])
        assert df.empty
        assert list(df.columns) == RESPONSE_COLUMNS


class TestExtractSurveyResponses:
    def test_dedup_then_flatten(self):
        events = [
            make_event(duration=1000),
            make_event(duration=9000),  # duplicate, longer -> kept
            make_event(timestamp=BASE_TS + 86400000, slices=SLICES_B),
        ]
        df = extract_survey_responses(events)
        # 2 rows from the surviving duplicate + 1 from the distinct event
        assert len(df) == 3

    def test_deduplicate_flag_off(self):
        events = [make_event(duration=1000), make_event(duration=9000)]
        df = extract_survey_responses(events, deduplicate=False)
        assert len(df) == 4

    def test_composes_with_survey_score(self, sample_survey_data):
        df = extract_survey_responses(
            sample_survey_data, survey_names={"survey_001": "Mood Survey"}
        )
        scoring_dict = {
            "category_list": ["mood"],
            "questions": {
                "I felt happy today": {"category": "mood", "scoring": "agree_scale"},
                "I felt anxious today": {"category": "mood", "scoring": "agree_scale"},
            },
            "agree_scale": {
                "Strongly Agree": 3,
                "Agree": 2,
                "Disagree": 1,
                "Strongly Disagree": 0,
            },
        }
        scores = survey_score(df, scoring_dict)
        # day1: Agree(2) + Disagree(1); day2: Strongly Agree(3) + Agree(2) => 8
        assert scores == {"mood": 8}

    def test_conftest_sample_data_shape(self, sample_survey_data):
        df = extract_survey_responses(sample_survey_data)
        assert len(df) == 4
        for col in ["timestamp", "survey", "item", "value", "duration"]:
            assert col in df.columns
