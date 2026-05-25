from app.schemas.healthcare import DISCLAIMER


class LLMExplanationService:
    """LLM-ready explanation layer.

    In production, call a provider here with strict medical-safety instructions.
    The deterministic fallback keeps demos safe and testable when no API key exists.
    """

    def explain_condition(self, condition: str, key_symptoms: list[str], confidence: float) -> str:
        symptoms = ", ".join(key_symptoms) if key_symptoms else "the symptoms provided"
        return (
            f"{condition} is included because it is commonly associated with {symptoms}. "
            f"The confidence score ({confidence:.0%}) reflects pattern similarity, not a diagnosis. {DISCLAIMER}"
        )

    def followup_rationale(self, conditions: list[str]) -> str:
        if conditions:
            return "Questions focus on severity, duration, red-flag symptoms, and details that separate the leading possibilities."
        return "Questions focus on clarifying symptom pattern, severity, and whether urgent care may be needed."

