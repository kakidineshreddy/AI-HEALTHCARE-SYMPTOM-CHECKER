import asyncio
import json
from datetime import datetime, timezone

from fastapi import WebSocket

from app.db.session import SessionLocal
from app.services.fraud_service import FraudService


class StreamManager:
    def __init__(self) -> None:
        self.connections: set[WebSocket] = set()
        self.service = FraudService()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self.connections.discard(websocket)

    async def stream(self, websocket: WebSocket) -> None:
        await self.connect(websocket)
        try:
            while True:
                await asyncio.sleep(1.5)
                with SessionLocal() as db:
                    tx = self.service.simulated_transaction()
                    prediction = self.service.predict(db, tx)
                    payload = {
                        "transaction": tx.model_dump(),
                        "prediction": prediction.model_dump(),
                        "created_at": datetime.now(timezone.utc).isoformat(),
                    }
                await websocket.send_text(json.dumps(payload))
        finally:
            self.disconnect(websocket)


stream_manager = StreamManager()
