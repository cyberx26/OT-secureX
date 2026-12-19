# ai_engine/ids_model.py
# Isolation Forest - Anomaly Detection Engine

import numpy as np
import pandas as pd
import joblib
import os
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_MODELS_DIR = os.path.join(PROJECT_DIR, "ai_engine", "saved_models")

class IDSModel:
    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.4,   # ~40% of data is attack
            random_state=42
        )
        self.scaler = StandardScaler()
        self.is_trained = False
        self.feature_columns = [
            "request_count",
            "packet_size",
            "login_attempts",
            "file_entropy",
            "duration_sec"
        ]

    def train(self, df: pd.DataFrame):
        """Train the IDS model on network traffic data"""
        print("🔄 Training IDS Model...")

        # Select only numeric features
        X = df[self.feature_columns]

        # Scale features
        X_scaled = self.scaler.fit_transform(X)

        # Train Isolation Forest
        self.model.fit(X_scaled)
        self.is_trained = True

        print("✅ IDS Model trained successfully!")
        return self

    def predict(self, data: dict):
        """
        Predict if traffic is normal or suspicious
        Input: dict with feature values
        Output: dict with prediction result
        """
        if not self.is_trained:
            self.load()

        # Convert input to DataFrame
        df = pd.DataFrame([data])

        # Fill missing features with 0
        for col in self.feature_columns:
            if col not in df.columns:
                df[col] = 0

        X = df[self.feature_columns]
        X_scaled = self.scaler.transform(X)

        # Predict: -1 = anomaly, 1 = normal
        prediction = self.model.predict(X_scaled)[0]
        score = self.model.decision_function(X_scaled)[0]

        # Convert to readable result
        is_anomaly = bool(prediction == -1)
        risk_score = int((1 - (score + 0.5)) * 100)
        risk_score = max(0, min(100, risk_score))  # clamp 0-100

        result = {
            "status": "suspicious" if is_anomaly else "normal",
            "is_anomaly": is_anomaly,
            "risk_score": risk_score,
            "raw_score": round(float(score), 4)
        }

        return result

    def save(self, path=DEFAULT_MODELS_DIR):
        """Save trained model to disk"""
        os.makedirs(path, exist_ok=True)
        joblib.dump(self.model, os.path.join(path, "ids_model.pkl"))
        joblib.dump(self.scaler, os.path.join(path, "ids_scaler.pkl"))
        print(f"💾 IDS Model saved to {path}")

    def load(self, path=DEFAULT_MODELS_DIR):
        """Load trained model from disk"""
        self.model = joblib.load(os.path.join(path, "ids_model.pkl"))
        self.scaler = joblib.load(os.path.join(path, "ids_scaler.pkl"))
        self.is_trained = True
        print("📂 IDS Model loaded from disk")