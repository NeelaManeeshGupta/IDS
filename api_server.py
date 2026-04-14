from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import os
from datetime import datetime
import json

from model import AdaptiveIDS
from data_generator import build_synthetic_dataset

app = Flask(__name__)
CORS(app)

# Global IDS model instance
ids_model = None
MODEL_PATH = "ids_model.pkl"


def initialize_model():
    """Initialize or load the IDS model"""
    global ids_model
    
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            ids_model = pickle.load(f)
        print(f"✅ Model loaded from {MODEL_PATH}")
    else:
        print("🔄 Initializing new IDS model...")
        dataset = build_synthetic_dataset(sample_count=450)
        ids_model = AdaptiveIDS()
        ids_model.fit(dataset, feature_names=[
            "duration", "src_bytes", "dst_bytes", "wrong_fragment", "urgent",
            "hot", "num_failed_logins", "count", "srv_count",
            "same_srv_rate", "diff_srv_rate", "dst_host_count", "dst_host_srv_count"
        ])
        save_model()
        print("✅ Model initialized and saved")


def save_model():
    """Persist the model to disk"""
    global ids_model
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(ids_model, f)


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "Adaptive IDS API",
        "model_trained": ids_model.is_trained,
        "model_updates": ids_model.update_count,
        "timestamp": datetime.now().isoformat()
    }), 200


@app.route('/api/predict', methods=['POST'])
def predict():
    """
    Predict on a single network event
    
    Expected JSON:
    {
        "duration": float,
        "src_bytes": float,
        "dst_bytes": float,
        ...
    }
    """
    if not ids_model or not ids_model.is_trained:
        return jsonify({"error": "Model not initialized"}), 503
    
    try:
        data = request.get_json()
        
        # Build feature vector
        feature_names = [
            "duration", "src_bytes", "dst_bytes", "wrong_fragment", "urgent",
            "hot", "num_failed_logins", "count", "srv_count",
            "same_srv_rate", "diff_srv_rate", "dst_host_count", "dst_host_srv_count"
        ]
        
        import pandas as pd
        df = pd.DataFrame([data])
        
        # Ensure all required features are present
        for fname in feature_names:
            if fname not in df.columns:
                return jsonify({"error": f"Missing feature: {fname}"}), 400
        
        # Make prediction
        result = ids_model.predict(df[feature_names], return_explanations=True)
        
        prediction = result.iloc[0]
        
        return jsonify({
            "predicted_attack": prediction["predicted_attack"],
            "confidence": float(prediction["confidence"]),
            "anomaly_score": float(prediction["anomaly_score"]),
            "security_status": prediction["security_status"],
            "severity_level": prediction["severity_level"],
            "suggested_action": prediction["suggested_action"],
            "explanation": prediction["explanation"],
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/batch-predict', methods=['POST'])
def batch_predict():
    """
    Batch predict on multiple events
    
    Expected JSON:
    {
        "events": [
            {"duration": ..., "src_bytes": ...},
            ...
        ]
    }
    """
    if not ids_model or not ids_model.is_trained:
        return jsonify({"error": "Model not initialized"}), 503
    
    try:
        data = request.get_json()
        events = data.get('events', [])
        
        if not events:
            return jsonify({"error": "No events provided"}), 400
        
        feature_names = [
            "duration", "src_bytes", "dst_bytes", "wrong_fragment", "urgent",
            "hot", "num_failed_logins", "count", "srv_count",
            "same_srv_rate", "diff_srv_rate", "dst_host_count", "dst_host_srv_count"
        ]
        
        import pandas as pd
        df = pd.DataFrame(events)
        
        # Validate all required features
        for fname in feature_names:
            if fname not in df.columns:
                return jsonify({"error": f"Missing feature: {fname}"}), 400
        
        # Make predictions
        results = ids_model.predict(df[feature_names], return_explanations=True)
        
        predictions = []
        for idx, row in results.iterrows():
            predictions.append({
                "event_id": idx,
                "predicted_attack": row["predicted_attack"],
                "confidence": float(row["confidence"]),
                "anomaly_score": float(row["anomaly_score"]),
                "security_status": row["security_status"],
                "severity_level": row["severity_level"],
                "suggested_action": row["suggested_action"],
                "explanation": row["explanation"]
            })
        
        return jsonify({
            "total_events": len(predictions),
            "predictions": predictions,
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/feedback', methods=['POST'])
def feedback():
    """
    Submit feedback to retrain the model
    
    Expected JSON:
    {
        "event": {"duration": ..., "src_bytes": ...},
        "correct_label": "dos"
    }
    """
    if not ids_model or not ids_model.is_trained:
        return jsonify({"error": "Model not initialized"}), 503
    
    try:
        data = request.get_json()
        event = data.get('event', {})
        correct_label = data.get('correct_label', '')
        
        if not correct_label:
            return jsonify({"error": "Missing correct_label"}), 400
        
        feature_names = [
            "duration", "src_bytes", "dst_bytes", "wrong_fragment", "urgent",
            "hot", "num_failed_logins", "count", "srv_count",
            "same_srv_rate", "diff_srv_rate", "dst_host_count", "dst_host_srv_count"
        ]
        
        import pandas as pd
        df = pd.DataFrame([event])
        
        # Validate features
        for fname in feature_names:
            if fname not in df.columns:
                return jsonify({"error": f"Missing feature: {fname}"}), 400
        
        # Add label and update model
        df["attack_type"] = correct_label
        ids_model.update_with_feedback(df[feature_names + ["attack_type"]])
        save_model()
        
        return jsonify({
            "status": "success",
            "message": f"Model updated with feedback: {correct_label}",
            "model_updates": ids_model.update_count,
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/explain/<int:feature_rank>', methods=['GET'])
def explain_features(feature_rank):
    """
    Get top N feature explanations
    
    Example: /api/explain/6 returns top 6 important features
    """
    if not ids_model or not ids_model.is_trained:
        return jsonify({"error": "Model not initialized"}), 503
    
    try:
        feature_rank = min(feature_rank, 13)  # Max 13 features
        top_features = ids_model.explain_top_features(top_n=feature_rank)
        
        features = [{"name": fname, "importance": float(imp)} for fname, imp in top_features]
        
        return jsonify({
            "top_features": features,
            "total_features": len(ids_model.feature_names),
            "timestamp": datetime.now().isoformat()
        }), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 400


@app.route('/api/model-info', methods=['GET'])
def model_info():
    """Get model information and statistics"""
    if not ids_model:
        return jsonify({"error": "Model not initialized"}), 503
    
    return jsonify({
        "is_trained": ids_model.is_trained,
        "update_count": ids_model.update_count,
        "total_features": len(ids_model.feature_names),
        "feature_names": ids_model.feature_names,
        "timestamp": datetime.now().isoformat()
    }), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return jsonify({"error": "Internal server error"}), 500


if __name__ == '__main__':
    initialize_model()
    app.run(host='0.0.0.0', port=5000, debug=True)
