# Product Requirements Document (PRD) — MindPulse / MindEase

**Version:** 1.0.0  
**Status:** Deployed & Production-Ready  
**Live Application:** [https://ai-stress-management-0aei.onrender.com](https://ai-stress-management-0aei.onrender.com)

---

## 1. Executive Summary

**MindPulse (MindEase)** is an AI-powered mental health, stress intelligence, and daily wellbeing platform. It combines multi-dimensional daily self-tracking (mood, stress assessments, sleep, physical activity, and habits), machine-learning **next-day high-stress risk prediction**, interactive breathing exercises, and a safety-first **AI Coping Assistant** into a responsive, mobile-first Progressive Web App (PWA) backed by FastAPI and SQLite.

---

## 2. Goals & Objectives

1. **Proactive Stress Awareness**: Predict next-day elevated stress risk (`score >= 61`) from 19 longitudinal biometric and behavioral features before burnout escalates.
2. **Low-Friction Daily Check-Ins**: Enable users to log mood, perceived stress, energy levels, triggers, and reflections in under 30 seconds on both mobile and desktop.
3. **Safe, Supportive AI Guidance**: Provide an empathetic, evidence-based CBT & breathing coping companion with strict non-clinical boundaries and immediate crisis helpline escalation.
4. **Privacy-First Architecture**: Minimize data exposure, store user records securely in account-scoped SQLite tables, and provide explicit user controls for data export and erasure.
5. **Accessible & Cross-Browser UX**: Achieve zero WCAG/axe accessibility violations and clean cross-browser rendering across Chrome, Edge, Safari/iOS, and Firefox.

---

## 3. Target Users & Personas

- **Working Professionals & Students**: Seeking quick daily emotional check-ins, workload pacing strategies, and early warnings when sleep debt or stress trends climb.
- **Evaluators & Reviewers (Demo Access)**: Requiring frictionless one-click entry (**Quick Demo Access**) with pre-populated longitudinal records to explore analytics, predictions, and AI chat without mandatory registration.

---

## 4. Core Functional Requirements

### 4.1 Authentication & Demo Access (`backend/routes/auth.py`, `backend/middleware/auth.py`)

- **Email/Password Registration & Sign-In**: PBKDF2-HMAC-SHA256 password hashing and JWT access/refresh token issuance.
- **Quick Demo Access**: One-click demo login (`demo@mindpulse.io`) and backend recognition of `demo-local-session` tokens mapped to the seeded demo profile (`00000000-0000-0000-0000-000000000001`).
- **Dynamic User Personalization**: Displays the authenticated user's actual name, initials, and email across greetings, profile views, and AI assistant conversations.

### 4.2 Daily Check-In & Multi-Dimensional Tracking (`backend/routes/trackers.py`)

- **Mood Logging**: 5-state mood selector (`Very Happy`, `Calm`, `Neutral`, `Anxious`, `Sad`), 1–10 energy/stress sliders, contextual influence tags (`Work`, `Study`, `Family`, `Health`, `Social`, `Rest`, `Sleep`, `Finances`), and private reflection notes.
- **8-Dimension Stress Assessment**: Structured questionnaire scoring perceived stress, sleep quality, energy, concentration difficulty, workload, social connection, physical activity, and overwhelm.
- **Sleep, Activity & Habits (`backend/routes/habits.py`)**: Track sleep duration/quality, daily steps/active minutes, and habit completion streaks.

### 4.3 ML Next-Day Stress Prediction (`backend/ml_service/`, `backend/routes/predictions.py`)

- **Model Pipeline**: Ensemble `VotingClassifier` (Balanced Random Forest + Tuned XGBoost) trained on a 22,112-row synthetic biometric dataset across 19 features.
- **Explainable Output**: Returns a 0–100 risk score, risk tier (`low`, `moderate`, `high`), model confidence, and top contributing factor categories (`Sleep`, `Mood`, `Activity`, `Stress`, `Heart Rate`, `Habits`), accompanied by a clear non-diagnostic disclaimer.

### 4.4 AI Coping Assistant (`backend/routes/chat.py`, `frontend/js/app.js`)

- **Pre-Filter Crisis Detection**: Regex-based acute crisis / self-harm screening that immediately halts standard chat, flags the session, and displays verified 24/7 helplines (988 Lifeline, Crisis Text Line `741741`, Vandrevala Foundation, KIRAN Helpline, International Befrienders).
- **Non-Clinical Guardrails**: Intercepts medication, prescription, or psychiatric diagnosis queries and redirects to licensed healthcare providers.
- **Context-Aware Wellness Guidance**: Reads minimal aggregated user summaries (first name, 3-day rolling sleep average, latest stress score, latest mood label — never raw private notes) to tailor responses for breathing (`4-7-8`), anxiety grounding (`5-4-3-2-1`), sleep hygiene, burnout management, and emotional support.
- **Resilient Dual-Engine Fallback**: Client-side `generateLocalAssistantResponse()` mirrors intent-specific guidance when offline or during cloud cold-starts, paired with horizontally scrollable dynamic quick-reply pills.

### 4.5 Interactive Breathing Pacer & Insights (`frontend/index.html`, `backend/routes/dashboard.py`)

- **Breathing Visualizer**: Guided **Box Breathing (4-4-4-4)** and **4-7-8 Relaxation** pacer animations.
- **Analytics Dashboard**: Aggregated daily KPIs, mood distribution chart, stress/sleep trend visualizations, and personalized wellness recommendations.

### 4.6 Privacy Center (`backend/routes/users.py`)

- User-controlled toggles for **Biometric Data Sync** and **Anonymous AI Telemetry**.
- Endpoints and UI actions for exporting user records and deleting chat history (`DELETE /api/chat/history`) with audit logging.

---

## 5. Non-Functional Requirements

- **Accessibility**: Full `axe-core` compliance — explicit `<label for="...">` bindings, `title`/`placeholder` attributes on form inputs, and `aria-label` + `type="button"` on icon/toggle buttons.
- **Cross-Browser & Mobile Responsiveness**: Zero horizontal overflow or overlapping labels on narrow mobile viewports; `-webkit-backdrop-filter` prefixes for Safari/iOS; WebKit scrollbar styling; zero inline HTML styles.
- **Deployment**: Containerized via multi-stage `Dockerfile` running `uvicorn backend.main:app` on Render, serving both the REST API and static frontend SPA from a single origin.

---

## 6. Technical Architecture

| Layer | Technology |
| --- | --- |
| **Frontend** | HTML5, CSS3 (Design System + Dark Mode), Vanilla JS, PWA Manifest, Inlined SVG Icons |
| **Backend API** | Python 3.11+, FastAPI, Uvicorn, Pydantic |
| **ML Inference** | scikit-learn, XGBoost, joblib, pandas, NumPy |
| **Database** | SQLite 3 (17 relational tables, CSV seeding, migration DDL) |
| **Authentication** | JWT Bearer tokens + PBKDF2-HMAC-SHA256 |
| **Testing** | pytest + FastAPI `TestClient` (`tests/test_api.py`, 7/7 tests passing) |

---

## 7. Future Roadmap

1. **Generative LLM Integration**: Optional Google Gemini / OpenAI backend behind the existing crisis pre-filter and privacy minimization layer.
2. **Native Health Sync**: Android Health Connect and iOS HealthKit mobile companion apps (per `docs/mobile-health-integration.md`).
3. **Voice Check-Ins**: Speech-to-text reflection logging and acoustic stress indicators.
4. **Clinician Export**: Shareable PDF wellness summaries for therapy sessions.

