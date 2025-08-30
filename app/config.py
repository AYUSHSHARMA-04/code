
from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    google_api_key: Optional[str] = None
    upload_dir: str = "/tmp/sessions"
    max_file_size: int = 50 * 1024 * 1024  # 50MB
    allowed_extensions: str = ".docx,.pdf,.doc"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.google_api_key:
            self.google_api_key = os.getenv("GOOGLE_API_KEY")
    
    def get_allowed_extensions(self) -> list:
        """Get allowed extensions as a list"""
        return [ext.strip() for ext in self.allowed_extensions.split(",")]

settings = Settings()
