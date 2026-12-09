from langchain_openai import ChatOpenAI

from app.core.config import settings


if not settings.OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY is missing from the environment")

if not settings.OPENROUTER_MODEL:
    raise RuntimeError("OPENROUTER_MODEL is missing from the environment")


llm = ChatOpenAI(
    model=settings.OPENROUTER_MODEL,
    api_key=settings.OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    max_tokens=settings.OPENROUTER_MAX_TOKENS,
    temperature=0
)
