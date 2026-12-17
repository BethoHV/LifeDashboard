from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configurações lidas de variáveis de ambiente ou do arquivo .env."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./lifedashboard.db"
    # Em dev o Vite faz proxy de /api, então o CORS só importa para acessos diretos.
    cors_origins: list[str] = ["http://localhost:5173"]


settings = Settings()
