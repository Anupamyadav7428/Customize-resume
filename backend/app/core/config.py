from pydantic_settings import BaseSetting, SettingConfigDict


class Setting(BaseSetting):
    APP_NAME: str = "AI Resume Builder"

    UPLOAD_DIR: str = "./uploads"
    OUTPUT_DIR : str = "./generated_resume"

    model_config= SettingConfigDict (
        env_file=".env",
        extra="ignore"
    )


setting=Setting()


