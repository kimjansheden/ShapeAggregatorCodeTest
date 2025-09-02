# Shape Aggregator

## Quickstart

1. Create and activate a virtual environment (optional but recommended):

```bash
python -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the program with a JSON file:

```bash
python main.py --file shapes.json
```

## Example Output

Given an input file containing multiple shapes, the program prints the total area and per-shape counts and writes the total area to `area.txt`:

```
Total area: 111.5
Shape counts: circle: 1, rectangle: 1, square: 1, triangle: 1
```

## Extensibility

To add a new shape, create a new class in `shapes/` that subclasses `Shapes` and name the type according to the class name. The system discovers new shapes dynamically.

Example: `shapes/square.py`

```python
from shapes.shapes import Shapes


class Square(Shapes):
    def __init__(self, side: float):
        super().__init__()
        self.side = side

    def area(self) -> float:
        return self.side * self.side
```

Use it in JSON as:

```json
{ "type": "square", "side": 5 }
```
