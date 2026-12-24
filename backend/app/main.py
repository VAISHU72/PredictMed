
import logging
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.datasets import router as datasets_router
from app.api.auth import router as auth_router
from app.api.agents import router as agents_router
from app.api.admin_imports import router as admin_imports_router
from app.api.admin_operations import router as admin_operations_router
from app.api.ai_transparency import router as ai_transparency_router
from app.api.assistant import router as assistant_router
from app.api.data_sources import router as data_sources_router, synchronization_loop
from app.api.health import router as health_router
from app.api.patients import router as patients_router
from app.api.predictions import router as predictions_router
from app.api.workspace import router as workspace_router
from app.services.research_prediction import ResearchPredictionService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("predictmed")


@asynccontextmanager
async def lifespan(application: FastAPI):
    service = ResearchPredictionService()
    try:
        service.initialize()
    except Exception:
        logger.exception("Research prediction service could not be initialized")
        service = None
    application.state.research_prediction_service = service
    scheduler_task = asyncio.create_task(synchronization_loop())
    try:
        yield
    finally:
        scheduler_task.cancel()
        try:
            await scheduler_task
        except asyncio.CancelledError:
            pass

app = FastAPI(
    title="PredictMed API",
    description=(
        "PredictMed API. Research predictions are limited to verified synthetic fixtures "
        "and are not clinically validated."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["system"])
async def root() -> dict[str, str]:
    logger.info("Root endpoint requested")
    return {
        "project": "PredictMed",
        "message": "Backend is running",
        "version": "1.0.0",
    }


app.include_router(health_router, prefix="/api/v1")
app.include_router(auth_router, prefix="/api/v1")
app.include_router(agents_router, prefix="/api/v1")
app.include_router(admin_imports_router, prefix="/api/v1")
app.include_router(admin_operations_router, prefix="/api/v1")
app.include_router(ai_transparency_router, prefix="/api/v1")
app.include_router(assistant_router, prefix="/api/v1")
app.include_router(data_sources_router, prefix="/api/v1")
app.include_router(datasets_router, prefix="/api/v1")
app.include_router(patients_router, prefix="/api/v1")
app.include_router(predictions_router, prefix="/api/v1")
app.include_router(workspace_router, prefix="/api/v1")
