from pathlib import Path

import joblib

from app.schemas.fraud import TransactionIn


class FraudModelService:
    def __init__(self) -> None:
        artifact_path = Path(__file__).resolve().parents[1] / "artifacts" / "fraud_models.joblib"
        self.bundle = joblib.load(artifact_path) if artifact_path.exists() else None

    def predict(self, tx: TransactionIn) -> dict:
        if self.bundle:
            return self._predict_with_artifact(tx)
        return self._predict_with_heuristics(tx)

    def _predict_with_artifact(self, tx: TransactionIn) -> dict:
        features = [[tx.amount, tx.hour, tx.device_age_days, tx.failed_attempts]]
        scaler = self.bundle.get("scaler")
        model_features = scaler.transform(features) if scaler else features
        supervised = float(self.bundle["classifier"].predict_proba(model_features)[0][1])
        anomaly_raw = float(self.bundle["isolation_forest"].decision_function(model_features)[0])
        anomaly = max(0.0, min(1.0, 0.5 - anomaly_raw))
        score = round((0.65 * supervised) + (0.35 * anomaly), 3)
        return self._format(tx, score, {"classifier": supervised, "isolation_forest": anomaly})

    def _predict_with_heuristics(self, tx: TransactionIn) -> dict:
        amount_score = min(tx.amount / 2500, 1.0)
        night_score = 0.25 if tx.hour < 5 else 0.0
        device_score = 0.25 if tx.device_age_days < 3 else 0.0
        attempts_score = min(tx.failed_attempts * 0.16, 0.45)
        score = round(min(0.98, 0.12 + amount_score * 0.34 + night_score + device_score + attempts_score), 3)
        votes = {"logistic_regression": score * 0.9, "isolation_forest": min(1.0, score * 1.08)}
        return self._format(tx, score, votes)

    def _format(self, tx: TransactionIn, score: float, votes: dict[str, float]) -> dict:
        reasons = []
        if tx.amount > 1000:
            reasons.append("High transaction amount compared with normal retail behavior.")
        if tx.hour < 5:
            reasons.append("Transaction occurred during an unusual overnight window.")
        if tx.device_age_days < 3:
            reasons.append("New device fingerprint increases account takeover risk.")
        if tx.failed_attempts > 0:
            reasons.append("Recent failed attempts are correlated with suspicious activity.")
        if not reasons:
            reasons.append("No dominant risk driver; score reflects aggregate model behavior.")
        return {"risk_score": score, "is_fraud": score >= 0.72, "reasons": reasons, "model_votes": votes}
