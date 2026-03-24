#!/usr/bin/env python3
"""
A Typora-like Markdown Editor built with PySide6
Following the 5 core principles of excellent code.

This application provides a split-pane interface with live markdown preview.
"""

import sys
import os
from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTextEdit, QPlainTextEdit, QSplitter, QMenuBar, QFileDialog,
    QMessageBox, QStatusBar, QToolBar
)
from PySide6.QtCore import Qt, QTimer, Signal, QUrl
from PySide6.QtGui import QAction, QFont, QKeySequence, QTextCharFormat, QColor
from PySide6.QtWebEngineWidgets import QWebEngineView
from common import MarkdownProcessor, FileManager, MarkdownHighlighter


class MarkdownEditor(QMainWindow):
    """
    Main application window.
    Orchestrates all components following single responsibility principle.
    """

    def __init__(self):
        super().__init__()

        # Initialize components - each has a single responsibility
        self.file_manager = FileManager()
        self.markdown_processor = MarkdownProcessor()
        self.current_theme = "light"

        # Set up the UI
        self.setup_ui()
        self.setup_menu_bar()
        self.setup_status_bar()
        self.setup_connections()

        # Initialize Syntax Highlighter
        self.highlighter = MarkdownHighlighter(self.text_editor.document())

        # Auto-update timer for live preview
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_preview)
        self.update_timer.setSingleShot(True)

        # Initialize with welcome content
        self.load_welcome_content()

    def setup_ui(self):
        """Set up the main user interface components."""
        self.setWindowTitle("Markdown Editor")
        self.setGeometry(100, 100, 1200, 800)

        # Central widget with splitter for editor and preview
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QHBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)

        # Create splitter for resizable panes
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        layout.addWidget(self.splitter)

        # Text editor pane
        self.text_editor = QPlainTextEdit()
        self.setup_text_editor()
        self.splitter.addWidget(self.text_editor)

        # Preview pane
        self.preview_pane = QWebEngineView()
        self.splitter.addWidget(self.preview_pane)

        # Set equal sizes for both panes
        self.splitter.setSizes([600, 600])

    def setup_text_editor(self):
        """Configure the text editor with appropriate settings."""
        # Use a monospace font for editing
        font = QFont("Cascadia Code", 11)
        if not font.exactMatch():
            font = QFont("Consolas", 11)
        if not font.exactMatch():
            font = QFont("Courier New", 11)
        self.text_editor.setFont(font)

        self.text_editor.setTabStopDistance(
            4 * self.text_editor.fontMetrics().horizontalAdvance(' '))

        self.text_editor.setLineWrapMode(
            QPlainTextEdit.LineWrapMode.WidgetWidth)
        
        # Styling the editor
        self._apply_editor_theme()

    def _apply_editor_theme(self):
        if self.current_theme == "dark":
            self.text_editor.setStyleSheet("""
                QPlainTextEdit {
                    background-color: #1e1e1e;
                    color: #d4d4d4;
                    border: none;
                    padding: 20px;
                }
            """)
        else:
            self.text_editor.setStyleSheet("""
                QPlainTextEdit {
                    background-color: #ffffff;
                    color: #333333;
                    border: none;
                    padding: 20px;
                }
            """)

    def setup_menu_bar(self):
        """Create the application menu bar with clear, descriptive actions."""
        menubar = self.menuBar()

        # File menu
        file_menu = menubar.addMenu("&File")

        new_action = QAction("&New", self)
        new_action.setShortcut(QKeySequence.StandardKey.New)
        new_action.triggered.connect(self.new_file)
        file_menu.addAction(new_action)

        open_action = QAction("&Open", self)
        open_action.setShortcut(QKeySequence.StandardKey.Open)
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)

        save_action = QAction("&Save", self)
        save_action.setShortcut(QKeySequence.StandardKey.Save)
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)

        save_as_action = QAction("Save &As...", self)
        save_as_action.setShortcut(QKeySequence.StandardKey.SaveAs)
        save_as_action.triggered.connect(self.save_file_as)
        file_menu.addAction(save_as_action)

        file_menu.addSeparator()

        # Export submenu
        export_menu = file_menu.addMenu("&Export")
        
        export_pdf_action = QAction("Export to &PDF", self)
        export_pdf_action.triggered.connect(self.export_pdf)
        export_menu.addAction(export_pdf_action)

        export_html_action = QAction("Export to &HTML", self)
        export_html_action.triggered.connect(self.export_html)
        export_menu.addAction(export_html_action)

        file_menu.addSeparator()

        exit_action = QAction("E&xit", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        # View menu
        view_menu = menubar.addMenu("&View")
        
        self.dark_mode_action = QAction("&Dark Mode", self)
        self.dark_mode_action.setCheckable(True)
        self.dark_mode_action.triggered.connect(self.toggle_theme)
        view_menu.addAction(self.dark_mode_action)

    def setup_status_bar(self):
        """Create a status bar to show file information."""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.update_status_bar()

    def setup_connections(self):
        """Connect signals to slots."""
        self.text_editor.textChanged.connect(self.on_text_changed)

    def toggle_theme(self):
        self.current_theme = "dark" if self.dark_mode_action.isChecked() else "light"
        self._apply_editor_theme()
        self.update_preview()

    def on_text_changed(self):
        self.file_manager.is_modified = True
        self.update_status_bar()
        self.update_timer.start(300)

    def update_preview(self):
        """Update the HTML preview pane with current markdown content."""
        markdown_text = self.text_editor.toPlainText()
        html_content = self.markdown_processor.convert_to_html(markdown_text, theme=self.current_theme)
        
        # Set base URL if a file is open to allow relative image paths
        base_url = QUrl("")
        if self.file_manager.current_file_path:
            base_url = QUrl.fromLocalFile(str(self.file_manager.current_file_path.parent) + os.sep)
            
        self.preview_pane.setHtml(html_content, baseUrl=base_url)

    def update_status_bar(self):
        """Update the status bar with current file information."""
        filename = self.file_manager.get_current_filename()
        if self.file_manager.is_modified:
            filename += " *"

        text = self.text_editor.toPlainText()
        word_count = len(text.split()) if text.strip() else 0

        self.status_bar.showMessage(f"{filename} | Words: {word_count}")

    def new_file(self):
        """Create a new empty document."""
        if self.check_unsaved_changes():
            self.text_editor.clear()
            self.file_manager.current_file_path = None
            self.file_manager.is_modified = False
            self.update_status_bar()
            self.update_preview()

    def open_file(self):
        """Open a file dialog and load the selected file."""
        if not self.check_unsaved_changes():
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Open Markdown File",
            "",
            "Markdown files (*.md *.markdown *.txt);;All files (*)"
        )

        if file_path:
            try:
                content = self.file_manager.open_file(file_path)
                self.text_editor.setPlainText(content)
                self.update_status_bar()
                self.update_preview()
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def save_file(self):
        """Save the current document."""
        if self.file_manager.current_file_path:
            content = self.text_editor.toPlainText()
            if self.file_manager.save_file(content):
                self.update_status_bar()
            else:
                QMessageBox.warning(self, "Error", "Could not save file")
        else:
            self.save_file_as()

    def save_file_as(self):
        """Save the current document with a new name."""
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Markdown File",
            self.file_manager.get_current_filename(),
            "Markdown files (*.md);;All files (*)"
        )

        if file_path:
            content = self.text_editor.toPlainText()
            if self.file_manager.save_file(content, file_path):
                self.update_status_bar()
            else:
                QMessageBox.warning(self, "Error", "Could not save file")

    def export_pdf(self):
        """Export the current view to a PDF file."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export to PDF", "document.pdf", "PDF files (*.pdf)"
        )
        if file_path:
            self.preview_pane.page().printToPdf(file_path)
            self.status_bar.showMessage(f"Exported to {file_path}", 3000)

    def export_html(self):
        """Export the current view to an HTML file."""
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Export to HTML", "document.html", "HTML files (*.html)"
        )
        if file_path:
            markdown_text = self.text_editor.toPlainText()
            html_content = self.markdown_processor.convert_to_html(markdown_text, theme="light")
            try:
                Path(file_path).write_text(html_content, encoding='utf-8')
                self.status_bar.showMessage(f"Exported to {file_path}", 3000)
            except Exception as e:
                QMessageBox.warning(self, "Error", f"Could not export HTML: {e}")

    def check_unsaved_changes(self) -> bool:
        """
        Check if there are unsaved changes and ask user what to do.
        Returns True if it's safe to proceed, False if user cancelled.
        """
        if not self.file_manager.is_modified:
            return True

        reply = QMessageBox.question(
            self,
            "Unsaved Changes",
            "You have unsaved changes. Do you want to save them?",
            QMessageBox.StandardButton.Save |
            QMessageBox.StandardButton.Discard |
            QMessageBox.StandardButton.Cancel
        )

        if reply == QMessageBox.StandardButton.Save:
            self.save_file()
            return True
        elif reply == QMessageBox.StandardButton.Discard:
            return True
        else:
            return False

    def load_welcome_content(self):
        """Load some welcome content to demonstrate the editor."""
        welcome_text = """# Welcome to Markdown Editor!

This is a **Typora-like** markdown editor built with Python and PySide6.

## Features

- ✅ Live preview
- ✅ Split pane interface  
- ✅ Syntax highlighting
- ✅ File operations (New, Open, Save)
- ✅ **Export to PDF & HTML**
- ✅ **Dark Mode Support**

## How to Use

1. Type your markdown in the left pane
2. See the live preview in the right pane
3. Use `Ctrl+N` for new file, `Ctrl+O` to open, `Ctrl+S` to save

### Code Example

```python
def hello_world():
    print("Hello, Markdown World!")
```

> This editor follows the 5 core principles of excellent code:
> Readability, Simplicity, DRY, Single Responsibility, and Testing.

Happy writing! 🚀
"""
        self.text_editor.setPlainText(welcome_text)
        self.update_preview()

    def closeEvent(self, event):
        """Handle application close event."""
        if self.check_unsaved_changes():
            event.accept()
        else:
            event.ignore()


def main():
    """Main function to run the application."""
    app = QApplication(sys.argv)
    app.setApplicationName("Markdown Editor")
    app.setOrganizationName("PythonMarkdownEditor")

    editor = MarkdownEditor()
    editor.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
