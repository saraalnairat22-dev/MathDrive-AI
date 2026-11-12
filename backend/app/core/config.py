from pydantic_settings import BaseSettings
class Settings(BaseSettings):
    APP_NAME: str = "MathDrive AI"
    VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api"
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    CAMERA_INDEX: int = 0
    class Config:
        env_file = ".env"
settings = Settings()
