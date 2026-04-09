# Pitwall AI 🏎️

![Version](https://img.shields.io/badge/version-1.0.0-red.svg)
![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![Next.js](https://img.shields.io/badge/Next.js-14.2-black.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-00a393.svg)

**Pitwall AI** is a real-time, broadcast-quality Formula 1 race strategy reasoning system. Designed to emulate the sophisticated command centers utilized by tier-one Formula 1 teams, this application dynamically streams genuine telemetry data via the FIA FastF1 API, predicting tactical deployment probabilities mathematically and offering an interactive LLM-powered RAG chatbot for tactical queries.

## 🚀 Key Features (v1.0.0)

1. **Authentic FastF1 Telemetry Streaming**
   - Directly interfaces with official FIA databases via `fastf1`.
   - Simulates physical lap-by-lap websocket event pipelines accurately accounting for precise gaps, tyre compounds, and DNF statuses.

2. **XGBoost Safety Car Predictor**
   - Live predictive hazard mapping analyzing the variance in on-track incidents to forecast the percentage likelihood of an imminent Safety Car or VSC.

3. **Gaussian Process Regression (GPR) Tyre Degradation**
   - Advanced uncertainty matrices mapping exact tire cliff-laps, dynamically tracking the crossover points between Soft, Medium, and Hard compounds over multiple stints.

4. **K-Means "Driver DNA" Clustering**
   - Analyzes raw micro-sector steering geometries, throttle application vectors, and braking zones to isolate distinct "Driver DNA" tactical profiles (e.g., Aggressive Late Braker, Corner-speed specialist).

5. **LLM Strategy Commander (RAG)**
   - Fully aware of the active race session, this conversational agent reads the live NextJS arrays and responds to dynamic tactical scenarios ("How is Hamilton's pace relative to Verstappen?") with structural intelligence.

6. **Broadcast-Quality Next.js Interface**
   - Custom `TailwindCSS` dashboards modeled heavily heavily off official F1TV telemetry feeds natively rendering glowing SVGs, mathematical matrices, and high-frequency WebSocket state engines.

---

## 🛠️ System Architecture

- **Backend Hub:** `FastAPI` + `Uvicorn`
- **Data Integrations:** `Pandas`, `FastF1 API`
- **Machine Learning Models:** `scikit-learn`, `xgboost`, `numba`
- **LLM Engine:** `LangChain`, `Llama-3.1` (via Ollama local host)
- **Frontend Dashboard:** `Next.js 14` App Router, `React`, `Recharts`, `TailwindCSS`

---

## 🏁 Quickstart Deployment

### 1. Python AI Backend
```bash
# Initialize Virtual Environment
python3 -m venv venv
source venv/bin/activate

# Install Dependencies
pip install -r requirements.txt

# Boot the Live Replay WebSockets and RAG API
python -m uvicorn api.main:app --reload --port 8000
```

### 2. Next.js Command Center
```bash
# Navigate to the React dashboard workspace
cd dashboard

# Install JS Dependencies
npm install

# Initialize the Broadcast Interface
npm run dev
```
Navigate to `http://localhost:3000` to view the Pitwall. The system leverages local F1 caching natively; initial boots may pause as telemetry payload limits download.

---

## 📝 License
Proprietary / MIT License Implementation. Designed natively for race engineering research.
