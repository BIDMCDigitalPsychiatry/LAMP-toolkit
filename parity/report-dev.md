# Parity Report

Data: `parity/data/recorded-dev`

| status | count |
|---|---|
| CORTEX_ERROR | 6 |
| MATCH | 52 |
| MISMATCH | 14 |
| TOOLKIT_ERROR | 4 |

| participant | feature | status | detail |
|---|---|---|---|
| dev-U2494931511 | hometime | MISMATCH | ts 1700006400000: cortex=49800000 toolkit=50400000; ts 1700092800000: cortex=49800000 toolkit=50400000; ts 1700179200000: cortex=49800000 toolkit=50400000; ts 1 |
| dev-U2494931511 | entropy | MATCH | 7 window(s) |
| dev-U2494931511 | trip_distance | MATCH | 7 window(s) |
| dev-U2494931511 | trip_duration | MATCH | 7 window(s) |
| dev-U2494931511 | screen_duration | MISMATCH | ts 1700006400000: cortex=0.0 toolkit=6600000; ts 1700092800000: cortex=0.0 toolkit=6600000; ts 1700179200000: cortex=0.0 toolkit=6600000; ts 1700265600000: cort |
| dev-U2494931511 | screen_unlocks | MISMATCH | ts 1700006400000: cortex=9 toolkit=4; ts 1700092800000: cortex=9 toolkit=4; ts 1700179200000: cortex=9 toolkit=4; ts 1700265600000: cortex=9 toolkit=4; ts 17003 |
| dev-U2494931511 | screen_wakes | MATCH | 7 window(s) |
| dev-U2494931511 | screen_unlock_duration | MATCH | 7 window(s) |
| dev-U2494931511 | inactive_duration | MATCH | both empty |
| dev-U2494931511 | call_number | MISMATCH | ts 1700006400000: cortex=5 toolkit=3; ts 1700092800000: cortex=5 toolkit=3; ts 1700179200000: cortex=5 toolkit=3; ts 1700265600000: cortex=5 toolkit=3; ts 17003 |
| dev-U2494931511 | call_duration | MATCH | 7 window(s) |
| dev-U2494931511 | call_degree | MATCH | 7 window(s) |
| dev-U2494931511 | text_number | MATCH | 7 window(s) |
| dev-U2494931511 | text_degree | MISMATCH | ts 1700006400000: cortex=6 toolkit=None; ts 1700092800000: cortex=6 toolkit=None; ts 1700179200000: cortex=6 toolkit=None; ts 1700265600000: cortex=6 toolkit=No |
| dev-U2494931511 | step_count | MATCH | both empty |
| dev-U2494931511 | battery_level | CORTEX_ERROR | KeyError: 'battery_level' |
| dev-U2494931511 | sleep_duration | MATCH | 7 window(s) |
| dev-U2494931511 | nearby_device_count | MATCH | 7 window(s) |
| dev-U2494931511 | data_quality | TOOLKIT_ERROR | TypeError: data_quality() got an unexpected keyword argument 'id' |
| dev-U6124670552 | hometime | MISMATCH | ts 1699920000000: cortex=None toolkit=0; ts 1700006400000: cortex=9000000 toolkit=50400000; ts 1700092800000: cortex=9600000 toolkit=49200000; ts 1700179200000: |
| dev-U6124670552 | entropy | MISMATCH | ts 1699920000000: cortex=None toolkit=0.0 |
| dev-U6124670552 | trip_distance | CORTEX_ERROR | ValueError: Cannot set a DataFrame with multiple columns to the single column distance |
| dev-U6124670552 | trip_duration | CORTEX_ERROR | ValueError: Cannot set a DataFrame with multiple columns to the single column distance |
| dev-U6124670552 | screen_duration | MISMATCH | ts 1700006400000: cortex=0.0 toolkit=6600000; ts 1700092800000: cortex=0.0 toolkit=6600000; ts 1700179200000: cortex=0.0 toolkit=6600000; ts 1700438400000: cort |
| dev-U6124670552 | screen_unlocks | MISMATCH | ts 1700006400000: cortex=9 toolkit=4; ts 1700092800000: cortex=9 toolkit=4; ts 1700179200000: cortex=9 toolkit=4; ts 1700438400000: cortex=9 toolkit=4; ts 17005 |
| dev-U6124670552 | screen_wakes | MATCH | 8 window(s) |
| dev-U6124670552 | screen_unlock_duration | MATCH | 8 window(s) |
| dev-U6124670552 | inactive_duration | MATCH | both empty |
| dev-U6124670552 | call_number | MISMATCH | ts 1700006400000: cortex=5 toolkit=3; ts 1700092800000: cortex=5 toolkit=3; ts 1700179200000: cortex=5 toolkit=3; ts 1700438400000: cortex=5 toolkit=3; ts 17005 |
| dev-U6124670552 | call_duration | MATCH | 8 window(s) |
| dev-U6124670552 | call_degree | MATCH | 8 window(s) |
| dev-U6124670552 | text_number | MATCH | 8 window(s) |
| dev-U6124670552 | text_degree | MISMATCH | ts 1700006400000: cortex=6 toolkit=None; ts 1700092800000: cortex=6 toolkit=None; ts 1700179200000: cortex=6 toolkit=None; ts 1700438400000: cortex=6 toolkit=No |
| dev-U6124670552 | step_count | MATCH | both empty |
| dev-U6124670552 | battery_level | CORTEX_ERROR | KeyError: 'battery_level' |
| dev-U6124670552 | sleep_duration | MATCH | 8 window(s) |
| dev-U6124670552 | nearby_device_count | MATCH | 8 window(s) |
| dev-U6124670552 | data_quality | TOOLKIT_ERROR | TypeError: data_quality() got an unexpected keyword argument 'id' |
| dev-U6973172369 | hometime | MATCH | both empty |
| dev-U6973172369 | entropy | MATCH | both empty |
| dev-U6973172369 | trip_distance | MATCH | both empty |
| dev-U6973172369 | trip_duration | MISMATCH | ts 1700006400000: cortex=0 toolkit=None; ts 1700092800000: cortex=0 toolkit=None; ts 1700179200000: cortex=0 toolkit=None; ts 1700265600000: cortex=0 toolkit=No |
| dev-U6973172369 | screen_duration | MATCH | both empty |
| dev-U6973172369 | screen_unlocks | MATCH | both empty |
| dev-U6973172369 | screen_wakes | MATCH | both empty |
| dev-U6973172369 | screen_unlock_duration | MATCH | both empty |
| dev-U6973172369 | inactive_duration | MATCH | both empty |
| dev-U6973172369 | call_number | MATCH | both empty |
| dev-U6973172369 | call_duration | MATCH | both empty |
| dev-U6973172369 | call_degree | MATCH | both empty |
| dev-U6973172369 | text_number | MATCH | both empty |
| dev-U6973172369 | text_degree | MATCH | both empty |
| dev-U6973172369 | step_count | MATCH | both empty |
| dev-U6973172369 | battery_level | MATCH | both empty |
| dev-U6973172369 | sleep_duration | MATCH | both empty |
| dev-U6973172369 | nearby_device_count | MATCH | both empty |
| dev-U6973172369 | data_quality | TOOLKIT_ERROR | TypeError: data_quality() got an unexpected keyword argument 'id' |
| dev-U8349039851 | hometime | MISMATCH | ts 1700006400000: cortex=None toolkit=0 |
| dev-U8349039851 | entropy | MISMATCH | ts 1700006400000: cortex=None toolkit=0.0 |
| dev-U8349039851 | trip_distance | CORTEX_ERROR | ValueError: Cannot set a DataFrame with multiple columns to the single column distance |
| dev-U8349039851 | trip_duration | CORTEX_ERROR | ValueError: Cannot set a DataFrame with multiple columns to the single column distance |
| dev-U8349039851 | screen_duration | MATCH | both empty |
| dev-U8349039851 | screen_unlocks | MATCH | both empty |
| dev-U8349039851 | screen_wakes | MATCH | both empty |
| dev-U8349039851 | screen_unlock_duration | MATCH | both empty |
| dev-U8349039851 | inactive_duration | MATCH | both empty |
| dev-U8349039851 | call_number | MATCH | both empty |
| dev-U8349039851 | call_duration | MATCH | both empty |
| dev-U8349039851 | call_degree | MATCH | both empty |
| dev-U8349039851 | text_number | MATCH | both empty |
| dev-U8349039851 | text_degree | MATCH | both empty |
| dev-U8349039851 | step_count | MATCH | both empty |
| dev-U8349039851 | battery_level | MATCH | both empty |
| dev-U8349039851 | sleep_duration | MATCH | both empty |
| dev-U8349039851 | nearby_device_count | MATCH | both empty |
| dev-U8349039851 | data_quality | TOOLKIT_ERROR | TypeError: data_quality() got an unexpected keyword argument 'id' |

Blocked server-write attempts: 42 (keys: ['cortex.trips'])
