<div align="center">

# RailCast

### Machine learning for the journey ahead.

Predict train arrival delays from historical running patterns, live observations, and station-level context.

### [Launch RailCast — Live App](https://rail-cast.vercel.app/)

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)
![Git LFS](https://img.shields.io/badge/Model_storage-Git_LFS-181717?style=flat-square&logo=git&logoColor=white)

[Overview](#overview) · [Sequential prediction](#sequential-prediction) · [ML model](#ml-model) · [Results](#evaluation-results) · [Quick start](#quick-start) · [API](#api-reference)

</div>

---

## Overview

**RailCast** is an end-to-end machine learning project for estimating Indian Railways train arrival delays. It brings together historical data preparation, regression experiments, a live prediction API, and interactive interfaces.

The prediction task is **supervised regression**: estimate `delay_arrival_min`, a continuous delay in minutes. Where a scheduled arrival timestamp is available, the API also calculates an estimated arrival clock time.

| Experience | What it provides | Entry point |
| --- | --- | --- |
| Live train predictor | Train lookup, timetable and live-status alignment, station selection, delay prediction | FastAPI + HTML/CSS/JavaScript, `src/main.py` |
| ML experimentation | Data cleaning, feature engineering, model comparison, and saved evaluation outputs | `notebooks/` |

### Highlights

- **Live context:** combines timetable information with observed station delays.
- **Sequential prediction context:** uses station-ordered arrival/departure delays and a rolling delay average to capture how a journey evolves.
- **Station-level estimates:** predicts delay for a selected station on a supported route.
- **India-local time handling:** processes timestamps in `Asia/Kolkata`, including journey day offsets.
- **Inspectable ML artifacts:** includes notebooks, preprocessing mappings, saved models, and evaluation metadata.
- **Versioned model storage:** large model binaries are managed through Git LFS.

## Sequential prediction

**A train's recent journey provides context for its next arrival.** RailCast's key ML approach is to preserve station order and turn recent delay observations into features for station-level prediction. This lets the model learn how earlier delays relate to delay at a later stop.

### How the sequence becomes a prediction

1. **Order the route:** sort station records by stop sequence before calculating lagged inputs.
2. **Read observed delays:** use available observations from passed and current stations.
3. **Build recent history:** capture the previous station's arrival and departure delays, arrival delays two and three stops back, and the average of available arrival delays across the preceding three stops.
4. **Add station context:** combine that history with distance, timetable interval, station identity, and calendar features.
5. **Estimate the selected arrival:** align the inputs to the model's 147-feature schema, predict delay in minutes, and add it to the scheduled arrival time when available.

```mermaid
flowchart LR
    A[Earlier stop: observed delay] --> B[Previous stop: observed delay]
    B --> C[Current stop: observed delay]
    A --> H[Ordered lag and rolling features]
    B --> H
    C --> H
    H --> M[Random Forest + target station context]
    M --> P[Selected station arrival estimate]
```

### Example: the next station after three observations

Suppose three consecutive stations report arrival delays of **20, 24, and 27 minutes**. For the immediately following station, the arrival-history inputs are:

| Feature | Value |
| --- | ---: |
| `previous_delay` | 27 minutes |
| `previous_delay2` | 24 minutes |
| `previous_delay3` | 20 minutes |
| `last_three_delay_avg` | 23.67 minutes |

The model combines these values with the next station's other features to estimate its delay. The example illustrates feature construction; it is not a measured model prediction.

**Implementation scope:** sequential context is represented through engineered features in a Random Forest, rather than a recurrent neural network. The current API makes one prediction for the selected station; it does not recursively feed predicted delays into later stations. Unobserved future stops are not filled with earlier predictions, and missing numeric history is filled with zero after feature calculation. Refreshing live data rebuilds the inputs from the latest observations.

## Architecture

```mermaid
flowchart LR
    U[Web interface] -->|GET /live| A[FastAPI]
    A --> L[Live-status and timetable API]
    L --> M[Match stations and reconcile observations]
    M --> F[Build lag, route, and time features]
    P[Preprocessing mappings] --> F
    F --> R[Latest report in server memory]
    U -->|POST /predict| R
    R --> E[Encode and align 147 features]
    E --> RF[Random Forest Regressor]
    RF --> O[Predicted delay and arrival time]
    O --> U
```

The live integration currently calls `api.irctc.dev` for live status and timetable data. It matches stops using distance, proximity, and station-name aliases before constructing model inputs. The frontend is served directly by FastAPI; no Node.js build is required.

## ML model

### Live prediction model

The FastAPI application loads **`src/ml/model.pkl`**, a scikit-learn `RandomForestRegressor`. The following settings were inspected directly from the saved artifact:

| Property | Value |
| --- | --- |
| Target | Arrival delay in minutes (`delay_arrival_min`) |
| Estimator | Random Forest Regressor |
| Trees | 100 |
| Maximum tree depth | 20 |
| Minimum samples to split / per leaf | 2 / 1 |
| Split criterion | Squared error |
| Bootstrap sampling | Enabled |
| Features considered per split | `max_features=1.0` — all input features |
| Random seed | 42 |
| Input dimensions | 147: 16 non-station features + 131 station indicators |
| Artifact size | Approximately 124.32 MiB, stored in Git LFS |
| Runtime compatibility | Python 3.12 and scikit-learn 1.6.1 |

Each tree learns nonlinear relationships between a train's context and its arrival delay. The forest averages predictions across its trees. The live model receives encoded tabular features directly, without a separate scaler.

### Data and preprocessing

The live-model workflow uses four train datasets: **12625, 16306, 16325, and 16346**. Its preprocessing documentation records **127,610 cleaned rows** after reported-row filtering, duplicate removal, and journey grouping. Training CSVs and notebook experiments are included under `notebooks/`.

The preparation workflow includes:

1. Filter usable reported observations and remove duplicate records.
2. Order stops within train journeys before calculating historical features.
3. Normalize platform values and handle missing inputs.
4. Derive lagged delays, inter-station distance, and timetable interval features.
5. Encode train identifiers and train types; one-hot encode station codes.
6. Align inference columns to the saved model's `feature_names_in_`.

[`src/ml/preprocessing.json`](src/ml/preprocessing.json) stores **475 timetable-interval categories** and training station-sequence mappings. These mappings must be regenerated alongside the model when retraining.

### Feature groups

| Group | Inputs | Purpose |
| --- | --- | --- |
| Train and route | `train_no`, `train_type`, `seq`, `halts_here`, `platform`, `distance_km` | Describe the service and its position along the route |
| Recent delay history | `previous_delay`, `previous_departure_delay`, `previous_delay2`, `previous_delay3`, `last_three_delay_avg` | Capture how delay develops across observed stops |
| Inter-station context | `previous_distance_diff`, `station_time_difference` | Represent distance and scheduled travel intervals |
| Calendar and time | `is_weekend`, `month`, `sch_arrival_hour` | Represent temporal context |
| Station identity | 131 `station_code_*` indicators | Represent station-specific patterns |

**Leading feature importances in the live-model artifact:**

| Feature | Impurity-based importance |
| --- | ---: |
| Previous arrival delay | 72.07% |
| Average of the last three arrival delays | 7.89% |
| Distance from origin | 3.06% |
| Distance from previous stop | 1.80% |
| Encoded timetable interval | 1.64% |

These values describe how the fitted forest uses features; they do not establish causal effects.

## Evaluation results

### Live-model notebook experiments

The main notebook records an **80/20 random train/test split** with `random_state=42` and the following saved outputs:

| Experiment | Test R² | MAE, minutes | RMSE, minutes |
| --- | ---: | ---: | ---: |
| **Random Forest — exported as `model2`** | **0.8339** | **6.26** | Not recorded here |
| LightGBM experiment | 0.8528 | 6.30 | 25.86 |

Source: [`notebooks/Train_Time_Delay_Prediction_(ML_Project)_(1) (3).ipynb`](notebooks/Train_Time_Delay_Prediction_%28ML_Project%29_%281%29%20%283%29.ipynb). The notebook exports `model2`, the Random Forest, rather than its LightGBM experiment.

**How to interpret the results:** these are stored notebook results, not newly reproduced benchmarks or measured live-service accuracy. A random row split can share related journey patterns across training and test sets; evaluation on held-out journeys and later dates is needed to assess future-trip generalization.

### Train-wise evaluation

The second notebook examines prediction errors **by train number**, making route-level performance visible alongside aggregate scores. Its saved test output covers **train 16346** and contains **25,522 station observations**.

| Train number | Recorded test observations | Random Forest R² | MAE, minutes | Evaluation coverage |
| --- | ---: | ---: | ---: | --- |
| 12625 | — | — | — | No test-group result recorded in this experiment |
| 16306 | — | — | — | No test-group result recorded in this experiment |
| 16325 | — | — | — | No test-group result recorded in this experiment |
| **16346** | **25,522** | **0.6987** | **6.70** | Recorded test group |

#### Model comparison on the recorded test group

| Model | R² ↑ | MAE, minutes ↓ |
| --- | ---: | ---: |
| Linear Regression | 0.3673 | 10.45 |
| **Random Forest** | 0.6987 | **6.70** |
| XGBoost | 0.4260 | 7.27 |
| LightGBM | **0.8225** | 7.70 |

**Random Forest has the lowest average absolute error in this experiment; LightGBM has the highest R².** MAE expresses the average error in minutes, while R² measures performance relative to predicting the test-set mean.

#### Random Forest error distribution for train 16346

| Error measure | Recorded value |
| --- | ---: |
| Minimum absolute error | 0.000918 minutes |
| Mean absolute error | 6.703669 minutes |
| Maximum absolute error | 1,017.08 minutes |
| Predictions with absolute error above 1 minute | 21,863 |
| Predictions with absolute error above 2 minutes | 18,397 |
| Predictions with absolute error above 5 minutes | 10,656 |

The threshold counts overlap: errors above five minutes are also counted above two and one minute. The large maximum error shows why average performance should be read alongside the error distribution.

**Evaluation method:** the notebook orders data by train, journey date, and station sequence, then calls `train_test_split(..., test_size=0.2, shuffle=False)`. This is an ordered row holdout, not a guaranteed train-disjoint or journey-disjoint split; importing `GroupShuffleSplit` does not apply it. The saved grouped outputs contain only encoded train `3`, mapped to `16346`, so these results do not establish performance on unseen trains.

This experiment uses a **120-tree Random Forest** with `max_depth=None`, `min_samples_split=5`, `min_samples_leaf=2`, and `max_features=0.8`. It is a separate experiment from the 100-tree live-model artifact described above.

Source: [train-wise evaluation notebook](notebooks/data/Train_Time_Delay_Prediction_%28ML_Project%29_%281%29%20%288%29.ipynb), including its model comparison and “Granular Model Evaluation per Train Route” sections. Values are taken from saved notebook outputs; models were not retrained for this documentation update.

## Quick start

### 1. Clone with model artifacts

Install Python 3.12, Git, and Git LFS, then run:

```powershell
git lfs install
git clone https://github.com/safvenn/RailCast.git
cd RailCast
git lfs pull
```

Use Git with LFS to retrieve the model binaries. A small text pointer in place of a model file means its LFS content has not been downloaded.

### 2. Create the Python environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install python-dotenv
```

[`requirements.txt`](requirements.txt) is tracked in this repository and contains the application dependency list. `python-dotenv` is imported by the live API but is not explicitly listed in that file, so install it with the additional command above. Use the requirements file for application setup; `pyproject.toml` currently contains only a partial dependency list.

### 3. Configure live API access

Create a project-root `.env` file with your provider credential:

```dotenv
API_KEY=replace_with_your_api_key
```

The application checks `src/.env`, then the project-root `.env`, then the `API_KEY` environment variable. Keep credentials local; `.env` files are ignored by Git.

### 4. Check the model path

> **Current portability requirement:** `src/main.py` loads the model from a hard-coded Windows path. If your checkout is in a different directory, change that `joblib.load(...)` argument before starting the API. `PROJECT_DIR` is already defined in that module, so the portable expression is:

```python
app.state.model = joblib.load(PROJECT_DIR / "src" / "ml" / "model.pkl")
```

### 5. Start the live predictor

```powershell
.\.venv\Scripts\python.exe -m uvicorn src.main:app --reload --port 8000
```

- **Web interface:** http://127.0.0.1:8000/
- **Interactive API docs:** http://127.0.0.1:8000/docs
- **OpenAPI schema:** http://127.0.0.1:8000/openapi.json

Fetch a supported train, select a station, and request a prediction. Live predictions require valid upstream API access and usable observed stops.

## API reference

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Serve the RailCast web interface |
| `GET` | `/live?train_no=16346` | Fetch live status and timetable; prepare prediction inputs |
| `POST` | `/predict?station_code=ALLP` | Predict using the latest report stored by the server |
| `GET` | `/docs` | Explore the API interactively |

The live endpoint accepts `12625`, `16306`, `16325`, and `16346`. A train being accepted does not guarantee that every station has compatible model inputs or current observations.

```powershell
# Fetch live context first.
Invoke-RestMethod "http://127.0.0.1:8000/live?train_no=16346"

# Then predict for a station in that report.
Invoke-RestMethod -Method Post "http://127.0.0.1:8000/predict?station_code=ALLP"
```

Prediction responses include `train_no`, `station_code`, `predicted_delay_arrival_min`, `predict_time`, and `prediction_note`. `predict_time` can be null if a usable scheduled arrival is unavailable.

Common errors include `400` when no live report has been fetched, `404` when the station is missing from the latest report, and `422` when its inputs cannot be matched to training categories. Provider failures and missing credentials return explanatory HTTP errors.

## Repository structure

```text
RailCast/
├── src/
│   ├── main.py                 # FastAPI application and model loading
│   ├── routes/                 # Live data and prediction route modules
│   ├── services/               # Feature engineering and inference
│   ├── schemas/                # Pydantic schema definitions
│   ├── depends/                # Shared report state and dependencies
│   └── ml/                     # Live model and preprocessing mappings
├── frontend/                   # HTML, CSS, JavaScript, and visual assets
├── models/                     # Additional model artifacts and metadata
├── notebooks/                  # Training experiments and CSV datasets
├── presentation/               # Slides and supporting project documentation
├── tests/                      # Prediction behavior tests
├── model.pkl                   # Additional experiment artifact; not the live API model
├── requirements.txt            # Application dependencies
├── .gitattributes              # Git LFS rules for model formats
└── .gitignore                  # Local environments, secrets, and cache exclusions
```

---

<div align="center">

**Built by Safvan Sidheeq**

[GitHub](https://github.com/safvenn) · [Report an issue](https://github.com/safvenn/RailCast/issues)

*Historical patterns. Live context. More informed arrival estimates.*

</div>
