from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    IG_USERNAME: str
    IG_PASSWORD: str
    IG_SESSION_PATH: str = "session.json"
    TARGET_THREAD_ID: str = ""
    DATABASE_URL: str 
    AMOUNT_TO_ARCHIVE: int

    model_config = SettingsConfigDict(env_file=".env")

settings = Settings()