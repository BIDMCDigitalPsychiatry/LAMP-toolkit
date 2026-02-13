"""
Game performance metrics and analysis.

Provides functions for calculating advanced game performance metrics,
trend analysis, and aggregation utilities.
"""

import pandas as pd
from typing import List, Optional, Dict

from lamp_toolkit.core import MS_IN_DAY


def detect_game_type(spec: str, name: str = '') -> str:
    """
    Detect game type from activity spec or name.

    Parameters
    ----------
    spec : str
        Activity spec (e.g., 'lamp.jewels_a')
    name : str, default=''
        Activity name

    Returns
    -------
    str
        Game type identifier
    """
    spec_lower = str(spec).lower()
    name_lower = str(name).lower()

    # Check spec first
    if 'jewels' in spec_lower:
        return 'jewels'
    elif 'spatial_span' in spec_lower or 'spatial span' in spec_lower:
        return 'spatial_span'
    elif 'digit_span' in spec_lower or 'digit span' in spec_lower:
        return 'digit_span'
    elif 'trails' in spec_lower:
        return 'trails'
    elif 'cats_and_dogs' in spec_lower or 'cats and dogs' in spec_lower:
        return 'cats_and_dogs'
    elif 'pop_the_bubbles' in spec_lower or 'pop the bubbles' in spec_lower:
        return 'pop_the_bubbles'
    elif 'balloon_risk' in spec_lower or 'balloon risk' in spec_lower:
        return 'balloon_risk'
    elif 'dbt_diary_card' in spec_lower or 'dbt diary' in spec_lower:
        return 'dbt_diary_card'
    elif 'spin_the_wheel' in spec_lower or 'spin the wheel' in spec_lower:
        return 'spin_the_wheel'
    elif 'scratch_image' in spec_lower or 'scratch' in spec_lower:
        return 'scratch_image'
    elif 'journal' in spec_lower:
        return 'journal'
    elif 'breathe' in spec_lower:
        return 'breathe'

    # Check name if spec didn't match
    if 'jewels' in name_lower:
        return 'jewels'
    elif 'spatial' in name_lower:
        return 'spatial_span'
    elif 'digit' in name_lower:
        return 'digit_span'
    elif 'trails' in name_lower or 'trail' in name_lower:
        return 'trails'

    return 'unknown'


def calculate_game_performance_metrics(
    game_scores: List[Dict],
    window_days: Optional[int] = 7,
    end_time: Optional[int] = None
) -> Dict:
    """
    Calculate performance metrics for game scores.

    Metrics include:
    - Total games played
    - Average score
    - Best/worst scores
    - Score trend (improving/declining/stable)
    - Consistency (std dev)

    Parameters
    ----------
    game_scores : list of dict
        Game scores from game_level_scores()
    window_days : int or None, default=7
        Days to look back for trend analysis
    end_time : int or None, optional
        End time for trend calculation. If None, uses max timestamp.

    Returns
    -------
    dict
        Performance metrics
    """
    if not game_scores:
        return {
            'total_games': 0,
            'mean_score': None,
            'max_score': None,
            'min_score': None,
            'score_std': None,
            'recent_trend': None,
            'mean_tap_time': None,
            'mean_perc_correct': None
        }

    df = pd.DataFrame(game_scores)

    # Basic statistics
    metrics = {
        'total_games': len(df),
        'mean_score': None,
        'max_score': None,
        'min_score': None,
        'score_std': None,
        'recent_trend': None,
        'mean_tap_time': None,
        'mean_perc_correct': None
    }

    # Score metrics (if available)
    if 'score' in df.columns and df['score'].notna().any():
        metrics['mean_score'] = df['score'].mean()
        metrics['max_score'] = df['score'].max()
        metrics['min_score'] = df['score'].min()
        metrics['score_std'] = df['score'].std()

    # Tap time metrics
    if 'avg_tap_time' in df.columns and df['avg_tap_time'].notna().any():
        metrics['mean_tap_time'] = df['avg_tap_time'].mean()

    # Percent correct metrics
    if 'perc_correct' in df.columns and df['perc_correct'].notna().any():
        metrics['mean_perc_correct'] = df['perc_correct'].mean()

    # Calculate trend
    if len(df) >= 2 and 'start' in df.columns:
        df = df.sort_values('start')

        # Determine end_time
        if end_time is None:
            end_time = df['start'].max()

        if window_days is not None:
            recent_cutoff = end_time - (window_days * MS_IN_DAY)
            recent = df[df['start'] >= recent_cutoff]
            earlier = df[df['start'] < recent_cutoff]

            if not recent.empty and not earlier.empty:
                # Use perc_correct or score for trend
                metric_col = 'perc_correct' if 'perc_correct' in df.columns else 'score'

                if metric_col in df.columns:
                    recent_mean = recent[metric_col].mean()
                    earlier_mean = earlier[metric_col].mean()

                    if pd.notna(recent_mean) and pd.notna(earlier_mean) and earlier_mean > 0:
                        if recent_mean > earlier_mean * 1.05:
                            metrics['recent_trend'] = 'improving'
                        elif recent_mean < earlier_mean * 0.95:
                            metrics['recent_trend'] = 'declining'
                        else:
                            metrics['recent_trend'] = 'stable'
                    else:
                        metrics['recent_trend'] = 'insufficient_data'
                else:
                    metrics['recent_trend'] = 'insufficient_data'
            else:
                metrics['recent_trend'] = 'insufficient_data'

    return metrics


