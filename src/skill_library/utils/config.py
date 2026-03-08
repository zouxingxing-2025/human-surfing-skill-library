"""
配置管理
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv


@dataclass
class Config:
    project_root: Path = field(default_factory=lambda: Path.cwd())
    
    openai_api_key: str = ""
    openai_api_base: str = "https://api.openai.com/v1"
    model_name: str = "gpt-4"
    
    screenshot_dir: Path = field(default_factory=lambda: Path("screenshots"))
    temp_dir: Path = field(default_factory=lambda: Path("temp"))
    
    default_timeout: float = 30.0
    click_delay: float = 0.1
    type_delay: float = 0.05
    scroll_amount: int = 3
    
    vision_confidence: float = 0.8
    ocr_language: str = "ch_sim+en"
    
    memory_db_path: str = "memory.db"
    vector_db_path: str = "vector_db"
    
    safe_mode: bool = True
    require_confirmation: bool = True
    
    def __post_init__(self):
        if isinstance(self.project_root, str):
            self.project_root = Path(self.project_root)
        if isinstance(self.screenshot_dir, str):
            self.screenshot_dir = Path(self.screenshot_dir)
        if isinstance(self.temp_dir, str):
            self.temp_dir = Path(self.temp_dir)
        
        self.screenshot_dir = self.project_root / self.screenshot_dir
        self.temp_dir = self.project_root / self.temp_dir
    
    @classmethod
    def from_env(cls, project_root: Optional[Path] = None) -> "Config":
        load_dotenv()
        
        root = project_root or Path.cwd()
        
        return cls(
            project_root=root,
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            openai_api_base=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1"),
            model_name=os.getenv("MODEL_NAME", "gpt-4"),
            screenshot_dir=Path(os.getenv("SCREENSHOT_DIR", "screenshots")),
            temp_dir=Path(os.getenv("TEMP_DIR", "temp")),
            default_timeout=float(os.getenv("DEFAULT_TIMEOUT", "30.0")),
            click_delay=float(os.getenv("CLICK_DELAY", "0.1")),
            type_delay=float(os.getenv("TYPE_DELAY", "0.05")),
            scroll_amount=int(os.getenv("SCROLL_AMOUNT", "3")),
            vision_confidence=float(os.getenv("VISION_CONFIDENCE", "0.8")),
            ocr_language=os.getenv("OCR_LANGUAGE", "ch_sim+en"),
            memory_db_path=os.getenv("MEMORY_DB_PATH", "memory.db"),
            vector_db_path=os.getenv("VECTOR_DB_PATH", "vector_db"),
            safe_mode=os.getenv("SAFE_MODE", "true").lower() == "true",
            require_confirmation=os.getenv("REQUIRE_CONFIRMATION", "true").lower() == "true",
        )
    
    def ensure_dirs(self) -> None:
        self.screenshot_dir.mkdir(parents=True, exist_ok=True)
        self.temp_dir.mkdir(parents=True, exist_ok=True)


_config: Optional[Config] = None


def get_config() -> Config:
    global _config
    if _config is None:
        _config = Config.from_env()
    return _config


def set_config(config: Config) -> None:
    global _config
    _config = config
