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

**RailCast** estimates how many minutes a train will be delayed at a selected station. It combines historical running patterns, recent station observations, timetable context, and a FastAPI inference service.

**Try it:** open the [live app](https://rail-cast.vercel.app/), find a train, choose an upcoming station, and request its predicted delay and arrival time.

The prediction task is **supervised regression**: estimate `delay_arrival_min`, a continuous delay in minutes. Where a scheduled arrival timestamp is available, the API also calculates an estimated arrival clock time.

| Latest notebook at a glance | Recorded result |
| --- | --- |
| Data after cleaning | 127,610 observations across four trains |
| Encoded inputs | 147 features |
| Random Forest test MAE | **5.93 minutes** |
| Random Forest test R² | **0.8355** |
| Random Forest mean 3-fold CV R² | **0.8517** |

These are offline experiment results. See [ML model](#ml-model) for the distinction between the latest notebook and the current API artifact.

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

During training, the notebook groups records by `(train_no, date)` before computing lag features, using the assumption that the date identifies a journey. This keeps earlier-stop features within their journey group.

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

### Latest experiment and current API model

The latest notebook compares **Linear Regression, Random Forest, XGBoost, and LightGBM**. Its Random Forest has the lowest recorded test MAE. The API loads a separately saved Random Forest from `src/ml/model.pkl`.

| Setting | Latest notebook Random Forest | Current API Random Forest |
| --- | --- | --- |
| Source | [Analysis notebook][analysis-notebook], `model2` | `src/ml/model.pkl` |
| Trees | 120 | 100 |
| Maximum depth | Unlimited (`None`) | 20 |
| Minimum samples to split | 2 | 2 |
| Minimum samples per leaf | 1 | 1 |
| Feature fraction per split | 0.8 | 1.0 |
| Random seed | 42 | 42 |
| Parallel jobs | All available cores (`-1`) | Default (`None`) |

The notebook's model-export cell is commented out. Updating the notebook **does not replace the API artifact** or establish that the public deployment serves the new experiment. The checked-in API artifact has 147 inputs and is approximately 124.32 MiB, stored through Git LFS. Its documented runtime is Python 3.12 with scikit-learn 1.6.1.

Each tree learns relationships between train context and arrival delay; the forest averages their predictions. The live model receives encoded tabular features directly, without a separate scaler.

### Data and preprocessing

The [latest notebook][analysis-notebook] downloads train CSVs from the Hugging Face dataset identified in its code as `yadavsaurabh/indian-railways-runs`. Its saved execution successfully loads four trains:

| Train | Service name used in the app | Cleaned observations |
| --- | --- | ---: |
| 12625 | Kerala SF Express | 55,586 |
| 16306 | Kannur-Ernakulam Intercity | 23,992 |
| 16325 | Nilambur Road-Kottayam Express | 9,206 |
| 16346 | Nethravathi Express | 38,826 |
| **Total** | **Four train services** | **127,610** |

Two additional download attempts fail in the recorded execution and are not included in this coverage.

```text
173,636 raw rows
    -> 128,123 reported rows with a recorded arrival delay
    -> remove 513 duplicate rows
    -> 127,610 cleaned observations
    -> engineer and encode 147 model features
```

Preprocessing orders stops within `(train_no, date)` journey groups, normalizes platform values, handles missing data, and derives delay history and calendar features. It encodes train/type categories and one-hot encodes stations. The target arrival delay and current departure delay are excluded from the predictor matrix.

The current API's [`preprocessing.json`](src/ml/preprocessing.json) stores **475 timetable-interval categories** and training station-sequence mappings. These mappings belong to the existing runtime artifact and must remain aligned with that model when it is replaced.

### Feature groups

| Group | Inputs | Purpose |
| --- | --- | --- |
| Train and route | `train_no`, `train_type`, `seq`, `halts_here`, `platform`, `distance_km` | Describe the service and its position along the route |
| Recent delay history | `previous_delay`, `previous_departure_delay`, `previous_delay2`, `previous_delay3`, `last_three_delay_avg` | Capture how delay develops across observed stops |
| Inter-station context | `previous_distance_diff`, `station_time_difference` | Represent distance and scheduled travel intervals |
| Calendar and time | `is_weekend`, `month`, `sch_arrival_hour` | Represent temporal context |
| Station identity | 131 `station_code_*` indicators | Represent station-specific patterns |

## Evaluation results

All results below come from saved outputs in the [latest analysis notebook][analysis-notebook]. They replace the previous notebook's results.

### Evaluation setup

| Item | Recorded configuration |
| --- | --- |
| Holdout method | Random 80/20 row split, `random_state=42` |
| Training observations | 102,088 |
| Test observations | 25,522 |
| Cross-validation | Three folds on the training partition |
| Primary error measure | Mean absolute error (MAE), in minutes |

The executed split is `train_test_split(x, y, test_size=.2, random_state=42)`. Although a notebook heading describes a group-based split, the code does not use `GroupShuffleSplit`. The train-wise analysis below groups test errors by train; it does not hold out entire train groups.

### Model comparison

| Model | Test R² | Test MAE, minutes | Mean 3-fold CV R² |
| --- | ---: | ---: | ---: |
| Linear Regression | 0.8066 | 7.73 | Not recorded |
| **Random Forest** | **0.8355** | **5.93** | **0.8517** |
| XGBoost | 0.7893 | 6.95 | 0.7952 |
| LightGBM | **0.8552** | 7.35 | 0.8437 |

**Random Forest achieves the lowest test MAE and highest recorded mean cross-validation R². LightGBM achieves the highest holdout R².** Lower MAE means smaller errors in minutes; higher R² means better performance relative to predicting the evaluation set's mean. R² is not a percentage of correct predictions.

### Train-wise Random Forest evaluation

The new notebook records error analysis for **all four train services**, replacing the older single-train evaluation.

| Train | Mean absolute error, minutes | Maximum absolute error, minutes | Errors above 5 minutes |
| --- | ---: | ---: | ---: |
| 12625 | 7.47 | 1,357.21 | 4,525 |
| 16306 | 3.62 | 1,454.33 | 578 |
| **16325** | **1.64** | 88.35 | 92 |
| 16346 | 6.17 | 1,465.99 | 2,862 |

Train **16325** has the lowest recorded MAE, while **12625** has the highest. The threshold column contains counts, not rates: route sample sizes differ, so counts alone should not be used to rank routes. Large maximum errors show why the average does not describe every prediction.

These are stored offline results, not a fresh benchmark or measured live-app accuracy. Related journey rows can occur on both sides of the random split, and preprocessing occurs before splitting. These scores therefore do not establish generalization to entirely unseen journeys or trains.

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

## Project guide

| Location | What to find |
| --- | --- |
| [Latest analysis notebook][analysis-notebook] | EDA, sequential features, model comparison, cross-validation, and train-wise results |
| [`src/main.py`](src/main.py) | API startup, model loading, and frontend serving |
| [`src/routes/live_data.py`](src/routes/live_data.py) | Provider requests and timetable/live-stop matching |
| [`src/services/`](src/services/) | Feature construction and prediction logic |
| [`src/ml/`](src/ml/) | Current API model and preprocessing mappings |
| [`frontend/`](frontend/) | Web interface and assets |
| [`notebooks/data/`](notebooks/data/) | Dataset files and an earlier analysis notebook |
| [`models/`](models/) | Additional experiment artifacts and metadata |
| [`presentation/`](presentation/) | Project slides and supporting material |
| [`requirements.txt`](requirements.txt) | Application dependencies |
| [`.gitattributes`](.gitattributes) | Git LFS rules for model artifacts |

The latest notebook is the source for this page's evaluation results. The older notebook remains available for reference; its different split and scores are not mixed into the current comparison.

---

<div align="center">

**Built by Safvan Sidheeq**

[GitHub](https://github.com/safvenn) · [Report an issue](https://github.com/safvenn/RailCast/issues)

*Historical patterns. Live context. More informed arrival estimates.*

</div>

[analysis-notebook]: notebooks/Train_Time_Delay_Prediction_%28ML_Project%29_%281%29%20%2811%29.ipynb