def aggregate_game_scores_by_date(
    game_scores: List[Dict],
    tz: str = 'America/New_York'
) -> pd.DataFrame:
    """
    Aggregate game scores by date.

    Calculates daily statistics: mean score, total games, best score.

    Parameters
    ----------
    game_scores : list of dict
        Game scores from game_level_scores()
    tz : str, default='America/New_York'
        Timezone for date conversion

    Returns
    -------
    pd.DataFrame
        Daily aggregated scores
    """
    if not game_scores:
        return pd.DataFrame()

    df = pd.DataFrame(game_scores)

    if 'start' not in df.columns:
        return pd.DataFrame()

    # Convert timestamp to date
    df['date'] = pd.to_datetime(df['start'], unit='ms', utc=True)
    df['date'] = df['date'].dt.tz_convert(tz).dt.date

    # Determine which metrics to aggregate
    agg_dict = {}
    if 'perc_correct' in df.columns:
        agg_dict['perc_correct'] = ['mean', 'max', 'count']
    if 'avg_tap_time' in df.columns:
        agg_dict['avg_tap_time'] = 'mean'
    if 'score' in df.columns:
        agg_dict['score'] = ['mean', 'max']

    if not agg_dict:
        # Just count games per day
        return df.groupby('date').size().reset_index(name='game_count')

    # Aggregate
    agg_df = df.groupby('date').agg(agg_dict).reset_index()

    # Flatten column names
    agg_df.columns = ['_'.join(col).strip('_') if isinstance(col, tuple) else col for col in agg_df.columns]

    return agg_df


def extract_game_scores_wide(
    game_scores: List[Dict],
    game_type: Optional[str] = None,
    tz: str = 'America/New_York'
) -> pd.DataFrame:
    """
    Extract game scores in wide format with one row per date.

    Parameters
    ----------
    game_scores : list of dict
        Game scores
    game_type : str or None, optional
        Game type name for column prefixes
    tz : str, default='America/New_York'
        Timezone for date conversion

    Returns
    -------
    pd.DataFrame
        Wide format with date rows
    """
    daily = aggregate_game_scores_by_date(game_scores, tz=tz)

    if daily.empty:
        return pd.DataFrame()

    # Add game type prefix to columns if provided
    if game_type:
        daily.columns = [
            f'{game_type}_{col}' if col != 'date' else col
            for col in daily.columns
        ]

    return daily


def count_game_completions(
    activity_events: pd.DataFrame,
    game_spec_filter: Optional[str] = None
) -> int:
    """
    Count game completions in activity events.

    Parameters
    ----------
    activity_events : pd.DataFrame
        Activity events
    game_spec_filter : str or None, optional
        Filter by game spec (e.g., 'jewels', 'spatial_span')

    Returns
    -------
    int
        Number of game completions
    """
    if activity_events.empty:
        return 0

    # Check if these are game events (have static_data with score/point)
    count = 0
    for _, event in activity_events.iterrows():
        static_data = event.get('static_data', {})
        if isinstance(static_data, dict):
            if 'score' in static_data or 'point' in static_data:
                # Check game type filter
                if game_spec_filter:
                    spec = event.get('spec', event.get('activity_spec', ''))
                    name = event.get('name', event.get('activity_name', ''))
                    detected_type = detect_game_type(spec, name)
                    if detected_type == game_spec_filter:
                        count += 1
                else:
                    count += 1

    return count
