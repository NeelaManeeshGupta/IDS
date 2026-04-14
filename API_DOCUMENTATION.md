# Adaptive Intrusion Detection System - API Documentation

## Base URL
```
http://localhost:5000
```

## Endpoints

### 1. Health Check
**GET** `/health`

Check if the API is operational and model status.

**Response:**
```json
{
  "status": "healthy",
  "service": "Adaptive IDS API",
  "model_trained": true,
  "model_updates": 0,
  "timestamp": "2024-01-15T10:30:00"
}
```

---

### 2. Single Event Prediction
**POST** `/api/predict`

Predict on a single network event.

**Request Body:**
```json
{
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
}
```

**Response:**
```json
{
  "predicted_attack": "normal",
  "confidence": 0.92,
  "anomaly_score": 0.15,
  "security_status": "NORMAL",
  "severity_level": "Low",
  "suggested_action": "Allow",
  "explanation": "Predicted as normal with 0.92 confidence...",
  "timestamp": "2024-01-15T10:30:00"
}
```

---

### 3. Batch Predictions
**POST** `/api/batch-predict`

Predict on multiple network events at once.

**Request Body:**
```json
{
  "events": [
    {
      "duration": 10.5,
      "src_bytes": 150,
      ...
    },
    {
      "duration": 0.5,
      "src_bytes": 30,
      ...
    }
  ]
}
```

**Response:**
```json
{
  "total_events": 2,
  "predictions": [
    {
      "event_id": 0,
      "predicted_attack": "normal",
      "confidence": 0.92,
      "anomaly_score": 0.15,
      "security_status": "NORMAL",
      "severity_level": "Low",
      "suggested_action": "Allow",
      "explanation": "..."
    },
    ...
  ],
  "timestamp": "2024-01-15T10:30:00"
}
```

---

### 4. Submit User Feedback
**POST** `/api/feedback`

Label an event and retrain the model with user feedback.

**Request Body:**
```json
{
  "event": {
    "duration": 0.5,
    "src_bytes": 30,
    "dst_bytes": 5,
    "wrong_fragment": 1,
    "urgent": 0,
    "hot": 2,
    "num_failed_logins": 0,
    "count": 200,
    "srv_count": 180,
    "same_srv_rate": 0.95,
    "diff_srv_rate": 0.01,
    "dst_host_count": 25,
    "dst_host_srv_count": 20
  },
  "correct_label": "dos"
}
```

**Response:**
```json
{
  "status": "success",
  "message": "Model updated with feedback: dos",
  "model_updates": 1,
  "timestamp": "2024-01-15T10:30:00"
}
```

---

### 5. Feature Importance
**GET** `/api/explain/<rank>`

Get top N important features for attack detection.

**Example:**
```
GET /api/explain/6
```

**Response:**
```json
{
  "top_features": [
    {
      "name": "count",
      "importance": 0.125
    },
    {
      "name": "same_srv_rate",
      "importance": 0.112
    },
    ...
  ],
  "total_features": 13,
  "timestamp": "2024-01-15T10:30:00"
}
```

---

### 6. Model Information
**GET** `/api/model-info`

Get current model statistics and metadata.

**Response:**
```json
{
  "is_trained": true,
  "update_count": 0,
  "total_features": 13,
  "feature_names": [
    "duration",
    "src_bytes",
    "dst_bytes",
    ...
  ],
  "timestamp": "2024-01-15T10:30:00"
}
```

---

## Feature Reference

| Feature | Description | Type | Range |
|---------|-------------|------|-------|
| duration | Connection duration | Float | 0-1000 |
| src_bytes | Bytes sent from source | Float | 0-10000 |
| dst_bytes | Bytes sent to destination | Float | 0-10000 |
| wrong_fragment | Number of wrong fragments | Int | 0-100 |
| urgent | Count of urgent packets | Int | 0-10 |
| hot | Count of "hot" indicators | Int | 0-100 |
| num_failed_logins | Number of failed login attempts | Int | 0-100 |
| count | Number of connections | Int | 1-255 |
| srv_count | Number of server connections | Int | 1-255 |
| same_srv_rate | % of same service connections | Float | 0-1 |
| diff_srv_rate | % of different service connections | Float | 0-1 |
| dst_host_count | Count of destination hosts | Int | 0-255 |
| dst_host_srv_count | Count of destination services | Int | 0-255 |

---

## Attack Types

- **normal**: Benign network traffic
- **dos**: Denial of Service attacks
- **probe**: Network reconnaissance/probing
- **r2l**: Remote-to-Local privilege attacks
- **u2r**: User-to-Root privilege escalation
- **unknown**: Insufficient confidence in classification

---

## Security Status

- **CRITICAL ATTACK**: High anomaly score + high confidence → Action: Block
- **SUSPICIOUS**: Moderate scores → Action: Monitor
- **NORMAL**: Low scores → Action: Allow

---

## Example cURL Commands

### Predict on single event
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

### Get health status
```bash
curl http://localhost:5000/health
```

### Get model info
```bash
curl http://localhost:5000/api/model-info
```

### Get top 6 features
```bash
curl http://localhost:5000/api/explain/6
```

---

## Python Client Example

```python
import requests
import json

API_URL = "http://localhost:5000"

# Single prediction
event = {
    "duration": 10.5,
    "src_bytes": 150,
    "dst_bytes": 120,
    # ... other features
}

response = requests.post(f"{API_URL}/api/predict", json=event)
result = response.json()
print(f"Attack Type: {result['predicted_attack']}")
print(f"Confidence: {result['confidence']}")
print(f"Action: {result['suggested_action']}")
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Missing feature: duration"
}
```

### 503 Service Unavailable
```json
{
  "error": "Model not initialized"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error"
}
```
