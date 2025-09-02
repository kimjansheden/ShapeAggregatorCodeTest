import sys
import shape_aggregator
from cli import Cli


if __name__ == "__main__":
    cli = Cli(
        "ShapeAggregator",
        "Aggregate areas of shapes from a JSON file.",
        "Example: python main.py --file shapes.json",
    )

    args = cli.parse_args()
    logger = cli.setup_environment()
    success = shape_aggregator.run(args.file, logger)
    sys.exit(0 if success else 1)
