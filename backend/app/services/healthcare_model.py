from pathlib import Path

import joblib


CONDITION_RULES: dict[str, dict[str, float]] = {
    "Viral upper respiratory infection": {"fever": 0.24, "cough": 0.26, "sore throat": 0.22, "fatigue": 0.16, "headache": 0.12},
    "Influenza-like illness": {"fever": 0.30, "fatigue": 0.24, "headache": 0.18, "cough": 0.18, "sore throat": 0.10},
    "Possible asthma or bronchospasm": {"shortness of breath": 0.38, "cough": 0.22, "chest pain": 0.18, "fatigue": 0.08},
    "Gastroenteritis": {"nausea": 0.30, "abdominal pain": 0.28, "fever": 0.14, "fatigue": 0.08, "dizziness": 0.08},
    "Possible diabetes symptoms": {"increased thirst": 0.34, "frequent urination": 0.34, "fatigue": 0.16, "dizziness": 0.08},
    "Allergic or dermatologic reaction": {"rash": 0.42, "shortness of breath": 0.10, "dizziness": 0.08},
}

URGENT_SYMPTOMS = {"chest pain", "shortness of breath", "severe headache", "fainting"}


class SymptomModelService:
    def __init__(self) -> None:
        artifact_path = Path(__file__).resolve().parents[1] / "artifacts" / "healthcare_model.joblib"
        self.model_bundle = joblib.load(artifact_path) if artifact_path.exists() else None

    def predict(self, symptoms: list[str], top_k: int = 5) -> list[dict]:
        if self.model_bundle:
            return self._predict_with_artifact(symptoms, top_k)
        return self._predict_with_rules(symptoms, top_k)

    def _predict_with_artifact(self, symptoms: list[str], top_k: int) -> list[dict]:
        vectorizer = self.model_bundle["vectorizer"]
        model = self.model_bundle["model"]
        labels = self.model_bundle["labels"]
        text = " ".join(symptoms)
        probabilities = model.predict_proba(vectorizer.transform([text]))[0]
        ranked = sorted(zip(labels, probabilities), key=lambda item: item[1], reverse=True)[:top_k]
        return [
            {
                "condition": label,
                "confidence": round(float(prob), 3),
                "key_symptoms": symptoms,
                "feature_importance": {symptom: round(1 / max(len(symptoms), 1), 3) for symptom in symptoms},
                "urgency": self._urgency(symptoms),
            }
            for label, prob in ranked
        ]

    def _predict_with_rules(self, symptoms: list[str], top_k: int) -> list[dict]:
        symptom_set = set(symptoms)
        rows = []
        for condition, weights in CONDITION_RULES.items():
            matched = symptom_set.intersection(weights)
            raw_score = sum(weights[symptom] for symptom in matched)
            confidence = min(0.92, 0.08 + raw_score)
            if matched:
                rows.append(
                    {
                        "condition": condition,
                        "confidence": round(confidence, 3),
                        "key_symptoms": sorted(matched),
                        "feature_importance": {symptom: weights[symptom] for symptom in sorted(matched)},
                        "urgency": self._urgency(symptoms),
                    }
                )
        if not rows:
            rows.append(
                {
                    "condition": "Non-specific symptoms",
                    "confidence": 0.21,
                    "key_symptoms": symptoms,
                    "feature_importance": {symptom: 0.1 for symptom in symptoms},
                    "urgency": "routine",
                }
            )
        return sorted(rows, key=lambda row: row["confidence"], reverse=True)[:top_k]

    def _urgency(self, symptoms: list[str]) -> str:
        return "urgent" if URGENT_SYMPTOMS.intersection(symptoms) else "routine"

