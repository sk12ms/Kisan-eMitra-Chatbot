import logging
import sys

import constants

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
log_formatter = logging.Formatter(
    fmt="%(asctime)s %(levelname)s [%(filename)s] [%(funcName)s] [LOC:%(lineno)d] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

file_handler = logging.FileHandler(constants.LOG_FILE_PATH)
console_handler = logging.StreamHandler(sys.stdout)
file_handler.setFormatter(log_formatter)
console_handler.setFormatter(log_formatter)
logger.addHandler(file_handler)
logger.addHandler(console_handler)
