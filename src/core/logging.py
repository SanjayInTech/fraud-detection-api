import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from src.core.config import get_settings

settings = get_settings()


def setup_logging() -> logging.Logger:
    logger = logging.getLogger("fraud_detection_api")
    logger.setLevel(getattr(logging, settings.log_level))
    
    logger.handlers.clear()
    
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    log_path = Path(settings.log_file)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    
    file_handler = RotatingFileHandler(
        settings.log_file,
        maxBytes=10485760,
        backupCount=5
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


logger = setup_logging()
