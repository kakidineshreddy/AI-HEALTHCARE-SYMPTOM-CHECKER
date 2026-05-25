from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.errors import register_exception_handlers
from app.core.logging import configure_logging
from app.db.session import Base, engine
from app.routes import auth, fraud, healthcare


configure_logging()
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Responsible healthcare suggestions and real-time fraud detection APIs.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(healthcare.router, prefix="/api/healthcare", tags=["healthcare"])
app.include_router(fraud.router, prefix="/api/fraud", tags=["fraud"])


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}

