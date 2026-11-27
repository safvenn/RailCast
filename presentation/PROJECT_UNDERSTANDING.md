# Train Time Delay Prediction — Project Understanding Notes

> Analyst: Antigravity AI · Date: November 2025  
> Source: Full codebase inspection (src/, notebooks/, models/, app.py)

---

## A. Project Overview

| Field | Detail |
|---|---|
| **Project Title** | Train Time Delay Prediction (Indian Railways) |
| **Objective** | Predict arrival delay (in minutes) at any upcoming station for a live-running Indian Railways train |
| **Problem Type** | Supervised Regression |
| **Target Variable** | `delay_arrival_min` — continuous minutes of delay at station arrival |
| **Intended Users** | Passengers, station managers, railway operations, transit app developers |
| **Input** | Train number + station code + live status from IRCTC API |
| **Output** | Predicted delay in minutes + adjusted expected arrival time (HH:MM:SS) |

---

## B. Data Source & Scale

- **Source**: HuggingFace dataset `yadavsaurabh/indian-railways-runs`
- **Trains covered**: 12625, 16306, 16325, 16346 (4 routes — South Indian + cross-country)
- **Raw files**: 4 CSVs merged into `railway_raw_combined.csv`
- **Post-cleaning rows**: 127,610 (filtered: `reported=1`, `delay_arrival_min not null`, no duplicates)
- **Train/test split**: 80/20, `random_state=42`

---

## C. Features (147 Total)

### Numeric Features
| Feature | Description |
|---|---|
| `train_no` | Label-encoded train identifier (0–3) |
| `seq` | Stop sequence number within the journey |
| `halts_here` | Whether train physically halts (1/0) |
| `platform` | Platform number (outliers >10 → mode; Devanagari digits normalised) |
| `distance_km` | Distance from origin station (km) |
| `previous_delay` | Arrival delay at immediately previous station (min) |
| `previous_departure_delay` | Departure delay at previous station (min) |
| `previous_delay2` | Arrival delay 2 stops ago (min) |
| `previous_delay3` | Arrival delay 3 stops ago (min) |
| `previous_distance_diff` | Distance gap from previous stop to this one (km) |
| `last_three_delay_avg` | Rolling mean of last 3 stations' arrival delays |
| `station_time_difference` | Integer code (0–474) for minutes between prev departure and this arrival |
| `is_weekend` | 1 if Sat/Sun, else 0 |
| `month` | Arrival month (1–12) |
| `sch_arrival_hour` | Scheduled arrival hour (0–23) |

### One-Hot Encoded
- `station_code_*` — ~130 binary columns, one per station
- `train_type_SUF` — 1 if Superfast, 0 if Express/Mail
- `weekend_Mon/Tue/Wed/Thu/Sat/Sun` — day of week
- `Time_morning/noon/night` — time-of-day bucket

---

## D. Preprocessing Pipeline

1. **Filter**: `reported==1`, `delay_arrival_min not null`
2. **Drop duplicates** → 127,610 rows
3. **Drop unused columns**: date, train_name, actual arrival/departure times, lat, lng, departed, etc.
4. **Missing values**:
   - `delay_departure_min`, `delay_arrival_min` → `fillna(0)`
   - `platform` → `fillna(mode())`
   - `halts_here` → `fillna(mode())`
   - All numerics → `fillna(0)`; all strings → `fillna('0')`
5. **Sort**: `[train_no, date, seq]` to establish chronological journey order
6. **Lag features**: `shift(1/2/3)` and `rolling(3).mean()` within each journey group
7. **station_time_difference**: minutes from previous departure to current arrival; wraps at midnight
8. **Platform normalisation**: Devanagari → ASCII, strip `.0`, map `1A→1`, `3A→3`, outliers → mode
9. **Encoding**:
   - `LabelEncoder` on `train_type`
   - `pd.get_dummies(station_code)` — one-hot
10. **Final feature space**: 147 columns (verified via `model.feature_names_in_`)

---

## E. ML Algorithm — Random Forest Regressor

**Model file**: `src/ml/model.pkl` (~124 MB, scikit-learn 1.6.1)

```
RandomForestRegressor(
    n_estimators  = 100,
    max_depth     = 20,
    min_samples_leaf  = 1,
    min_samples_split = 2,
    random_state  = 42
)
```

### How It Works

1. **Bootstrap sampling**: Each of the 100 trees trains on a random sample of rows (with replacement).
2. **Feature randomisation**: At each split, only a random subset of features is considered (typically `sqrt(147) ≈ 12`).
3. **Split selection**: Each node picks the feature+threshold that minimises MSE across the two child nodes.
4. **Leaf values**: Each terminal node stores the **mean** `delay_arrival_min` of training samples that reached it.
5. **Prediction**: New input traverses all 100 trees → 100 leaf values averaged → final prediction.

