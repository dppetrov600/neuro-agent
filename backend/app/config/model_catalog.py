from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class ModelProfile:
    profile: str
    label: str
    provider_model_name: str
    family: str
    quantization: str
    recommended_ram: str
    default_max_tokens: int
    description: str
    is_low_memory: bool = False


MODEL_CATALOG: Dict[str, ModelProfile] = {
    "qwen3-4b-q4km": ModelProfile(
        profile="qwen3-4b-q4km",
        label="Qwen3 4B Instruct GGUF Q4_K_M",
        provider_model_name="qwen3-4b-instruct-q4_k_m",
        family="Qwen3-4B-Instruct",
        quantization="Q4_K_M",
        recommended_ram="~8 GB RAM",
        default_max_tokens=512,
        description="Основной CPU-friendly профиль для дипломной демонстрации.",
    ),
    "qwen3-4b-q5km": ModelProfile(
        profile="qwen3-4b-q5km",
        label="Qwen3 4B Instruct GGUF Q5_K_M",
        provider_model_name="qwen3-4b-instruct-q5_k_m",
        family="Qwen3-4B-Instruct",
        quantization="Q5_K_M",
        recommended_ram="8+ GB RAM",
        default_max_tokens=512,
        description="Более качественная, но менее экономичная альтернатива.",
    ),
    "qwen2.5-3b-q4km": ModelProfile(
        profile="qwen2.5-3b-q4km",
        label="Qwen2.5 3B Instruct GGUF Q4_K_M",
        provider_model_name="qwen2.5-3b-instruct-q4_k_m",
        family="Qwen2.5-3B-Instruct",
        quantization="Q4_K_M",
        recommended_ram="6-8 GB RAM",
        default_max_tokens=384,
        description="Low-memory fallback для слабых CPU/RAM-конфигураций.",
        is_low_memory=True,
    ),
    "qwen2.5-3b-q5km": ModelProfile(
        profile="qwen2.5-3b-q5km",
        label="Qwen2.5 3B Instruct GGUF Q5_K_M",
        provider_model_name="qwen2.5-3b-instruct-q5_k_m",
        family="Qwen2.5-3B-Instruct",
        quantization="Q5_K_M",
        recommended_ram="8 GB RAM",
        default_max_tokens=384,
        description="Чуть качественнее low-memory варианта, но тяжелее по памяти.",
        is_low_memory=True,
    ),
}


def get_model_profile(profile_name: str) -> ModelProfile:
    try:
        return MODEL_CATALOG[profile_name]
    except KeyError as exc:
        available = ", ".join(sorted(MODEL_CATALOG))
        raise ValueError(f"Unknown model profile '{profile_name}'. Available profiles: {available}") from exc



def list_model_profiles() -> List[ModelProfile]:
    return [MODEL_CATALOG[key] for key in sorted(MODEL_CATALOG)]
