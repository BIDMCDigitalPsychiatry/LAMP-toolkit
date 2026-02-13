# LAMP-Cortex Parity Analysis

> **Generated:** 2026-02-13
> **Purpose:** Gap analysis between LAMP-toolkit and LAMP-cortex to ensure feature parity before public release
> **Method:** Automated codebase comparison using Claude Code

This document identifies functionality present in [LAMP-cortex](https://github.com/BIDMCDigitalPsychiatry/LAMP-cortex) that may need to be implemented or documented in LAMP-toolkit for full feature parity.

---

## Executive Summary

LAMP-toolkit provides **most core feature computation capabilities** with improved architecture, but is missing several utility modules and advanced features from cortex. The gaps fall into three categories:

1. **Feature computation gaps** - Minor; most features have parity
2. **Utility/infrastructure gaps** - MongoDB utilities, caching, CLI not present
3. **Analysis extension gaps** - ParticipantExt/StudyExt classes not ported

---

## 1. Feature Comparison

### 1.1 Raw Data Access

**Cortex** exposes 31 raw data extraction modules as standalone features. **Toolkit** handles raw data internally via fetchers but does not expose them as user-callable features.

| Cortex Raw Module | Toolkit Equivalent | Status |
|-------------------|-------------------|--------|
| `accelerometer` | Internal fetcher | Not exposed |
| `gyroscope` | Not implemented | Missing |
| `ambient_light` | Not implemented | Missing |
| `gps` | `fetch_gps()` | Internal only |
| `device_state` | `fetch_device_state()` | Internal only |
| `device_motion` | Not implemented | Missing |
| `bluetooth` | `fetch_nearby_devices()` | Internal only |
| `calls` | `fetch_telephony()` | Internal only |
| `sms` | `fetch_messages()` | Internal only |
| `steps` | `fetch_steps()` | Internal only |
| `sleep` | `fetch_sleep()` | Internal only |
| `survey` | `fetch_activity_events()` | Internal only |
| `visits` | `fetch_visits()` | Internal only |
| `device_usage` | `fetch_device_usage()` | Internal only |
| `phone_usage` | `fetch_device_usage()` | Internal only |
| `messages_usage` | `fetch_messages()` | Internal only |
| `analytics` | Not implemented | Missing |
| `voice_survey` | Not implemented | Missing |

**Game-specific raw modules** (all internal in toolkit via activity events):
- `balloon_risk`, `cats_and_dogs`, `dcog`, `digit_span`, `fragmented_letters`, `funny_memory`, `jewels_a`, `jewels_b`, `pop_the_bubbles`, `spatial_span`, `trails_b`

**Recommendation:** Document that raw data access is available via `LAMP.SensorEvent.all_by_participant()` directly, or consider exposing fetchers as public API.

### 1.2 Primary Features

| Cortex Primary | Toolkit Equivalent | Status |
|----------------|-------------------|--------|
| `trips` | `trips()` | **Parity** |
| `significant_locations` | `significant_locations()` | **Partial** (see Logic Differences) |
| `screen_active` | `screen_active()` | **Parity** |
| `acc_jerk` | `acc_jerk()` | **Parity** |
| `survey_scores` | `survey_results()` | **Verify logic** |
| `game_level_scores` | `game_scores()` / `game_performance()` | **Verify logic** |

### 1.3 Secondary Features

| Cortex Secondary | Toolkit Equivalent | Status |
|------------------|-------------------|--------|
| `hometime` | `hometime()` | **Parity** |
| `entropy` | `entropy()` | **Parity** |
| `trip_distance` | `trip_distance()` | **Parity** |
| `trip_duration` | `trip_duration()` | **Parity** |
| `visit_time` | `visit_time()` | **Parity** |
| `screen_duration` | `screen_duration()` | **Parity** |
| `screen_unlocks` | `screen_unlocks()` | **Parity** |
| `screen_unlock_duration` | `screen_unlock_duration()` | **Parity** |
| `screen_wakes` | `screen_wakes()` | **Parity** |
| `inactive_duration` | `inactive_duration()` | **Parity** |
| `call_number` | `call_number()` | **Parity** |
| `call_duration` | `call_duration()` | **Parity** |
| `call_degree` | `call_degree()` | **Parity** |
| `text_number` | `text_number()` | **Parity** |
| `text_degree` | `text_degree()` | **Parity** |
| `step_count` | `step_count()` | **Parity** |
| `healthkit_sleep_duration` | `sleep_duration()` | **Parity** (renamed) |
| `battery_level` | `battery_level()` | **Parity** |
| `nearby_device_count` | `nearby_device_count()` | **Parity** |
| `app_time` | `app_time()` | **Parity** |
| `data_quality` | `data_quality()` | **Parity** |
| `survey_results` | `survey_results()` | **Verify logic** |
| `game_results` | `game_results()` | **Verify logic** |

### 1.4 Toolkit-Only Features

Features in toolkit not present in cortex:

| Feature | Description |
|---------|-------------|
| `heart_rate` (mean, min, max, median, std) | Heart rate aggregations |
| `resting_hr` | 5th percentile estimate |
| `hrv_rmssd` | HRV approximation from HR data |
| Multi-source normalization | Automatic source detection (Apple Watch, Fitbit, Garmin, etc.) |
| `beautify()` | Human-readable output formatting |
| `export_report()` | Markdown report generation |
| Engagement monitoring | Login frequency, engagement scores |
| Data quality workflows | Structured quality assessment |

---

## 2. Logic Differences

### 2.1 Significant Locations

| Aspect | Cortex | Toolkit |
|--------|--------|---------|
| Clustering methods | `mode` AND `k_means` | `mode` only |
| DBSCAN data reduction | Yes (for k_means method) | No |
| Attachment caching | Yes (incremental updates via `LAMP.Type.set_attachment`) | No |
| Distance function | Euclidean (fast) + Haversine | Haversine only |
| Output field | `duration` | `duration_ms` |

**Impact:** Users requiring KMeans clustering must use cortex or implement separately.

**Recommendation:** Add `method='k_means'` option to match cortex capability.

### 2.2 Entropy

| Aspect | Cortex | Toolkit |
|--------|--------|---------|
| Formula | `-sum(p * log(p))` | `-sum(p * log(p))` |

**Status:** Logic is identical.

### 2.3 Hometime

| Aspect | Cortex | Toolkit |
|--------|--------|---------|
| Logic | Duration of rank=0 location | Duration of rank=0 location |
| Field name | `duration` | `duration_ms` |

**Status:** Logic is identical; field name differs.

### 2.4 Trip Detection

| Parameter | Cortex | Toolkit |
|-----------|--------|---------|
| Speed threshold | 10 km/h | 10 km/h |
| Time threshold | 600s (10 min) | 600s (10 min) |
| Distance calculation | Haversine | Haversine |

**Status:** Should verify implementation matches.

---

## 3. Missing Utility Modules

### 3.1 MongoDB Utilities (`cortex/utils/db.py`)

Cortex provides direct MongoDB access for operations not exposed via LAMP API:

| Function | Purpose |
|----------|---------|
| `change_parent()` | Move entities between studies |
| `restore_activities_manually()` | Interactive activity restoration |
| `list_deleted_activities()` | Query soft-deleted activities |
| `restore_activities()` | Restore deleted activities |
| `list_deleted_participants()` | Query soft-deleted participants |
| `restore_participant()` | Restore deleted participants |
| `get_survey_names()` | Get survey metadata from DB |

**Recommendation:** These are admin utilities. Consider a separate `lamp-admin-tools` package or document that users should use cortex for these operations.

### 3.2 Caching System

Cortex implements compress-pickle caching:

```python
# Cortex caching features
- CORTEX_CACHE_DIR environment variable
- Multiple compression formats (gz, bz2, lzma, zip)
- Cache export/import utilities
- Automatic cache validation
```

**Impact:** Large analyses may be slower without caching.

**Recommendation:** Consider adding caching for expensive features (significant_locations, acc_jerk).

### 3.3 Attachment Storage

Cortex stores computed primary features as LAMP attachments for incremental updates:

```python
LAMP.Type.set_attachment(participant_id, 'me',
    attachment_key='cortex.significant_locations',
    body=computed_data)
```

**Impact:** Re-running cortex on the same participant reuses cached computation.

**Recommendation:** Document this as a cortex-specific optimization; toolkit recalculates each time.

### 3.4 CLI Interface

Cortex provides command-line execution:

```bash
python3 -m cortex significant_locations \
  --id=U26468383 \
  --start=1583532346000 \
  --end=1583618746000 \
  --format=csv
```

**Recommendation:** Add `python -m lamp_toolkit` CLI for feature extraction.

---

## 4. Missing Analysis Extensions

### 4.1 ParticipantExt Class

Cortex provides an extended participant object with analysis methods:

```python
class ParticipantExt:
    def normalize(domains, domain_means, domain_vars, in_sample)
    def impute(domains)
    def bin(domains, window_size)
    def impute_bins(domains)
    def get_transitions(domains, joint_size)
    def domain_bouts(domains)
```

**Use cases:**
- Z-score normalization across features
- Missing value imputation
- Temporal binning
- State transition analysis
- Bout detection (elevated/sedated periods)

### 4.2 StudyExt Class

Cortex provides cohort-level analysis:

```python
class StudyExt:
    def mean_age(), std_age()
    def domain_mean(domain), domain_stdev(domain)
    def normalize(domains, dom_means, dom_vars, in_sample)
    def impute(domains)
    def bin(domains, window_size)
    def transition_probabilities(domains, joint_size)
    def domain_bouts(domains)
```

**Recommendation:** These are advanced research features. Document that users should use cortex or pandas directly for these analyses.

---

## 5. Missing Visualization Modules

Cortex includes visualization utilities:

| Module | Purpose |
|--------|---------|
| `visualizations/data_quality.py` | Data quality graphs with Altair |
| `visualizations/participant.py` | Individual participant dashboards |
| `visualizations/correlation_functions.py` | Correlation analysis |

**Recommendation:** Consider a separate `lamp-viz` package or document visualization approaches in tutorials.

---

## 6. Field Name Mapping

For users migrating from cortex, these field names differ:

| Cortex Field | Toolkit Field | Context |
|--------------|---------------|---------|
| `duration` | `duration_ms` | Significant locations, trips |
| `healthkit_sleep_duration` | `sleep_duration` | Feature name |
| `survey_scores` | `survey_results` | Feature name |

---

## 7. Recommendations Summary

### High Priority (Before Public Release)

1. **Verify survey/game logic parity** - Ensure `survey_results` and `game_results` produce identical outputs
2. **Document raw data access** - Explain how to get raw sensor data (via LAMP API directly)
3. **Test trip detection** - Verify thresholds and calculations match

### Medium Priority (Near-term Roadmap)

4. **Add KMeans option** to `significant_locations` for full parity
5. **Add CLI interface** (`python -m lamp_toolkit`)
6. **Add basic caching** for expensive features

### Lower Priority (Consider for Future)

7. **MongoDB utilities** - Separate package or document cortex usage
8. **ParticipantExt/StudyExt** - Advanced analysis features
9. **Visualization modules** - Separate package

---

## 8. Testing Parity

To validate feature parity, run both libraries on the same data:

```python
import cortex
from lamp_toolkit.features.location import hometime as toolkit_hometime

# Same participant, same time range
params = {
    'id': 'U123',
    'start': 1700000000000,
    'end': 1700086400000,
    'resolution': 86400000
}

cortex_result = cortex.secondary.hometime.hometime(**params)
toolkit_result = toolkit_hometime(**params)

# Compare values
assert cortex_result['data'][0]['value'] == toolkit_result['data'][0]['value']
```

See `parity_testing.ipynb` for comprehensive parity tests.

---

## Appendix: Cortex Feature Inventory

### Raw Features (31)
accelerometer, ambient_light, analytics, balloon_risk, bluetooth, calls, cats_and_dogs, dcog, device_motion, device_state, device_usage, digit_span, fragmented_letters, funny_memory, gps, gyroscope, jewels_a, jewels_b, messages_usage, nearby_device, phone_usage, pop_the_bubbles, screen_state, sleep, sms, spatial_span, steps, survey, telephony, trails_b, visits, voice_survey

### Primary Features (6)
acc_jerk, game_level_scores, screen_active, significant_locations, survey_scores, trips

### Secondary Features (24)
app_time, battery_level, call_degree, call_duration, call_number, data_quality, entropy, game_results, healthkit_sleep_duration, hometime, inactive_duration, nearby_device_count, screen_duration, screen_unlock_duration, screen_unlocks, screen_wakes, step_count, survey_results, text_degree, text_number, trip_distance, trip_duration, visit_time
