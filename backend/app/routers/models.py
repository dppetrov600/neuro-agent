from fastapi import APIRouter, Depends

from backend.app.dependencies import get_generation_service
from backend.app.schemas.models import ModelsListResponse

router = APIRouter(tags=["models"])


@router.get("/models", response_model=ModelsListResponse)
def get_models(service=Depends(get_generation_service)) -> ModelsListResponse:
    return service.list_models()
