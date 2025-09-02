from collections import Counter
import json
from logging import Logger

from utils.shape_utils import load_shapes


def run(file: str, logger: Logger):
    """
    Reads shape data from a JSON file, calculates the total area of all shapes, counts shapes by type, and outputs results to both stdout and a file named 'area.txt'.

    Args:
        file (str): The path to the JSON file containing shape data.
        logger (Logger): Logger instance for logging errors.

    Raises:
        FileNotFoundError: If the specified file does not exist.
        json.JSONDecodeError: If the file content is not valid JSON.
        ValueError: If the shape data is invalid or contains unknown shape types.
        TypeError: If the shape parameters are of incorrect types.

    Returns:
        bool: True if the operation was successful, False otherwise.
    """
    try:
        shapes_data = load_shapes(file, logger)

        # Compute total area and per-type counts
        total_area = 0.0
        counts = Counter()
        for shape in shapes_data:
            total_area += shape.area()
            counts[shape.type] += 1

        # Output to stdout and write to file
        output = f"Total area: {total_area:.1f}"
        print(output)
        if counts:
            counts_str = ", ".join(
                f"{shape_type}: {count}" for shape_type, count in sorted(counts.items())
            )
            print(f"Shape counts: {counts_str}")
        with open("area.txt", "w") as out:
            out.write(f"{total_area:.1f}\n")

        return True

    except FileNotFoundError:
        logger.error(f"Error: The file '{file}' was not found.")
        return False
    except json.JSONDecodeError as e:
        logger.error(f"Error: Failed to parse JSON file '{file}'. {str(e)}")
        return False
    except ValueError as e:
        logger.error(f"Error: {str(e)}")
        return False
    except TypeError as e:
        logger.error(f"Error: {str(e)}")
        return False
