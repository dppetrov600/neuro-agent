from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.config.settings import get_settings
from backend.app.routers.generate import router as generate_router
from backend.app.routers.health import router as health_router
from backend.app.routers.models import router as models_router
from backend.app.utils.errors import AppError

settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="CPU-first AI agent for local text generation via llama.cpp.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router)
app.include_router(models_router)
app.include_router(generate_router)


@app.exception_handler(AppError)
async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.get("/")
async def root() -> dict[str, str]:
    return {"message": "Neuro Agent backend is running"}
