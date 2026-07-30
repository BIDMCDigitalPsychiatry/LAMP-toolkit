"""
Audio file extraction from mindLAMP activity events.

Extracts and saves audio recordings from audio/voice recording activities.
"""

import os
import base64
import pandas as pd
from typing import List, Optional, Dict
from pathlib import Path


def extract_audio_files(
    activity_events: pd.DataFrame,
    output_dir: str,
    participant_id: str = "unknown",
    file_format: str = "mp3",
    skip_existing: bool = True,
) -> List[str]:
    """
    Extract audio files from activity events and save to disk.

    Audio data is stored as base64-encoded strings in static_data['url'].
    This function decodes and saves them as audio files.

    Parameters
    ----------
    activity_events : pd.DataFrame
        Activity events with static_data containing audio URLs
    output_dir : str
        Directory to save audio files
    participant_id : str, default='unknown'
        Participant ID for naming files
    file_format : str, default='mp3'
        File format for saved audio ('mp3' or 'wav')
    skip_existing : bool, default=True
        If True, skips files that already exist

    Returns
    -------
    list of str
        List of saved file paths
    """
    os.makedirs(output_dir, exist_ok=True)
    saved_files = []

    if activity_events.empty:
        return saved_files

    for _, event in activity_events.iterrows():
        # Check if this event has audio data
        static_data = event.get("static_data", {})
        if isinstance(static_data, dict):
            audio_url = static_data.get("url")
        else:
            audio_url = None

        if not audio_url:
            continue

        # Generate filename
        timestamp = event.get("timestamp", 0)
        filename = f"{participant_id}_{timestamp}.{file_format}"
        file_path = os.path.join(output_dir, filename)

        # Skip if file exists
        if skip_existing and os.path.exists(file_path):
            saved_files.append(file_path)
            continue

        try:
            # Extract base64 data (format is typically "data:audio/mp3;base64,...")
            if "," in str(audio_url):
                base64_data = str(audio_url).split(",")[1]
            else:
                base64_data = str(audio_url)

            # Decode and save
            with open(file_path, "wb") as f:
                f.write(base64.b64decode(base64_data))

            saved_files.append(file_path)

        except Exception as e:
            print(f"Error saving {filename}: {e}")
            continue

    return saved_files


def extract_audio_metadata(
    activity_events: pd.DataFrame, participant_id: str = "unknown"
) -> pd.DataFrame:
    """
    Get metadata about audio recordings without downloading files.

    Parameters
    ----------
    activity_events : pd.DataFrame
        Activity events
    participant_id : str, default='unknown'
        Participant ID

    Returns
    -------
    pd.DataFrame
        DataFrame with columns:
        - participant_id
        - activity_id
        - timestamp
        - has_audio
        - audio_size_bytes (estimated)
    """
    metadata = []

    if activity_events.empty:
        return pd.DataFrame(metadata)

    for _, event in activity_events.iterrows():
        static_data = event.get("static_data", {})
        if isinstance(static_data, dict):
            audio_url = static_data.get("url")
        else:
            audio_url = None

        has_audio = bool(audio_url)

        # Estimate size from base64 length
        audio_size = None
        if audio_url:
            if "," in str(audio_url):
                base64_data = str(audio_url).split(",")[1]
            else:
                base64_data = str(audio_url)
            # Base64 is roughly 4/3 the size of binary data
            audio_size = int(len(base64_data) * 3 / 4)

        metadata.append(
            {
                "participant_id": participant_id,
                "activity_id": event.get("activity"),
                "timestamp": event.get("timestamp"),
                "has_audio": has_audio,
                "audio_size_bytes": audio_size,
            }
        )

    return pd.DataFrame(metadata)


def batch_extract_audio(
    activity_events_by_participant: Dict[str, pd.DataFrame],
    output_dir: str,
    file_format: str = "mp3",
    create_subdirectories: bool = True,
) -> Dict:
    """
    Extract audio files for multiple participants.

    Parameters
    ----------
    activity_events_by_participant : dict
        Dictionary mapping participant_id to activity events DataFrame
    output_dir : str
        Base output directory
    file_format : str, default='mp3'
        File format ('mp3' or 'wav')
    create_subdirectories : bool, default=True
        If True, creates a subdirectory per participant

    Returns
    -------
    dict
        Summary with keys:
        - total_participants
        - total_files_extracted
        - participants_with_audio
        - file_paths
    """
    summary = {
        "total_participants": len(activity_events_by_participant),
        "total_files_extracted": 0,
        "participants_with_audio": 0,
        "file_paths": {},
    }

    for participant_id, events in activity_events_by_participant.items():
        # Determine output directory
        if create_subdirectories:
            participant_dir = os.path.join(output_dir, participant_id)
        else:
            participant_dir = output_dir

        # Extract audio files
        files = extract_audio_files(
            events, participant_dir, participant_id=participant_id, file_format=file_format
        )

        if files:
            summary["participants_with_audio"] += 1
            summary["total_files_extracted"] += len(files)
            summary["file_paths"][participant_id] = files

    return summary


def count_audio_files(activity_events: pd.DataFrame) -> int:
    """
    Count audio files in activity events without downloading.

    Parameters
    ----------
    activity_events : pd.DataFrame
        Activity events

    Returns
    -------
    int
        Number of events with audio data
    """
    if activity_events.empty:
        return 0

    count = 0
    for _, event in activity_events.iterrows():
        static_data = event.get("static_data", {})
        if isinstance(static_data, dict) and static_data.get("url"):
            count += 1

    return count


def is_audio_activity(activity_spec: str, activity_name: str = "") -> bool:
    """
    Check if activity is an audio/voice recording activity.

    Parameters
    ----------
    activity_spec : str
        Activity spec string
    activity_name : str, default=''
        Activity name

    Returns
    -------
    bool
        True if this is an audio activity
    """
    spec_lower = str(activity_spec).lower()
    name_lower = str(activity_name).lower()

    audio_keywords = ["audio", "voice", "recording", "speech"]

    return any(keyword in spec_lower or keyword in name_lower for keyword in audio_keywords)
