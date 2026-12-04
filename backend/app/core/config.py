"""Configuración central (DEC-01 monolito modular, DOC-04)."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de datos: por defecto PostgreSQL (stack DOC-04); los tests la sobrescriben con SQLite.
    database_url: str = "postgresql+psycopg2://concilia:concilia@db:5432/concilia_ph"

    # Seguridad (RNF-003, JWT). En producción debe venir del entorno, nunca del código.
    secret_key: str = "cambie-esta-clave-en-produccion-concilia-ph"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 8  # jornada laboral

    # CORS para el frontend
    frontend_origin: str = "http://localhost:5173"

    app_name: str = "CONCILIA PH API"
    api_version: str = "0.1.0"


settings = Settings()
