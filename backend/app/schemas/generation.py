import re
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator

class OutputFormat(str, Enum):
    plain = "plain"
    markdown = "markdown"


class GenerationRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=300)
    genre: str = Field(..., min_length=2, max_length=100)
    style: str = Field(..., min_length=2, max_length=120)
    tone: str = Field(..., min_length=2, max_length=120)
    audience: str = Field(..., min_length=2, max_length=200)
    language: str = Field(default="ru")
    length: str = Field(default="100 слов", max_length=100)
    keywords: List[str] = Field(default_factory=list)
    constraints: List[str] = Field(default_factory=list)
    prompt_template: str = Field(default="neutral", min_length=2, max_length=300)
    output_format: OutputFormat = Field(default=OutputFormat.plain)
    model_profile: Optional[str] = Field(default=None)
    max_tokens: Optional[int] = Field(default=None, ge=64, le=4096)
    temperature: Optional[float] = Field(default=None, ge=0.0, le=2.0)
    top_p: Optional[float] = Field(default=None, gt=0.0, le=1.0)

    @field_validator("keywords", "constraints", mode="before")
    @classmethod
    def normalize_list(cls, value: Any) -> List[str]:
        if value is None:
            return []
        if isinstance(value, str):
            return [item.strip() for item in re.split(r"[\n,]", value) if item.strip()]
        return [str(item).strip() for item in value if str(item).strip()]

    @field_validator("prompt_template", "genre", "style", "tone", "audience", "language", "length", mode="before")
    @classmethod
    def normalize_text(cls, value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()


class GenerationResponse(BaseModel):
    generated_text: str
    final_prompt: str
    model_name: str
    model_profile: str
    provider: str
    generation_params: Dict[str, Any]
    warnings: List[str] = Field(default_factory=list)


class RuntimeGenerationResult(BaseModel):
    text: str
    provider: str
    raw_response: Dict[str, Any] = Field(default_factory=dict)
