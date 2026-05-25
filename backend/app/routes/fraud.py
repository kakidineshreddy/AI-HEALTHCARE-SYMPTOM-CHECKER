from fastapi import APIRouter, Depends, Query, Request, WebSocket
from sqlalchemy.orm import Session

from app.core.rate_limit import rate_limiter
from app.db.session import get_db
from app.schemas.fraud import AnalyticsResponse, FraudPrediction, TransactionIn, TransactionOut
from app.services.fraud_service import FraudService
from app.services.stream_manager import stream_manager


router = APIRouter()
service = FraudService()


@router.get("/transactions", response_model=list[TransactionOut])
def transactions(
    request: Request,
    db: Session = Depends(get_db),
    limit: int = Query(default=50, ge=1, le=200),
    region: str | None = None,
) -> list[TransactionOut]:
    rate_limiter.check(request)
    return service.recent_transactions(db, limit=limit, region=region)


@router.post("/predict", response_model=FraudPrediction)
def predict(payload: TransactionIn, request: Request, db: Session = Depends(get_db)) -> FraudPrediction:
    rate_limiter.check(request)
    return service.predict(db, payload)


@router.get("/analytics", response_model=AnalyticsResponse)
def analytics(request: Request, db: Session = Depends(get_db)) -> AnalyticsResponse:
    rate_limiter.check(request)
    return service.analytics(db)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket) -> None:
    await stream_manager.stream(websocket)

