# DocumentationViewer

A local Markdown documentation explorer and live editor built with Python.

## Apps

- `python document.py` — Tkinter-based documentation viewer
- `python document_pyside.py` — PySide6-based documentation viewer
- `python typro.py` — Typora-style PySide6 markdown editor (split editor/preview)

## Requirements

1. Create a virtual environment:
   ```bash
   python -m venv .venv
   .\.venv\Scripts\activate
   ```
2. Install:
   ```bash
   pip install -r requirements.txt
   ```

## Structure

- `document.py`: Tkinter markdown browser with custom text rendering
- `document_pyside.py`: PySide6 navigation + HTML preview
- `typro.py`: Editor with live preview + file operations
- `common.py`: Shared `MarkdownProcessor` and `FileManager`
- `documentation structure/`: sample docs tree

## Notes

- Images in Markdown should be referenced as relative paths inside `documentation structure/`
- Use `QWebEngineView` docs if running PySide6 apps fails on missing Qt WebEngine
