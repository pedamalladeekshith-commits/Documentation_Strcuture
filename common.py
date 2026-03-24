import os
from pathlib import Path
from typing import Optional

try:
    import markdown
    from markdown.extensions import codehilite, tables, fenced_code
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False


class MarkdownProcessor:
    """Handles conversion of markdown text to HTML."""

    def __init__(self):
        if MARKDOWN_AVAILABLE:
            self.md = markdown.Markdown(extensions=[
                'tables',
                'fenced_code',
                'codehilite'
            ])
        else:
            self.md = None

    def convert_to_html(self, markdown_text: str) -> str:
        if not self.md:
            return self._basic_markdown_fallback(markdown_text)

        try:
            html_content = self.md.convert(markdown_text)
            return self._wrap_in_html_template(html_content)
        except Exception as e:
            print(f"Markdown conversion error: {e}")
            return self._basic_markdown_fallback(markdown_text)

    def _basic_markdown_fallback(self, text: str) -> str:
        escaped_text = text.replace('&', '&amp;').replace(
            '<', '&lt;').replace('>', '&gt;')
        with_breaks = escaped_text.replace('\n', '<br>')
        return self._wrap_in_html_template(with_breaks)

    def _wrap_in_html_template(self, content: str) -> str:
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset=\"utf-8\">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    line-height: 1.6;
                    max-width: 800px;
                    margin: 20px;
                    color: #333;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: #2E86AB;
                    margin-top: 1.5em;
                }}
                code {{
                    background-color: #f4f4f4;
                    padding: 2px 4px;
                    border-radius: 3px;
                    font-family: 'Courier New', monospace;
                }}
                pre {{
                    background-color: #f4f4f4;
                    padding: 10px;
                    border-radius: 5px;
                    overflow-x: auto;
                }}
                blockquote {{
                    border-left: 4px solid #ddd;
                    margin-left: 0;
                    padding-left: 20px;
                    color: #666;
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                }}
                th, td {{
                    border: 1px solid #ddd;
                    padding: 8px;
                    text-align: left;
                }}
                th {{
                    background-color: #f2f2f2;
                }}
            </style>
        </head>
        <body>
            {content}
        </body>
        </html>
        """


class FileManager:
    """Handles file operations."""

    def __init__(self):
        self.current_file_path: Optional[Path] = None
        self.is_modified = False

    def open_file(self, file_path: str) -> str:
        path = Path(file_path)
        content = path.read_text(encoding='utf-8')
        self.current_file_path = path
        self.is_modified = False
        return content

    def save_file(self, content: str, file_path: Optional[str] = None) -> bool:
        if file_path:
            path = Path(file_path)
        elif self.current_file_path:
            path = self.current_file_path
        else:
            return False

        path.write_text(content, encoding='utf-8')
        self.current_file_path = path
        self.is_modified = False
        return True

    def get_current_filename(self) -> str:
        return self.current_file_path.name if self.current_file_path else "Untitled"
