from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    oracle_user: str
    oracle_password: str
    oracle_dsn: str
    oracle_wallet_dir: str

    app_env: str = "development"
    api_secret_key: str = "changeme"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
