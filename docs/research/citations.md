# Feature Research Citations

Each feature in LAMP-Toolkit is grounded in published digital phenotyping research. This page links features to their supporting literature.

## Location Features

### Hometime

Time spent at the most-visited location (presumed home).

**Citations:**

- Saeb, S., et al. (2015). "Mobile phone sensor correlates of depressive symptom severity in daily-life behavior: an exploratory study." *Journal of Medical Internet Research*, 17(7). DOI:10.2196/jmir.4273

- Canzian, L., & Musolesi, M. (2015). "Trajectories of depression: unobtrusive monitoring of depressive states by means of smartphone mobility traces analysis." *UbiComp*. DOI:10.1145/2750858.2805845

**Used in LAMP Studies:**

- BIDMC Digital Psychiatry studies on depression and mobility

### Entropy (Location)

Shannon entropy of the distribution of time spent at different locations.

**Citations:**

- Palmius, N., et al. (2017). "Detecting bipolar depression from geographic location data." *IEEE Transactions on Biomedical Engineering*. DOI:10.1109/TBME.2016.2611862

### Significant Locations

Clustering of GPS points to identify meaningful places.

**Citations:**

- Barnett, I., et al. (2018). "Inferring mobility measures from GPS traces with missing data." *Biostatistics*. DOI:10.1093/biostatistics/kxy059

---

## Screen Features

### Screen Duration / Unlocks

Total screen-on time and number of device unlocks.

**Citations:**

- Torous, J., et al. (2018). "New Tools for New Research in Psychiatry: A Scalable and Customizable Platform to Empower Data Driven Smartphone Research." *JMIR Mental Health*. DOI:10.2196/mental.7997

---

## Health Features

### Heart Rate / HRV

Heart rate aggregates and heart rate variability metrics.

**Citations:**

- Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996). "Heart rate variability: standards of measurement, physiological interpretation and clinical use." *Circulation*, 93(5). DOI:10.1161/01.CIR.93.5.1043

- Shaffer, F., & Ginsberg, J. P. (2017). "An Overview of Heart Rate Variability Metrics and Norms." *Frontiers in Public Health*, 5. DOI:10.3389/fpubh.2017.00258

- Thayer, J. F., et al. (2012). "A meta-analysis of heart rate variability and neuroimaging studies: implications for heart rate variability as a marker of stress and health." *Neuroscience & Biobehavioral Reviews*. DOI:10.1016/j.neubiorev.2011.11.009

### Step Count

Daily step count from wearables and smartphones.

**Citations:**

- Schuch, F. B., et al. (2018). "Physical Activity and Incident Depression: A Meta-Analysis of Prospective Cohort Studies." *American Journal of Psychiatry*. DOI:10.1176/appi.ajp.2018.17111194

### Sleep Duration

Sleep metrics from HealthKit and wearable devices.

**Citations:**

- Buysse, D. J., et al. (1989). "The Pittsburgh Sleep Quality Index: a new instrument for psychiatric practice and research." *Psychiatry Research*. DOI:10.1016/0165-1781(89)90047-4

---

## Communication Features

### Call/Text Patterns

Communication frequency and network metrics.

**Citations:**

- Saeb, S., et al. (2015). "The relationship between clinical, momentary, and sensor-based assessment of depression." *International Conference on Pervasive Computing Technologies for Healthcare*. DOI:10.4108/icst.pervasivehealth.2015.259034

---

## Adding Citations

When contributing a new feature, document its research basis:

```python
from lamp_toolkit.features.registry import register_feature

@register_feature(
    name="my_feature",
    category="health",
    description="Description of the feature",
    unit="bpm",
    data_sources=["lamp.heart_rate"],
    research_citations=[
        "Author et al. (Year). Title. Journal. DOI:10.xxxx/xxxxx",
    ],
)
def my_feature(...):
    ...
```

## General Digital Phenotyping References

- Torous, J., et al. (2016). "New dimensions and new tools to realize the potential of RDoC: digital phenotyping via smartphones and connected devices." *Translational Psychiatry*. DOI:10.1038/tp.2016.25

- Onnela, J. P., & Rauch, S. L. (2016). "Harnessing Smartphone-Based Digital Phenotyping to Enhance Behavioral and Mental Health." *Neuropsychopharmacology*. DOI:10.1038/npp.2016.7

- Barnett, I., et al. (2018). "Relapse prediction in schizophrenia through digital phenotyping: a pilot study." *Neuropsychopharmacology*. DOI:10.1038/s41386-018-0030-z
