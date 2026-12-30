from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "smart-meeting-minutes-system"
    database_url: str = "sqlite:///./data/meeting.db"
    funasr_ws_url: str = "ws://127.0.0.1:10095"
    asr_engine: str = "funasr"
    speaker_engine: str = "disabled"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]


settings = Settings()
