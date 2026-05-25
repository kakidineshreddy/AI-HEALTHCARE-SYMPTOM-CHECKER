from app.schemas.healthcare import (
    ConditionPrediction,
    FollowupRequest,
    FollowupResponse,
    SymptomPredictRequest,
    SymptomPredictResponse,
)
from app.services.healthcare_model import CONDITION_RULES
from app.services.healthcare_nlp import SYMPTOM_ALIASES, SymptomNLPService
from app.services.llm_explainer import LLMExplanationService


class HealthcareService:
    def __init__(self) -> None:
        from app.services.healthcare_model import SymptomModelService

        self.nlp = SymptomNLPService()
        self.model = SymptomModelService()
        self.explainer = LLMExplanationService()

    def predict(self, request: SymptomPredictRequest) -> SymptomPredictResponse:
        symptoms = self.nlp.normalize(request.symptoms_text, request.selected_symptoms)
        predictions = []
        for row in self.model.predict(symptoms):
            predictions.append(
                ConditionPrediction(
                    condition=row["condition"],
                    confidence=row["confidence"],
                    explanation=self.explainer.explain_condition(row["condition"], row["key_symptoms"], row["confidence"]),
                    key_symptoms=row["key_symptoms"],
                    feature_importance=row["feature_importance"],
                    urgency=row["urgency"],
                )
            )
        return SymptomPredictResponse(
            predictions=predictions,
            follow_up_questions=self._followup_questions(symptoms, [p.condition for p in predictions]),
            when_to_see_doctor=self._doctor_guidance(symptoms),
        )

    def followup(self, request: FollowupRequest) -> FollowupResponse:
        return FollowupResponse(
            questions=self._followup_questions(request.symptoms, request.current_condition_candidates),
            rationale=self.explainer.followup_rationale(request.current_condition_candidates),
        )

    def conditions(self) -> list[dict[str, object]]:
        return [
            {"name": condition, "associated_symptoms": sorted(weights.keys())}
            for condition, weights in CONDITION_RULES.items()
        ]

    def symptom_options(self) -> list[str]:
        return sorted(SYMPTOM_ALIASES.keys())

    def _followup_questions(self, symptoms: list[str], candidates: list[str]) -> list[str]:
        questions = ["How long have these symptoms been present?", "Are symptoms getting worse, improving, or staying the same?"]
        if "fever" in symptoms:
            questions.append("What is the highest measured temperature and did it respond to medication?")
        if "shortness of breath" in symptoms or "chest pain" in symptoms:
            questions.append("Is breathing difficult at rest or is chest pain severe or spreading?")
        if "rash" in symptoms:
            questions.append("Is the rash spreading quickly or associated with swelling of lips, face, or throat?")
        if not candidates:
            questions.append("Are there any new medications, travel, exposures, or chronic conditions?")
        return questions[:5]

    def _doctor_guidance(self, symptoms: list[str]) -> list[str]:
        guidance = [
            "Seek professional care if symptoms are severe, persistent, unusual, or concerning.",
            "Use emergency services for severe chest pain, severe breathing difficulty, fainting, confusion, or signs of stroke.",
        ]
        if "fever" in symptoms:
            guidance.append("Contact a clinician for high fever, fever lasting more than three days, or fever in high-risk patients.")
        if "shortness of breath" in symptoms or "chest pain" in symptoms:
            guidance.append("Shortness of breath or chest pain should be assessed urgently, especially if sudden or severe.")
        return guidance

