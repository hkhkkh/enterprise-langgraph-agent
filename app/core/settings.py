from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache

class Settings(BaseSettings):
    """
    应用配置类。
    使用 pydantic-settings 进行环境变量管理，提供类型安全和默认值。
    """
    APP_NAME: str = "LangGraph Enterprise Agent"
    DEBUG: bool = True
    
    # LLM Configuration
    DEEPSEEK_API_KEY: str
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    MODEL_NAME: str = "deepseek-chat"
    
    # App Settings
    THREAD_ID: str = "default_thread"
    
    # Database Settings
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "root"
    DB_NAME: str = "company_db"
    
    # Reporting
    REPORT_DIR: str = "reports"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

@lru_cache
def get_settings():
    """获取缓存的设置实例，避免重复读取 .env 文件"""
    return Settings()
