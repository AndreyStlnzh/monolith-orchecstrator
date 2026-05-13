from pydantic_settings import BaseSettings, SettingsConfigDict

WAITING_TIME = 10

class Settings(BaseSettings):
    DEBUG: bool = False

    HOST: str
    PORT: int
    CASHIER_URL: str
    
    POSTGRESQL_DB_NAME: str
    POSTGRESQL_USER: str
    POSTGRESQL_PASSWORD: str
    POSTGRESQL_HOST: str
    POSTGRESQL_PORT: int

    MINIO_BACK_URL: str
    MINIO_ROOT_USER: str
    MINIO_ROOT_PASSWORD: str
    MINIO_BUCKET: str


    model_config = SettingsConfigDict(
        env_file=".env"
    )

    def get_minio_client_settings(self):
        return {
            "endpoint": self.MINIO_BACK_URL,
            "access_key": self.MINIO_ROOT_USER,
            "secret_key": self.MINIO_ROOT_PASSWORD,
            "secure": False,
        }
    
settings = Settings()
