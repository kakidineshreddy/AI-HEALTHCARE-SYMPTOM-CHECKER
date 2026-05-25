from fastapi import APIRouter, Depends, Request

from app.core.rate_limit import rate_limiter
from app.schemas.healthcare import FollowupRequest, FollowupResponse, SymptomPredictRequest, SymptomPredictResponse
from app.services.healthcare_service import HealthcareService


router = APIRouter()
service = HealthcareService()


@router.post("/predict", response_model=SymptomPredictResponse)
def predict(payload: SymptomPredictRequest, request: Request) -> SymptomPredictResponse:
    rate_limiter.check(request)
    return service.predict(payload)


@router.post("/followup", response_model=FollowupResponse)
def followup(payload: FollowupRequest, request: Request) -> FollowupResponse:
    rate_limiter.check(request)
    return service.followup(payload)


@router.get("/conditions")
def conditions() -> dict[str, object]:
    return {"conditions": service.conditions(), "symptom_options": service.symptom_options()}

