import argparse
import sys


class CustomArgumentParser(argparse.ArgumentParser):
    """
    CustomArgumentParser class extends the argparse.ArgumentParser class.
    It overrides the error method to print the help message and exit with an error code.
    This allows the user to provide invalid arguments and get a helpful error message.
    The error message is printed to stderr instead of stdout.
    The exit code is 1, which indicates an error.

    Args:
        argparse.ArgumentParser: The base class for all argument parsers.
    """

    def error(self, message):
        self.print_help(sys.stderr)
        self.exit(1, f"\n{self.prog}: error: {message}\n")
