import json
from dataclasses import dataclass


@dataclass
class AppConfig:
    """Application configuration management"""
    ollama_api_url: str = "http://localhost:11434/api/generate"
    # Backward compat: `model` if present, else use chat_model
    model: str = ""
    chat_model: str = "gemma2:2b"
    code_model: str = "qwen3:4b"
    theme: str = "dark"
    auto_save: bool = True
    auto_save_interval: int = 300  # seconds
    font_family: str = "Cascadia Code"
    font_size: int = 11
    tab_width: int = 4
    show_whitespace: bool = False
    word_wrap: bool = False
    highlight_current_line: bool = True
    show_line_numbers: bool = True

    @classmethod
    def load_from_file(cls, filepath: str = "config.json") -> "AppConfig":
        """Load configuration from JSON file"""
        try:
            with open(filepath, "r") as f:
                data = json.load(f)
                cfg = cls(**data)
                # If legacy `model` exists but chat_model empty, map it
                if cfg.chat_model == "" and cfg.model:
                    cfg.chat_model = cfg.model
                return cfg
        except (FileNotFoundError, json.JSONDecodeError):
            config = cls()
            config.save_to_file(filepath)
            return config

    def save_to_file(self, filepath: str = "config.json"):
        """Save configuration to JSON file"""
        with open(filepath, "w") as f:
            json.dump(self.__dict__, f, indent=4)


