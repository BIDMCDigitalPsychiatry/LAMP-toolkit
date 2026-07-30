"""
Feature registry for automatic discovery and documentation.

Provides a centralized registry of all features with metadata including
descriptions, units, data sources, and research citations.
"""

from dataclasses import dataclass, field
from functools import wraps
from typing import Any, Callable, Dict, List, Optional


@dataclass
class FeatureMetadata:
    """Metadata for a registered feature."""

    name: str
    function: Callable
    category: str  # location, screen, communication, health, motion, device, activities
    description: str
    unit: str  # ms, count, bpm, meters, etc.
    resolution_support: bool
    data_sources: List[str]  # lamp.gps, lamp.device_state, lamp.heart_rate, etc.
    research_citations: List[str] = field(default_factory=list)  # DOIs or paper titles


# Global feature registry
FEATURE_REGISTRY: Dict[str, FeatureMetadata] = {}


def register_feature(
    name: str,
    category: str,
    description: str,
    unit: str,
    data_sources: List[str],
    resolution_support: bool = True,
    research_citations: Optional[List[str]] = None,
) -> Callable:
    """
    Decorator to register a feature with metadata.

    Parameters
    ----------
    name : str
        Unique feature name (e.g., 'hometime', 'heart_rate')
    category : str
        Feature category: location, screen, communication, health, motion, device, activities
    description : str
        Human-readable description of what the feature measures
    unit : str
        Unit of measurement (e.g., 'ms', 'bpm', 'count', 'meters')
    data_sources : List[str]
        LAMP sensor types used (e.g., ['lamp.gps'], ['lamp.heart_rate'])
    resolution_support : bool
        Whether the feature supports windowed aggregation via resolution parameter
    research_citations : List[str], optional
        Research papers supporting this feature (DOIs or full citations)

    Returns
    -------
    Callable
        Decorated function

    Examples
    --------
    >>> @register_feature(
    ...     name="heart_rate",
    ...     category="health",
    ...     description="Heart rate aggregate features from wearable data",
    ...     unit="bpm",
    ...     data_sources=["lamp.heart_rate"],
    ...     research_citations=[
    ...         "Task Force (1996). Heart rate variability. DOI:10.1161/01.CIR.93.5.1043"
    ...     ],
    ... )
    ... def heart_rate(id=None, data=None, **kwargs):
    ...     pass
    """

    def decorator(func: Callable) -> Callable:
        FEATURE_REGISTRY[name] = FeatureMetadata(
            name=name,
            function=func,
            category=category,
            description=description,
            unit=unit,
            resolution_support=resolution_support,
            data_sources=data_sources,
            research_citations=research_citations or [],
        )

        @wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            return func(*args, **kwargs)

        return wrapper

    return decorator


def get_feature(name: str) -> Optional[FeatureMetadata]:
    """
    Get a registered feature by name.

    Parameters
    ----------
    name : str
        Feature name

    Returns
    -------
    FeatureMetadata or None
        Feature metadata if found, None otherwise
    """
    return FEATURE_REGISTRY.get(name)


def list_features(category: Optional[str] = None) -> List[FeatureMetadata]:
    """
    List all registered features, optionally filtered by category.

    Parameters
    ----------
    category : str, optional
        Filter by category (location, screen, communication, health, etc.)

    Returns
    -------
    List[FeatureMetadata]
        List of feature metadata objects
    """
    features = list(FEATURE_REGISTRY.values())
    if category:
        features = [f for f in features if f.category == category]
    return features


def list_categories() -> List[str]:
    """
    List all unique feature categories.

    Returns
    -------
    List[str]
        Sorted list of category names
    """
    return sorted(set(f.category for f in FEATURE_REGISTRY.values()))


def get_features_by_data_source(data_source: str) -> List[FeatureMetadata]:
    """
    Get all features that use a specific data source.

    Parameters
    ----------
    data_source : str
        LAMP sensor type (e.g., 'lamp.gps', 'lamp.heart_rate')

    Returns
    -------
    List[FeatureMetadata]
        Features using this data source
    """
    return [f for f in FEATURE_REGISTRY.values() if data_source in f.data_sources]


def feature_summary() -> Dict[str, Any]:
    """
    Generate a summary of all registered features.

    Returns
    -------
    Dict
        Summary with counts by category and data source coverage
    """
    features = list(FEATURE_REGISTRY.values())

    # Count by category
    category_counts: Dict[str, int] = {}
    for f in features:
        category_counts[f.category] = category_counts.get(f.category, 0) + 1

    # Unique data sources
    all_sources: set = set()
    for f in features:
        all_sources.update(f.data_sources)

    return {
        "total_features": len(features),
        "by_category": category_counts,
        "data_sources": sorted(all_sources),
        "with_citations": sum(1 for f in features if f.research_citations),
    }
