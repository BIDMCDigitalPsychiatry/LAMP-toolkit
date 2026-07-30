"""
App usage time calculation.

Calculates total time spent using apps by category.
"""

from typing import Optional, Union, Dict

import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_device_usage


# Category mapping from friendly names to SensorKit category identifiers
CATEGORY_MAP = {
    "books": "SRDeviceUsageCategoryBooks",
    "business": "SRDeviceUsageCategoryBusiness",
    "catalogs": "SRDeviceUsageCategoryCatalogs",
    "developer": "SRDeviceUsageCategoryDeveloperTools",
    "education": "SRDeviceUsageCategoryEducation",
    "entertainment": "SRDeviceUsageCategoryEntertainment",
    "finance": "SRDeviceUsageCategoryFinance",
    "dining": "SRDeviceUsageCategoryFoodAndDrink",
    "games": "SRDeviceUsageCategoryGames",
    "design": "SRDeviceUsageCategoryGraphicsAndDesign",
    "health": "SRDeviceUsageCategoryHealthAndFitness",
    "kids": "SRDeviceUsageCategoryKids",
    "lifestyle": "SRDeviceUsageCategoryLifestyle",
    "medical": "SRDeviceUsageCategoryMedical",
    "misc": "SRDeviceUsageCategoryMiscellaneous",
    "music": "SRDeviceUsageCategoryMusic",
    "navigation": "SRDeviceUsageCategoryNavigation",
    "news": "SRDeviceUsageCategoryNews",
    "applenews": "SRDeviceUsageCategoryNewsstand",
    "photo_video": "SRDeviceUsageCategoryPhotoAndVideo",
    "productivity": "SRDeviceUsageCategoryProductivity",
    "reference": "SRDeviceUsageCategoryReference",
    "shopping": "SRDeviceUsageCategoryShopping",
    "social": "SRDeviceUsageCategorySocialNetworking",
    "sports": "SRDeviceUsageCategorySports",
    "stickers": "SRDeviceUsageCategoryStickers",
    "travel": "SRDeviceUsageCategoryTravel",
    "utilities": "SRDeviceUsageCategoryUtilities",
    "weather": "SRDeviceUsageCategoryWeather",
}


def _compute_app_time_single(
    device_usage_data: pd.DataFrame,
    category: str = "all",
) -> Optional[int]:
    """Compute app time for a single time window."""
    if device_usage_data.empty:
        return None

    if "applicationUsageByCategory" not in device_usage_data.columns:
        return None

    if category != "all" and category not in CATEGORY_MAP:
        valid_categories = ["all"] + list(CATEGORY_MAP.keys())
        raise ValueError(f"Invalid category: {category}. Must be one of: {valid_categories}")

    # Extract all usage records
    app_usage = [
        row["applicationUsageByCategory"]
        for _, row in device_usage_data.iterrows()
        if len(row["applicationUsageByCategory"]) > 0
    ]

    if len(app_usage) == 0:
        return None

    # Sum usage times
    total_time = 0

    if category == "all":
        # Sum across all categories in the mapping
        for usage_dict in app_usage:
            for cat_id in CATEGORY_MAP.values():
                if cat_id in usage_dict:
                    for record in usage_dict[cat_id]:
                        total_time += record.get("usageTime", 0)
    else:
        # Sum for specific category only
        cat_id = CATEGORY_MAP[category]
        for usage_dict in app_usage:
            if cat_id in usage_dict:
                for record in usage_dict[cat_id]:
                    total_time += record.get("usageTime", 0)

    return int(total_time) if total_time > 0 else None


def app_time(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
    category: str = "all",
) -> Union[Optional[int], Dict]:
    """
    Calculate total app usage time by category.

    Parameters
    ----------
    id : str, optional
        Participant ID. If provided, fetches device usage data from LAMP.
    data : pd.DataFrame, optional
        Pre-loaded device usage data. Use this OR id, not both.
    start : int, optional
        Start time (epoch ms). Required when using id.
    end : int, optional
        End time (epoch ms). Required when using id.
    resolution : int, optional
        Time resolution in ms (e.g., MS_IN_DAY for daily values).
    category : str, optional
        App category to measure. Use "all" for total across categories,
        or one of: books, business, catalogs, developer, education,
        entertainment, finance, dining, games, design, health, kids,
        lifestyle, medical, misc, music, navigation, news, applenews,
        photo_video, productivity, reference, shopping, social, sports,
        stickers, travel, utilities, weather. Default is "all".

    Returns
    -------
    int, None, or dict
        - If resolution is None: Total usage time (ms), or None
        - If resolution is provided: Dict with 'data' list
    """
    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' are required when using participant ID")
        device_data = fetch_device_usage(id, start, end)
    elif data is not None:
        device_data = data
        if not device_data.empty and "timestamp" in device_data.columns:
            if start is None:
                start = int(device_data["timestamp"].min())
            if end is None:
                end = int(device_data["timestamp"].max())
    else:
        raise ValueError("Must provide either 'id' or 'data'")

    if resolution is None:
        return _compute_app_time_single(device_data, category)

    if start is None or end is None:
        raise ValueError("'start' and 'end' are required when using resolution")

    n_windows = max(1, int((end - start) / resolution))
    windows = [(start + i * resolution, start + (i + 1) * resolution) for i in range(n_windows)]

    results = []
    for window_start, window_end in windows:
        if device_data.empty:
            window_data = pd.DataFrame()
        else:
            mask = (device_data["timestamp"] >= window_start) & (
                device_data["timestamp"] < window_end
            )
            window_data = device_data[mask]
        value = _compute_app_time_single(window_data, category)
        results.append({"timestamp": window_start, "value": value})

    return {"timestamp": start, "duration": end - start, "resolution": resolution, "data": results}
