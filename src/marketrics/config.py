import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DB_USER: str = os.getenv("DB_USER")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD")
    DB_HOST: str = os.getenv("DB_HOST")
    DB_PORT: str = os.getenv("DB_PORT")
    DB_NAME: str = os.getenv("DB_NAME")

    DOLT_HOST: str = os.environ["DOLT_HOST"]
    DOLT_PORT: int = int(os.environ["DOLT_PORT"])
    DOLT_USER: str = os.environ["DOLT_USER"]
    DOLT_PASSWORD: str = os.environ["DOLT_PASSWORD"]
    DOLT_CONNECT_TIMEOUT: int = int(os.environ["DOLT_CONNECT_TIMEOUT"])
    DOLT_READ_TIMEOUT: int = int(os.environ["DOLT_READ_TIMEOUT"])
    DOLT_WRITE_TIMEOUT: int = int(os.environ["DOLT_WRITE_TIMEOUT"])

    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

settings = Settings()
