from typing import List, Optional

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str
    app_name: str
    runtime_provider: str
    runtime_ready: bool
    runtime_url: str
    active_model_profile: str
    warnings: List[str] = Field(default_factory=list)
    detail: Optional[str] = None
