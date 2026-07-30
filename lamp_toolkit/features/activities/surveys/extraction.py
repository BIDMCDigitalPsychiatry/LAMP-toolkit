"""
Raw survey response extraction.

Turns raw LAMP ActivityEvents into a tidy per-question DataFrame that
composes directly with survey_score() / survey_results().

Ports the extraction pipeline from LAMP-cortex ``raw/survey.py``,
including its duplicate-event rule: events whose ``temporal_slices``
are identical are collapsed to the single event with the longest
``duration``.

Pure functions operate on plain event dicts (from the API, a DataLoader,
or fixtures); ``fetch_survey_responses`` is the optional API-reading
convenience on top.
"""

import logging
from typing import Any, Dict, List, Optional

import pandas as pd

log = logging.getLogger(__name__)

#: Page size used when requesting ActivityEvents; also the server's max
#: return size, so a full page means there may be more data to fetch.
MAX_RETURN_SIZE = 10000

#: Columns of the flattened survey response DataFrame.
RESPONSE_COLUMNS = ["timestamp", "survey", "item", "value", "duration"]


def deduplicate_survey_events(events: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Remove duplicate survey ActivityEvents.

    Two events are duplicates when their ``temporal_slices`` compare
    equal; the event with the longer ``duration`` is kept (ties keep the
    first seen). This is the same rule cortex applied, preserved so
    longitudinal survey counts do not shift across the migration.

    Parameters
    ----------
    events : list of dict
        Raw ActivityEvent dicts with ``temporal_slices`` and ``duration``.

    Returns
    -------
    list of dict
        Events with duplicates collapsed, in first-seen order.
    """
    deduplicated: List[Dict[str, Any]] = []
    for event in events:
        slices = event.get("temporal_slices")
        match_index = next(
            (i for i, kept in enumerate(deduplicated) if kept.get("temporal_slices") == slices),
            None,
        )
        if match_index is None:
            deduplicated.append(event)
        elif event.get("duration", 0) > deduplicated[match_index].get("duration", 0):
            deduplicated[match_index] = event
    return deduplicated


def flatten_survey_events(
    events: List[Dict[str, Any]],
    survey_names: Optional[Dict[str, str]] = None,
) -> pd.DataFrame:
    """
    Unpack ActivityEvents' ``temporal_slices`` into one row per question.

    Parameters
    ----------
    events : list of dict
        Raw ActivityEvent dicts. Events without a non-empty
        ``temporal_slices`` are skipped.
    survey_names : dict, optional
        Mapping of activity id -> survey name. When provided, only
        events whose ``activity`` is in the mapping are included (i.e.
        the mapping doubles as the survey filter) and the ``survey``
        column holds the human-readable name. When omitted, all events
        with slices are included and ``survey`` holds the activity id.

    Returns
    -------
    pd.DataFrame
        Columns ``timestamp, survey, item, value, duration`` (plus any
        extra keys present in the slices, e.g. ``type``/``level``).
        Empty (with those columns) when there is nothing to flatten.
    """
    rows = [
        {
            "timestamp": event["timestamp"],
            "survey": (
                survey_names[event["activity"]]
                if survey_names is not None
                else event.get("activity")
            ),
            **slice_,
        }
        for event in events
        if event.get("activity") is not None
        and (survey_names is None or event["activity"] in survey_names)
        and event.get("temporal_slices")
        for slice_ in event["temporal_slices"]
    ]
    if not rows:
        return pd.DataFrame(columns=RESPONSE_COLUMNS)
    return pd.DataFrame(rows)


def extract_survey_responses(
    events: List[Dict[str, Any]],
    survey_names: Optional[Dict[str, str]] = None,
    deduplicate: bool = True,
) -> pd.DataFrame:
    """
    Deduplicate and flatten raw survey ActivityEvents.

    The result feeds directly into ``survey_score(survey_data, scoring_dict)``.

    Parameters
    ----------
    events : list of dict
        Raw ActivityEvent dicts (API response ``data``, DataLoader
        output records, or fixtures).
    survey_names : dict, optional
        Activity id -> survey name mapping; see ``flatten_survey_events``.
    deduplicate : bool
        Apply the duplicate-event rule before flattening (default True).

    Returns
    -------
    pd.DataFrame
        One row per question response; see ``flatten_survey_events``.
    """
    if deduplicate:
        events = deduplicate_survey_events(events)
    return flatten_survey_events(events, survey_names=survey_names)


def fetch_survey_responses(
    participant_id: str,
    start: Optional[int] = None,
    end: Optional[int] = None,
    replace_ids: bool = True,
    deduplicate: bool = True,
    limit: int = MAX_RETURN_SIZE,
    recursive: bool = True,
) -> pd.DataFrame:
    """
    Fetch and extract a participant's survey responses from the LAMP API.

    Read-only: fetches the participant's activities (to identify surveys
    and their names) and ActivityEvents (paginated), then applies
    ``extract_survey_responses``.

    Parameters
    ----------
    participant_id : str
        LAMP participant ID.
    start, end : int, optional
        Epoch-ms bounds for the events query.
    replace_ids : bool
        Map activity ids to survey names in the ``survey`` column
        (default True). When False, ``survey`` holds activity ids but
        results are still filtered to ``lamp.survey`` activities.
    deduplicate : bool
        Apply the duplicate-event rule (default True).
    limit : int
        Page size per request.
    recursive : bool
        Keep requesting older pages until all events in range are
        returned (default True). A single page otherwise.

    Returns
    -------
    pd.DataFrame
        One row per question response; see ``flatten_survey_events``.
    """
    import LAMP  # guarded by _check_lamp_available below

    from lamp_toolkit.core.data_fetchers import _check_lamp_available, _retry_with_backoff

    _check_lamp_available()

    activities = _retry_with_backoff(
        lambda: LAMP.Activity.all_by_participant(participant_id)["data"]
    )
    surveys = {a["id"]: a["name"] for a in activities if a.get("spec") == "lamp.survey"}
    if not surveys:
        return pd.DataFrame(columns=RESPONSE_COLUMNS)

    kwargs: Dict[str, Any] = {"_limit": limit}
    if start is not None:
        kwargs["_from"] = start
    if end is not None:
        kwargs["to"] = end

    events = _retry_with_backoff(
        lambda: LAMP.ActivityEvent.all_by_participant(participant_id, **kwargs)["data"]
    )
    # The server caps each response at `limit`; page backwards through
    # older events until a short page signals the range is exhausted.
    page = events
    while recursive and len(page) == limit:
        oldest = int(page[-1]["timestamp"])
        page_kwargs = dict(kwargs, to=oldest)
        page = _retry_with_backoff(
            lambda: LAMP.ActivityEvent.all_by_participant(participant_id, **page_kwargs)["data"]
        )
        events += page

    if not replace_ids:
        # Filter to surveys but keep activity ids as the survey label.
        survey_names = {aid: aid for aid in surveys}
    else:
        survey_names = surveys

    return extract_survey_responses(events, survey_names=survey_names, deduplicate=deduplicate)
