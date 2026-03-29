import os
from pathlib import Path
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application
    APP_NAME: str = "WebHulk"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Database
    DATABASE_URL: str = "sqlite:///./data/webhulk.db"
    
    # Directories
    BASE_DIR: Path = Path("/app")
    DATA_DIR: Path = BASE_DIR / "data"
    PROJECTS_DIR: Path = DATA_DIR / "projects"
    RESULTS_DIR: Path = DATA_DIR / "results"
    EXPORTS_DIR: Path = DATA_DIR / "exports"
    TOOLS_DIR: Path = BASE_DIR / "tools"
    
    # Tool paths
    SUBFINDER_PATH: str = "/usr/local/bin/subfinder"
    HTTPX_PATH: str = "/usr/local/bin/httpx"
    GAU_PATH: str = "/usr/local/bin/gau"
    WAYBACKURLS_PATH: str = "/usr/local/bin/waybackurls"
    KATANA_PATH: str = "/usr/local/bin/katana"
    HAKRAWLER_PATH: str = "/usr/local/bin/hakrawler"
    GOSPIDER_PATH: str = "/usr/local/bin/gospider"
    DALFOX_PATH: str = "/usr/local/bin/dalfox"
    URO_PATH: str = "/usr/local/bin/uro"
    ANEW_PATH: str = "/usr/local/bin/anew"
    GF_PATH: str = "/usr/local/bin/gf"
    QSREPLACE_PATH: str = "/usr/local/bin/qsreplace"
    
    # Scan settings
    MAX_PARALLEL_TASKS: int = 10
    SCAN_TIMEOUT: int = 7200  # 2 hours
    TOOL_TIMEOUT: int = 3600  # 1 hour per tool
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: Path = DATA_DIR / "webhulk.log"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Create directories if they don't exist
        for dir_path in [self.DATA_DIR, self.PROJECTS_DIR, self.RESULTS_DIR, self.EXPORTS_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)

settings = Settings()
