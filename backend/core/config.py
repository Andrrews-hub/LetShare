from urllib.parse import quote
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "LAN Share API"
    ENV: str = "dev"
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000

    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "@LocalHost2020"
    DB_NAME: str = "myshare_db"

    SQLALCHEMY_ECHO: bool = False

    # CORS origins - comma-separated list (allows all common LAN IPs for dev)
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000,http://192.168.29.1:3000,http://192.168.227.1:3000,http://192.168.0.193:3000"
    

    @property
    def DATABASE_URL(self) -> str:
        
        # mysql-connector-python driver
        # URL-encode the password to handle special characters like @, :, etc.
        encoded_password = quote(self.DB_PASSWORD, safe='')
        return (
            f"mysql+mysqlconnector://{self.DB_USER}:{encoded_password}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )


settings = Settings()
