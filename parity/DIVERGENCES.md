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

## Recorded-dev run (2026-07-21) — richer signal, the owner's adjudication queue

Against `recorded-dev/` (server-shaped data, 4 seeded participants): **52 MATCH, 14 MISMATCH, 6 CORTEX_ERROR, 4 TOOLKIT_ERROR**. Real volume *resolved* several synthetic mismatches (entropy, trip_distance, trip_duration, screen_wakes, screen_unlock_duration, sleep, nearby_device, call_duration/degree, text_number all MATCH on clean-week). These remain for the owner to classify — some are true library differences, some may be seeding-payload artifacts (the synthetic payloads are our invention; where cortex and toolkit disagree on parsing, check a REAL device payload before ruling):

| feature | observation (clean-week unless noted) | leaning | for owner |
|---|---|---|---|
| hometime | cortex 49.8M vs toolkit 50.4M ms every day (~1.2%) | needs-adjudication | clustering-parameter difference; consistent, not noise |
| screen_duration | cortex **0.0** vs toolkit 6.6M ms | needs-investigation | cortex reading nothing from the seeded device_state — parsing/field mismatch; confirm real device_state payload shape |
| screen_unlocks | cortex 9 vs toolkit 4 | needs-investigation | different unlock definition (cortex may count value transitions incl. battery events; toolkit counts value==3) |
| call_number | cortex 5 vs toolkit 3 | needs-investigation | likely a seeding artifact (duplicate trace handling) vs real difference |
| text_degree | cortex 6 vs toolkit **None** | toolkit-gap? | toolkit returns nothing for messages_usage unique-contacts; check text_degree source path |
| battery_level | CORTEX_ERROR `KeyError: 'battery_level'` (all participants) | needs-investigation | cortex can't read battery from seeded device_state — do real devices send battery in device_state or a separate sensor? Resolve the seed payload |
| trip_distance/duration (messy) | CORTEX_ERROR `ValueError: Cannot set a DataFrame with multiple columns` | **known-cortex-bug (robustness)** | cortex CRASHES on the chaos participant's out-of-order/duplicate GPS; toolkit survives. Exactly what the messy participant was built to find |
| data_quality | TOOLKIT_ERROR `unexpected keyword 'id'` (all participants) | **toolkit-bug** | data_quality lacks id-mode kwargs its siblings accept; clear fix |

Note: 42 `cortex.trips` attach-cache writes were intercepted (not executed) — confirms the mock's write-blocking and that cortex's feature caching is correctly neutralized offline.
