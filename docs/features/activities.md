# Activities Features

Survey and cognitive game features from LAMP activity events.

## Survey Results

Process survey responses.

```python
from lamp_toolkit.features.activities import survey_results

results = survey_results(activity_events=events, activity_id='survey_001')
```

## Game Performance

Cognitive game performance metrics.

```python
from lamp_toolkit.features.activities import game_performance

performance = game_performance(activity_events=events, activity_id='jewels_a')
```

## Clinical Scales

Scoring for standardized clinical scales:

- PHQ-9 (Depression)
- GAD-7 (Anxiety)
- PSQI (Sleep Quality)

```python
from lamp_toolkit.features.activities.surveys.scales import phq9_score

score = phq9_score(responses=survey_data)
```
