"""
Export utilities for LAMP toolkit output.

Provides functions to transform raw toolkit output into clean,
human-readable formats organized by category.
"""

import os
import re
from typing import Dict, List, Optional, Union
from pathlib import Path

import pandas as pd


# Feature category mappings
FEATURE_CATEGORIES = {
    "location": [
        "hometime",
        "entropy",
        "trips",
        "significant_locations",
        "trip_distance",
        "trip_duration",
    ],
    "screen": [
        "screen_duration",
        "screen_unlocks",
        "screen_wakes",
        "screen_active",
        "inactive_duration",
        "screen_unlock_duration",
    ],
    "communication": [
        "call_number",
        "call_number_incoming",
        "call_number_outgoing",
        "call_duration",
        "call_degree",
        "text_number",
        "text_number_incoming",
        "text_number_outgoing",
        "text_degree",
    ],
    "health": [
        "step_count",
        "sleep_duration",
        "battery_level",
        "heart_rate",
        "mean_hr",
        "min_hr",
        "max_hr",
        "std_hr",
        "median_hr",
        "resting_hr",
        "hrv_rmssd",
    ],
    "motion": ["acc_jerk"],
    "device": ["nearby_device_count"],
}

# Human-readable column names (base names, units added after conversion)
COLUMN_LABELS = {
    # Location
    "hometime": "Home Time",
    "entropy": "Location Entropy (bits)",
    "trips": "Trip Count",
    "significant_locations": "Significant Locations",
    "trip_distance": "Trip Distance (km)",
    "trip_duration": "Trip Duration",
    # Screen
    "screen_duration": "Screen Time",
    "screen_unlocks": "Screen Unlocks",
    "screen_wakes": "Screen Wakes",
    "screen_active": "Active Screen Sessions",
    "inactive_duration": "Inactive Time",
    "screen_unlock_duration": "Unlock Duration",
    # Communication
    "call_number": "Total Calls",
    "call_number_incoming": "Incoming Calls",
    "call_number_outgoing": "Outgoing Calls",
    "call_duration": "Call Duration",
    "call_degree": "Unique Contacts (Calls)",
    "text_number": "Total Texts",
    "text_number_incoming": "Incoming Texts",
    "text_number_outgoing": "Outgoing Texts",
    "text_degree": "Unique Contacts (Texts)",
    # Health
    "step_count": "Steps",
    "sleep_duration": "Sleep Duration",
    "battery_level": "Battery (%)",
    "heart_rate": "Heart Rate (bpm)",
    "mean_hr": "Avg Heart Rate (bpm)",
    "min_hr": "Min Heart Rate (bpm)",
    "max_hr": "Max Heart Rate (bpm)",
    "std_hr": "Heart Rate Std Dev (bpm)",
    "median_hr": "Median Heart Rate (bpm)",
    "resting_hr": "Resting Heart Rate (bpm)",
    "hrv_rmssd": "HRV RMSSD (ms)",
    # Motion
    "acc_jerk": "Jerk (m/s³)",
    # Device
    "nearby_device_count": "Nearby Devices",
}

# Labels to use AFTER unit conversion (these override base labels)
COLUMN_LABELS_WITH_UNITS = {
    # Converted to hours
    "hometime": "Home Time (hrs)",
    "sleep_duration": "Sleep (hrs)",
    # Converted to minutes
    "screen_duration": "Screen Time (min)",
    "screen_unlock_duration": "Unlock Duration (min)",
    "inactive_duration": "Inactive Time (min)",
    "trip_duration": "Trip Duration (min)",
    "call_duration": "Call Duration (min)",
}

# Source labels
SOURCE_LABELS = {
    "native": "Phone",
    "sensorkit": "SensorKit",
    "apple_health": "Apple Health",
    "apple_watch": "Apple Watch",
    "fitbit": "Fitbit",
    "garmin": "Garmin",
    "oura": "Oura",
    "samsung_health": "Samsung Health",
    "google_fit": "Google Fit",
}

# Duration columns (in milliseconds) to convert to minutes
DURATION_COLUMNS_MS = {
    "hometime",
    "screen_duration",
    "screen_unlock_duration",
    "inactive_duration",
    "trip_duration",
    "call_duration",
    "sleep_duration",
}


