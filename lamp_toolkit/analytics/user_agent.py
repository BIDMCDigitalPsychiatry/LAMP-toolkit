"""
User agent parsing utilities for mindLAMP analytics data.

Parses user agent strings from lamp.analytics sensor to extract
mindLAMP version, operating system, and device information.
"""

import re
import pandas as pd
from typing import Dict, Optional


def parse_mindlamp_user_agent(user_agent: Optional[str]) -> Dict[str, str]:
    """
    Parse mindLAMP user agent string into components.

    The mindLAMP app reports user agent strings in the format:
    "mindLAMP/version; OS version; Device model"

    Parameters
    ----------
    user_agent : str or None
        User agent string from lamp.analytics sensor

    Returns
    -------
    dict
        Dictionary with keys:
        - 'mindlamp_version': mindLAMP app version (e.g., '2.0.0')
        - 'operating_system': OS and version (e.g., 'iOS 15.0', 'Android 12')
        - 'device_hardware': Device model (e.g., 'iPhone 13', 'Samsung Galaxy')
        Empty strings if components cannot be parsed.
    """
    result = {
        'mindlamp_version': '',
        'operating_system': '',
        'device_hardware': ''
    }

    if not user_agent or (isinstance(user_agent, float) and pd.isna(user_agent)):
        return result

    # Split by semicolon and trim whitespace
    parts = [part.strip() for part in str(user_agent).split(';')]

    # Extract mindLAMP version (first part after '/')
    if len(parts) >= 1:
        version_match = re.search(r'mindLAMP[/\s]+([^\s;]+)', parts[0], re.IGNORECASE)
        if version_match:
            result['mindlamp_version'] = version_match.group(1)

    # Extract OS (second part)
    if len(parts) >= 2:
        result['operating_system'] = parts[1]

    # Extract device hardware (third part)
    if len(parts) >= 3:
        result['device_hardware'] = parts[2]

    return result


def extract_platform(operating_system: str) -> str:
    """
    Extract platform name from operating system string.

    Parameters
    ----------
    operating_system : str
        Operating system string (e.g., 'iOS 15.0', 'Android 12')

    Returns
    -------
    str
        Platform name: 'iOS', 'Android', 'Web', or 'Unknown'
    """
    os_lower = str(operating_system).lower()

    if 'ios' in os_lower or 'iphone' in os_lower:
        return 'iOS'
    elif 'android' in os_lower:
        return 'Android'
    elif any(web in os_lower for web in ['windows', 'mac', 'linux', 'chrome', 'firefox', 'safari']):
        return 'Web'
    else:
        return 'Unknown'


def is_mobile_device(operating_system: str) -> bool:
    """
    Check if operating system indicates a mobile device.

    Parameters
    ----------
    operating_system : str
        Operating system string

    Returns
    -------
    bool
        True if mobile (iOS or Android), False otherwise
    """
    platform = extract_platform(operating_system)
    return platform in ['iOS', 'Android']


def is_mobile_dashboard_access(device_type: str, operating_system: str) -> bool:
    """
    Detect dashboard access from a mobile device.

    This is often a data quality issue - when users access the dashboard
    from a mobile browser rather than the mobile app.

    Parameters
    ----------
    device_type : str
        Device type from lamp.analytics (e.g., 'Dashboard', 'iOS', 'Android')
    operating_system : str
        Operating system string

    Returns
    -------
    bool
        True if dashboard access from mobile device
    """
    if str(device_type).lower() != 'dashboard':
        return False

    return is_mobile_device(operating_system)


def extract_mindlamp_version_number(version_string: str) -> Optional[str]:
    """
    Extract semantic version number from version string.

    Parameters
    ----------
    version_string : str
        Version string (e.g., '2.0.0', 'v2.1.5', 'mindLAMP 2.0.0')

    Returns
    -------
    str or None
        Semantic version (e.g., '2.0.0') or None if not found
    """
    if not version_string:
        return None

    # Match semantic version pattern (X.Y.Z)
    match = re.search(r'(\d+\.\d+\.\d+)', str(version_string))

    return match.group(1) if match else None


def compare_versions(version1: str, version2: str) -> int:
    """
    Compare two semantic version strings.

    Parameters
    ----------
    version1 : str
        First version string (e.g., '2.0.0')
    version2 : str
        Second version string (e.g., '2.1.0')

    Returns
    -------
    int
        -1 if version1 < version2
         0 if version1 == version2
         1 if version1 > version2
    """
    def version_tuple(v):
        """Convert version string to tuple of integers."""
        v_clean = extract_mindlamp_version_number(v)
        if not v_clean:
            return (0, 0, 0)
        return tuple(map(int, v_clean.split('.')))

    v1 = version_tuple(version1)
    v2 = version_tuple(version2)

    if v1 < v2:
        return -1
    elif v1 > v2:
        return 1
    else:
        return 0


def parse_user_agents_dataframe(
    df: pd.DataFrame,
    user_agent_col: str = 'user_agent'
) -> pd.DataFrame:
    """
    Parse user agent column in DataFrame and add component columns.

    Parameters
    ----------
    df : pd.DataFrame
        DataFrame containing user agent strings
    user_agent_col : str, default='user_agent'
        Name of column containing user agent strings

    Returns
    -------
    pd.DataFrame
        DataFrame with added columns: mindlamp_version, operating_system, device_hardware
    """
    df = df.copy()

    if user_agent_col not in df.columns:
        df['mindlamp_version'] = ''
        df['operating_system'] = ''
        df['device_hardware'] = ''
        return df

    # Parse user agents
    parsed = df[user_agent_col].apply(parse_mindlamp_user_agent)

    # Extract components into separate columns
    df['mindlamp_version'] = parsed.apply(lambda x: x['mindlamp_version'])
    df['operating_system'] = parsed.apply(lambda x: x['operating_system'])
    df['device_hardware'] = parsed.apply(lambda x: x['device_hardware'])

    return df
