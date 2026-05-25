from datetime import datetime

from pydantic import BaseModel, Field


class TransactionIn(BaseModel):
    transaction_id: str | None = None
    user_id: str
    region: str
    amount: float = Field(gt=0)
    merchant: str
    hour: int = Field(ge=0, le=23)
    device_age_days: int = Field(ge=0)
    failed_attempts: int = Field(ge=0)


class FraudPrediction(BaseModel):
    transaction_id: str
    risk_score: float
    is_fraud: bool
    reasons: list[str]
    model_votes: dict[str, float]


class TransactionOut(BaseModel):
    transaction_id: str
    user_id: str
    region: str
    amount: float
    merchant: str
    risk_score: float
    is_fraud: bool
    created_at: datetime


class AnalyticsResponse(BaseModel):
    total_transactions: int
    fraud_count: int
    fraud_rate: float
    average_risk: float
    by_region: dict[str, int]
    risk_trend: list[dict[str, float | str]]

