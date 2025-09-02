from shapes.shapes import Shape


class Triangle(Shape):
    def __init__(self, base: float, height: float):
        super().__init__()  # Initialize base class attributes (type, params)
        self.base = base
        self.height = height

    def area(self) -> float:
        return 0.5 * self.base * self.height
