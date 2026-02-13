"""
Communication features (calls and texts).

Features:
- call_number: Number of calls (incoming/outgoing)
- call_duration: Total call duration
- call_degree: Unique contacts called
- text_number: Number of texts (incoming/outgoing)
- text_degree: Unique contacts texted
"""

from lamp_toolkit.features.communication.call_number import call_number
from lamp_toolkit.features.communication.call_duration import call_duration
from lamp_toolkit.features.communication.call_degree import call_degree
from lamp_toolkit.features.communication.text_number import text_number
from lamp_toolkit.features.communication.text_degree import text_degree

__all__ = [
    "call_number",
    "call_duration",
    "call_degree",
    "text_number",
    "text_degree",
]
