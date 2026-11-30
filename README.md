# MindPulse (MindEase) — AI Stress & Mental Health Analytics Platform

Full-stack mental health tracking, **next-day stress risk prediction**, and **AI coping support** platform. Combines a FastAPI backend, an ML inference engine (Balanced Random Forest + Tuned XGBoost on 19 biometric features), a responsive accessible SPA/PWA frontend, and a SQLite persistence layer.

🌐 **Live Deployment:** [https://ai-stress-management-0aei.onrender.com](https://ai-stress-management-0aei.onrender.com)

---

## 📁 Repository Structure

```text
AI-Stress-Management/
│
├── backend/                        # FastAPI backend service & ML engine
│   ├── main.py                     # App entrypoint, lifespan, router registration & static mounts
│   ├── config.py                   # Environment & settings management
│   ├── database.py                 # SQLite connection, transactions & schema initialization
│   ├── middleware/                 # JWT authentication & demo session middleware
│   ├── models/                     # Data layer models
│   ├── routes/                     # API endpoints (auth, users, trackers, dashboard, predictions, habits, chat)
│   ├── schemas/                    # Request & response Pydantic schemas
│   └── ml_service/                 # Consolidated ML inference service
│       ├── main.py                 # FastAPI ML service endpoints
│       ├── predictor.py            # Model loader, risk scoring & factor explanations
│       ├── schemas.py              # ML input/output schemas
│       └── requirements.txt        # ML-specific dependencies
│
├── frontend/                       # Single-Page Application (SPA) frontend
│   ├── index.html                  # Accessible Web & PWA entrypoint (0 inline styles, inlined SVGs)
│   ├── css/
│   │   └── style.css               # MindEase UI design system, mobile responsive layout & dark mode
│   ├── js/
│   │   ├── app.js                  # Client-side app logic, local AI fallback engine & FastAPI bridge
│   │   ├── icons.json              # Offline vector icon definitions
│   │   └── lucide.min.js           # Local Lucide icon bundle
│   ├── assets/                     # High-resolution vector icons (192, 512, SVG)
│   ├── manifest.webmanifest        # PWA configuration
│   ├── sw.js                       # Service Worker for cache invalidation
│   └── README.md                   # Frontend documentation
│
├── dataset/                        # Biometric data assets & trained models
│   ├── ml_training_dataset.csv     # 22,112-row synthetic training set
│   ├── best_model.joblib           # Trained pipeline bundle (VotingClassifier RF + XGBoost)
│   ├── evaluation_report.json      # Detailed evaluation metrics
│   ├── model_comparison.csv        # Model comparison table
│   └── *.csv                       # 17 application table CSV exports
│
├── scripts/                        # Data generation, training, evaluation & seeding scripts
│   ├── generate_dataset.py         # Synthetic biometric dataset generator
│   ├── train_model.py              # ML training pipeline
│   ├── train_and_compare_models.py # Multi-model comparison & evaluation generator
│   ├── evaluate_comprehensive.py   # Full evaluation with confusion matrices
│   └── seed_data.py                # Database seeding from CSV exports
│
├── db/
│   └── migrations/
│       └── 001_initial_schema.sql  # DDL for all 17 application tables
│
├── docs/                           # Project documentation & architecture specs
│   ├── PRD.md                      # Product Requirements Document
│   ├── methodology.md              # Solution methodology & feature categories
│   └── mobile-health-integration.md # Wearable and mobile health integration spec
│
├── tests/                          # Automated test suite
│   └── test_api.py                 # End-to-end API integration tests (7/7 passing)
│
├── Dockerfile                      # Production container for Render deployment
├── docker-compose.yml              # Local multi-service orchestration
├── requirements.txt                # Project Python dependencies
└── .gitignore                      # Git ignore rules
```

---

## ✨ Key Features

- **Next-Day Stress Risk Prediction**: ML ensemble (`VotingClassifier` combining Balanced Random Forest + Tuned XGBoost) predicting elevated stress risk across 19 biometric and behavioral dimensions with factor-level explanations.
- **AI Coping Assistant (`/api/chat`)**: Context-aware CBT, 4-7-8 breathing, sleep hygiene, burnout, and 5-4-3-2-1 grounding companion with strict non-clinical guardrails, acute crisis helpline escalation (988, 741741, Vandrevala, KIRAN), and an offline client-side fallback engine.
- **Daily Check-In & Trackers**: Mobile-friendly mood emoji selector, stress/energy sliders, trigger tags, sleep tracking, and habit streaks.
- **Interactive Breathing Pacer**: Guided **Box Breathing** and **4-7-8 Relaxation** visualizer.
- **Quick Demo Access & JWT Auth**: Full email/password signup and login plus instant one-click demo access (`demo@mindpulse.io`).
- **Accessible & Cross-Browser UI**: Dark/light theme toggle, `axe`-compliant form labels and button names, Safari `-webkit-backdrop-filter` support, and zero inline HTML styles.

---

## 📊 Benchmark Results (Validation Set)

Evaluated on the **22,112-sample synthetic biometric dataset** with stratified 80/20 holdout split:

| Metric | Baseline RF | Improved Balanced RF | Tuned XGBoost | Notes |
| --- | --- | --- | --- | --- |
| **Accuracy** | 0.8512 | 0.8275 | 0.8270 | Trade-off for higher recall |
| **Precision** | 0.7658 | 0.6232 | 0.6211 | Balanced for clinical use |
| **Recall** | 0.5811 | **0.7797** | **0.7860** | +19.86pp gain over baseline |
| **F1 Score** | 0.6608 | 0.6927 | **0.6939** | Best overall harmonic mean |
| **ROC AUC** | 0.8981 | 0.9009 | **0.9011** | Strong class separation |
| **False Negatives** | 462 | 243 | **236** | Nearly halved vs baseline |

### Breakdown by Evaluation Strategy

- **Stratified Holdout** (4,422 samples): Best F1 = **0.6939** (Tuned XGBoost at threshold 0.58)
- **Unseen Users Group Split** (4,219 samples): Best F1 = **0.6762** (Tuned XGBoost at threshold 0.58)
- **Optimal Classification Threshold**: 0.54–0.58 (empirically selected via threshold sweep)

### Key Features (19 Biometric Dimensions)

```text
mood_score, stress_score, sleep_duration, sleep_quality, steps, active_minutes,
resting_hr, hrv, habit_completion, previous_stress, stress_3d_mean, stress_7d_mean,
mood_3d_mean, sleep_3d_mean, sleep_7d_std, steps_7d_mean, day_of_week, is_weekend,
has_wearable
```

---

## 🚀 Reproduction & Execution Guide

### 1. Environment Setup

```bash
# Clone the repository
git clone https://github.com/ShraySingal/AI-Stress-Management.git
cd AI-Stress-Management

# Create virtual environment
python -m venv .venv
source .venv/bin/activate   # Linux/macOS
.venv\Scripts\activate      # Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Train the ML Model

Executes feature engineering, trains Balanced Random Forest + Tuned XGBoost, sweeps decision thresholds, and saves `dataset/best_model.joblib`:

```bash
python scripts/train_model.py
```

### 3. Run Comprehensive Evaluation

Generates confusion matrices, classification reports, and updates `dataset/evaluation_report.json` and `dataset/model_comparison.csv`:

```bash
python scripts/evaluate_comprehensive.py
```

### 4. Seed the Database

Populates the SQLite database with synthetic CSV data for all 17 tables:

```bash
python scripts/seed_data.py
```

### 5. Start the Application

Launches the FastAPI backend (serves both API and frontend SPA):

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Then open [http://localhost:8000](http://localhost:8000) in your browser.

### 6. Run Tests

Validates API health, authentication, mood/stress tracking, dashboard analytics, habits, and AI Coping Assistant chat endpoints:

```bash
python -m pytest tests/test_api.py -v
```

---

## 🛠️ Tech Stack

| Layer | Technology |
| --- | --- |
| **Backend Framework** | FastAPI 0.104+ & Uvicorn |
| **ML Framework** | scikit-learn, XGBoost, joblib |
| **Database** | SQLite 3 (via Python stdlib) |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, PWA |
| **Authentication** | JWT (JSON Web Tokens) + Demo Session Support |
| **Testing** | pytest, FastAPI TestClient |
| **Data Processing** | pandas, NumPy |
| **Deployment** | Docker + Render |

---

## 📐 API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/auth/login` | User authentication, returns JWT |
| `POST` | `/api/auth/signup` | New user registration |
| `GET` | `/api/users/me` | Fetch authenticated user profile |
| `GET` | `/api/dashboard/summary` | Aggregated health analytics |
| `POST` | `/api/mood` | Log a mood entry |
| `GET` | `/api/mood` | Retrieve mood history |
| `POST` | `/api/stress` | Submit stress assessment |
| `GET` | `/api/predictions/latest` | Get latest stress prediction |
| `POST` | `/api/predictions/predict` | Run ML prediction with features |
| `GET` | `/api/habits` | List habit definitions |
| `POST` | `/api/habits/log` | Log daily habit completion |
| `POST` | `/api/chat` | Send message to AI Coping Assistant (crisis pre-filter + context) |
| `GET` | `/api/chat/history` | Retrieve active chat session history |
| `DELETE` | `/api/chat/history` | Delete chat history (Privacy Center) |
| `GET` | `/api/health` | Service health check |

---

## 📝 License

This project was developed as a capstone project for academic evaluation.
