# Parity Divergence Log

Classification: `known-cortex-bug` (toolkit is right; document) · `toolkit-bug` (fix in toolkit) · `needs-adjudication` (Matt decides which behavior is correct) · `harness-note` (data/harness artifact, not a library difference).

Seeded from the first synthetic run (2026-07-21). Owner: keep this current as findings resolve.

| feature | observation | classification | status |
|---|---|---|---|
| hometime | cortex 55,200,000 vs toolkit 55,500,000 ms (0.5%) on identical GPS | needs-adjudication | open — likely clustering-parameter difference (KMeans elbow/DBSCAN thresholds); fixture hand-computed value is 55,800,000, so *neither* matches known truth exactly |
| entropy | 0.64278 vs 0.64419 on identical GPS | needs-adjudication | open — same clustering roots as hometime |
| trip_distance | 13.406 vs 13.139 km (~2%) | needs-adjudication | open — trip-detection threshold difference; fixture truth ≈13.6 km |
| trip_distance / trip_duration | day-2 window: cortex emits `0`, toolkit emits no row | needs-adjudication | open — empty-window semantics (0 vs absent); pick one convention and document in migration guide |
| screen_duration | CORTEX_ERROR `KeyError: 'state'` | harness-note | open — cortex expects device_state payload field the synthetic fixture doesn't emit; resolve payload schema during DEV_SEED (real server shapes are the arbiter) |
| screen_unlocks | CORTEX_ERROR `KeyError: 'totalUnlocks'` | harness-note | open — same class: device_usage payload field naming |
| battery_level | CORTEX_ERROR `KeyError: 'battery_level'` | harness-note | open — cortex iterates mixed device_state events and hard-KeyErrors on screen events lacking the field; may reclassify known-cortex-bug after checking real payload mix |
| data_quality (toolkit) | TOOLKIT_ERROR `unexpected keyword 'id'` | toolkit-bug | open — toolkit data_quality signature doesn't accept id-mode kwargs like its siblings (red-suite era refactor) |
| step_count / text_* / inactive_duration | both empty on synthetic store | harness-note | open — fixture payloads don't reach these features' expected shapes yet (e.g. steps source semantics); revisit with DEV_SEED data |
| trip_distance (cortex, latent) | cortex returns key `'trip_distance'` instead of `'value'` in its no-raw-data branch | known-cortex-bug | documented (audit); not yet exercised by synthetic data |

## Recorded-dev run (2026-07-21) — ADJUDICATED

Against `recorded-dev/`: **52 MATCH, 14 MISMATCH, 6 CORTEX_ERROR, 4 TOOLKIT_ERROR**. All divergences investigated (both implementations read line-by-line against the real recorded payloads + authored seed ground-truth). Every one is now resolved to a correct answer and classification.

**Scoreboard:** toolkit is correct on 5 value/robustness questions; cortex on 2; 3 are toolkit bugs to fix before 0.1.0; 1 is a pure seed-consistency artifact.

