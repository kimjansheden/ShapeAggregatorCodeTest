from abc import ABC, abstractmethod


class Shape(ABC):
    def __init__(self):
        """
        Initialize a new Shape instance.

        This constructor sets up the basic structure for a shape object with empty type and parameters that will be populated when loading shape data from JSON.

        Attributes:
            _type (str): The type of the shape (e.g., "circle", "rectangle").
            _params (dict[str, int | float]): Dictionary containing shape-specific parameters.
        """
        # These will be set when loading from JSON
        self._type: str = ""
        self._params: dict[str, int | float] = {}

    @property
    def type(self) -> str:
        """Returns the shape type."""
        return self._type

    @type.setter
    def type(self, value: str):
        """
        Sets the type of the shape, ensuring it is stored in lowercase and without leading or trailing whitespace.

        Args:
            value (str): The type of the shape to set. Must be a lowercase, whitespace-trimmed string.

        Raises:
            ValueError: If the provided value is not already normalized (i.e., not lowercase or contains extra whitespace).
        """
        # Ensure type is always stored in lowercase without whitespace
        # We should never get to a failure here if JSON input is validated correctly at load time
        normalized = str(value).strip().casefold()
        if value != normalized:
            raise ValueError("Shape type must be lower-case normalized")
        self._type = value

    @property
    def params(self) -> dict[str, int | float]:
        """Return the raw parameter mapping originating from JSON input."""
        return self._params

    @params.setter
    def params(self, value: dict[str, int | float]):
        """Set the raw parameter mapping for this shape."""
        self._params = value

    @abstractmethod
    def area(self) -> float:
        """
        Calculate the area of the shape.

        Returns:
            float: The area of the shape.

        Raises:
            NotImplementedError: If the method is not implemented by a subclass.
        """
        raise NotImplementedError("Subclasses must implement this method")
