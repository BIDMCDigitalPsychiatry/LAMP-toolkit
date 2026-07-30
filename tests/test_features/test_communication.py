"""
Tests for communication features.

These tests use fixtures with known expected values to verify
the correctness of communication feature implementations.
"""

import pandas as pd
import pytest

from tests.fixtures.communication_fixtures import (
    create_typical_day_calls,
    create_no_calls,
    create_incoming_only_calls,
    create_typical_day_messages,
    create_no_messages,
    EXPECTED_TYPICAL_CALLS,
    EXPECTED_INCOMING_ONLY,
    EXPECTED_TYPICAL_MESSAGES,
)

from lamp_toolkit.features.communication.call_number import call_number
from lamp_toolkit.features.communication.call_duration import call_duration
from lamp_toolkit.features.communication.call_degree import call_degree
from lamp_toolkit.features.communication.text_number import text_number
from lamp_toolkit.features.communication.text_degree import text_degree


class TestCallNumber:
    """Tests for call counting."""

    def test_typical_day_all_calls(self):
        """Test total call count for typical day."""
        calls = create_typical_day_calls()
        result = call_number(data=calls, direction="all")

        assert result == EXPECTED_TYPICAL_CALLS["total_calls"]

    def test_typical_day_incoming_calls(self):
        """Test incoming call count."""
        calls = create_typical_day_calls()
        result = call_number(data=calls, direction="incoming")

        assert result == EXPECTED_TYPICAL_CALLS["incoming_calls"]

    def test_typical_day_outgoing_calls(self):
        """Test outgoing call count."""
        calls = create_typical_day_calls()
        result = call_number(data=calls, direction="outgoing")

        assert result == EXPECTED_TYPICAL_CALLS["outgoing_calls"]

    def test_no_calls_returns_none(self):
        """Test that no calls returns None."""
        calls = create_no_calls()
        result = call_number(data=calls)

        assert result is None

    def test_incoming_only_data(self):
        """Test with only incoming calls."""
        calls = create_incoming_only_calls()

        assert call_number(data=calls, direction="all") == EXPECTED_INCOMING_ONLY["total_calls"]
        assert (
            call_number(data=calls, direction="incoming")
            == EXPECTED_INCOMING_ONLY["incoming_calls"]
        )
        assert (
            call_number(data=calls, direction="outgoing")
            == EXPECTED_INCOMING_ONLY["outgoing_calls"]
        )

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = call_number(data=pd.DataFrame())
        assert result is None


class TestCallDuration:
    """Tests for call duration calculation."""

    def test_typical_day_total_duration(self):
        """Test total call duration for typical day."""
        calls = create_typical_day_calls()
        result = call_duration(data=calls, direction="all")

        assert result == EXPECTED_TYPICAL_CALLS["total_duration_ms"]

    def test_typical_day_incoming_duration(self):
        """Test incoming call duration."""
        calls = create_typical_day_calls()
        result = call_duration(data=calls, direction="incoming")

        assert result == EXPECTED_TYPICAL_CALLS["incoming_duration_ms"]

    def test_typical_day_outgoing_duration(self):
        """Test outgoing call duration."""
        calls = create_typical_day_calls()
        result = call_duration(data=calls, direction="outgoing")

        assert result == EXPECTED_TYPICAL_CALLS["outgoing_duration_ms"]

    def test_no_calls_returns_none(self):
        """Test that no calls returns None."""
        calls = create_no_calls()
        result = call_duration(data=calls)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = call_duration(data=pd.DataFrame())
        assert result is None


class TestCallDegree:
    """Tests for unique contact counting (calls)."""

    def test_typical_day_all_contacts(self):
        """Test unique contact count for all calls."""
        calls = create_typical_day_calls()
        result = call_degree(data=calls, direction="all")

        assert result == EXPECTED_TYPICAL_CALLS["unique_contacts_all"]

    def test_typical_day_incoming_contacts(self):
        """Test unique contacts for incoming calls."""
        calls = create_typical_day_calls()
        result = call_degree(data=calls, direction="incoming")

        assert result == EXPECTED_TYPICAL_CALLS["unique_contacts_incoming"]

    def test_typical_day_outgoing_contacts(self):
        """Test unique contacts for outgoing calls."""
        calls = create_typical_day_calls()
        result = call_degree(data=calls, direction="outgoing")

        assert result == EXPECTED_TYPICAL_CALLS["unique_contacts_outgoing"]

    def test_no_calls_returns_none(self):
        """Test that no calls returns None."""
        calls = create_no_calls()
        result = call_degree(data=calls)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = call_degree(data=pd.DataFrame())
        assert result is None


class TestTextNumber:
    """Tests for text message counting."""

    def test_typical_day_all_texts(self):
        """Test total text count for typical day."""
        messages = create_typical_day_messages()
        result = text_number(data=messages, direction="all")

        assert result == EXPECTED_TYPICAL_MESSAGES["total_messages"]

    def test_typical_day_incoming_texts(self):
        """Test incoming text count."""
        messages = create_typical_day_messages()
        result = text_number(data=messages, direction="incoming")

        assert result == EXPECTED_TYPICAL_MESSAGES["incoming_messages"]

    def test_typical_day_outgoing_texts(self):
        """Test outgoing text count."""
        messages = create_typical_day_messages()
        result = text_number(data=messages, direction="outgoing")

        assert result == EXPECTED_TYPICAL_MESSAGES["outgoing_messages"]

    def test_no_messages_returns_none(self):
        """Test that no messages returns None."""
        messages = create_no_messages()
        result = text_number(data=messages)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = text_number(data=pd.DataFrame())
        assert result is None


class TestTextDegree:
    """Tests for unique contact counting (texts)."""

    def test_typical_day_contacts(self):
        """Test unique contact count for typical day."""
        messages = create_typical_day_messages()
        result = text_degree(data=messages)

        assert result == EXPECTED_TYPICAL_MESSAGES["unique_contacts"]

    def test_no_messages_returns_none(self):
        """Test that no messages returns None."""
        messages = create_no_messages()
        result = text_degree(data=messages)

        assert result is None

    def test_empty_dataframe(self):
        """Test handling of empty input."""
        result = text_degree(data=pd.DataFrame())
        assert result is None
