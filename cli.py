from argparse import Namespace
from logging import Logger
import os
from utils.custom_argument_parser import CustomArgumentParser
from utils.create_logger import create_logger

from dotenv import load_dotenv

load_dotenv()


class Cli:
    """
    Provides common functionality for command-line parsing and setup.
    """

    def __init__(self, name: str, description: str, epilog: str):
        """
        Initialize the front-end with specific parameters.

        Args:
            name: Name for the logger.
            description: Description for the help text.
            epilog: Example usage for the help text.
        """
        self.name = name
        self.parser = CustomArgumentParser(
            description=description,
            epilog=epilog,
        )
        self.set_up_parser()

    def set_up_parser(self):
        """Set up common command line arguments."""
        self.parser.add_argument(
            "--file",
            required=True,
            help=f"Path to JSON file with shape data.",
        )

    def parse_args(self) -> Namespace:
        """
        Parses the command line arguments using the configured argument parser.

        Returns:
            Namespace: An object containing the parsed command line arguments.
        """
        args = self.parser.parse_args()
        return args

    def setup_environment(self) -> Logger:
        """
        Set up the environment.

        Returns:
            Logger instance.
        """
        log_level = os.getenv("LOG_LEVEL", "INFO")
        logger = create_logger(self.name.lower(), log_level)
        return logger
