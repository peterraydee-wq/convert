import curses
import os
import sys
from converters import perform_conversion

# We define colors
COLOR_HEADER = 1
COLOR_BUTTON = 2
COLOR_BORDER = 3
COLOR_HIGHLIGHT = 4
COLOR_ERROR = 5
COLOR_SUCCESS = 6

def init_colors():
    if curses.has_colors():
        curses.use_default_colors()
        curses.init_pair(COLOR_HEADER, curses.COLOR_CYAN, -1)
        curses.init_pair(COLOR_BUTTON, curses.COLOR_BLACK, curses.COLOR_WHITE)
        curses.init_pair(COLOR_BORDER, curses.COLOR_BLUE, -1)
        curses.init_pair(COLOR_HIGHLIGHT, curses.COLOR_YELLOW, -1)
        curses.init_pair(COLOR_ERROR, curses.COLOR_RED, -1)
        curses.init_pair(COLOR_SUCCESS, curses.COLOR_GREEN, -1)

class ConverterTUI:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.input_file = ""
        self.output_file = ""
        self.preview_lines = []
        self.message = ""
        self.message_color = COLOR_HIGHLIGHT

        # Cursor selection fields:
        # 0: Input file path input
        # 1: Output file path input
        # 2: Convert button
        # 3: Exit button
        self.focus_idx = 0

        # Set up screen
        curses.curs_set(1)
        self.stdscr.keypad(True)
        self.stdscr.nodelay(False)
        init_colors()

    def load_preview(self):
        if not self.input_file or not os.path.exists(self.input_file):
            self.preview_lines = []
            return

        try:
            # Let's read first 50 lines or up to 2KB
            if os.path.isdir(self.input_file):
                self.preview_lines = ["[Directory path detected. Select a file.]"]
                return

            # If it's a known binary file extension, show binary notice
            _, ext = os.path.splitext(self.input_file.lower())
            if ext in ('.pdf', '.png', '.jpg', '.jpeg', '.gif', '.webp', '.zip', '.tar', '.gz', '.db', '.bmp', '.tiff', '.tga'):
                self.preview_lines = ["[Binary File - Preview Not Available]"]
                return

            with open(self.input_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read(4096)
                self.preview_lines = content.splitlines()[:100]
                if not self.preview_lines:
                    self.preview_lines = ["[Empty File]"]
        except Exception as e:
            self.preview_lines = [f"[Error loading preview: {str(e)}]"]

    def draw_box(self, y, x, h, w, title=""):
        # Draw border
        attr = curses.color_pair(COLOR_BORDER)
        for i in range(h):
            if i == 0:
                self.stdscr.addstr(y + i, x, "┌" + "─" * (w - 2) + "┐", attr)
            elif i == h - 1:
                self.stdscr.addstr(y + i, x, "└" + "─" * (w - 2) + "┘", attr)
            else:
                self.stdscr.addstr(y + i, x, "│" + " " * (w - 2) + "│", attr)
        if title:
            # Center or draw near left
            self.stdscr.addstr(y, x + 2, f" {title} ", attr | curses.A_BOLD)

    def draw(self):
        self.stdscr.erase()
        h, w = self.stdscr.getmaxyx()

        # Check minimum dimensions
        if h < 24 or w < 80:
            self.stdscr.addstr(0, 0, f"Screen too small ({w}x{h}). Need at least 80x24.", curses.color_pair(COLOR_ERROR))
            self.stdscr.refresh()
            return

        # Title block
        title_ascii = [
            "  ___ ___  _ __ __   __ ___ _ __ | |_ ",
            " / __/ _ \\| '_ \\\\ \\ / // _ \\ '__|| __|",
            "| (_| (_) | | | |\\ V /|  __/ |   | |_ ",
            " \\___\\___/|_| |_| \\_/  \\___|_|    \\__|"
        ]

        # Draw Title
        for idx, line in enumerate(title_ascii):
            if idx < h:
                self.stdscr.addstr(1 + idx, 2, line, curses.color_pair(COLOR_HEADER) | curses.A_BOLD)

        self.stdscr.addstr(2, 45, "Terminal TUI File Converter", curses.color_pair(COLOR_HIGHLIGHT) | curses.A_BOLD)
        self.stdscr.addstr(3, 45, "Inspiration from p2r3/convert", curses.A_DIM)

        # Main form box
        form_h = 10
        form_w = 40
        self.draw_box(6, 2, form_h, form_w, "Conversion Details")

        # Form field labels
        self.stdscr.addstr(8, 4, "Input File Path:")
        self.stdscr.addstr(11, 4, "Output File Path:")

        # Fields backgrounds/contents
        input_disp = (self.input_file[-32:] if len(self.input_file) > 32 else self.input_file)
        output_disp = (self.output_file[-32:] if len(self.output_file) > 32 else self.output_file)

        # Highlight input fields based on focus
        input_attr = curses.A_REVERSE if self.focus_idx == 0 else curses.A_NORMAL
        output_attr = curses.A_REVERSE if self.focus_idx == 1 else curses.A_NORMAL

        self.stdscr.addstr(9, 4, f" {input_disp:<34} ", input_attr)
        self.stdscr.addstr(12, 4, f" {output_disp:<34} ", output_attr)

        # Buttons
        conv_button_attr = curses.color_pair(COLOR_BUTTON) | curses.A_BOLD if self.focus_idx == 2 else curses.A_NORMAL
        exit_button_attr = curses.color_pair(COLOR_BUTTON) | curses.A_BOLD if self.focus_idx == 3 else curses.A_NORMAL

        self.stdscr.addstr(14, 4, " [ CONVERT ] ", conv_button_attr)
        self.stdscr.addstr(14, 25, " [ EXIT ] ", exit_button_attr)

        # Preview Box
        prev_h = h - 8
        prev_w = w - 45
        self.draw_box(6, 43, prev_h, prev_w, "File Preview (Text Only)")

        # Draw preview lines
        for idx in range(prev_h - 2):
            if idx < len(self.preview_lines):
                line = self.preview_lines[idx][:prev_w - 4]
                self.stdscr.addstr(7 + idx, 45, f"{line:<{prev_w-4}}")
            else:
                # Fill empty spaces
                self.stdscr.addstr(7 + idx, 45, " " * (prev_w - 4))

        # Status Message Box / Footer Instructions
        inst_y = h - 5
        self.stdscr.addstr(inst_y, 2, "Instructions:", curses.A_BOLD)
        self.stdscr.addstr(inst_y + 1, 2, "• Use [Tab] / [Shift+Tab] or [Up/Down Arrow] to navigate between fields.", curses.A_DIM)
        self.stdscr.addstr(inst_y + 2, 2, "• Press [Enter] on input fields to edit path, then [Enter] again to apply.", curses.A_DIM)
        self.stdscr.addstr(inst_y + 3, 2, "• Navigate to [ CONVERT ] and press [Enter] to run. Press [Escape] or Exit to quit.", curses.A_DIM)

        if self.message:
            msg_y = h - 7
            # Clear message line first
            self.stdscr.addstr(msg_y, 2, " " * 40)
            self.stdscr.addstr(msg_y, 2, f"Status: {self.message}", curses.color_pair(self.message_color) | curses.A_BOLD)

        # Move physical cursor to current input field if in text mode, or keep it hidden
        if self.focus_idx == 0:
            cursor_col = min(4 + len(input_disp), 37)
            self.stdscr.move(9, cursor_col)
            curses.curs_set(1)
        elif self.focus_idx == 1:
            cursor_col = min(4 + len(output_disp), 37)
            self.stdscr.move(12, cursor_col)
            curses.curs_set(1)
        else:
            curses.curs_set(0)

        self.stdscr.refresh()

    def prompt_text(self, y, x, label, initial_val):
        """Allows interactive line editing inside the field."""
        curses.curs_set(1)
        val = initial_val
        while True:
            # Draw input box
            self.stdscr.move(y, x)
            disp_val = val[-32:] if len(val) > 32 else val
            self.stdscr.addstr(y, x, f" {disp_val:<34} ", curses.A_REVERSE)
            self.stdscr.refresh()

            ch = self.stdscr.getch()
            if ch in (10, 13): # Enter
                break
            elif ch in (27,): # Escape
                return initial_val # cancel
            elif ch in (curses.KEY_BACKSPACE, 127, 8):
                val = val[:-1]
            elif 32 <= ch <= 126:
                val += chr(ch)
        return val.strip()

    def handle_conversion(self):
        if not self.input_file or not self.output_file:
            self.message = "Please specify both input and output files."
            self.message_color = COLOR_ERROR
            return

        if not os.path.exists(self.input_file):
            self.message = "Input file does not exist!"
            self.message_color = COLOR_ERROR
            return

        self.message = "Converting... please wait..."
        self.message_color = COLOR_HIGHLIGHT
        self.draw()

        try:
            # Read input file in binary or text depending on extension
            _, in_ext = os.path.splitext(self.input_file.lower())
            in_ext = in_ext.lstrip('.')
            image_extensions = {"png", "jpg", "jpeg", "webp", "gif", "bmp", "tiff", "tga"}

            if in_ext in image_extensions:
                with open(self.input_file, 'rb') as f:
                    content = f.read()
            else:
                with open(self.input_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()

            converted_data, is_binary = perform_conversion(self.input_file, self.output_file, content)

            # Write output file
            if is_binary:
                with open(self.output_file, 'wb') as f:
                    f.write(converted_data)
            else:
                with open(self.output_file, 'w', encoding='utf-8') as f:
                    f.write(converted_data)

            self.message = f"Converted successfully to {os.path.basename(self.output_file)}!"
            self.message_color = COLOR_SUCCESS
        except Exception as e:
            self.message = f"Error: {str(e)[:30]}"
            self.message_color = COLOR_ERROR

    def run(self):
        while True:
            self.draw()
            ch = self.stdscr.getch()

            if ch == 27: # Escape
                break
            elif ch in (ord('\t'), curses.KEY_DOWN):
                self.focus_idx = (self.focus_idx + 1) % 4
            elif ch in (curses.KEY_BTAB, curses.KEY_UP):
                self.focus_idx = (self.focus_idx - 1) % 4
            elif ch in (10, 13): # Enter
                if self.focus_idx == 0:
                    # Edit input file path
                    old_path = self.input_file
                    self.input_file = self.prompt_text(9, 4, "Input File Path:", self.input_file)
                    if self.input_file != old_path:
                        self.load_preview()
                        # Suggest output name based on input name
                        if self.input_file and not self.output_file:
                            base, _ = os.path.splitext(self.input_file)
                            self.output_file = base + ".json" # default hint
                elif self.focus_idx == 1:
                    # Edit output file path
                    self.output_file = self.prompt_text(12, 4, "Output File Path:", self.output_file)
                elif self.focus_idx == 2:
                    self.handle_conversion()
                elif self.focus_idx == 3:
                    break
            elif ch == curses.KEY_RESIZE:
                # Handle screen resize safely
                pass

def start_tui():
    curses.wrapper(lambda stdscr: ConverterTUI(stdscr).run())
