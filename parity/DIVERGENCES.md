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
