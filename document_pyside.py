import sys
import os
from pathlib import Path
from typing import Optional
import re

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QPlainTextEdit, QSplitter, QMenuBar, QFileDialog,
    QMessageBox, QStatusBar, QToolBar, QPushButton, QFrame, QLabel, QScrollArea,
    QLineEdit, QStyle
)
from PySide6.QtCore import Qt, QTimer, Signal, QUrl, QSize
from PySide6.QtGui import QAction, QFont, QKeySequence, QTextCharFormat, QColor, QIcon
from PySide6.QtWebEngineWidgets import QWebEngineView
from common import MarkdownProcessor, FileManager

try:
    import markdown
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False
    print("Warning: python-markdown not installed. Install with: pip install markdown")


class Accordion(QScrollArea):
    file_selected = Signal(str)

    def __init__(self, parent=None, directory=".", on_file_select_callback=None):
        super().__init__(parent)
        self.directory = directory
        self.on_file_select_callback = on_file_select_callback
        self.ignore_list = ["app.py", "desktop.ini", "assets", "__pycache__",
                            ".git", "document.py", "typro.py", "document_pyside.py"]
        self.selected_button = None
        self.all_item_widgets = [] # List of (button, item_path, display_name, is_file, parent_frame)

        self.setWidgetResizable(True)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self.content_widget = QWidget()
        self.setWidget(self.content_widget)
        self.layout = QVBoxLayout(self.content_widget)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(1)

        self._build_ui_recursively(self.layout, self.directory, 0)

        # Add a stretch to push content to the top
        self.layout.addStretch()

    def _format_name(self, name, is_file=False):
        if is_file:
            name, _ = os.path.splitext(name)
        name = re.sub(r'^\d+[_\-.]*', '', name)
        name = name.replace('_', ' ').replace('-', ' ')
        return name.title() if len(name.split()) > 1 else name.capitalize()

    def _create_hover_button(self, parent_layout, text, command, indent, is_file=False):
        btn = QPushButton(text)
        
        # Set icon
        if is_file:
            icon = self.style().standardIcon(QStyle.StandardPixmap.SP_FileIcon)
        else:
            icon = self.style().standardIcon(QStyle.StandardPixmap.SP_DirIcon)
        btn.setIcon(icon)
        btn.setIconSize(QSize(16, 16))
        
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setStyleSheet(f"""
            QPushButton {{
                text-align: left;
                padding: 8px 10px 8px {10 + (indent * 20)}px;
                background-color: #005495;
                color: #e0e0e0;
                border: none;
                font-family: 'Segoe UI';
                font-size: 11pt;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #004070;
                color: #ffffff;
            }}
            QPushButton:checked {{
                background-color: #4a90e2;
                color: #ffffff;
            }}
        """)
        btn.setCheckable(True)
        if command:
            btn.clicked.connect(command)
        parent_layout.addWidget(btn)
        return btn

    def filter_items(self, search_text):
        search_text = search_text.lower()
        for btn, path, name, is_file, frame in self.all_item_widgets:
            match = search_text in name.lower() or search_text in path.lower()
            btn.setVisible(match)
            if frame:
                # For folders, if searching, show the frame if any child matches
                # But here we just hide the button itself for simplicity.
                # A more complex filter would show hierarchy.
                pass

    def _select_button(self, button):
        if self.selected_button and self.selected_button != button:
            self.selected_button.setChecked(False)
        self.selected_button = button
        if self.selected_button:
            self.selected_button.setChecked(True)

    def _toggle_pane(self, content_frame, button):
        content_frame.setVisible(not content_frame.isVisible())
        if content_frame.isVisible():
            button.setText(button.text().replace("▶", "▼"))
        else:
            button.setText(button.text().replace("▼", "▶"))

    def _build_ui_recursively(self, parent_layout, path, indent_level):
        try:
            items = sorted(os.listdir(path))
        except PermissionError:
            return

        for item_name in items:
            if item_name in self.ignore_list or item_name.startswith('.'):
                continue

            folder_name = os.path.basename(path)
            if os.path.isfile(os.path.join(path, item_name)):
                file_name_without_ext, ext = os.path.splitext(item_name)
                if ext == '.md' and file_name_without_ext == folder_name:
                    continue

            item_path = os.path.join(path, item_name)
            display_name = self._format_name(
                item_name, is_file=os.path.isfile(item_path))

            if os.path.isdir(item_path):
                try:
                    contents = [f for f in os.listdir(item_path)
                                if (f.endswith('.md') or os.path.isdir(os.path.join(item_path, f))) and f not in self.ignore_list and not f.startswith('.')]
                except PermissionError:
                    continue

                if len(contents) == 1 and os.path.isfile(os.path.join(item_path, contents[0])):
                    file_path = os.path.join(item_path, contents[0])
                    btn = self._create_hover_button(
                        parent_layout,
                        display_name,
                        None, # set later
                        indent_level,
                        is_file=True
                    )
                    btn.clicked.connect(lambda checked, p=file_path, b=btn: self._on_file_click(p, b))
                    self.all_item_widgets.append((btn, file_path, display_name, True, None))
                else:
                    header_text = f"▶ {display_name}"
                    header_btn = self._create_hover_button(
                        parent_layout,
                        header_text,
                        None,
                        indent_level,
                        is_file=False
                    )

                    content_frame = QFrame()
                    content_frame.setStyleSheet("background-color: #005495;")
                    content_layout = QVBoxLayout(content_frame)
                    content_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
                    content_layout.setContentsMargins(0, 0, 0, 0)
                    content_layout.setSpacing(1)
                    content_frame.setVisible(False)
                    parent_layout.addWidget(content_frame)

                    header_btn.clicked.connect(
                        lambda checked, cf=content_frame, hb=header_btn, p=item_path: self._on_folder_click(cf, hb, p))
                    
                    self.all_item_widgets.append((header_btn, item_path, display_name, False, content_frame))

                    self._build_ui_recursively(
                        content_layout, item_path, indent_level + 1)
            elif item_name.endswith('.md'):
                btn = self._create_hover_button(
                    parent_layout,
                    display_name,
                    None,
                    indent_level,
                    is_file=True
                )
                btn.clicked.connect(lambda checked, p=item_path, b=btn: self._on_file_click(p, b))
                self.all_item_widgets.append((btn, item_path, display_name, True, None))

    def _on_file_click(self, path, button):
        self._select_button(button)
        if self.on_file_select_callback:
            self.on_file_select_callback(path)
        self.file_selected.emit(path)

    def _on_folder_click(self, content_frame, button, path):
        self._toggle_pane(content_frame, button)
        folder_name = os.path.basename(path)
        matching_md_file = os.path.join(path, f"{folder_name}.md")
        if os.path.exists(matching_md_file):
            if self.on_file_select_callback:
                self.on_file_select_callback(matching_md_file)
            self.file_selected.emit(matching_md_file)


