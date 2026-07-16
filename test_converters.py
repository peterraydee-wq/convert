import unittest
import os
import tempfile
from converters import perform_conversion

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

if __name__ == "__main__":
    unittest.main()
