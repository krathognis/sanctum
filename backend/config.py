from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    ollama_url: str = "http://tower.local:11434"
    ollama_model: str = "llama3.1:8b"
    vault_path: str = "/mnt/Media/Obsidian/Sanctum"
    database_url: str = "postgresql://agents:CHANGE_ME@192.168.1.8:5432/Agents_DB"  # set real password in .env
    foundry_url: str = "http://tower.local:30000"
    active_system: str = "ose"
    # Token budget for AI context injection — keep responses grounded
    ai_max_context_tokens: int = 2048


settings = Settings()