def _parse_column_name(col: str) -> tuple:
    """Parse a column name into (feature, source) tuple."""
    if "__" in col:
        parts = col.rsplit("__", 1)
        return parts[0], parts[1]
    return col, None


def _format_column_name(
    feature: str,
    source: Optional[str] = None,
    units_converted: bool = False,
) -> str:
    """Format a column name for human readability.

    Parameters
    ----------
    feature : str
        Base feature name (e.g., "hometime")
    source : str, optional
        Data source (e.g., "native", "apple_health")
    units_converted : bool
        If True, use labels with unit suffixes for converted columns

    Returns
    -------
    str
        Human-readable column name
    """
    # Use unit-aware labels if conversions were applied
    if units_converted and feature in COLUMN_LABELS_WITH_UNITS:
        label = COLUMN_LABELS_WITH_UNITS[feature]
    else:
        label = COLUMN_LABELS.get(feature, feature.replace("_", " ").title())

    if source:
        source_label = SOURCE_LABELS.get(source, source.replace("_", " ").title())
        return f"{label} ({source_label})"

    return label


def _convert_ms_to_minutes(value):
    """Convert milliseconds to minutes, handling None/NaN."""
    if pd.isna(value) or value is None:
        return None
    return round(value / 60000, 1)


def _convert_ms_to_hours(value):
    """Convert milliseconds to hours, handling None/NaN."""
    if pd.isna(value) or value is None:
        return None
    return round(value / 3600000, 2)


def _get_feature_base(col: str) -> str:
    """Get the base feature name from a column (strips source suffix)."""
    feature, _ = _parse_column_name(col)
    return feature


def _categorize_columns(columns: List[str]) -> Dict[str, List[str]]:
    """Group columns by category."""
    categorized = {cat: [] for cat in FEATURE_CATEGORIES}
    categorized["other"] = []

    for col in columns:
        if col in ["id", "timestamp", "datetime"]:
            continue

        feature = _get_feature_base(col)
        found = False

        for category, features in FEATURE_CATEGORIES.items():
            if feature in features:
                categorized[category].append(col)
                found = True
                break

        if not found:
            categorized["other"].append(col)

    return categorized


def beautify(
    df: pd.DataFrame,
    output_dir: str,
    format: str = "by_category",
    convert_units: bool = True,
    clean_names: bool = True,
) -> Dict[str, str]:
    """
    Transform raw toolkit output into clean, organized files.

    Parameters
    ----------
    df : pd.DataFrame
        Raw output from run() function.
    output_dir : str
        Directory to save output files.
    format : str, default="by_category"
        Output format:
        - "by_category": Separate files per category (location, screen, etc.)
        - "by_source": Separate files per data source (native, sensorkit, etc.)
        - "combined": Single file with all data, cleaned column names
        - "summary": Daily summary with key metrics only
    convert_units : bool, default=True
        Convert durations from ms to minutes/hours.
    clean_names : bool, default=True
        Use human-readable column names.

    Returns
    -------
    dict
        Mapping of output file names to their paths.

    Examples
    --------
    >>> from lamp_toolkit.run import run
    >>> from lamp_toolkit.export import beautify
    >>>
    >>> df = run('U123', features=['hometime', 'step_count', 'call_number'])
    >>> files = beautify(df, './output', format='by_category')
    >>> print(files)
    {'location.csv': './output/U123/location.csv', ...}
    """
    if df.empty:
        return {}

    output_path = Path(output_dir)
    output_files = {}

    # Get unique participants
    participants = df["id"].unique() if "id" in df.columns else ["unknown"]

    for participant in participants:
        if "id" in df.columns:
            pdata = df[df["id"] == participant].copy()
        else:
            pdata = df.copy()

        # Create participant directory
        participant_dir = output_path / participant
        participant_dir.mkdir(parents=True, exist_ok=True)

        if format == "by_category":
            files = _export_by_category(pdata, participant_dir, convert_units, clean_names)
        elif format == "by_source":
            files = _export_by_source(pdata, participant_dir, convert_units, clean_names)
        elif format == "combined":
            files = _export_combined(pdata, participant_dir, convert_units, clean_names)
        elif format == "summary":
            files = _export_summary(pdata, participant_dir, convert_units, clean_names)
        else:
            raise ValueError(f"Unknown format: {format}")

        output_files[participant] = files

    return output_files


