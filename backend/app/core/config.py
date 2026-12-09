from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "AI Resume Builder"

    UPLOAD_DIR: str = "./uploads"
    OUTPUT_DIR: str = "./generated_resume"

    OPENROUTER_API_KEY: str | None = None
    OPENROUTER_MODEL: str | None = None
    # Keep the reserved completion budget modest to reduce OpenRouter's
    # maximum-cost preflight requirement. Override in .env when necessary.
    OPENROUTER_MAX_TOKENS: int = 2048

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
