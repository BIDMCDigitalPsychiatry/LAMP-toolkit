"""
Communication test fixtures with known expected values.

These fixtures provide telephony and messages data with manually calculated
expected outcomes for testing communication features.

Telephony Data Schema:
    - timestamp: Event timestamp (ms)
    - type: "incoming" or "outgoing"
    - duration: Call duration (ms)
    - trace: Phone number (hashed/anonymized identifier)

Messages Usage Data Schema:
    - timestamp: Event timestamp (ms)
    - totalIncomingMessages: Count of incoming messages
    - totalOutgoingMessages: Count of outgoing messages
    - totalUniqueContacts: Number of unique contacts messaged

Test Scenario: Typical Day Communication
========================================
A participant's typical day:
- 3 incoming calls from 2 unique contacts
- 2 outgoing calls to 2 unique contacts
- 5 incoming texts from 3 unique contacts
- 8 outgoing texts to 4 unique contacts
"""

from typing import List, Dict, Any

import pandas as pd

# Constants
MS_IN_MINUTE = 60 * 1000
MS_IN_HOUR = 60 * MS_IN_MINUTE

# Base timestamp: 8:00 AM on a test day
BASE_TIMESTAMP = 1700028000000  # 2023-11-15 08:00:00 UTC


def create_typical_day_calls() -> pd.DataFrame:
    """
    Create telephony data for a typical day.

    Calls:
    1. 8:30 AM - Incoming from contact A (5 min)
    2. 9:00 AM - Outgoing to contact B (3 min)
    3. 12:00 PM - Incoming from contact A (10 min)
    4. 3:00 PM - Incoming from contact C (2 min)
    5. 6:00 PM - Outgoing to contact D (15 min)

    Expected:
    - Total calls: 5
    - Incoming calls: 3
    - Outgoing calls: 2
    - Total duration: 5+3+10+2+15 = 35 minutes = 2,100,000 ms
    - Incoming duration: 5+10+2 = 17 minutes
    - Outgoing duration: 3+15 = 18 minutes
    - Unique contacts (all): 4 (A, B, C, D)
    - Unique incoming contacts: 2 (A, C)
    - Unique outgoing contacts: 2 (B, D)
    """
    calls = [
        {
            "timestamp": BASE_TIMESTAMP + 30 * MS_IN_MINUTE,
            "type": "incoming",
            "duration": 5 * MS_IN_MINUTE,
            "trace": "contact_A",
        },
        {
            "timestamp": BASE_TIMESTAMP + 1 * MS_IN_HOUR,
            "type": "outgoing",
            "duration": 3 * MS_IN_MINUTE,
            "trace": "contact_B",
        },
        {
            "timestamp": BASE_TIMESTAMP + 4 * MS_IN_HOUR,
            "type": "incoming",
            "duration": 10 * MS_IN_MINUTE,
            "trace": "contact_A",  # Same contact as first call
        },
        {
            "timestamp": BASE_TIMESTAMP + 7 * MS_IN_HOUR,
            "type": "incoming",
            "duration": 2 * MS_IN_MINUTE,
            "trace": "contact_C",
        },
        {
            "timestamp": BASE_TIMESTAMP + 10 * MS_IN_HOUR,
            "type": "outgoing",
            "duration": 15 * MS_IN_MINUTE,
            "trace": "contact_D",
        },
    ]
    return pd.DataFrame(calls)


def create_no_calls() -> pd.DataFrame:
    """Create empty telephony data."""
    return pd.DataFrame(columns=["timestamp", "type", "duration", "trace"])


def create_incoming_only_calls() -> pd.DataFrame:
    """Create telephony data with only incoming calls."""
    calls = [
        {
            "timestamp": BASE_TIMESTAMP,
            "type": "incoming",
            "duration": 5 * MS_IN_MINUTE,
            "trace": "contact_X",
        },
        {
            "timestamp": BASE_TIMESTAMP + MS_IN_HOUR,
            "type": "incoming",
            "duration": 10 * MS_IN_MINUTE,
            "trace": "contact_Y",
        },
    ]
    return pd.DataFrame(calls)


def create_typical_day_messages() -> pd.DataFrame:
    """
    Create messages_usage data for a typical day.

    This simulates aggregated message data (like from SensorKit).

    Expected totals:
    - Total incoming: 15
    - Total outgoing: 20
    - Total unique contacts: 8
    """
    messages = [
        {
            "timestamp": BASE_TIMESTAMP,
            "totalIncomingMessages": 5,
            "totalOutgoingMessages": 8,
            "totalUniqueContacts": 3,
        },
        {
            "timestamp": BASE_TIMESTAMP + 6 * MS_IN_HOUR,
            "totalIncomingMessages": 10,
            "totalOutgoingMessages": 12,
            "totalUniqueContacts": 5,
        },
    ]
    return pd.DataFrame(messages)


def create_no_messages() -> pd.DataFrame:
    """Create empty messages data."""
    return pd.DataFrame(
        columns=[
            "timestamp",
            "totalIncomingMessages",
            "totalOutgoingMessages",
            "totalUniqueContacts",
        ]
    )


# Expected values for tests
EXPECTED_TYPICAL_CALLS = {
    "total_calls": 5,
    "incoming_calls": 3,
    "outgoing_calls": 2,
    "total_duration_ms": 35 * MS_IN_MINUTE,  # 35 minutes
    "incoming_duration_ms": 17 * MS_IN_MINUTE,  # 17 minutes
    "outgoing_duration_ms": 18 * MS_IN_MINUTE,  # 18 minutes
    "unique_contacts_all": 4,
    "unique_contacts_incoming": 2,
    "unique_contacts_outgoing": 2,
}

EXPECTED_INCOMING_ONLY = {
    "total_calls": 2,
    "incoming_calls": 2,
    "outgoing_calls": 0,
    "total_duration_ms": 15 * MS_IN_MINUTE,
    "unique_contacts": 2,
}

EXPECTED_TYPICAL_MESSAGES = {
    "total_messages": 35,  # 5+8+10+12
    "incoming_messages": 15,  # 5+10
    "outgoing_messages": 20,  # 8+12
    "unique_contacts": 8,  # 3+5
}
