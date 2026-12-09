from pydantic_settings import BaseSettings, SettingsConfigDict


class Setting(BaseSettings):
    APP_NAME: str = "AI Resume Builder"

    UPLOAD_DIR: str = "./uploads"
    OUTPUT_DIR : str = "./generated_resume"

    model_config= SettingsConfigDict (
        env_file=".env",
        extra="ignore"
    )


setting=Setting()


