from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://governance:governance@localhost:5432/governance"
    pipefy_api_url: str = "https://api.pipefy.com/graphql"
    pipefy_token: str = ""
    llm_api_key: str = ""
    llm_model: str = "gemini-2.0-flash"
    api_key: str = ""
    log_level: str = "INFO"

    model_config = {"env_prefix": "GOV_"}


settings = Settings()