class DocumentationViewer(QMainWindow):
    def __init__(self, directory):
        super().__init__()
        self.directory = directory
        self.current_file = None
        self.current_theme = "light"
        self.markdown_processor = MarkdownProcessor()
        self.file_manager = FileManager()

        self._setup_ui()
        self._setup_status_bar()
        self._setup_connections()
        self.select_initial_file()

    def _setup_ui(self):
        self.setWindowTitle("Documentation Viewer")
        self.setGeometry(100, 100, 1400, 900)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(self.splitter)

        # Left sidebar
        self.sidebar_frame = QFrame()
        self.sidebar_frame.setFixedWidth(300)
        self.sidebar_frame.setStyleSheet("background-color: #005495;")
        sidebar_layout = QVBoxLayout(self.sidebar_frame)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        sidebar_header = QLabel("📚 Documentation")
        sidebar_header.setStyleSheet("""
            QLabel {
                background-color: #009fe3;
                color: #ffffff;
                font-family: 'Segoe UI';
                font-size: 14pt;
                font-weight: bold;
                padding: 15px 20px;
            }
        """)
        sidebar_header.setFixedHeight(60)
        sidebar_layout.addWidget(sidebar_header)

        # Search Bar
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("🔍 Search documentation...")
        self.search_bar.setStyleSheet("""
            QLineEdit {
                background-color: #ffffff;
                border: none;
                padding: 8px 15px;
                margin: 10px;
                border-radius: 4px;
                font-size: 10pt;
            }
        """)
        sidebar_layout.addWidget(self.search_bar)

        self.accordion = Accordion(
            parent=self, directory=self.directory, on_file_select_callback=self.on_file_select)
        sidebar_layout.addWidget(self.accordion)
        self.splitter.addWidget(self.sidebar_frame)

        # Right content area
        self.content_frame = QFrame()
        self.content_frame.setStyleSheet("background-color: #ffffff;")
        content_layout = QVBoxLayout(self.content_frame)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)

        self.content_header = QFrame()
        self.content_header.setStyleSheet("background-color: #f8f9fa; border-bottom: 1px solid #e0e0e0;")
        self.content_header.setFixedHeight(60)
        content_header_layout = QHBoxLayout(self.content_header)
        content_header_layout.setContentsMargins(30, 0, 20, 0)

        self.title_label = QLabel("Welcome")
        self.title_label.setStyleSheet("""
            QLabel {
                color: #005495;
                font-family: 'Segoe UI';
                font-size: 16pt;
                font-weight: bold;
            }
        """)
        content_header_layout.addWidget(self.title_label)
        
        content_header_layout.addStretch()

        # Theme Toggle Button
        self.theme_btn = QPushButton("🌙 Dark Mode")
        self.theme_btn.setCheckable(True)
        self.theme_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.theme_btn.setStyleSheet("""
            QPushButton {
                background-color: #e0e0e0;
                border-radius: 15px;
                padding: 5px 15px;
                font-weight: bold;
            }
            QPushButton:checked {
                background-color: #333333;
                color: #ffffff;
            }
        """)
        self.theme_btn.clicked.connect(self.toggle_theme)
        content_header_layout.addWidget(self.theme_btn)

        content_layout.addWidget(self.content_header)

        self.preview_pane = QWebEngineView()
        content_layout.addWidget(self.preview_pane)
        self.splitter.addWidget(self.content_frame)

        self.splitter.setSizes([300, 1100])

    def _setup_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready")

    def _setup_connections(self):
        self.accordion.file_selected.connect(self.on_file_select)
        self.search_bar.textChanged.connect(self.accordion.filter_items)

    def toggle_theme(self):
        if self.theme_btn.isChecked():
            self.current_theme = "dark"
            self.theme_btn.setText("☀️ Light Mode")
            self.content_frame.setStyleSheet("background-color: #1e1e1e;")
            self.content_header.setStyleSheet("background-color: #2d2d2d; border-bottom: 1px solid #444;")
            self.title_label.setStyleSheet("color: #4a90e2; font-family: 'Segoe UI'; font-size: 16pt; font-weight: bold;")
        else:
            self.current_theme = "light"
            self.theme_btn.setText("🌙 Dark Mode")
            self.content_frame.setStyleSheet("background-color: #ffffff;")
            self.content_header.setStyleSheet("background-color: #f8f9fa; border-bottom: 1px solid #e0e0e0;")
            self.title_label.setStyleSheet("color: #005495; font-family: 'Segoe UI'; font-size: 16pt; font-weight: bold;")
        
        if self.current_file:
            self.on_file_select(self.current_file)

    def select_initial_file(self):
        possible_files = ["gemini.md", "README.md", "readme.md", "index.md"]
        for filename in possible_files:
            initial_file_path = os.path.join(self.directory, filename)
            if os.path.exists(initial_file_path):
                self.on_file_select(initial_file_path)
                return

        try:
            for root, _, files in os.walk(self.directory):
                for item in files:
                    if item.endswith('.md') and item not in self.accordion.ignore_list:
                        self.on_file_select(os.path.join(root, item))
                        return
        except Exception as e:
            print(f"Error finding initial file: {e}")

    def on_file_select(self, item_path):
        if item_path and os.path.isfile(item_path):
            self.current_file = item_path
            filename = os.path.basename(item_path)
            display_name = self.accordion._format_name(filename, is_file=True)
            self.title_label.setText(display_name)

            try:
                content = self.file_manager.open_file(item_path)
                html_content = self.markdown_processor.convert_to_html(content, theme=self.current_theme)
                base_url = QUrl.fromLocalFile(
                    os.path.dirname(item_path) + os.sep)
                self.preview_pane.setHtml(html_content, baseUrl=base_url)
                self.status_bar.showMessage(f"Loaded: {filename}")
            except Exception as e:
                self.preview_pane.setHtml(f"<h1>Error</h1><p>{e}</p>")
                self.status_bar.showMessage(f"Error loading {filename}")
        else:
            self.title_label.setText("File Not Found")
            self.preview_pane.setHtml("<h1>File Not Found</h1>")

    def closeEvent(self, event):
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Documentation Viewer")
    
    start_directory = os.path.join(os.path.dirname(
        os.path.abspath(__file__)), "documentation structure")

    viewer = DocumentationViewer(directory=start_directory)
    viewer.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
