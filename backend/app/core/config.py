from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Billing Service"
    environment: str = "development"
    database_url: str = "postgresql+psycopg://billing:billing@localhost:54321/billing_service"
    cors_origins: str = "http://localhost:5174,http://127.0.0.1:5174"
    default_provider: str = "deepseek"
    default_model_name: str = "deepseek-v4-pro"
    default_cost_input_per_1k_tokens: str = "0.002000"
    default_cost_output_per_1k_tokens: str = "0.008000"
    default_sale_input_per_1k_tokens: str = "0.010000"
    default_sale_output_per_1k_tokens: str = "0.020000"
    llm_api_base_url: str = "https://api.deepseek.com"
    llm_api_key: str = ""
    llm_provider_model_name: str = ""
    llm_timeout_seconds: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
