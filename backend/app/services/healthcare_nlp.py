import re


SYMPTOM_ALIASES: dict[str, list[str]] = {
    "fever": ["fever", "high temperature", "temperature"],
    "cough": ["cough", "coughing"],
    "fatigue": ["fatigue", "tired", "weakness", "exhausted"],
    "headache": ["headache", "head pain", "migraine"],
    "sore throat": ["sore throat", "throat pain"],
    "shortness of breath": ["shortness of breath", "breathless", "difficulty breathing"],
    "chest pain": ["chest pain", "tight chest"],
    "nausea": ["nausea", "vomiting", "throwing up"],
    "rash": ["rash", "skin spots"],
    "abdominal pain": ["abdominal pain", "stomach pain", "belly pain"],
    "dizziness": ["dizziness", "lightheaded"],
    "increased thirst": ["increased thirst", "very thirsty"],
    "frequent urination": ["frequent urination", "peeing often"],
}


class SymptomNLPService:
    def normalize(self, symptoms_text: str, selected_symptoms: list[str]) -> list[str]:
        text = symptoms_text.lower()
        found = {self._clean(symptom) for symptom in selected_symptoms if symptom.strip()}
        for canonical, aliases in SYMPTOM_ALIASES.items():
            if any(re.search(rf"\b{re.escape(alias)}\b", text) for alias in aliases):
                found.add(canonical)
        return sorted(found)

    def _clean(self, symptom: str) -> str:
        return re.sub(r"\s+", " ", symptom.strip().lower())

