from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding='utf-8')

    SECRET_KEY: str = 'jhjdfbgjbdsfjghbjksdfhgjkdsfg'
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60*24
    ALGORITHM: str = 'HS256'

    DATABASE_URL: str = 'sqlite:///./todo.db'

settings = Settings()

