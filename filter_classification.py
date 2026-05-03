"""
Instagram Filter Preference Classification
==========================================
Trains 3 classifiers (Random Forest, SVM, Gradient Boosting) to predict
the preferred Instagram filter from image color/tone features.

Usage:
    python filter_classification.py

Requires:
    pip install scikit-learn numpy pandas Pillow
"""

import numpy as np
import pandas as pd
from PIL import Image
import os
import warnings
warnings.filterwarnings('ignore')

from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score, StratifiedKFold, cross_val_predict
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, top_k_accuracy_score, confusion_matrix
import joblib

# ── Configuration ─────────────────────────────────────────────────────────────
CSV_PATH  = "prefs.csv"
IMG_ROOT  = "."        # folder containing ai/ and real/ subdirectories
N_SPLITS  = 5
RANDOM_STATE = 42


# ── Feature Extraction ────────────────────────────────────────────────────────
def extract_features(img_path: str) -> np.ndarray:
    """
    Extract color, luminance, saturation, and histogram features from an image.

    Features (65-dim):
    - Luminance statistics: mean, std, p5, p25, p75, p95           (6)
    - Per-channel (R,G,B) statistics: mean, std, min, max, p10, p90 (18)
    - Color difference ratios (warmth / tint proxies)               (5)
    - Saturation statistics: mean, std, p90, contrast               (4)
    - Per-channel 8-bin histograms (R, G, B)                        (24)
    - Luminance 8-bin histogram                                      (8)
    """
    img = Image.open(img_path).convert('RGB')
    arr = np.array(img, dtype=float)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Luminance (ITU-R BT.601)
    lum = 0.299 * r + 0.587 * g + 0.114 * b

    features = []

    # Luminance statistics
    features += [lum.mean(), lum.std(),
                 np.percentile(lum, 5), np.percentile(lum, 25),
                 np.percentile(lum, 75), np.percentile(lum, 95)]

    # Per-channel statistics
    for ch in [r, g, b]:
        features += [ch.mean(), ch.std(), ch.min(), ch.max(),
                     np.percentile(ch, 10), np.percentile(ch, 90)]

    # Color differences (warmth/tint)
    features += [r.mean() - b.mean(),           # warmth
                 r.mean() - g.mean(),            # red tint
                 g.mean() - b.mean()]            # green-blue tint
    features += [r.mean() / (b.mean() + 1),
                 r.mean() / (g.mean() + 1)]

    # Saturation (HSV-style approximation)
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / (mx + 1)
    features += [sat.mean(), sat.std(), np.percentile(sat, 90),
                 lum.std() / (lum.mean() + 1)]   # normalized contrast

    # 8-bin histograms per channel
    for ch in [r, g, b]:
        hist, _ = np.histogram(ch, bins=8, range=(0, 256))
        features += list(hist / hist.sum())

    # Luminance histogram
    hist_lum, _ = np.histogram(lum, bins=8, range=(0, 256))
    features += list(hist_lum / hist_lum.sum())

    return np.array(features)


# ── Data Loading ──────────────────────────────────────────────────────────────
def load_data(csv_path: str, img_root: str):
    df = pd.read_csv(csv_path)
    X, y = [], []
    for _, row in df.iterrows():
        path = os.path.join(img_root, row['img'])
        X.append(extract_features(path))
        y.append(row['filter'])
    X = np.array(X)
    le = LabelEncoder()
    y_enc = le.fit_transform(y)
    return X, y_enc, le, df


# ── Model Definitions ─────────────────────────────────────────────────────────
def build_models(random_state: int = RANDOM_STATE) -> dict:
    return {
        "Random Forest": Pipeline([
            ('scaler', StandardScaler()),
            ('clf', RandomForestClassifier(
                n_estimators=300, max_depth=10,
                random_state=random_state, n_jobs=-1))
        ]),
        "SVM (RBF)": Pipeline([
            ('scaler', StandardScaler()),
            ('clf', SVC(
                kernel='rbf', C=50, gamma='scale',
                probability=True, random_state=random_state))
        ]),
        "Gradient Boosting": Pipeline([
            ('scaler', StandardScaler()),
            ('clf', GradientBoostingClassifier(
                n_estimators=200, max_depth=4,
                random_state=random_state))
        ]),
    }


