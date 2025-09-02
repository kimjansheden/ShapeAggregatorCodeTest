import json
from math import pi
import os
from pathlib import Path
import subprocess
import sys
from shapes.rectangle import Rectangle
from shapes.triangle import Triangle
from shapes.circle import Circle
import shape_aggregator
import pytest
import tempfile
from unittest.mock import Mock


class TestJsonHandling:
    def setup_method(self):
        # Create a fresh mock logger for each test method
        self.mock_logger = Mock()

    def call_method(
        self, json_content: str, create_temp_file: bool = True, should_fail: bool = True
    ) -> str:
        """Helper method to call shape_aggregator.run with given JSON content.

        Args:
            json_content (str): The JSON content to write to a temporary file.
            create_temp_file (bool): Whether to create a temporary file. Defaults to True.
            should_fail (bool): Whether the call is expected to fail. Defaults to True.

        Returns:
            The error message logged by the mock logger, if any.
        """
        if not create_temp_file:
            shape_aggregator.run("non_existent_file.json", self.mock_logger)
        else:
            # Create a temporary file with the above JSON content
            with tempfile.NamedTemporaryFile(mode="w+") as temp_file:
                temp_file.write(json_content)

                # We flush because on some systems the file may not be written to disk until closed
                temp_file.flush()

                # Call the function with the path to the temporary file
                shape_aggregator.run(temp_file.name, self.mock_logger)

        if should_fail:
            # Verify that the logger.error method was called exactly once
            self.mock_logger.error.assert_called_once()

            # Extract the actual error message that was logged
            call_args = self.mock_logger.error.call_args[0][0]

            return call_args
        else:
            # Verify that logger.error was not called
            self.mock_logger.error.assert_not_called()
            return ""

    def call_cli(
        self,
        json_content: str,
        missing_file_path: bool = False,
        wrong_file_path: bool = False,
    ):
        """
        Helper method to execute the main.py CLI script with specified JSON content and file path conditions.

        Args:
            json_content (str): The JSON content to write to a temporary file.
            missing_file_path (bool, optional): If True, runs the script without providing
                a file path argument. Defaults to False.
            wrong_file_path (bool, optional): If True, runs the script with a non-existent
                file path. Defaults to False.

        Returns:
            tuple[subprocess.CompletedProcess, str]: A tuple containing:
                - The subprocess result with stdout, stderr, and return code
                - The content of the generated area.txt file (empty string if file
                  doesn't exist due to error conditions)
        """
        script = Path(__file__).resolve().parents[1] / "main.py"

        with tempfile.TemporaryDirectory() as workdir:
            with tempfile.NamedTemporaryFile(mode="w+", delete=False) as temp_file:
                temp_file.write(json_content)
                temp_file.flush()

                if missing_file_path:
                    args = [sys.executable, str(script)]
                elif wrong_file_path:
                    args = [
                        sys.executable,
                        str(script),
                        "--file",
                        "non_existent_file.json",
                    ]
                else:
                    args = [sys.executable, str(script), "--file", temp_file.name]
                result = subprocess.run(
                    args,
                    cwd=workdir,
                    capture_output=True,
                    text=True,
                )

                if wrong_file_path or missing_file_path:
                    file_content = ""
                else:
                    with open(os.path.join(workdir, "area.txt")) as f:
                        file_content = f.read().strip()

        return result, file_content

    def test_correct_cli_arguments_should_pass(self):
        # Create valid JSON content with one circle and one rectangle
        valid_json = json.dumps(
            [
                {"type": "circle", "radius": 5},
                {"type": "rectangle", "width": 4, "height": 6},
            ]
        )
        result, file_content = self.call_cli(valid_json)
        assert result.returncode == 0, result.stderr
        expected = pi * 5**2 + 4 * 6
        assert f"Total area: {expected:.1f}" in result.stdout
        assert file_content == f"{expected:.1f}"

    def test_missing_cli_arguments_should_fail(self):
        result, _ = self.call_cli("", missing_file_path=True)
        assert result.returncode != 0
        assert "the following arguments are required: --file" in result.stderr

    def test_wrong_cli_file_path_should_fail(self):
        result, _ = self.call_cli("", wrong_file_path=True)
        assert "was not found" in result.stderr

    def test_missing_file_should_fail(self):
        # Call the function with a non-existent file path
        # This should not raise an exception but handle it internally
        call_args = self.call_method("", create_temp_file=False)

        assert "was not found" in call_args

    def test_malformed_json_should_fail(self):
        invalid_json = "{'invalid_json': 'foo"
        call_args = self.call_method(invalid_json)
        assert "Failed to parse JSON" in call_args

    def test_unknown_shape_type_should_fail(self):
        # Create JSON content with an unknown shape type
        json_with_unknown_shape = json.dumps(
            [
                {"type": "circle", "radius": 5},
                {"type": "unknown_shape", "foo": 10},
            ]
        )

        call_args = self.call_method(json_with_unknown_shape)

        assert "Unknown shape type" in call_args

    def test_non_list_json_root_should_fail(self):
        # Create JSON content where the root is not a list
        json_with_non_list_root = json.dumps(
            {
                "type": "circle",
                "radius": 5,
            }
        )

        call_args = self.call_method(json_with_non_list_root)

        assert "JSON root must be a list of shapes" in call_args

    def test_shape_missing_type_should_fail(self):
        # Create JSON content where a shape is missing the 'type' field
        json_with_missing_type = json.dumps(
            [
                {"radius": 5},
                {"type": "rectangle", "width": 4, "height": 6},
            ]
        )

        call_args = self.call_method(json_with_missing_type)

        assert "Each shape must be an object with a 'type'" in call_args

    def test_more_than_one_of_each_shape_type_should_pass_with_correct_count(self):
        # Create JSON content with multiple shapes of the same type
        json_with_multiple_shapes = json.dumps(
            [
                {"type": "circle", "radius": 5},
                {"type": "circle", "radius": 10},
                {"type": "rectangle", "width": 4, "height": 6},
                {"type": "rectangle", "width": 2, "height": 3},
            ]
        )

        result, file_content = self.call_cli(json_with_multiple_shapes)
        assert result.returncode == 0, result.stderr

        expected_total = pi * 5**2 + pi * 10**2 + 4 * 6 + 2 * 3
        assert f"Total area: {expected_total:.1f}" in result.stdout
        assert file_content == f"{expected_total:.1f}"

        # Check that the counts line is present and correct
        prefix = "Shape counts: "
        counts_line = next(
            (line for line in result.stdout.splitlines() if line.startswith(prefix)),
            "",
        )
        assert counts_line, f"No counts line in stdout:\n{result.stdout}"

        counts_str = counts_line[
            len(prefix) :
        ].strip()  # e.g. "circle: 2, rectangle: 2, triangle: 1"
        parts = [p.strip() for p in counts_str.split(",")]
        counts = {k: int(v) for k, v in (part.split(": ") for part in parts)}

        assert counts == {"circle": 2, "rectangle": 2}

    def test_upper_case_shape_type_should_pass(self):
        # Create JSON content with uppercase shape type
        json_with_uppercase_type = json.dumps(
            [
                {"type": "CIRCLE", "radius": 5},
                {"type": "RECTANGLE", "width": 4, "height": 6},
            ]
        )

        # This should not raise an exception
        self.call_method(json_with_uppercase_type, should_fail=False)

    def test_missing_parameters_for_shape_should_fail(self):
        # Create JSON content with a shape missing required parameters
        json_with_missing_params = json.dumps(
            [
                {"type": "circle"},  # Missing radius
                {"type": "rectangle", "width": 4, "height": 6},
            ]
        )

        call_args = self.call_method(json_with_missing_params)

        assert "Invalid parameters for Circle" in call_args

    def test_shape_type_not_normalized_should_fail(self):
        # Create a Shapes instance with non-normalized type
        with pytest.raises(ValueError, match="must be lower-case normalized"):
            shape_instance = Circle(5)
            shape_instance.type = "CIRCLE"

    def test_wrong_parameter_type_should_fail(self):
        # Create JSON content with a shape having wrong parameter type
        json_with_wrong_param_type = json.dumps(
            [
                {"type": "circle", "radius": "five"},  # radius should be a number
                {"type": "rectangle", "width": 4, "height": 6},
            ]
        )

        call_args = self.call_method(json_with_wrong_param_type)

        assert "must be a number" in call_args

    def test_wrong_parameter_value_should_fail(self):
        # Create JSON content with a shape having invalid parameter value
        json_with_invalid_param_value = json.dumps(
            [
                {
                    "type": "circle",
                    "width": 4,
                    "height": 6,
                },  # circle should not have width/height
            ]
        )

        call_args = self.call_method(json_with_invalid_param_value)

        assert "Invalid parameters for Circle" in call_args

    def test_all_shape_area_calculations_should_pass(self):
        # Test area calculations for all shapes
        circle = Circle(5)
        assert abs(circle.area() - (pi * 5**2)) < 1e-6

        rectangle = Rectangle(4, 6)
        assert rectangle.area() == 24

        triangle = Triangle(4, 6)
        assert triangle.area() == 12

        # Test all shapes together using the real app
        valid_json = json.dumps(
            [
                {"type": "circle", "radius": 5},
                {"type": "rectangle", "width": 4, "height": 6},
                {"type": "triangle", "base": 4, "height": 6},
            ]
        )
        result, file_content = self.call_cli(valid_json)
        assert result.returncode == 0, result.stderr
        expected = pi * 5**2 + 4 * 6 + 0.5 * 4 * 6
        assert f"Total area: {expected:.1f}" in result.stdout
        assert file_content == f"{expected:.1f}"
