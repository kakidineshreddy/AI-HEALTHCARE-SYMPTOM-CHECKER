from pydantic import BaseModel, Field


DISCLAIMER = "This is not medical advice. Consult a professional."


class SymptomPredictRequest(BaseModel):
    symptoms_text: str = Field(default="", max_length=2000)
    selected_symptoms: list[str] = Field(default_factory=list)
    age: int | None = Field(default=None, ge=0, le=120)
    sex: str | None = Field(default=None, max_length=40)


class ConditionPrediction(BaseModel):
    condition: str
    confidence: float
    explanation: str
    key_symptoms: list[str]
    feature_importance: dict[str, float]
    urgency: str


class SymptomPredictResponse(BaseModel):
    predictions: list[ConditionPrediction]
    follow_up_questions: list[str]
    when_to_see_doctor: list[str]
    disclaimer: str = DISCLAIMER


class FollowupRequest(BaseModel):
    symptoms: list[str]
    current_condition_candidates: list[str] = Field(default_factory=list)
    answer_history: dict[str, str] = Field(default_factory=dict)


class FollowupResponse(BaseModel):
    questions: list[str]
    rationale: str
    disclaimer: str = DISCLAIMER

