from shapes.shapes import Shape
import math


class Circle(Shape):
    def __init__(self, radius: float):
        super().__init__()  # Initialize base class attributes (type, params)
        self.radius = radius

    def area(self) -> float:
        return math.pi * (self.radius**2)
