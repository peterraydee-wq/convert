import unittest
import sys
import os
import subprocess
import tempfile
from PIL import Image
import io

class TestCLI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_help_command(self):
        result = subprocess.run(
            ["python3", "./convert", "-h"],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("A truly versatile, interactive TUI/CLI File Converter tool", result.stdout)

    def test_json_to_yaml_conversion(self):
        in_path = os.path.join(self.temp_dir.name, "input.json")
        out_path = os.path.join(self.temp_dir.name, "output.yaml")

        with open(in_path, "w") as f:
            f.write('{"key": "value"}')

        result = subprocess.run(
            ["python3", "./convert", in_path, out_path],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertTrue(os.path.exists(out_path))

        with open(out_path, "r") as f:
            data = f.read()
            self.assertIn("key: value", data)

    def test_image_png_to_webp_cli(self):
        in_path = os.path.join(self.temp_dir.name, "input.png")
        out_path = os.path.join(self.temp_dir.name, "output.webp")

        # Create valid input PNG
        img = Image.new("RGBA", (16, 16), color="green")
        img.save(in_path, format="PNG")

        result = subprocess.run(
            ["python3", "./convert", in_path, out_path],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 0)
        self.assertTrue(os.path.exists(out_path))

        # Load and verify format
        with Image.open(out_path) as out_img:
            self.assertEqual(out_img.format, "WEBP")

    def test_invalid_arguments(self):
        result = subprocess.run(
            ["python3", "./convert", "one_arg"],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("Invalid arguments", result.stdout)

    def test_missing_input_file(self):
        result = subprocess.run(
            ["python3", "./convert", "nonexistent.json", "out.yaml"],
            capture_output=True,
            text=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not exist", result.stdout)

if __name__ == "__main__":
    unittest.main()
