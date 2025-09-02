from logging import Logger
import logging
import os


def create_logger(name: str, log_level: str) -> Logger:
    """
    Create a logger object with the specified name.

    Args:
        name (str): The name of the logger.
        log_level (str): The logging level (e.g., "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL").

    Returns:
        Logger: The logger object.
    """
    # Create a logger object
    logger = logging.getLogger(name)

    # Make sure logs dir exists
    logs_dir = "logs"
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)

    # Set up the logger to log both to file and console
    logger.setLevel(log_level)
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    file_handler = logging.FileHandler(os.path.join(logs_dir, f"{name}.log"))
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger
