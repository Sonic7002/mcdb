import json
from pathlib import Path

from platformdirs import user_config_path

APP_NAME = "mcdb"

CONFIG_DIR = user_config_path(APP_NAME)
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG = {
    "database": {
        "url": "sqlite:///./minecraft.db"
    }
}


def initialize_config() -> dict:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    if not CONFIG_FILE.exists():
        CONFIG_FILE.write_text(
            json.dumps(DEFAULT_CONFIG, indent=4),
            encoding="utf-8"
        )

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_config_path() -> Path:
    return CONFIG_FILE