| feature | correct answer | right lib | classification | root cause (file:line) |
|---|---|---|---|---|
| hometime | **50,400,000 ms/day** (= 14h ground truth) | toolkit | **cortex-bug** (off-by-one) | cortex `_location_duration` uses span `last−first` (drops one interval/run) → 49.8M; toolkit attributes each sample the interval to the next (`significant_locations.py:80`). cortex `significant_locations.py:159` |
| trips (messy) | 0 trips, no crash | toolkit | **cortex-bug (robustness)** | cortex never sorts/resets index (`trips.py:94`); label-slicing on non-monotonic index → `ValueError`. toolkit sorts first (`trips.py:68`). cortex `trips.py:85` |
| screen_duration | **6,600,000 ms/day** | toolkit | **cortex-bug** | cortex flip-disambiguation heuristic (`screen_active.py:73-86`) inverts correct data to 0 when no activity event lands in a screen-on bout; also ignores the requested window (`:46-52`). toolkit trusts the documented encoding |
| battery_level | **65.0** | toolkit | **cortex-bug** | cortex bare `state['battery_level']` over ALL device_state records (`battery_level.py:34`) KeyErrors on screen-only `{value}` events. toolkit guards with `.get`/dropna |
| call_number | **5** | cortex | **toolkit-bug** (source-precedence) | `fetch_telephony(source="all")` merges native lamp.telephony (5) + SensorKit phone_usage (agg 2+1=3); compute checks SensorKit cols FIRST → discards 5 native rows (`call_number.py:23`). NOT a default-direction issue |
| text_degree | **6** | cortex (value) | **toolkit-bug** (field rename) | fetcher renames `totalUniqueContacts→unique_contacts` (`data_fetchers.py:712`) but feature reads `totalUniqueContacts` (`text_degree.py:21`) → None. (cortex's `np.sum` is a latent multi-report bug, harmless at 1 report/day) |
| screen_unlocks | 4 (device_state) / 9 (SensorKit) | both (diff sensors) | **seed-consistency artifact** | cortex reads `com.apple.sensorkit.device_usage.totalUnlocks` (seeded 9); toolkit counts `device_state value==3` (seeded 4). Both internally correct; the SEED set the two inconsistently |
| data_quality | should run (id-mode) | cortex | **toolkit-bug** (signature) | toolkit sig is `(sensor_data, start, end, bin_size)` — never got the id-mode refactor siblings have (`device/data_quality.py:11-16`) |

### Two systemic findings (bigger than any single row)

1. **Toolkit's `source="all"` multi-source merge is fragile — a bug CLASS, not two instances.** Both `call_number` (SensorKit column-presence shadows native rows) and `text_degree` (fetcher output column ≠ what the compute reads) fail on the same seam: fetchers merge native + SensorKit streams into one frame, and the compute functions branch on column presence / read specific column names that don't line up. **Audit ALL multi-source features** (`call_degree`, `call_duration`, `text_number`, `call_number`, `text_degree`, anything using `fetch_telephony`/`fetch_messages` with `source="all"`) — the ones that currently MATCH may only do so because a participant lacks the overlapping SensorKit stream. Fix the merge contract once (decide native-vs-aggregate precedence deliberately; unify fetcher output column names with what features read) rather than per-feature.

2. **The seed inconsistently populates SensorKit aggregates vs native streams.** `totalUnlocks=9` ≠ 4 native unlock bouts; `phone_usage` 2+1=3 ≠ 5 native calls; SensorKit `messages_usage.totalUniqueContacts=6` while the seed also emits `lamp.messages_usage` events (3/5 unique) that **no library reads** (both consume `com.apple.sensorkit.messages_usage`). Seed fixes: (a) make each SensorKit aggregate numerically consistent with the participant's native events, or split participants so "native-path" ones carry no overlapping SensorKit stream; (b) drop the dead `lamp.messages_usage` emission (or point the libraries' intent at it) — currently it's inert.

### Additional toolkit bug found via unit tests (2026-07-30)

**step_count sums cumulative readings.** `step_count(data=<steps>)` returns 22600 for a fixture whose expected total is 8500 (the last cumulative value). It's summing per-reading cumulative counts instead of taking last/max (or diffing). Genuine value bug — cumulative-vs-sum semantics, source-dependent (pedometer cumulative vs HealthKit deltas), so it needs adjudication against real device data, not a blind fix. The unit test is marked `xfail(strict=True)` (`tests/test_features/test_health_motion.py::TestStepCount::test_typical_day_steps`) — fixing step_count will flip it to xpass and fail CI, forcing removal of the marker. Classification: **toolkit-bug (needs-adjudication)**.

### Actionable outcomes

- **Toolkit fixes before 0.1.0 (3):** `data_quality` signature → id-mode; `call_number` source-precedence; `text_degree` column-name (`unique_contacts`). Then re-audit the multi-source class (finding #1).
- **Seed fixes:** SensorKit/native consistency + the inert `lamp.messages_usage` (finding #2). After, re-run parity — several MISMATCH/ERROR rows should flip to MATCH.
- **Migration guide (toolkit is right, don't replicate):** hometime off-by-one, the trips no-sort crash, the screen_active flip heuristic, the battery bare-subscript. Document the hometime convention ("each sample owns the interval to the next") explicitly.
- **cortex tally:** 4 genuine cortex bugs surfaced (off-by-one, robustness crash, flip heuristic, bare subscript) — independent validation that the migration improves correctness, not just packaging.

Note: 42 `cortex.trips` attach-cache writes were intercepted (not executed) — confirms the mock's write-blocking and that cortex's feature caching is correctly neutralized offline.
