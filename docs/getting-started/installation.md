# Installation

## Requirements

- Python 3.9 or higher
- pip or Poetry

## Install from PyPI

```bash
pip install lamp-toolkit
```

Or with Poetry:

```bash
poetry add lamp-toolkit
```

## Optional Dependencies

### Location Features

For location-based features (clustering, distance calculations):

```bash
pip install lamp-toolkit[location]
```

### All Extras

Install all optional dependencies:

```bash
pip install lamp-toolkit[all]
```

## Development Installation

For contributing to LAMP-Toolkit:

```bash
# Clone the repository
git clone https://github.com/BIDMCDigitalPsychiatry/LAMP-toolkit.git
cd LAMP-toolkit

# Install with development dependencies
poetry install --with dev --all-extras

# Install pre-commit hooks
poetry run pre-commit install
```

## LAMP API Configuration

To fetch data from the LAMP API, you need to configure your credentials:

```python
import LAMP

# Option 1: Environment variables (recommended)
# Set LAMP_ACCESS_KEY and LAMP_SECRET_KEY

# Option 2: Direct configuration
LAMP.connect(
    access_key="your_access_key",
    secret_key="your_secret_key",
    server_address="api.lamp.digital"  # or your server
)
```

## Verify Installation

```python
import lamp_toolkit

# Check version
print(lamp_toolkit.__version__)

# List available features
from lamp_toolkit.features import list_features
for feature in list_features():
    print(f"- {feature.name}: {feature.description}")
```
