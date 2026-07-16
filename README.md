# convert 🔄

```
                            __ 
 _______  ___ _  _____ ____/ /_
/ __/ _ \/ _ \ |/ / -_) __/ __/
\__/\___/_//_/___/\__/_/  \__/ 
```

**convert** is a truly versatile, universal terminal-based File Converter TUI and CLI tool. Inspired by the web-based multi-converter **p2r3/convert**, this application runs natively in your terminal with beautiful responsive curses interfaces and rich text-previews.

---

## 🚀 Features

- 🖥️ **Interactive Terminal TUI**: Fast, responsive keyboard-driven navigation using Python's standard `curses` library.
- 📂 **Auto-Preview**: Real-time text/document content preview right inside the terminal when specifying an input file!
- ⚡ **Seamless CLI Mode**: Need a fast non-interactive conversion? Use the direct terminal parameters.
- 🦄 **Versatile Format support**: Convert between modern data, structured markup, and documents instantly.

---

## 🛠️ Supported Formats

Our universal parser resolves and supports the following format pairings:

- **JSON** $\leftrightarrow$ **YAML / YML**
- **JSON** $\leftrightarrow$ **TOML**
- **YAML** $\leftrightarrow$ **TOML**
- **CSV** $\rightarrow$ **JSON**
- **CSV** $\rightarrow$ **YAML**
- **JSON** $\rightarrow$ **CSV**
- **YAML** $\rightarrow$ **CSV**
- **Markdown / MD** $\rightarrow$ **HTML**
- **Plain Text / MD / JSON / YAML** $\rightarrow$ **PDF**

---

## ⚙️ Installation

To use **convert**, ensure you have Python 3 installed.

First, clone this repository or download its source, and install the lightweight requirements:
```bash
pip install -r requirements.txt
```

Mark the converter script as executable:
```bash
chmod +x convert
```

---

## 📖 Usage

### 1. Interactive TUI (Graphical terminal interface)
Simply run the script without arguments:
```bash
./convert
```
- **Navigation**: Use `Tab`, `Shift+Tab`, or the `Up/Down Arrow` keys to move between input fields.
- **Editing Files**: Press `Enter` on "Input File Path" or "Output File Path" fields, type/edit your file path, and press `Enter` to finalize.
- **Conversion & Output**: Navigate to the `[ CONVERT ]` button and press `Enter`.
- **Exit**: Press `Escape` or select the `[ EXIT ]` button.

### 2. Direct CLI Conversion
To perform quick, non-interactive transformations:
```bash
./convert <input.file> <output.file>
```

#### Examples:
```bash
# Convert a JSON configuration to clean TOML
./convert config.json config.toml

# Convert structured CSV data to JSON
./convert records.csv data.json

# Render a rich Markdown document into HTML
./convert report.md document.html

# Compile plain text notes or reports directly to PDF
./convert logs.txt printable.pdf
```

### 3. Display Help Documentation
```bash
./convert --help
```

---

## 🧪 Testing

We include comprehensive unit test suites for verifying all format conversion parsers and CLI parameter actions.

Run the test suite using Python's standard `unittest`:
```bash
python3 -m unittest discover -s .
```
