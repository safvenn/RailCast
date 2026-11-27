# Presentation Slide Summary
## Train Time Delay Prediction — 17-Slide PPTX

| Slide | Title | What It Explains |
|-------|-------|-----------------|
| 01 | **Title Slide** | Project name, 4 key stats (R²=0.834, MAE=6.26 min, 4 trains, 475 time categories), tech stack badges |
| 02 | **Problem Statement** | Indian Railways scale (13B+ journeys/year), 3 impact stats, 4 real problems delay prediction solves |
| 03 | **Project Objective & Solution** | What the system does, who benefits, what it outputs (delay + adjusted arrival time) |
| 04 | **System Architecture** | 5-layer diagram: Data → Processing → ML → API → UI layers with tech names |
| 05 | **Dataset & Features** | Source (HuggingFace), 127,610 rows, 4 trains, 5 feature groups (identity, station, delay history, temporal, spatial) |
| 06 | **Data Preparation** | 6 numbered steps: filter → missing values → lag engineering → time-difference → temporal extraction → encoding |
| 07 | **ML Algorithm** | Random Forest intuition (ensemble + averaging), actual hyperparameters, model comparison table (LR vs RF vs LightGBM) |
| 08 | **How the Model Learns** | Training pipeline (6 steps: load → preprocess → split → fit → evaluate → save), what model.pkl contains |
| 09 | **How Prediction Works** | 7-step inference pipeline from user request → IRCTC API → feature extraction → model.predict → output |
| 10 | **Route & Spatial Tracking** | **Embedded Route Infographic**: Visualizing current vs target station (~366 km, 12 stops), spatial gap math (`previous_distance_diff`), and dwell time dynamics |
| 11 | **Prediction Walkthrough** | Illustrated step-by-step example for Train 16346 at station TCR (input → history → lag features → model input → prediction) |
| 12 | **Evaluation & Results** | R²=0.834, MAE=6.26, CV=0.699 with interpretation; gap between test and CV explained |
| 13 | **Real-World Usage** | 5-step user journey, 3 API endpoints with descriptions |
| 14 | **Limitations & Challenges** | 6 evidence-based constraints: route coverage, timetable dependency, no platform data, unpredictable shocks, CV gap, API key |
| 15 | **Possible Improvements** | 6 realistic future enhancements: more trains, temporal splits, retraining, Huber loss, graph features, notifications |
| 16 | **Key Takeaways** | 6 technical lessons: end-to-end system, feature engineering, Random Forest strengths, preprocessing consistency, real data challenges, actionable output |
| 17 | **Q&A** | Clean closing slide with project recap (data, algorithm, accuracy, deployment) |

---

## Output Files

| File | Path | Description |
|------|------|-------------|
| **PowerPoint** | `presentation/Train_Time_Delay_Prediction.pptx` | Main 17-slide editable presentation with embedded visual |
| **Infographic Image** | `presentation/route_distance_infographic.jpg` | High-res stylish route journey infographic (1600x900) |
| **Project Notes** | `presentation/PROJECT_UNDERSTANDING.md` | Detailed technical analysis of the project |
| **Slide Summary** | `presentation/SLIDE_SUMMARY.md` | This file — outline of each slide |
| **Generator Script** | `presentation/generate_pptx.py` | Python script that produced the PPTX |

## Design Choices

- **Colour palette**: Dark navy (#0D1324) background, electric blue (#388BFD) primary, teal (#2DD4BF) secondary, amber (#FBBF24) accent
- **Visual Asset**: Custom route illustration embedded directly into Slide 10 showing current station (ERS) to target station (TCR) distance
- **Typography**: Calibri (clean, PowerPoint-native), Courier New for code/endpoints
- **Layout**: Card-based grid layouts with coloured left-border accents
- **Visual hierarchy**: Section pill labels, accent lines, metric cards with large numbers
- **Slide 11 (Walkthrough)**: 5 horizontal cards show the full prediction pipeline with real feature values and illustrative output
