import unittest
import os
import tempfile
from converters import perform_conversion
from PIL import Image
import io

class TestConverters(unittest.TestCase):
    def test_json_to_yaml(self):
        json_data = '{"name": "Alice", "age": 30, "skills": ["Python", "Rust"]}'
        result, is_bin = perform_conversion("test.json", "test.yaml", json_data)
        self.assertFalse(is_bin)
        self.assertIn("name: Alice", result)
        self.assertIn("age: 30", result)

    def test_yaml_to_json(self):
        yaml_data = "name: Bob\nage: 25\n"
        result, is_bin = perform_conversion("test.yaml", "test.json", yaml_data)
        self.assertFalse(is_bin)
        self.assertIn('"name": "Bob"', result)

    def test_toml_to_json(self):
        toml_data = 'title = "TOML Example"\n[owner]\nname = "Tom"'
        result, is_bin = perform_conversion("test.toml", "test.json", toml_data)
        self.assertFalse(is_bin)
        self.assertIn('"title": "TOML Example"', result)

    def test_csv_to_json(self):
        csv_data = "name,role\nAlice,Admin\nBob,User\n"
        result, is_bin = perform_conversion("test.csv", "test.json", csv_data)
        self.assertFalse(is_bin)
        self.assertIn('"name": "Alice"', result)

    def test_markdown_to_html(self):
        md_data = "# Hello World\nThis is a **bold** test."
        result, is_bin = perform_conversion("test.md", "test.html", md_data)
        self.assertFalse(is_bin)
        self.assertIn("<h1>Hello World</h1>", result)
        self.assertIn("<strong>bold</strong>", result)

    def test_txt_to_pdf(self):
        txt_data = "Hello PDF\nThis is a line of text."
        result, is_bin = perform_conversion("test.txt", "test.pdf", txt_data)
        self.assertTrue(is_bin)
        self.assertTrue(isinstance(result, bytes))
        self.assertTrue(result.startswith(b"%PDF"))

    def test_image_png_to_jpeg(self):
        # Generate dummy 10x10 PNG image bytes
        img = Image.new("RGBA", (10, 10), color="blue")
        png_io = io.BytesIO()
        img.save(png_io, format="PNG")
        png_bytes = png_io.getvalue()

        result_bytes, is_bin = perform_conversion("image.png", "image.jpeg", png_bytes)
        self.assertTrue(is_bin)
        self.assertTrue(isinstance(result_bytes, bytes))

        # Verify it can be loaded as JPEG
        out_img = Image.open(io.BytesIO(result_bytes))
        self.assertEqual(out_img.format, "JPEG")

    def test_image_bmp_to_webp(self):
        img = Image.new("RGB", (10, 10), color="red")
        bmp_io = io.BytesIO()
        img.save(bmp_io, format="BMP")
        bmp_bytes = bmp_io.getvalue()

        result_bytes, is_bin = perform_conversion("img.bmp", "img.webp", bmp_bytes)
        self.assertTrue(is_bin)

        out_img = Image.open(io.BytesIO(result_bytes))
        self.assertEqual(out_img.format, "WEBP")

if __name__ == "__main__":
    unittest.main()
