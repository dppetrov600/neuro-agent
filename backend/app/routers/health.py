from fastapi import APIRouter, Depends

from backend.app.dependencies import get_generation_service
from backend.app.schemas.health import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
async def health(service=Depends(get_generation_service)) -> HealthResponse:
    return await service.health()
