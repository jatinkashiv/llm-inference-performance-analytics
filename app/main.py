
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routes.models import router as models_router
from app.routes.performance import router as performance_router

from app.services.analytics import load_processed_data


@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Loading benchmark dataset...")

    # Load processed data once during application startup
    app.state.df = load_processed_data()

    print("Benchmark dataset loaded successfully!")

    yield

    print("Shutting down API...")


app = FastAPI(
    title="LLM Inference Performance Analytics",
    description=(
        "An API platform for analysing "
        "LLM inference benchmark performance."
    ),
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {
        "message": "LLM Inference Performance Analytics API",
        "status": "running",
        "docs": "/docs"
    }


app.include_router(models_router)
app.include_router(performance_router)
