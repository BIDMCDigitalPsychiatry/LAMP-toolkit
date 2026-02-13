# Contributing to LAMP-Toolkit

Thank you for your interest in contributing to LAMP-Toolkit! This document provides guidelines for contributing to the project.

## Table of Contents

- [Development Setup](#development-setup)
- [Code Style](#code-style)
- [Adding a New Feature](#adding-a-new-feature)
- [Testing Guidelines](#testing-guidelines)
- [Pull Request Process](#pull-request-process)
- [Commit Message Format](#commit-message-format)

## Development Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit.git
   cd LAMP-toolkit
   ```

2. **Install Poetry** (if not already installed):
   ```bash
   curl -sSL https://install.python-poetry.org | python3 -
   ```

3. **Install dependencies:**
   ```bash
   poetry install --with dev --all-extras
   ```

4. **Install pre-commit hooks:**
   ```bash
   poetry run pre-commit install
   ```

5. **Run tests to verify setup:**
   ```bash
   poetry run pytest
   ```

## Code Style

We use the following tools to maintain code quality:

- **Formatter:** Black (line length 100)
- **Linter:** Ruff
- **Type Checker:** MyPy (strict mode)
- **Docstrings:** NumPy style

All code must pass these checks before merging:

```bash
poetry run black --check .
poetry run ruff check .
poetry run mypy lamp_toolkit
poetry run pytest --cov-fail-under=80
```

### Docstring Format

Use NumPy-style docstrings:

```python
def my_function(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[float], Dict]:
    """
    Short description of what the function does.

    Longer description with more details about the function's
    behavior, assumptions, and usage.

    Parameters
    ----------
    id : str, optional
        Participant ID for LAMP API fetch.
    data : pd.DataFrame, optional
        Pre-loaded data with 'timestamp' and 'value' columns.
    start : int, optional
        Start timestamp (ms).
    end : int, optional
        End timestamp (ms).
    resolution : int, optional
        Aggregation window size (ms). If provided, returns windowed results.

    Returns
    -------
    float, None, or dict
        Single value if no resolution, windowed dict if resolution provided.

    Examples
    --------
    >>> result = my_function(data=df, start=s, end=e)
    42.5

    >>> result = my_function(id='U123', start=s, end=e, resolution=MS_IN_DAY)
    {'timestamp': s, 'duration': ..., 'data': [...]}

    Notes
    -----
    Additional implementation notes or caveats.

    Research Citations
    ------------------
    - Author et al. (Year). "Title." Journal. DOI:...
    """
```

## Adding a New Feature

### 1. Choose the Right Category

Features are organized by domain:

| Category | Path | Description |
|----------|------|-------------|
| `location` | `features/location/` | GPS-based mobility features |
| `screen` | `features/screen/` | Screen state and usage features |
| `communication` | `features/communication/` | Call and SMS features |
| `health` | `features/health/` | HealthKit/wearable features |
| `motion` | `features/motion/` | Accelerometer features |
| `device` | `features/device/` | Device usage features |
| `activities` | `features/activities/` | Survey and game features |

### 2. Create the Feature File

Create a new file in the appropriate category directory:

```python
# lamp_toolkit/features/health/my_feature.py

"""
Short module description.

Detailed description of what this module provides.
"""

from typing import Optional, Union, Dict
import numpy as np
import pandas as pd

from lamp_toolkit.core.data_fetchers import fetch_my_data
from lamp_toolkit.features.registry import register_feature


@register_feature(
    name="my_feature",
    category="health",
    description="What this feature measures",
    unit="bpm",  # Or ms, count, meters, etc.
    data_sources=["lamp.heart_rate"],
    resolution_support=True,
    research_citations=[
        "Author et al. (Year). Title. Journal. DOI:10.xxxx/xxxxx",
    ],
)
def my_feature(
    id: Optional[str] = None,
    data: Optional[pd.DataFrame] = None,
    start: Optional[int] = None,
    end: Optional[int] = None,
    resolution: Optional[int] = None,
) -> Union[Optional[float], Dict]:
    """
    Calculate my feature.

    Parameters
    ----------
    id : str, optional
        Participant ID for LAMP API fetch.
    data : pd.DataFrame, optional
        Pre-loaded data. Use this OR id, not both.
    start : int, optional
        Start timestamp (ms). Required when using id or resolution.
    end : int, optional
        End timestamp (ms). Required when using id or resolution.
    resolution : int, optional
        Time resolution in ms for windowed aggregation.

    Returns
    -------
    float, None, or dict
        Single value if no resolution, windowed dict if resolution provided.
    """
    # Input validation
    if id is None and data is None:
        raise ValueError("Must provide either 'id' or 'data'")

    if id is not None:
        if start is None or end is None:
            raise ValueError("'start' and 'end' required when using 'id'")
        data = fetch_my_data(id, start, end)

    # Handle empty data
    if data is None or data.empty:
        return None

    # Single aggregate (no resolution)
    if resolution is None:
        return _compute_single(data)

    # Windowed aggregates
    if start is None or end is None:
        raise ValueError("'start' and 'end' required when using resolution")

    return _compute_windowed(data, start, end, resolution)


def _compute_single(data: pd.DataFrame) -> Optional[float]:
    """Compute single aggregate value."""
    # Implementation
    pass


def _compute_windowed(
    data: pd.DataFrame,
    start: int,
    end: int,
    resolution: int,
) -> Dict:
    """Compute windowed aggregates."""
    n_windows = max(1, int((end - start) / resolution))
    results = []

    for i in range(n_windows):
        window_start = start + i * resolution
        window_end = start + (i + 1) * resolution

        mask = (data['timestamp'] >= window_start) & (data['timestamp'] < window_end)
        window_data = data[mask]

        value = _compute_single(window_data)
        results.append({'timestamp': window_start, 'value': value})

    return {
        'timestamp': start,
        'duration': end - start,
        'resolution': resolution,
        'data': results,
    }
```

### 3. Add Data Fetcher (if needed)

If your feature uses a new LAMP sensor type, add a fetcher to `core/data_fetchers.py`:

```python
def fetch_my_data(participant_id: str, start: int, end: int) -> pd.DataFrame:
    """Fetch my data from LAMP API."""
    _check_lamp_available()

    events = LAMP.SensorEvent.all_by_participant(
        participant_id,
        origin='lamp.my_sensor',
        _from=start,
        to=end,
        _limit=0
    )['data']

    if not events:
        return pd.DataFrame()

    # Process events into DataFrame
    rows = []
    for event in events:
        row = {'timestamp': event.get('timestamp')}
        if 'data' in event and isinstance(event['data'], dict):
            row.update(event['data'])
        rows.append(row)

    return pd.DataFrame(rows)
```

### 4. Add to Module Exports

Update the category's `__init__.py`:

```python
# lamp_toolkit/features/health/__init__.py

from lamp_toolkit.features.health.my_feature import my_feature

__all__ = [
    # ... existing exports
    "my_feature",
]
```

### 5. Create Test Fixtures

Create fixtures with known expected values in `tests/fixtures/`:

```python
# tests/fixtures/my_feature_fixtures.py

import pandas as pd
import numpy as np

MS_IN_HOUR = 60 * 60 * 1000
BASE_TIMESTAMP = 1700006400000


def create_simple_fixture() -> pd.DataFrame:
    """
    Create simple test data with known expected values.

    Values: [10, 20, 30, 40, 50]
    Expected mean: 30.0
    """
    data = [
        {"timestamp": BASE_TIMESTAMP + i * MS_IN_HOUR, "value": (i + 1) * 10}
        for i in range(5)
    ]
    return pd.DataFrame(data)


EXPECTED_SIMPLE = {
    "mean": 30.0,
    "min": 10.0,
    "max": 50.0,
}
```

### 6. Write Tests

Create comprehensive tests in `tests/test_features/`:

```python
# tests/test_features/test_my_feature.py

import pytest
import pandas as pd

from lamp_toolkit.features.health import my_feature
from tests.fixtures.my_feature_fixtures import (
    create_simple_fixture,
    EXPECTED_SIMPLE,
)


class TestMyFeature:
    """Tests for my_feature."""

    def test_simple_case(self):
        """Test with simple known values."""
        data = create_simple_fixture()
        result = my_feature(data=data)

        assert result == pytest.approx(EXPECTED_SIMPLE["mean"], rel=1e-6)

    def test_empty_data_returns_none(self):
        """Test that empty data returns None."""
        result = my_feature(data=pd.DataFrame())
        assert result is None

    def test_resolution_returns_dict(self):
        """Test that resolution mode returns dict."""
        data = create_simple_fixture()
        start = int(data['timestamp'].min())
        end = int(data['timestamp'].max())

        result = my_feature(data=data, start=start, end=end, resolution=MS_IN_DAY)

        assert isinstance(result, dict)
        assert 'data' in result

    def test_missing_id_and_data_raises(self):
        """Test that missing both id and data raises error."""
        with pytest.raises(ValueError, match="Must provide either"):
            my_feature()
```

## Testing Guidelines

### Test Structure

- Place tests in `tests/test_features/test_<category>.py`
- Use fixtures with pre-calculated expected values
- Test both normal operation and edge cases

### Required Test Coverage

Each feature should have tests for:

1. **Normal operation** with known expected values
2. **Empty data** handling
3. **Resolution parameter** behavior
4. **Input validation** errors
5. **Edge cases** (single value, NaN values, etc.)

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=lamp_toolkit --cov-report=term-missing

# Run specific test file
poetry run pytest tests/test_features/test_health.py

# Run specific test
poetry run pytest tests/test_features/test_health.py::TestHeartRate::test_mean
```

## Pull Request Process

1. **Create a feature branch:**
   ```bash
   git checkout -b feature/my-feature
   ```

2. **Make your changes:**
   - Write clean, documented code
   - Add comprehensive tests
   - Update exports

3. **Run quality checks:**
   ```bash
   poetry run black .
   poetry run ruff check . --fix
   poetry run mypy lamp_toolkit
   poetry run pytest
   ```

4. **Push and create PR:**
   ```bash
   git push origin feature/my-feature
   ```

5. **PR Requirements:**
   - All CI checks pass
   - Code review approval
   - Tests for new functionality
   - Documentation updated if needed

## Commit Message Format

Use conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

### Types

| Type | Description |
|------|-------------|
| `feat` | New feature |
| `fix` | Bug fix |
| `docs` | Documentation only |
| `style` | Formatting, no code change |
| `refactor` | Code restructuring |
| `test` | Adding tests |
| `chore` | Maintenance tasks |

### Examples

```
feat(health): add heart rate feature

Implements mean, min, max, resting HR, and HRV RMSSD aggregates
from lamp.heart_rate data.

Closes #42
```

```
fix(location): handle empty GPS data gracefully

Returns None instead of raising when no GPS points available.
```

```
docs: update contributing guide with feature template
```

## Questions?

- Open an [issue](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/issues) for bugs or feature requests
- Start a [discussion](https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit/discussions) for questions
- Contact the maintainers directly for sensitive issues
