#!/usr/bin/env python3
import sys
import os
import csv
import json
import yaml
import toml
import markdown
from fpdf import FPDF
from fpdf.enums import XPos, YPos
from PIL import Image
import io

# Format definition categories and definitions.
# Inspired by p2r3/convert's versatility, we define our supported converter functions.

def convert_json_to_yaml(content: str) -> str:
    data = json.loads(content)
    return yaml.dump(data, sort_keys=False)

def convert_yaml_to_json(content: str) -> str:
    data = yaml.safe_load(content)
    return json.dumps(data, indent=2)

def convert_json_to_toml(content: str) -> str:
    data = json.loads(content)
    return toml.dumps(data)

def convert_toml_to_json(content: str) -> str:
    data = toml.loads(content)
    return json.dumps(data, indent=2)

def convert_yaml_to_toml(content: str) -> str:
    data = yaml.safe_load(content)
    return toml.dumps(data)

def convert_toml_to_yaml(content: str) -> str:
    data = toml.loads(content)
    return yaml.dump(data, sort_keys=False)

def convert_csv_to_json(content: str) -> str:
    reader = csv.DictReader(content.splitlines())
    data = list(reader)
    return json.dumps(data, indent=2)

def convert_json_to_csv(content: str) -> str:
    data = json.loads(content)
    if not isinstance(data, list):
        raise ValueError("JSON must be a list of objects to convert to CSV")
    if not data:
        return ""
    output = io.StringIO()
    headers = data[0].keys()
    writer = csv.DictWriter(output, fieldnames=headers)
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()

def convert_csv_to_yaml(content: str) -> str:
    reader = csv.DictReader(content.splitlines())
    data = list(reader)
    return yaml.dump(data, sort_keys=False)

def convert_yaml_to_csv(content: str) -> str:
    data = yaml.safe_load(content)
    if not isinstance(data, list):
        raise ValueError("YAML must be a list of objects to convert to CSV")
    if not data:
        return ""
    output = io.StringIO()
    headers = data[0].keys()
    writer = csv.DictWriter(output, fieldnames=headers)
    writer.writeheader()
    writer.writerows(data)
    return output.getvalue()

def convert_markdown_to_html(content: str) -> str:
    # Use full_html wrapper to make it a valid complete document
    html_body = markdown.markdown(content)
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Converted Document</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            line-height: 1.6;
            max-width: 800px;
            margin: 40px auto;
            padding: 0 20px;
            color: #333;
        }}
        pre {{
            background: #f4f4f4;
            padding: 10px;
            border-radius: 5px;
            overflow-x: auto;
        }}
        code {{
            font-family: Courier, monospace;
            background: #f4f4f4;
            padding: 2px 4px;
            border-radius: 3px;
        }}
    </style>
</head>
<body>
{html_body}
</body>
</html>"""

def convert_txt_to_pdf(content: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=11)

    # We should handle multi-line text nicely
    for line in content.splitlines():
        # fpdf2 expects latin-1 or we can use standard characters, or encode them
        # Let's clean up characters not in latin-1 to avoid fpdf errors
        cleaned_line = line.encode('latin-1', 'replace').decode('latin-1')
        pdf.cell(0, 8, text=cleaned_line, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    return bytes(pdf.output())

# Image conversions
# Supports conversions between PNG, JPEG, WEBP, GIF, BMP, TIFF
def convert_image(content_bytes: bytes, out_ext: str) -> bytes:
    # Open image from bytes
    in_io = io.BytesIO(content_bytes)
    img = Image.open(in_io)

    # Handle transparent channel if saving to formats that do not support transparency (like JPEG)
    out_format = out_ext.upper()
    if out_format in ("JPG", "JPEG"):
        out_format = "JPEG"
        if img.mode in ("RGBA", "LA", "P"):
            img = img.convert("RGB")

    out_io = io.BytesIO()
    img.save(out_io, format=out_format)
    return out_io.getvalue()

# High-level route selection based on file extensions.
# Accepts both str content or bytes content.
# Returns (converted_content_str_or_bytes, is_binary_flag)
def perform_conversion(input_path: str, output_path: str, content) -> tuple:
    _, in_ext = os.path.splitext(input_path.lower())
    _, out_ext = os.path.splitext(output_path.lower())

    in_ext = in_ext.lstrip('.')
    out_ext = out_ext.lstrip('.')

    if not in_ext or not out_ext:
        raise ValueError("Both input and output file paths must have extensions.")

    pair = (in_ext, out_ext)

    # Detect if image conversion
    image_extensions = {"png", "jpg", "jpeg", "webp", "gif", "bmp", "tiff", "tga"}
    if in_ext in image_extensions and out_ext in image_extensions:
        # Expect content to be bytes or convertible to bytes
        content_bytes = content if isinstance(content, bytes) else content.encode('utf-8', errors='ignore')
        return convert_image(content_bytes, out_ext), True

    # Standard text conversions expect string content
    content_str = content.decode('utf-8', errors='ignore') if isinstance(content, bytes) else content

    if pair == ("json", "yaml") or pair == ("json", "yml"):
        return convert_json_to_yaml(content_str), False
    elif (pair == ("yaml", "json") or pair == ("yml", "json")):
        return convert_yaml_to_json(content_str), False
    elif pair == ("json", "toml"):
        return convert_json_to_toml(content_str), False
    elif pair == ("toml", "json"):
        return convert_toml_to_json(content_str), False
    elif (pair == ("yaml", "toml") or pair == ("yml", "toml")):
        return convert_yaml_to_toml(content_str), False
    elif pair == ("toml", "yaml") or pair == ("toml", "yml"):
        return convert_toml_to_yaml(content_str), False
    elif pair == ("csv", "json"):
        return convert_csv_to_json(content_str), False
    elif pair == ("json", "csv"):
        return convert_json_to_csv(content_str), False
    elif pair == ("csv", "yaml") or pair == ("csv", "yml"):
        return convert_csv_to_yaml(content_str), False
    elif (pair == ("yaml", "csv") or pair == ("yml", "csv")):
        return convert_yaml_to_csv(content_str), False
    elif (pair == ("md", "html") or pair == ("markdown", "html")):
        return convert_markdown_to_html(content_str), False
    elif (pair == ("txt", "pdf") or pair == ("md", "pdf") or pair == ("markdown", "pdf") or pair == ("json", "pdf") or pair == ("yaml", "pdf") or pair == ("yml", "pdf")):
        return convert_txt_to_pdf(content_str), True
    else:
        # Fallback/Universal attempt: if they convert text to txt, we just return the text!
        if out_ext == "txt":
            return content_str, False
        # If output is html and input is txt, wrap it in pre/html
        elif out_ext == "html" and in_ext == "txt":
            import html
            safe_content = html.escape(content_str)
            html_content = f"<!DOCTYPE html><html><body><pre>{safe_content}</pre></body></html>"
            return html_content, False
        else:
            raise ValueError(f"Unsupported conversion format pairing: {in_ext} -> {out_ext}")
