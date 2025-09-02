from shapes.shapes import Shape


class Rectangle(Shape):
    def __init__(self, width: float, height: float):
        super().__init__()  # Initialize base class attributes (type, params)
        self.width = width
        self.height = height

    def area(self) -> float:
        return self.width * self.height
