from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # MySQL Database settings
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "server_admin"
    MYSQL_PASSWORD: str = "your_password"
    MYSQL_DATABASE: str = "server_monitoring"

    class Config:
        env_file = ".env"


settings = Settings()
