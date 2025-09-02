import importlib
import json
from logging import Logger
import pkgutil

from shapes import __path__ as shapes_pkg_path
from shapes.shapes import Shape


def _import_all_shape_modules() -> None:
    """Dynamically import all modules in the `shapes` package.

    Ensures all concrete `Shapes` subclasses are loaded so they appear in
    `Shapes.__subclasses__()` for dynamic discovery.
    """
    package_name = "shapes"
    for _, module_name, is_pkg in pkgutil.iter_modules(shapes_pkg_path):
        if is_pkg:
            continue
        # Skip the abstract base module
        if module_name in {"shapes", "__init__"}:
            continue
        importlib.import_module(f"{package_name}.{module_name}")


def discover_shape_classes() -> dict[str, type[Shape]]:
    """Discover available shape classes dynamically.

    Returns:
        Mapping from lowercase type name (e.g., "circle") to the class.
    """
    # Make sure all shape modules are imported so subclasses are registered
    _import_all_shape_modules()

    classes: dict[str, type[Shape]] = {}

    # Collect direct subclasses of Shapes
    for cls in Shape.__subclasses__():
        classes[cls.__name__.lower()] = cls

    return classes


def load_shapes(file: str, logger: Logger) -> list[Shape]:
    """
    Loads and validates the shapes from a JSON file.
    Args:
        file (str): Path to the JSON file.
        logger (Logger): Logger instance for logging errors.
    Returns:
        List of Shapes instances (Circle, Rectangle, etc.) converted from JSON data.
    """
    # Read and parse the JSON file
    with open(file, "r") as f:
        # First load as raw dictionary data from JSON
        raw_data: list[dict] = json.load(f)

        logger.debug(f"Loaded JSON data: {raw_data}")

        # Ensure JSON root is array
        if not isinstance(raw_data, list):
            raise ValueError("JSON root must be a list of shapes.")

        shape_instances: list[Shape] = []

        for item in raw_data:
            logger.debug(item)
            logger.debug(type(item))

            # Check for missing shape types
            if not isinstance(item, dict) or "type" not in item:
                raise ValueError("Each shape must be an object with a 'type'.")

            # Get the shape type (convert to lowercase for validation)
            shape_type = item["type"].lower()

            # Validate against dynamically discovered shape types
            classes = discover_shape_classes()
            valid_types = set(classes.keys())

            # Check for unknown shape types
            if shape_type not in valid_types:
                raise ValueError(f"Unknown shape type: {item.get('type')}")

            # Create concrete shape instance from JSON data
            shape_class = classes[shape_type]
            shape_instance = _create_shape_instance(shape_class, item, shape_type)
            shape_instances.append(shape_instance)

    return shape_instances


def _create_shape_instance(
    shape_class: type[Shape], item: dict, shape_type: str
) -> Shape:
    """
    Creates a shape instance from JSON data.
    Args:
        shape_class: The shape class to instantiate (Circle, Rectangle, etc.)
        item: Dictionary containing shape data from JSON
    Example:
            ```python
            item = {"type": "circle", "radius": 5}
            shape_instance = _create_shape_instance(Circle, item)
            ```
    Returns:
        Shape instance with type and params populated
    """
    # Extract and validate parameters (all items except "type")
    # Check that parameters are numeric (int or float)
    params = {}
    for k, v in item.items():
        if k == "type":
            continue
        if not isinstance(v, (int, float)):
            raise ValueError(
                f"Parameter '{k}' for shape type '{shape_type}' must be a number."
            )
        params[k] = v

    # Create instance based on shape type
    # Each shape class should accept its specific parameters
    try:
        shape_instance = shape_class(**params)
        # Populate the type and params attributes from JSON data
        shape_instance.type = shape_type
        shape_instance.params = params
        return shape_instance
    except TypeError as e:
        raise TypeError(
            f"Invalid parameters for {shape_class.__name__}: {params}. Error: {e}"
        )