def _export_by_category(
    df: pd.DataFrame,
    output_dir: Path,
    convert_units: bool,
    clean_names: bool,
) -> Dict[str, str]:
    """Export data separated by feature category."""
    files = {}
    categorized = _categorize_columns(df.columns.tolist())

    base_cols = ["id", "timestamp", "datetime"]
    base_cols = [c for c in base_cols if c in df.columns]

    for category, columns in categorized.items():
        if not columns:
            continue

        # Create category dataframe
        cat_df = df[base_cols + columns].copy()

        # Convert units
        if convert_units:
            cat_df = _apply_unit_conversions(cat_df)

        # Clean column names
        if clean_names:
            cat_df = _apply_clean_names(cat_df, units_converted=convert_units)

        # Save
        filepath = output_dir / f"{category}.csv"
        cat_df.to_csv(filepath, index=False)
        files[f"{category}.csv"] = str(filepath)

    return files


def _export_by_source(
    df: pd.DataFrame,
    output_dir: Path,
    convert_units: bool,
    clean_names: bool,
) -> Dict[str, str]:
    """Export data separated by data source."""
    files = {}

    base_cols = ["id", "timestamp", "datetime"]
    base_cols = [c for c in base_cols if c in df.columns]

    # Group columns by source
    source_columns: Dict[str, List[str]] = {}
    for col in df.columns:
        if col in base_cols:
            continue
        _, source = _parse_column_name(col)
        source = source or "unknown"
        if source not in source_columns:
            source_columns[source] = []
        source_columns[source].append(col)

    for source, columns in source_columns.items():
        if not columns:
            continue

        # Create source dataframe
        src_df = df[base_cols + columns].copy()

        # Convert units
        if convert_units:
            src_df = _apply_unit_conversions(src_df)

        # Clean column names (remove source suffix since it's in filename)
        if clean_names:
            rename_map = {}
            for col in columns:
                feature, _ = _parse_column_name(col)
                new_name = COLUMN_LABELS.get(feature, feature.replace("_", " ").title())
                rename_map[col] = new_name
            src_df = src_df.rename(columns=rename_map)

        # Save
        source_label = SOURCE_LABELS.get(source, source).lower().replace(" ", "_")
        filepath = output_dir / f"{source_label}.csv"
        src_df.to_csv(filepath, index=False)
        files[f"{source_label}.csv"] = str(filepath)

    return files


def _export_combined(
    df: pd.DataFrame,
    output_dir: Path,
    convert_units: bool,
    clean_names: bool,
) -> Dict[str, str]:
    """Export all data in a single cleaned file."""
    clean_df = df.copy()

    if convert_units:
        clean_df = _apply_unit_conversions(clean_df)

    if clean_names:
        clean_df = _apply_clean_names(clean_df, units_converted=convert_units)

    filepath = output_dir / "all_features.csv"
    clean_df.to_csv(filepath, index=False)

    return {"all_features.csv": str(filepath)}


def _export_summary(
    df: pd.DataFrame,
    output_dir: Path,
    convert_units: bool,
    clean_names: bool,
) -> Dict[str, str]:
    """Export a daily summary with key metrics."""
    # Select key metrics for summary
    key_features = [
        "hometime",
        "step_count",
        "screen_duration",
        "sleep_duration",
        "call_number",
        "text_number",
        "heart_rate",
        "mean_hr",
        "trips",
        "entropy",
    ]

    base_cols = ["id", "timestamp", "datetime"]
    base_cols = [c for c in base_cols if c in df.columns]

    # Find columns that match key features (any source)
    summary_cols = []
    for col in df.columns:
        if col in base_cols:
            continue
        feature = _get_feature_base(col)
        if feature in key_features:
            summary_cols.append(col)

    if not summary_cols:
        return {}

    summary_df = df[base_cols + summary_cols].copy()

    if convert_units:
        summary_df = _apply_unit_conversions(summary_df)

    if clean_names:
        summary_df = _apply_clean_names(summary_df, units_converted=convert_units)

    filepath = output_dir / "daily_summary.csv"
    summary_df.to_csv(filepath, index=False)

    return {"daily_summary.csv": str(filepath)}