# ── Evaluation ────────────────────────────────────────────────────────────────
def evaluate_models(X, y_enc, le, models, n_splits=N_SPLITS):
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=RANDOM_STATE)
    baseline = max(np.bincount(y_enc)) / len(y_enc)
    print(f"\nMajority-class baseline accuracy : {baseline:.3f}")
    print(f"Number of classes                : {len(le.classes_)}")
    print(f"Total samples                    : {len(y_enc)}")
    print(f"\n{'Model':<22} {'Top-1 Acc':>10} {'±':>5} {'Top-3 Acc':>10}")
    print("-" * 52)

    results = {}
    for name, model in models.items():
        scores = cross_val_score(model, X, y_enc, cv=cv, scoring='accuracy')
        y_proba = cross_val_predict(model, X, y_enc, cv=cv, method='predict_proba')
        top3 = top_k_accuracy_score(y_enc, y_proba, k=3)
        print(f"{name:<22} {scores.mean():>10.3f} {scores.std():>5.3f} {top3:>10.3f}")
        results[name] = {'top1_mean': scores.mean(), 'top1_std': scores.std(), 'top3': top3}

    return results


# ── Per-Split Analysis ────────────────────────────────────────────────────────
def per_split_analysis(X, y_enc, le, df):
    """Separate evaluation for AI-generated vs. real images."""
    ai_mask   = np.array([row['img'].startswith('ai/')   for _, row in df.iterrows()])
    real_mask = np.array([row['img'].startswith('real/') for _, row in df.iterrows()])

    rf = Pipeline([('scaler', StandardScaler()),
                   ('clf', RandomForestClassifier(n_estimators=300, random_state=RANDOM_STATE, n_jobs=-1))])

    cv5 = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    print("\n=== Random Forest — AI vs. Real images ===")
    for label, mask in [("AI images", ai_mask), ("Real images", real_mask)]:
        scores = cross_val_score(rf, X[mask], y_enc[mask], cv=cv5, scoring='accuracy')
        print(f"  {label:<15}: {scores.mean():.3f} ± {scores.std():.3f}")


# ── Train Final Model ─────────────────────────────────────────────────────────
def train_and_save(X, y_enc, le, output_dir="."):
    """Train Random Forest on full dataset and save model + label encoder."""
    rf = Pipeline([('scaler', StandardScaler()),
                   ('clf', RandomForestClassifier(n_estimators=300, max_depth=10,
                                                   random_state=RANDOM_STATE, n_jobs=-1))])
    rf.fit(X, y_enc)
    joblib.dump(rf, os.path.join(output_dir, 'rf_model.pkl'))
    joblib.dump(le, os.path.join(output_dir, 'label_encoder.pkl'))
    print(f"\nFinal model saved → rf_model.pkl, label_encoder.pkl")
    return rf


# ── Predict on new image ──────────────────────────────────────────────────────
def predict_filter(img_path: str, model_path: str = 'rf_model.pkl',
                   encoder_path: str = 'label_encoder.pkl') -> str:
    """Load saved model and predict preferred filter for a single image."""
    model = joblib.load(model_path)
    le    = joblib.load(encoder_path)
    feat  = extract_features(img_path).reshape(1, -1)
    pred  = model.predict(feat)[0]
    proba = model.predict_proba(feat)[0]
    top3_idx = np.argsort(proba)[::-1][:3]
    print(f"Predicted filter: {le.classes_[pred]}")
    print("Top-3 predictions:")
    for i in top3_idx:
        print(f"  {le.classes_[i]:<15} {proba[i]:.3f}")
    return le.classes_[pred]


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=== Instagram Filter Preference Classification ===\n")
    print("Loading data and extracting features...")
    X, y_enc, le, df = load_data(CSV_PATH, IMG_ROOT)
    print(f"Feature matrix shape : {X.shape}")

    models = build_models()
    results = evaluate_models(X, y_enc, le, models)
    per_split_analysis(X, y_enc, le, df)

    # Filter distribution
    print("\n=== Filter Frequency (preferred filters) ===")
    ai_df   = df[df['img'].str.startswith('ai/')]
    real_df = df[df['img'].str.startswith('real/')]
    dist = pd.DataFrame({
        'AI'  : ai_df['filter'].value_counts(),
        'Real': real_df['filter'].value_counts()
    }).fillna(0).astype(int).sort_index()
    print(dist.to_string())

    train_and_save(X, y_enc, le)
    print("\nDone.")
