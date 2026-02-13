"""
Messaging analytics for mindLAMP.

Extract and analyze participant-admin messaging data from the mindLAMP
messaging system.
"""

import pandas as pd
from typing import List, Optional, Dict

from lamp_toolkit.core import ms_to_datetime


def _parse_message_date(date_value) -> Optional[int]:
    """
    Parse message date to epoch milliseconds.

    Handles both string and numeric timestamps.

    Parameters
    ----------
    date_value : str or int
        Date value from message

    Returns
    -------
    int or None
        Epoch time in milliseconds
    """
    if date_value is None:
        return None

    if isinstance(date_value, str):
        try:
            dt = pd.to_datetime(date_value)
            return int(dt.timestamp() * 1000)
        except:
            return None
    elif isinstance(date_value, (int, float)):
        return int(date_value)
    else:
        return None


def get_messaging_summary(messages: List[Dict]) -> Dict:
    """
    Get messaging summary statistics.

    Parameters
    ----------
    messages : list of dict
        List of message dictionaries with keys: 'from', 'date', 'message'

    Returns
    -------
    dict
        Summary statistics including message counts and response times
    """
    # Separate participant and admin messages
    participant_messages = [msg for msg in messages if msg.get('from') == 'participant']
    admin_messages = [msg for msg in messages if msg.get('from') == 'researcher']

    summary = {
        'total_participant_messages': len(participant_messages),
        'total_admin_messages': len(admin_messages),
        'total_messages': len(messages),
        'last_participant_message': None,
        'last_admin_message': None,
        'avg_admin_response_time_hours': None,
        'has_messages': len(messages) > 0
    }

    # Get last participant message
    if participant_messages:
        timestamps = [_parse_message_date(msg.get('date')) for msg in participant_messages]
        valid_timestamps = [t for t in timestamps if t is not None]
        if valid_timestamps:
            summary['last_participant_message'] = max(valid_timestamps)

    # Get last admin message
    if admin_messages:
        timestamps = [_parse_message_date(msg.get('date')) for msg in admin_messages]
        valid_timestamps = [t for t in timestamps if t is not None]
        if valid_timestamps:
            summary['last_admin_message'] = max(valid_timestamps)

    # Calculate average admin response time
    if participant_messages and admin_messages:
        response_times = _calculate_admin_response_times(participant_messages, admin_messages)
        if response_times:
            avg_response_ms = sum(response_times) / len(response_times)
            summary['avg_admin_response_time_hours'] = avg_response_ms / (1000 * 60 * 60)

    return summary


def _calculate_admin_response_times(
    participant_messages: List[Dict],
    admin_messages: List[Dict]
) -> List[float]:
    """
    Calculate admin response times to participant messages.

    For each participant message, finds the next admin message and
    calculates the time difference.

    Parameters
    ----------
    participant_messages : list of dict
        Participant messages
    admin_messages : list of dict
        Admin messages

    Returns
    -------
    list of float
        List of response times in milliseconds
    """
    response_times = []

    # Sort messages by timestamp
    participant_msgs_sorted = sorted(
        participant_messages,
        key=lambda x: _parse_message_date(x.get('date')) or 0
    )
    admin_msgs_sorted = sorted(
        admin_messages,
        key=lambda x: _parse_message_date(x.get('date')) or 0
    )

    # For each participant message, find the next admin message
    for p_msg in participant_msgs_sorted:
        p_time = _parse_message_date(p_msg.get('date'))
        if p_time is None:
            continue

        # Find first admin message after this participant message
        for a_msg in admin_msgs_sorted:
            a_time = _parse_message_date(a_msg.get('date'))
            if a_time is None:
                continue

            if a_time > p_time:
                response_time = a_time - p_time
                response_times.append(response_time)
                break

    return response_times


def get_message_timeline(
    messages: List[Dict],
    include_content: bool = False
) -> pd.DataFrame:
    """
    Get chronological message timeline.

    Parameters
    ----------
    messages : list of dict
        List of message dictionaries
    include_content : bool, default=False
        Whether to include message content in output

    Returns
    -------
    pd.DataFrame
        DataFrame with columns: timestamp, date, sender, [message]
    """
    if not messages:
        return pd.DataFrame()

    parsed = []
    for msg in messages:
        timestamp = _parse_message_date(msg.get('date'))
        row = {
            'timestamp': timestamp,
            'date': ms_to_datetime(timestamp) if timestamp else None,
            'sender': msg.get('from', 'unknown')
        }
        if include_content:
            row['message'] = msg.get('message', '')

        parsed.append(row)

    df = pd.DataFrame(parsed)

    # Sort by timestamp
    if not df.empty and 'timestamp' in df.columns:
        df = df.sort_values('timestamp').reset_index(drop=True)

    return df


def analyze_messaging_patterns(messages: List[Dict]) -> Dict:
    """
    Analyze messaging patterns over time.

    Parameters
    ----------
    messages : list of dict
        List of message dictionaries

    Returns
    -------
    dict
        Analysis including daily patterns and response metrics
    """
    if not messages:
        return {
            'messages_per_day': {},
            'participant_messages_per_day': {},
            'admin_messages_per_day': {},
            'busiest_day': None,
            'avg_messages_per_day': 0
        }

    # Get timeline
    timeline = get_message_timeline(messages)

    if timeline.empty:
        return {
            'messages_per_day': {},
            'participant_messages_per_day': {},
            'admin_messages_per_day': {},
            'busiest_day': None,
            'avg_messages_per_day': 0
        }

    # Count messages per day
    timeline['day'] = pd.to_datetime(timeline['timestamp'], unit='ms').dt.date

    messages_per_day = timeline.groupby('day').size().to_dict()

    participant_msgs = timeline[timeline['sender'] == 'participant']
    admin_msgs = timeline[timeline['sender'] == 'researcher']

    participant_per_day = participant_msgs.groupby('day').size().to_dict() if not participant_msgs.empty else {}
    admin_per_day = admin_msgs.groupby('day').size().to_dict() if not admin_msgs.empty else {}

    busiest_day = max(messages_per_day, key=messages_per_day.get) if messages_per_day else None
    avg_per_day = sum(messages_per_day.values()) / len(messages_per_day) if messages_per_day else 0

    return {
        'messages_per_day': messages_per_day,
        'participant_messages_per_day': participant_per_day,
        'admin_messages_per_day': admin_per_day,
        'busiest_day': busiest_day,
        'avg_messages_per_day': round(avg_per_day, 2)
    }
