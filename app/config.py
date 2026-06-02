import yaml
from pathlib import Path
from typing import List, Dict

CONFIG_PATH = Path(__file__).parent.parent / "config.yaml"


def load_config() -> List[Dict[str, str]]:
    """Load log file definitions from config.yaml."""
    with open(CONFIG_PATH, "r") as f:
        data = yaml.safe_load(f)
    return data.get("log_files", [])
