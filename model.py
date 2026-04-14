import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.linear_model import SGDClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder

CLASS_LABELS = ["normal", "dos", "probe", "r2l", "u2r"]


class AdaptiveIDS:
    def __init__(self, random_state: int = 42):
        self.scaler = StandardScaler()
        self.classifier = SGDClassifier(loss="log_loss", max_iter=1000, tol=1e-3, random_state=random_state)
        self.anomaly_detector = IsolationForest(contamination=0.15, random_state=random_state)
        self.encoder = LabelEncoder().fit(CLASS_LABELS)
        self.is_trained = False
        self.replay_memory = []
        self.feature_names = []
        self.feature_baseline = {}
        self.update_count = 0

    def fit(self, df: pd.DataFrame, feature_names=None):
        self.feature_names = feature_names or [c for c in df.columns if c not in ["attack_type", "binary_label"]]
        x = df[self.feature_names].values
        y = self.encoder.transform(df["attack_type"].values)

        # Calculate baseline statistics for explainability
        self.feature_baseline = {fname: {"mean": x[:, i].mean(), "std": x[:, i].std()} 
                                 for i, fname in enumerate(self.feature_names)}

        x_scaled = self.scaler.fit_transform(x)
        self.classifier.partial_fit(x_scaled, y, classes=np.arange(len(self.encoder.classes_)))
        self.anomaly_detector.fit(x_scaled)
        self.is_trained = True
        self.replay_memory = df.copy().to_dict("records")
        return self

    def predict(self, df: pd.DataFrame, return_explanations: bool = False) -> pd.DataFrame:
        if not self.is_trained:
            raise RuntimeError("Model must be trained before prediction.")
        
        x = df[self.feature_names].values
        x_scaled = self.scaler.transform(x)
        proba = self.classifier.predict_proba(x_scaled)
        predicted_idx = np.argmax(proba, axis=1)
        anomaly_score = -self.anomaly_detector.score_samples(x_scaled)
        attack_pred = self.encoder.inverse_transform(predicted_idx)
        confidence = np.max(proba, axis=1)

        results = df.copy()
        # Unknown attack detection: if confidence < 0.6, mark as unknown
        results["predicted_attack"] = ["unknown" if conf < 0.6 else pred 
                                       for conf, pred in zip(confidence, attack_pred)]
        results["confidence"] = confidence
        results["anomaly_score"] = anomaly_score
        results["is_anomalous"] = anomaly_score > np.percentile(anomaly_score, 70)
        
        # Security decision layer
        results["security_status"] = results.apply(self._compute_security_status, axis=1)
        results["severity_level"] = results.apply(self._compute_severity_level, axis=1)
        results["suggested_action"] = results.apply(self._compute_suggested_action, axis=1)
        
        # Per-prediction explanations
        if return_explanations:
            results["explanation"] = [self._explain_prediction(x[i], prediction, confidence[i]) 
                                     for i, prediction in enumerate(results["predicted_attack"])]
        
        return results

    def _compute_security_status(self, row):
        """Determine security status based on anomaly score and confidence"""
        if row["anomaly_score"] > 0.7 and row["confidence"] > 0.8:
            return "CRITICAL ATTACK"
        elif row["anomaly_score"] > 0.5 or row["confidence"] > 0.65:
            return "SUSPICIOUS"
        else:
            return "NORMAL"

    def _compute_severity_level(self, row):
        """Determine severity level"""
        status = row["security_status"]
        if status == "CRITICAL ATTACK":
            return "High"
        elif status == "SUSPICIOUS":
            return "Medium"
        else:
            return "Low"

    def _compute_suggested_action(self, row):
        """Suggest action based on security status"""
        status = row["security_status"]
        if status == "CRITICAL ATTACK":
            return "Block"
        elif status == "SUSPICIOUS":
            return "Monitor"
        else:
            return "Allow"

    def _explain_prediction(self, features_array, prediction, confidence, top_n=3):
        """Generate per-prediction explanation"""
        if prediction == "unknown":
            return "Unknown threat detected. Insufficient confidence in classification."
        
        if not hasattr(self, 'feature_baseline') or not self.feature_baseline:
            return f"Predicted as {prediction} with {confidence:.2f} confidence."
        
        # Calculate deviation from baseline for each feature
        deviations = []
        for i, fname in enumerate(self.feature_names):
            baseline = self.feature_baseline.get(fname, {})
            mean = baseline.get("mean", features_array[i])
            std = baseline.get("std", 1)
            if std == 0:
                std = 1
            deviation = abs((features_array[i] - mean) / std) if std > 0 else 0
            deviations.append((fname, deviation, features_array[i]))
        
        # Sort by deviation and get top N
        top_features = sorted(deviations, key=lambda x: x[1], reverse=True)[:top_n]
        
        explanation = f"Predicted as {prediction} ({confidence:.2f} confidence). "
        feature_contributions = []
        for fname, deviation, value in top_features:
            if deviation > 0.5:
                feature_contributions.append(f"High {fname} ({value:.2f})")
        
        if feature_contributions:
            explanation += "Key factors: " + ", ".join(feature_contributions)
        else:
            explanation += "Normal feature patterns."
        
        return explanation

    def explain_prediction_detailed(self, df: pd.DataFrame, row_idx: int = 0, top_n: int = 3):
        """Detailed explanation of a specific prediction"""
        if not self.is_trained:
            return {}
        
        x = df[self.feature_names].values
        features = x[row_idx] if len(x.shape) > 1 else x
        
        deviations = []
        for i, fname in enumerate(self.feature_names):
            baseline = self.feature_baseline.get(fname, {})
            mean = baseline.get("mean", features[i])
            std = baseline.get("std", 1)
            if std == 0:
                std = 1
            deviation = abs((features[i] - mean) / std) if std > 0 else 0
            deviations.append({
                "feature": fname,
                "value": float(features[i]),
                "baseline_mean": float(mean),
                "deviation": float(deviation)
            })
        
        top_features = sorted(deviations, key=lambda x: x["deviation"], reverse=True)[:top_n]
        return top_features

    def update_with_feedback(self, df: pd.DataFrame):
        if not self.is_trained:
            raise RuntimeError("Model must be trained before feedback updates.")

        features = df[self.feature_names].values
        labels = self.encoder.transform(df["attack_type"].values)
        scaled = self.scaler.transform(features)
        self.classifier.partial_fit(scaled, labels)
        self.replay_memory.extend(df.copy().to_dict("records"))
        self.update_count += 1

        if len(self.replay_memory) > 200:
            self._refresh_anomaly_detector()

        return self

    def _refresh_anomaly_detector(self):
        replay_df = pd.DataFrame(self.replay_memory)
        x = replay_df[self.feature_names].values
        x_scaled = self.scaler.fit_transform(x)
        self.anomaly_detector = IsolationForest(contamination=0.15, random_state=42)
        self.anomaly_detector.fit(x_scaled)
        self.is_trained = True

    def explain_top_features(self, top_n=6):
        if not self.is_trained:
            return []

        coefs = np.abs(self.classifier.coef_).mean(axis=0)
        indices = np.argsort(coefs)[::-1][:top_n]
        return [(self.feature_names[i], float(coefs[i])) for i in indices]

    def get_attack_confidence(self, df: pd.DataFrame):
        if not self.is_trained:
            raise RuntimeError("Model must be trained before prediction.")
        return self.predict(df)
