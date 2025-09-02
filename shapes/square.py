from shapes.shapes import Shape


class Square(Shape):
    """Square shape with a single side length.

    Args:
        side: Length of one side of the square.
    """

    def __init__(self, side: float):
        super().__init__()
        self.side = side

    def area(self) -> float:
        """Return the area of the square (side^2)."""
        return self.side * self.side
