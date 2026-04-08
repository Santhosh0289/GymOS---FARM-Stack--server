from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    MONGO_URL: str = "mongodb+srv://mohanrajs2828:mohanrajs2828@cluster0.xargq.mongodb.net/?appName=Cluster0"
    DB_NAME: str = "gym_management"
    SECRET_KEY: str = "changeme"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    ADMIN_INVITE_CODE: str = "gymadmin2024"

    class Config:
        env_file = ".env"

settings = Settings()   