from typing import List

from pydantic import BaseModel


class ModelProfileResponse(BaseModel):
    profile: str
    label: str
    family: str
    quantization: str
    provider_model_name: str
    recommended_ram: str
    description: str
    default_max_tokens: int
    requires_runtime_restart: bool
    is_default: bool
    is_active: bool
    is_low_memory: bool


class ModelsListResponse(BaseModel):
    provider: str
    active_model_profile: str
    default_model_profile: str
    items: List[ModelProfileResponse]
