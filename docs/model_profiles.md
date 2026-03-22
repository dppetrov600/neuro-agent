# Model Profiles

Краткая памятка по профилям моделей, поддерживаемым проектом.

| Profile | Модель | Роль | RAM |
| --- | --- | --- | --- |
| `qwen3-4b-q4km` | Qwen3-4B-Instruct GGUF Q4_K_M | основной | около 8 ГБ |
| `qwen3-4b-q5km` | Qwen3-4B-Instruct GGUF Q5_K_M | улучшенное качество | 8+ ГБ |
| `qwen2.5-3b-q4km` | Qwen2.5-3B-Instruct GGUF Q4_K_M | low-memory fallback | 6-8 ГБ |
| `qwen2.5-3b-q5km` | Qwen2.5-3B-Instruct GGUF Q5_K_M | запасной fallback | около 8 ГБ |

Для `llama.cpp` смена профиля означает перезапуск runtime с другой GGUF-моделью.
