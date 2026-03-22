from pathlib import Path
import re

from fastapi import APIRouter, Depends
from fastapi.responses import Response

from backend.app.dependencies import get_generation_service
from backend.app.schemas.generation import GenerationRequest, GenerationResponse

router = APIRouter(tags=["generation"])


def _safe_filename(topic: str) -> str:
    normalized = re.sub(r"[^A-Za-z0-9_-]+", "_", topic.strip())
    normalized = normalized.strip("_") or "generated_text"
    return f"{normalized[:40]}.txt"


@router.post("/generate", response_model=GenerationResponse)
async def generate(
    payload: GenerationRequest,
    service=Depends(get_generation_service),
) -> GenerationResponse:
    return await service.generate(payload)


@router.post("/generate_file")
async def generate_file(
    payload: GenerationRequest,
    service=Depends(get_generation_service),
) -> Response:
    result = await service.generate(payload)
    filename = _safe_filename(Path(payload.topic).stem)
    headers = {"Content-Disposition": f'attachment; filename="{filename}"'}
    return Response(content=result.generated_text.encode("utf-8"), media_type="text/plain; charset=utf-8", headers=headers)
