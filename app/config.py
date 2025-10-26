from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Manages all application settings and environment variables.
    Reads from the .env file in the project root.
    """
    DATABASE_URL: str
    REDIS_URL: str
    
    model_config = SettingsConfigDict(env_file=".env")

# Create a single, global instance of the settings
settings = Settings()
