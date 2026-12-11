import logging
from .config import LOG_PATH
from .storage import ensure_paths

def get_logger():
    ensure_paths()
    logger = logging.getLogger("ghostgram")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
        handler.setFormatter(logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        ))
        logger.addHandler(handler)
    return logger

def record(event, username="system", detail=""):
    # Avoid logging passwords or message contents.
    safe_user = str(username).replace("\n", " ")[:40]
    safe_detail = str(detail).replace("\n", " ")[:160]
    get_logger().info("user=%s event=%s detail=%s", safe_user, event, safe_detail)