### Why Random Forest?

- Handles mixed numeric + one-hot features without scaling
- Robust to outliers (extreme delay spikes)
- Naturally captures non-linear interactions (delay at station A influences station B in complex ways)
- No preprocessing of numeric features required (no StandardScaler needed)

---

## F. Models Compared

| Model | R² (test) | MAE (min) | Notes |
|---|---|---|---|
| Linear Regression | 0.805 | — | Baseline; assumes linear relationships |
| **Random Forest ★** | **0.834** | **6.26** | **Selected model (model.pkl)** |
| LightGBM | 0.853 | 6.30 | Marginally better R², slightly worse MAE |
| RF (5-fold CV) | 0.699 | — | Conservative generalisation estimate |

> **Note**: The notebook saves `model2` (RandomForestRegressor) as `model.pkl`, not the LightGBM model. The LightGBM experiment was exploratory. The FastAPI backend loads and uses the RandomForest.

---

## G. Inference Pipeline (Live Prediction)

```
User selects train + station
        ↓
GET /live  →  IRCTC Live API  (status, positions, delays)
           →  IRCTC Trains API (timetable, distances)
        ↓
match_station_stop(): align timetable rows to live stops
  Priority: exact distance → ±2 km distance → name/alias match
        ↓
add_prediction_features(): compute lag features from passed stops
  - Only "passed" or "current" stops contribute delay history
  - station_time_difference → looked up in preprocessing.json (475 classes)
  - Unmapped: defaults to zero
        ↓
POST /predict?station_code=XXX
  - Retrieve features from latest report (in-memory)
  - Encode: train_no (label map), station_code (get_dummies)
  - reindex to 147 columns (fill_value=0 for unseen stations)
        ↓
model.predict(df)  →  delay_minutes (float)
        ↓
scheduled_arrival + timedelta(minutes=delay)  →  predicted_time
        ↓
Return: { predicted_delay_arrival_min, predict_time, train_no, station_code }
```

---

## H. Evaluation Results (from notebook outputs)

| Metric | Value | Context |
|---|---|---|
| R² (Linear Regression, test) | 0.805 | Baseline |
| R² (Random Forest, test) | **0.834** | Selected model |
| MAE (Random Forest, test) | **6.26 min** | Average absolute error |
| MAPE (Random Forest, test) | 0.46 | 46% mean absolute percentage error |
| R² (LightGBM, test) | 0.853 | Exploratory |
| MAE (LightGBM, test) | 6.30 min | Exploratory |
| R² (RF, 5-fold CV) | **0.699** | Conservative out-of-sample estimate |

**Interpretation**:
- 83.4% of delay variance is explained — strong for a noisy real-world signal
- 6.26 min MAE is actionable for journey planning
- Gap between test R² (0.834) and CV R² (0.699) is ~13 points — suggests mild temporal leakage (journeys from same train may be split across train/test rather than split by time)

---

## I. Important Technical Findings

1. **The deployed model is RandomForestRegressor** (`model2` in the notebook), not LightGBM. The notebook's final `joblib.dump(model2, 'model.pkl')` confirms this.

2. **preprocessing.json** is the only persistent preprocessing artifact alongside `model.pkl`. It stores:
   - `time_classes`: 475 sorted string categories for `station_time_difference`
   - `station_sequences`: station-to-sequence-number map per train (used to look up `seq` during live inference)

3. **Platform defaults to 1** in live prediction because the IRCTC live API does not return platform information.

4. **Delay history is never forward-filled**: Only observed (passed/current) stops contribute lag features. Future stops have all lag features = 0.

5. **Two model.pkl files exist**: root-level `model.pkl` (1.3 MB, old version) and `src/ml/model.pkl` (124 MB, production version loaded by FastAPI).

6. **Frontend**: Two frontends exist — a Streamlit app (`app.py`, 1083 lines) and a plain HTML+JS frontend (`frontend/index.html`) served by FastAPI. A Vercel-hosted version also exists (`vercel-frontend/`).

---

## J. Limitations (Evidence-Based)

1. Only 4 trains are supported — expanding requires new training data
2. Timetable accuracy is assumed; API mismatches can corrupt `station_time_difference`
3. No platform data from live API → all predictions use `platform=1`
4. Cross-validation R² (0.699) is 13 points below test R² → possible temporal leakage
5. Extreme delays (signal failures, natural disasters) are unpredictable by design
6. IRCTC API key required for live predictions; quota limits may apply
7. `model.pkl` saved with sklearn 1.6.1 — loading on newer sklearn versions triggers `InconsistentVersionWarning`
