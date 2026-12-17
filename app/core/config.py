from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str | None = None
    llm_provider: str = "openai"
    ocr_language: str = "eng"
    max_pages: int = 5

    model_config = SettingsConfigDict(env_file=".env", env_prefix="DOC_INTEL_")


settings = Settings()
