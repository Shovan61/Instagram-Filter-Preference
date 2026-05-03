# Instagram Filter Preference — Project Documentation

## Overview

This project addresses two goals:

1. **Automatic filter prediction**: Train classification models that predict the preferred Instagram filter for a given image (AI-generated or real photo) from low-level color/tone features.
2. **Subjective quality evaluation**: Design an online perceptual test using AVRateVoyager to rate the *original* and *preferred-filter* versions of images across three quality dimensions: **Quality**, **Appeal**, and **Realism**.

---

## Dataset Structure

```
insta_images/
├── ai/            # 54 AI-generated images (original, no filter)
├── ai_pref/       # 54 AI images with preferred filter applied
├── real/          # 54 real photographs (original)
├── real_pref/     # 54 real photos with preferred filter applied
└── prefs.csv      # filter label per image (108 rows: 54 AI + 54 real)
```

`prefs.csv` columns: `img` (relative path), `pid` (image ID p01–p54), `filter` (preferred filter name).

### Filter Distribution

| Filter      | AI count | Real count |
|-------------|----------|------------|
| brooklyn    | 10       | 2          |
| clarendon   | 4        | 16         |
| lofi        | 3        | 12         |
| org         | 7        | 4          |
| mayfair     | 3        | 7          |
| earlybird   | 4        | 0          |
| kelvin      | 3        | 3          |
| perpetua    | 4        | 1          |
| slumber     | 3        | 2          |
| gingham     | 3        | 2          |
| … (19 total)|          |            |

**Key observation**: Real photos strongly favour `clarendon` (16/54) and `lofi` (12/54), while AI images favour `brooklyn` (10/54). This suggests AI-generated content and real photography evoke different filter aesthetic preferences.

---

## Part 1: Classification Models

### Feature Extraction

Each image is represented by a **65-dimensional feature vector** capturing:

- Luminance statistics (mean, std, percentiles p5/p25/p75/p95)
- Per-channel (R, G, B) statistics (mean, std, min, max, p10, p90)
- Color difference proxies for warmth and tint (R−B, R−G, G−B, ratios)
- Saturation statistics (HSV-approximated; mean, std, p90)
- Normalized contrast (luminance std / mean)
- 8-bin histogram per channel (R, G, B) + luminance histogram

### Models

| Model | Description |
|---|---|
| **Random Forest** | 300 trees, max_depth=10, StandardScaler |
| **SVM (RBF)** | C=50, gamma='scale', probability=True |
| **Gradient Boosting** | 200 estimators, max_depth=4 |

### Results (5-fold stratified CV)

| Model | Top-1 Accuracy | ± std | Top-3 Accuracy |
|---|---|---|---|
| Majority-class baseline | 0.185 | — | — |
| **Random Forest** | **0.203** | 0.054 | **0.454** |
| **SVM (RBF)** | **0.203** | 0.086 | **0.454** |
| Gradient Boosting | 0.130 | 0.046 | 0.444 |

**Random Forest — AI vs. Real split:**

| Subset | Top-1 Accuracy |
|---|---|
| AI images only | 0.131 ± 0.049 |
| Real images only | 0.260 ± 0.070 |

### Discussion

Top-1 accuracy of ~20% is modest but above the majority-class baseline of 18.5%. The 19-class problem with only 54–108 samples per category is inherently difficult. Notably:

- **Real images are more predictable** (26%) than AI images (13%), likely because real photos have a more concentrated filter distribution (clarendon dominates).
- **Top-3 accuracy reaches ~45%**, meaning the correct filter is in the model's top-3 predictions nearly half the time — practically useful for a filter recommendation system.
- Low-level hand-crafted features have limited discriminative power across 19 classes; future work should explore deep CNN features (ResNet/ViT embeddings) and pairwise preference learning.

### Running the classifier

```bash
pip install scikit-learn numpy pandas Pillow joblib
python filter_classification.py
```

To predict on a new image:
```python
from filter_classification import predict_filter
predict_filter("my_image.png")
```

---

## Part 2: AVRateVoyager Online Test Design

### Setup

```bash
git clone https://github.com/Telecommunication-Telemedia-Assessment/AVrateVoyager.git
cd AVrateVoyager
docker-compose up --build
```

### File Placement

Copy the config files from `avrate_config/` into the AVrateVoyager directory:

| Source file | Destination |
|---|---|
| `avrate_config/config.json` | `app/config.json` |
| `avrate_config/stimuli.csv` | `app/stimuli.csv` |
| `avrate_config/instagram_filter.tpl` | `app/templates/rating/instagram_filter.tpl` |
| `avrate_config/questionnaire.tpl` | `app/templates/questionnaire.tpl` |
| `avrate_config/welcome.tpl` | `app/templates/welcome.tpl` |

Copy images into `app/media/` preserving the folder structure (`ai/`, `ai_pref/`, `real/`, `real_pref/`).

Update `app/config.json`:
```json
"rating_template": "rating/instagram_filter.tpl"
```

### Test Design

**Stimuli**: 48 images = 12 representative images (p01, p03, p05, p08, p12, p16, p21, p26, p34, p42, p48, p50) × 4 conditions:

| Condition | Description |
|---|---|
| `ai_orig` | AI-generated image, no filter |
| `ai_pref` | AI-generated image, preferred filter applied |
| `real_orig` | Real photograph, no filter |
| `real_pref` | Real photograph, preferred filter applied |

Images are selected to cover diverse filter types (warm/cool, high/low saturation) and content categories (portrait, landscape, urban).

**Rating dimensions** (5-point ACR scale, 1=worst, 5=best):

1. **Overall Visual Quality** — technical quality of the image
2. **Visual Appeal** — aesthetic attractiveness
3. **Realism** — perceived naturalness / photographic believability

**Questionnaire** (pre-test):
- Age range, gender
- Instagram usage frequency
- Photo editing experience
- Vision correction status
- Display type

**Target**: ≥ 20 participants, balanced across experience levels.

### Research Questions

- RQ1: Does applying the preferred filter improve perceived quality and appeal compared to the unfiltered original?
- RQ2: Is the quality/appeal gap between filtered and unfiltered larger for AI-generated or real images?
- RQ3: Do AI images achieve comparable realism ratings to real photos after filter application?
- RQ4: Which filters (clarendon, brooklyn, lofi, …) are associated with the highest quality and appeal ratings?

### Statistical Analysis

After data collection, export results via `/stats` and analyse in Python:
```python
import pandas as pd
from scipy import stats

df = pd.read_csv('avrate_results.csv')
# Paired t-test: original vs. preferred for each dimension
for dim in ['quality', 'appeal', 'realism']:
    orig = df[df['condition'].str.endswith('_orig')][dim]
    pref = df[df['condition'].str.endswith('_pref')][dim]
    t, p = stats.ttest_rel(orig, pref)
    print(f"{dim}: t={t:.3f}, p={p:.4f}")
```

---

## References

- Göring et al. "AVRate Voyager: an open source online testing platform." QoMEX, 2021.
- Göring et al. "Analysis of Appeal for realistic AI-generated Photos." CBMI, 2023.
- Kınlı et al. "AIM 2022 challenge on Instagram filter removal: methods and results." ECCVW, 2022.
