# Communication Features

Call and text messaging features from multiple sources.

## Data Sources

| Sensor Origin | Source | Description |
|---------------|--------|-------------|
| `lamp.telephony` | native | Direct call logs |
| `lamp.calls` | native | Alternative call sensor |
| `lamp.sms` | native | SMS logs |
| `com.apple.sensorkit.phone_usage` | sensorkit | iOS SensorKit call aggregates |
| `com.apple.sensorkit.messages_usage` | sensorkit | iOS SensorKit message aggregates |

**Output columns:** Features may appear with both `__native` and `__sensorkit` suffixes when data is available from multiple sources.

## Call Features

### call_number

Total number of calls.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `call_number__native`, `call_number__sensorkit` |
| **Export** | "Total Calls (Phone)", "Total Calls (SensorKit)" |

```python
from lamp_toolkit.features.communication import call_number
from lamp_toolkit.core import MS_IN_DAY

# All calls
total = call_number(id='U123', start=start, end=end)

# Daily call counts
daily = call_number(id='U123', start=start, end=end, resolution=MS_IN_DAY)
```

### call_number_incoming

Incoming call count.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `call_number_incoming__native`, `call_number_incoming__sensorkit` |

```python
from lamp_toolkit.features.communication import call_number_incoming

incoming = call_number_incoming(id='U123', start=start, end=end)
```

### call_number_outgoing

Outgoing call count.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `call_number_outgoing__native`, `call_number_outgoing__sensorkit` |

```python
from lamp_toolkit.features.communication import call_number_outgoing

outgoing = call_number_outgoing(id='U123', start=start, end=end)
```

### call_duration

Total duration of calls.

| Property | Value |
|----------|-------|
| **Unit** | milliseconds |
| **Sources** | native, sensorkit |
| **Output** | `call_duration__native`, `call_duration__sensorkit` |
| **Export** | "Call Duration (Phone)", "Call Duration (SensorKit)" |

```python
from lamp_toolkit.features.communication import call_duration

duration = call_duration(id='U123', start=start, end=end)
```

### call_degree

Number of unique contacts called.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `call_degree__native`, `call_degree__sensorkit` |
| **Export** | "Unique Contacts (Calls) (Phone)" |

```python
from lamp_toolkit.features.communication import call_degree

contacts = call_degree(id='U123', start=start, end=end)
```

---

## Text Features

### text_number

Total number of text messages.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `text_number__native`, `text_number__sensorkit` |
| **Export** | "Total Texts (Phone)", "Total Texts (SensorKit)" |

```python
from lamp_toolkit.features.communication import text_number
from lamp_toolkit.core import MS_IN_DAY

texts = text_number(id='U123', start=start, end=end)

# Daily text counts
daily = text_number(id='U123', start=start, end=end, resolution=MS_IN_DAY)
```

### text_number_incoming

Incoming text count.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `text_number_incoming__native`, `text_number_incoming__sensorkit` |

```python
from lamp_toolkit.features.communication import text_number_incoming

incoming = text_number_incoming(id='U123', start=start, end=end)
```

### text_number_outgoing

Outgoing text count.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `text_number_outgoing__native`, `text_number_outgoing__sensorkit` |

```python
from lamp_toolkit.features.communication import text_number_outgoing

outgoing = text_number_outgoing(id='U123', start=start, end=end)
```

### text_degree

Number of unique contacts texted.

| Property | Value |
|----------|-------|
| **Unit** | count |
| **Sources** | native, sensorkit |
| **Output** | `text_degree__native`, `text_degree__sensorkit` |
| **Export** | "Unique Contacts (Texts) (Phone)" |

```python
from lamp_toolkit.features.communication import text_degree

contacts = text_degree(id='U123', start=start, end=end)
```

---

## Native vs SensorKit

Communication features can come from two sources:

| Source | Pros | Cons |
|--------|------|------|
| **Native** | Detailed logs with timestamps, contact info | Requires app permissions, may miss calls/texts when app not running |
| **SensorKit** | Captures all activity, system-level access | Aggregated only (counts/durations), no individual event details |

When both sources are available, the toolkit outputs both columns so you can compare or choose the most appropriate source for your analysis.
