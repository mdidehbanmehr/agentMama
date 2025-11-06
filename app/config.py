from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/products_db",
        description="PostgreSQL connection string.",
    )
    product_feed_url: str = Field(
        default="https://hefitness.se/csv/",
        description="Remote CSV feed with product data.",
    )
    openai_api_key: SecretStr | None = Field(
        default=None, description="OpenAI API key for LangChain."
    )
    openai_model: str = Field(
        default="gpt-5-nano",
        description="Model name for title generation.",
    )
    openai_reasoning_effort: str = Field(
        default="minimal",
        description="Reasoning effort level for compatible OpenAI models.",
    )


settings = Settings()
