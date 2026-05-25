import random
import uuid
from datetime import datetime, timezone

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.models.db import Transaction
from app.schemas.fraud import AnalyticsResponse, FraudPrediction, TransactionIn, TransactionOut
from app.services.fraud_model import FraudModelService


REGIONS = ["North America", "Europe", "APAC", "Latin America", "Middle East"]
MERCHANTS = ["CloudCart", "MetroFuel", "SwiftTravel", "GameVault", "UrbanMart", "QuickPay"]


class FraudService:
    def __init__(self) -> None:
        self.model = FraudModelService()

    def predict(self, db: Session, tx: TransactionIn) -> FraudPrediction:
        transaction_id = tx.transaction_id or f"tx_{uuid.uuid4().hex[:12]}"
        result = self.model.predict(tx)
        db_tx = Transaction(
            transaction_id=transaction_id,
            user_id=tx.user_id,
            region=tx.region,
            amount=tx.amount,
            merchant=tx.merchant,
            risk_score=result["risk_score"],
            is_fraud=result["is_fraud"],
        )
        db.add(db_tx)
        db.commit()
        return FraudPrediction(transaction_id=transaction_id, **result)

    def recent_transactions(self, db: Session, limit: int = 50, region: str | None = None) -> list[TransactionOut]:
        query = db.query(Transaction)
        if region:
            query = query.filter(Transaction.region == region)
        rows = query.order_by(desc(Transaction.created_at)).limit(limit).all()
        return [TransactionOut.model_validate(row, from_attributes=True) for row in rows]

    def analytics(self, db: Session) -> AnalyticsResponse:
        rows = db.query(Transaction).order_by(Transaction.created_at.asc()).all()
        total = len(rows)
        fraud = sum(1 for row in rows if row.is_fraud)
        by_region: dict[str, int] = {}
        for row in rows:
            by_region[row.region] = by_region.get(row.region, 0) + (1 if row.is_fraud else 0)
        trend = [
            {"time": row.created_at.strftime("%H:%M:%S"), "risk": row.risk_score, "amount": row.amount}
            for row in rows[-30:]
        ]
        return AnalyticsResponse(
            total_transactions=total,
            fraud_count=fraud,
            fraud_rate=round(fraud / total, 3) if total else 0,
            average_risk=round(sum(row.risk_score for row in rows) / total, 3) if total else 0,
            by_region=by_region,
            risk_trend=trend,
        )

    def simulated_transaction(self) -> TransactionIn:
        is_risky = random.random() < 0.18
        return TransactionIn(
            user_id=f"user_{random.randint(1000, 9999)}",
            region=random.choice(REGIONS),
            amount=round(random.uniform(1200, 4600) if is_risky else random.uniform(8, 480), 2),
            merchant=random.choice(MERCHANTS),
            hour=random.randint(0, 4) if is_risky else random.randint(6, 23),
            device_age_days=random.randint(0, 2) if is_risky else random.randint(10, 800),
            failed_attempts=random.randint(1, 5) if is_risky else random.randint(0, 1),
        )