def _apply_unit_conversions(df: pd.DataFrame) -> pd.DataFrame:
    """Apply unit conversions to duration columns."""
    result = df.copy()

    for col in result.columns:
        feature = _get_feature_base(col)

        if feature in DURATION_COLUMNS_MS:
            # Convert to hours for long durations, minutes for shorter
            if feature in ["hometime", "sleep_duration"]:
                result[col] = result[col].apply(_convert_ms_to_hours)
            else:
                result[col] = result[col].apply(_convert_ms_to_minutes)

    return result


def _apply_clean_names(df: pd.DataFrame, units_converted: bool = False) -> pd.DataFrame:
    """Apply human-readable column names.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame to rename columns
    units_converted : bool
        If True, use labels with unit suffixes for converted duration columns

    Returns
    -------
    pd.DataFrame
        DataFrame with renamed columns
    """
    rename_map = {}

    for col in df.columns:
        if col in ["id", "timestamp", "datetime"]:
            rename_map[col] = col.title() if col != "id" else "Participant"
            continue

        feature, source = _parse_column_name(col)
        rename_map[col] = _format_column_name(feature, source, units_converted=units_converted)

    return df.rename(columns=rename_map)


def export_report(
    df: pd.DataFrame,
    output_dir: str,
    include_stats: bool = True,
) -> str:
    """
    Generate a comprehensive report with statistics.

    Parameters
    ----------
    df : pd.DataFrame
        Raw output from run() function.
    output_dir : str
        Directory to save report.
    include_stats : bool, default=True
        Include summary statistics per feature.

    Returns
    -------
    str
        Path to the generated report.
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    participants = df["id"].unique() if "id" in df.columns else ["unknown"]

    report_lines = ["# LAMP Toolkit Feature Report\n"]
    report_lines.append(f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    report_lines.append(f"Participants: {len(participants)}\n")

    if "datetime" in df.columns:
        date_range = f"{df['datetime'].min()} to {df['datetime'].max()}"
        report_lines.append(f"Date Range: {date_range}\n")

    report_lines.append("\n## Data Sources Detected\n")

    # Identify sources
    sources = set()
    for col in df.columns:
        _, source = _parse_column_name(col)
        if source:
            sources.add(source)

    for source in sorted(sources):
        label = SOURCE_LABELS.get(source, source)
        report_lines.append(f"- {label}\n")

    if include_stats:
        report_lines.append("\n## Feature Statistics\n")

        categorized = _categorize_columns(df.columns.tolist())

        for category, columns in categorized.items():
            if not columns:
                continue

            report_lines.append(f"\n### {category.title()}\n")
            report_lines.append("| Feature | Mean | Min | Max | Missing |\n")
            report_lines.append("|---------|------|-----|-----|--------|\n")

            for col in sorted(columns):
                feature, source = _parse_column_name(col)
                label = COLUMN_LABELS.get(feature, feature)
                if source:
                    label += f" ({SOURCE_LABELS.get(source, source)})"

                if df[col].dtype in ["float64", "int64", "float32", "int32"]:
                    mean_val = df[col].mean()
                    min_val = df[col].min()
                    max_val = df[col].max()
                    missing = df[col].isna().sum()

                    # Format based on magnitude
                    if pd.notna(mean_val):
                        if abs(mean_val) > 1000:
                            mean_str = f"{mean_val:,.0f}"
                            min_str = f"{min_val:,.0f}" if pd.notna(min_val) else "-"
                            max_str = f"{max_val:,.0f}" if pd.notna(max_val) else "-"
                        else:
                            mean_str = f"{mean_val:.2f}"
                            min_str = f"{min_val:.2f}" if pd.notna(min_val) else "-"
                            max_str = f"{max_val:.2f}" if pd.notna(max_val) else "-"
                    else:
                        mean_str = min_str = max_str = "-"

                    report_lines.append(
                        f"| {label} | {mean_str} | {min_str} | {max_str} | {missing} |\n"
                    )

    report_content = "".join(report_lines)
    report_path = output_path / "report.md"
    report_path.write_text(report_content)

    return str(report_path)
