import os
import json
import logging
import hashlib
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Project root is one level up from scripts/
PROJECT_ROOT = Path(__file__).parent.parent
OUTPUTS_DIR = PROJECT_ROOT / "outputs" / "accounts"
LOGS_DIR = PROJECT_ROOT / "logs"
TASKS_FILE = PROJECT_ROOT / "tasks.json"


def setup_logging():
    """Configure logging to both console and file."""
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LOGS_DIR / "pipeline.log"

    # Create formatter
    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # File handler
    file_handler = logging.FileHandler(log_file, mode="a")
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.setLevel(logging.INFO)

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Avoid duplicate handlers if called multiple times
    if not root_logger.handlers:
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)

    return root_logger


def generate_account_id(company_name):
    """Generate a clean account ID from company name."""
    clean = company_name.lower().strip()
    clean = clean.replace("&", "and")
    clean = "".join(c if c.isalnum() or c == " " else "" for c in clean)
    clean = "_".join(clean.split())

    if not clean:
        # Fallback: hash-based ID
        clean = "account_" + hashlib.md5(
            company_name.encode()
        ).hexdigest()[:8]

    return clean


def get_account_dir(account_id, version="v1"):
    """Get or create account output directory."""
    account_dir = OUTPUTS_DIR / account_id / version
    account_dir.mkdir(parents=True, exist_ok=True)
    return account_dir


def save_json(data, filepath):
    """Save dict as formatted JSON."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    logging.getLogger(__name__).debug(f"Saved JSON: {filepath}")


def load_json(filepath):
    """Load JSON file to dict."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def save_text(text, filepath):
    """Save text to file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)
    logging.getLogger(__name__).debug(f"Saved text: {filepath}")


def load_text(filepath):
    """Load text file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()


def timestamp_now():
    """Return current UTC timestamp as ISO string."""
    return datetime.now(timezone.utc).isoformat()


def find_audio_file(input_dir):
    """Find first audio file (.m4a, .mp3, .wav) in directory."""
    for ext in [".m4a", ".mp3", ".wav", ".mp4"]:
        files = list(input_dir.glob(f"*{ext}"))
        if files:
            return files[0]
    return None


def find_chat_file(input_dir):
    """Find chat.txt in directory."""
    chat = input_dir / "chat.txt"
    return chat if chat.exists() else None