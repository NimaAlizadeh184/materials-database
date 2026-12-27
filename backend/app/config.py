from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://matbase:matbase@db:5432/matbase"
    anthropic_api_key: str = ""
    debug: bool = False
    allowed_origins: str = ""  # extra websites allowed to call this API, comma-separated
    chat_daily_limit_per_visitor: int = 15
    chat_daily_limit_total: int = 50

    class Config:
        env_file = ".env"

    @property
    def cors_origins(self) -> list[str]:
        extra = [o.strip().rstrip("/") for o in self.allowed_origins.split(",") if o.strip()]
        return ["https://matbase-ai.vercel.app", "http://localhost:3000", *extra]


settings = Settings()
