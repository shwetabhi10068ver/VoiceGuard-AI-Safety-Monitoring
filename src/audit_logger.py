
import logging

from pathlib import Path
from logging.handlers import RotatingFileHandler


# Create logs directory in the project root
LOG_DIR = (
    Path(__file__).resolve().parent.parent
    / "logs"
)

LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "voiceguard.log"


# Create application logger
logger = logging.getLogger("voiceguard")

logger.setLevel(logging.INFO)

# Prevent duplicate output through the root logger
logger.propagate = False


# Avoid adding duplicate handlers
if not logger.handlers:

    handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=1_000_000,
        backupCount=3,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(message)s"
    )

    handler.setFormatter(formatter)

    logger.addHandler(handler)
