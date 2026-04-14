# Adaptive IDS - Quick Start Guide

## ✨ Recommended: Use Startup Script (Easiest)

The `startup.py` script automates setup, cache clearing, and dependency checking. **This is the recommended way to start.**

```bash
# First time only: Create virtual environment and install dependencies
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Mac/Linux
pip install -r requirements.txt

# Then start with any of these:

# Run Streamlit Dashboard (default)
python startup.py

# Run Flask API Server
python startup.py --api

# Run Comprehensive Demo
python startup.py --demo

# View all options
python startup.py --help
```

**What startup.py does:**
- ✅ Clears Streamlit cache to prevent stale model issues
- ✅ Removes old cached model files (ids_model.pkl)
- ✅ Verifies all dependencies are installed
- ✅ Starts the appropriate service
- ✅ Provides helpful error messages

---

## 🚀 Local Development Setup (Alternative Manual Methods)

### Option 1: Streamlit Dashboard Only
```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Mac/Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run dashboard
streamlit run app.py

# 4. Open browser to http://localhost:8501
```

### Option 2: Full Stack (Dashboard + API)
```bash
# 1. Create virtual environment
python -m venv .venv
.venv\Scripts\activate

# 2. Install production dependencies
pip install -r requirements-prod.txt

# 3. Terminal 1: Start Flask API
python api_server.py
# API running on http://localhost:5000

# 4. Terminal 2: Start Streamlit Dashboard
streamlit run app.py
# Dashboard on http://localhost:8501
```

### Option 3: Docker Production (Recommended for Teams)
```bash
# 1. Install Docker & Docker Compose
# 2. Build and run
docker-compose up -d --build

# Access URLs:
# Dashboard: http://localhost:8501
# API: http://localhost:5000
```

---

---

## 📊 Dashboard Features

### 1. 🏠 Overview Tab
- Training metrics
- Threat distribution pie chart
- Feature importance rankings
- Sample dataset explorer

### 2. 📊 How It Works
- Hybrid IDS approach explanation
- Anomaly Detection (Isolation Forest) overview
- Classification (SGDClassifier) details
- Decision logic flow diagram
- Adaptive learning mechanism

### 3. 👀 Live Monitoring
- **Batch Analysis**: Generate and analyze events in bulk
- **Continuous Stream**: Real-time event simulation
- Per-event explanations
- Top 3 contributing features
- Color-coded severity (Red/Yellow/Green)
- Anomaly distribution visualization

### 4. 🎓 Model Adaptation
- Select events to label
- Feedback submission
- Model retraining
- **Before/After Comparison**:
  - Confidence score improvement
  - Anomaly score changes
  - Prediction label changes

### 5. ⚗️ Attack Lab
- Create custom attack patterns
- Adjust attack intensity
- Real-time model response
- Feature profile visualization
- Radar chart display

---

## 🔌 API Usage Examples

### Test API Health
```bash
curl http://localhost:5000/health
```

### Single Event Prediction
```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{
    "duration": 10.5,
    "src_bytes": 150,
    "dst_bytes": 120,
    "wrong_fragment": 0,
    "urgent": 0,
    "hot": 3,
    "num_failed_logins": 0,
    "count": 45,
    "srv_count": 40,
    "same_srv_rate": 0.85,
    "diff_srv_rate": 0.05,
    "dst_host_count": 70,
    "dst_host_srv_count": 65
  }'
```

### Batch Predictions
```bash
curl -X POST http://localhost:5000/api/batch-predict \
  -H "Content-Type: application/json" \
  -d '{
    "events": [
      { "duration": 10.5, "src_bytes": 150, ... },
      { "duration": 0.5, "src_bytes": 30, ... }
    ]
  }'
```

### Submit User Feedback
```bash
curl -X POST http://localhost:5000/api/feedback \
  -H "Content-Type: application/json" \
  -d '{
    "event": {
      "duration": 0.5,
      "src_bytes": 30,
      ...
    },
    "correct_label": "dos"
  }'
```

### Get Feature Importance
```bash
curl http://localhost:5000/api/explain/6
```

---

## 📁 Project Structure

```
d:\i_d_s\
├── app.py                      # Streamlit dashboard
├── api_server.py               # Flask API backend
├── model.py                    # Adaptive IDS model logic
├── data_generator.py           # Synthetic dataset generator
├── requirements.txt            # Development dependencies
├── requirements-prod.txt       # Production dependencies
├── Dockerfile                  # Container image definition
├── docker-compose.yml          # Multi-container orchestration
├── nginx.conf                  # Reverse proxy configuration
├── .env.example                # Environment variables template
├── systemd/                    # Linux service files
│   ├── adaptive-ids-api.service
│   └── adaptive-ids-dashboard.service
├── .streamlit/
│   └── config.toml            # Streamlit theme configuration
├── API_DOCUMENTATION.md        # Detailed API reference
├── DEPLOYMENT_GUIDE.md         # Production deployment guide
├── README.md                   # Project overview
└── ids_model.pkl              # Trained model (auto-generated)
```

---

## ✨ Key Features

### Hybrid Detection
- **Anomaly Detection** (Isolation Forest): Detects novel/unknown attacks
- **Classification** (SGDClassifier): Identifies specific attack types
- Combined scoring for accurate threat assessment

### Adaptive Learning
- User feedback retrains the classifier
- Anomaly detector refreshes automatically
- Model improves with each labeled event

### Security Decision Layer
- **CRITICAL ATTACK**: High anomaly + high confidence → Block
- **SUSPICIOUS**: Moderate scores → Monitor
- **NORMAL**: Low scores → Allow

### Explainability
- Per-prediction explanations
- Top 3 contributing features shown
- Deviation from baseline displayed
- Feature importance rankings

### Unknown Attack Detection
- Confidence < 0.6 → "unknown" classification
- Allows labeling of new attack types
- Model adapts to novel threats

---

## �️ Local Maintenance Checklist

- [ ] Install dependencies
- [ ] Train model if needed
- [ ] Keep dependencies updated
- [ ] Clear Streamlit cache when stale
- [ ] Save `ids_model.pkl` for local persistence

---

## 🐛 Troubleshooting

### Streamlit won't start
```bash
# Clear Streamlit cache
streamlit cache clear

# Run with verbose logging
streamlit run app.py --logger.level=debug
```

### API port already in use
```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>
```

### Model not loading
```bash
# Delete cached model
del ids_model.pkl

# Restart application to retrain
```

---

## 📞 Support

For API details, see: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

---

## 📝 Notes

- Default port for API: 5000
- Default port for Dashboard: 8501
- Model auto-saves after feedback
- Session state is persisted per user
- Anomaly threshold: 70th percentile

---

**Happy intrusion detecting! 🛡️**
