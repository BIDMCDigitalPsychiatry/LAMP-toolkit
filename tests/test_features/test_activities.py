"""
Tests for activity features (surveys and games).

These tests use fixtures with known expected values to verify
the correctness of survey scoring and game metrics.
"""

import pandas as pd
import pytest

from tests.fixtures.activities_fixtures import (
    create_phq9_responses,
    create_gad7_responses,
    create_no_survey_responses,
    create_jewels_a_game,
    create_spatial_span_game,
    create_no_game_data,
    PHQ9_SCORING_DICT,
    GAD7_SCORING_DICT,
    EXPECTED_PHQ9,
    EXPECTED_GAD7,
    EXPECTED_JEWELS_A,
    EXPECTED_SPATIAL_SPAN,
)

from lamp_toolkit.features.activities.surveys.scoring import survey_score
from lamp_toolkit.features.activities.surveys.survey_results import survey_results
from lamp_toolkit.features.activities.games.game_scores import game_level_scores
from lamp_toolkit.features.activities.games.game_results import game_results


class TestSurveyScoring:
    """Tests for survey scoring."""

    def test_phq9_total_score(self):
        """Test PHQ-9 total score calculation."""
        responses = create_phq9_responses()
        result = survey_score(responses, PHQ9_SCORING_DICT)

        assert result["depression"] == EXPECTED_PHQ9["total_score"]

    def test_gad7_total_score(self):
        """Test GAD-7 total score calculation."""
        responses = create_gad7_responses()
        result = survey_score(responses, GAD7_SCORING_DICT)

        assert result["anxiety"] == EXPECTED_GAD7["total_score"]

    def test_no_responses_returns_empty(self):
        """Test that no responses returns empty dict."""
        responses = create_no_survey_responses()
        result = survey_score(responses, PHQ9_SCORING_DICT)

        assert result == {}

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = survey_score(pd.DataFrame(), PHQ9_SCORING_DICT)
        assert result == {}

    def test_missing_questions_handled(self):
        """Test that missing questions are handled gracefully."""
        # Create responses with only some questions
        responses = create_phq9_responses().head(3)
        result = survey_score(responses, PHQ9_SCORING_DICT)

        # Should still calculate a score from available questions
        assert "depression" in result
        assert result["depression"] == 3  # 1 + 2 + 0


class TestGameScores:
    """Tests for cognitive game scoring."""

    def test_jewels_a_level_scores(self):
        """Test Jewels A level-by-level scores."""
        game = create_jewels_a_game()
        result = game_level_scores(game, game_name="jewels_a")

        # Check level 1
        level_1 = [r for r in result if r["level"] == 1][0]
        assert level_1["perc_correct"] == pytest.approx(
            EXPECTED_JEWELS_A["level_1"]["perc_correct"]
        )
        assert level_1["avg_tap_time"] == pytest.approx(
            EXPECTED_JEWELS_A["level_1"]["avg_tap_time"]
        )
        assert level_1["jewels_collected"] == EXPECTED_JEWELS_A["level_1"]["jewels_collected"]

        # Check level 2
        level_2 = [r for r in result if r["level"] == 2][0]
        assert level_2["perc_correct"] == pytest.approx(
            EXPECTED_JEWELS_A["level_2"]["perc_correct"]
        )
        assert level_2["avg_tap_time"] == pytest.approx(
            EXPECTED_JEWELS_A["level_2"]["avg_tap_time"]
        )
        assert level_2["jewels_collected"] == EXPECTED_JEWELS_A["level_2"]["jewels_collected"]

    def test_spatial_span_level_scores(self):
        """Test Spatial Span level-by-level scores."""
        game = create_spatial_span_game()
        result = game_level_scores(game, game_name="spatial_span")

        # Check each level
        level_1 = [r for r in result if r["level"] == 1][0]
        assert level_1["perc_correct"] == pytest.approx(
            EXPECTED_SPATIAL_SPAN["level_1"]["perc_correct"]
        )

        level_2 = [r for r in result if r["level"] == 2][0]
        assert level_2["perc_correct"] == pytest.approx(
            EXPECTED_SPATIAL_SPAN["level_2"]["perc_correct"]
        )

        level_3 = [r for r in result if r["level"] == 3][0]
        assert level_3["perc_correct"] == pytest.approx(
            EXPECTED_SPATIAL_SPAN["level_3"]["perc_correct"]
        )

    def test_no_game_data_returns_empty(self):
        """Test that no game data returns empty list."""
        game = create_no_game_data()
        result = game_level_scores(game, game_name="jewels_a")

        assert result == []

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = game_level_scores(pd.DataFrame(), game_name="jewels_a")
        assert result == []

    def test_game_scores_have_required_fields(self):
        """Test that game scores have required output fields."""
        game = create_jewels_a_game()
        result = game_level_scores(game, game_name="jewels_a")

        for score in result:
            assert "start" in score
            assert "end" in score
            assert "level" in score
            assert "perc_correct" in score
            assert "avg_tap_time" in score


class TestSurveyResults:
    """Tests for survey results aggregation."""

    def test_average_category_score(self):
        """Test average score calculation for a category."""
        responses = create_phq9_responses()
        scores = survey_score(responses, PHQ9_SCORING_DICT)

        # Create score list in the format expected by survey_results
        score_list = [
            {
                "start": 0,
                "end": 1000,
                "category": "depression",
                "question": "depression",
                "score": scores["depression"],
            }
        ]

        result = survey_results(score_list, "depression")
        assert result == EXPECTED_PHQ9["total_score"]

    def test_no_scores_returns_none(self):
        """Test that no scores returns None."""
        result = survey_results([], "depression")
        assert result is None

    def test_missing_category_returns_none(self):
        """Test that missing category returns None."""
        score_list = [
            {"start": 0, "end": 1000, "category": "anxiety", "question": "anxiety", "score": 10}
        ]
        result = survey_results(score_list, "depression")
        assert result is None


class TestGameResults:
    """Tests for game results aggregation."""

    def test_average_tap_time(self):
        """Test average tap time calculation."""
        game = create_jewels_a_game()
        scores = game_level_scores(game, game_name="jewels_a")
        result = game_results(scores)

        # Average of level 1 (500ms) and level 2 (400ms)
        expected_avg = (500 + 400) / 2
        assert result == pytest.approx(expected_avg)

    def test_no_scores_returns_none(self):
        """Test that no scores returns None."""
        result = game_results([])
        assert result is None

    def test_spatial_span_average(self):
        """Test average for spatial span game."""
        game = create_spatial_span_game()
        scores = game_level_scores(game, game_name="spatial_span")
        result = game_results(scores)

        # Should return average tap time across all levels
        assert result is not None
        assert result > 0
