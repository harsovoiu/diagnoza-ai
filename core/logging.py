import logging
import os

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "diagnoza.log")

_logger = None

def get_logger(name: str = "diagnoza") -> logging.Logger:
    global _logger
    if _logger is not None:
        return _logger.getChild(name)

    os.makedirs(LOG_DIR, exist_ok=True)

    _logger = logging.getLogger("diagnoza")
    _logger.setLevel(logging.DEBUG)

    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))

    sh = logging.StreamHandler()
    sh.setLevel(logging.WARNING)
    sh.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(message)s"))

    _logger.addHandler(fh)
    _logger.addHandler(sh)

    return _logger.getChild(name)
