import os
from pathlib import Path
from typing import Optional

try:
    import markdown
    from markdown.extensions import codehilite, tables, fenced_code, toc, nl2br, attr_list
    MARKDOWN_AVAILABLE = True
except ImportError:
    MARKDOWN_AVAILABLE = False

try:
    from PySide6.QtGui import QSyntaxHighlighter, QTextCharFormat, QColor, QFont
    from PySide6.QtCore import QRegularExpression, Qt
    PYSIDE_GUI_AVAILABLE = True
except ImportError:
    PYSIDE_GUI_AVAILABLE = False


class MarkdownProcessor:
    """Handles conversion of markdown text to HTML."""

    def __init__(self):
        if MARKDOWN_AVAILABLE:
            self.md = markdown.Markdown(extensions=[
                'tables',
                'fenced_code',
                'codehilite',
                'toc',
                'nl2br',
                'attr_list'
            ])
        else:
            self.md = None

    def convert_to_html(self, markdown_text: str, theme: str = "light") -> str:
        if not self.md:
            return self._basic_markdown_fallback(markdown_text, theme)

        try:
            html_content = self.md.convert(markdown_text)
            return self._wrap_in_html_template(html_content, theme)
        except Exception as e:
            print(f"Markdown conversion error: {e}")
            return self._basic_markdown_fallback(markdown_text, theme)

    def convert_to_html_body(self, markdown_text: str) -> str:
        """Returns only the HTML body content (no template/CSS)."""
        if not self.md:
            return markdown_text.replace('\n', '<br>')
        try:
            return self.md.convert(markdown_text)
        except Exception as e:
            print(f"Markdown conversion error: {e}")
            return markdown_text.replace('\n', '<br>')

    def _basic_markdown_fallback(self, text: str, theme: str = "light") -> str:
        escaped_text = text.replace('&', '&amp;').replace(
            '<', '&lt;').replace('>', '&gt;')
        with_breaks = escaped_text.replace('\n', '<br>')
        return self._wrap_in_html_template(with_breaks, theme)

    def _wrap_in_html_template(self, content: str, theme: str = "light") -> str:
        bg_color = "#ffffff" if theme == "light" else "#1e1e1e"
        text_color = "#333333" if theme == "light" else "#d4d4d4"
        header_color = "#2E86AB" if theme == "light" else "#4a90e2"
        code_bg = "#f4f4f4" if theme == "light" else "#2d2d2d"
        border_color = "#dddddd" if theme == "light" else "#444444"
        blockquote_color = "#666666" if theme == "light" else "#a0a0a0"

        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset=\"utf-8\">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
                    line-height: 1.6;
                    max-width: 900px;
                    margin: 40px auto;
                    padding: 0 20px;
                    color: {text_color};
                    background-color: {bg_color};
                    word-wrap: break-word;
                }}
                h1, h2, h3, h4, h5, h6 {{
                    color: {header_color};
                    margin-top: 1.5em;
                    margin-bottom: 0.5em;
                    font-weight: 600;
                }}
                h1 {{ border-bottom: 1px solid {border_color}; padding-bottom: 0.3em; }}
                code {{
                    background-color: {code_bg};
                    padding: 0.2em 0.4em;
                    border-radius: 3px;
                    font-family: 'Cascadia Code', 'Consolas', 'Courier New', monospace;
                    font-size: 85%;
                }}
                pre {{
                    background-color: {code_bg};
                    padding: 16px;
                    border-radius: 6px;
                    overflow-x: auto;
                    line-height: 1.45;
                }}
                pre code {{
                    background-color: transparent;
                    padding: 0;
                    font-size: 100%;
                    word-break: normal;
                    white-space: pre;
                }}
                blockquote {{
                    border-left: 4px solid {border_color};
                    margin: 0;
                    padding: 0 1em;
                    color: {blockquote_color};
                }}
                table {{
                    border-collapse: collapse;
                    width: 100%;
                    margin-bottom: 16px;
                }}
                th, td {{
                    border: 1px solid {border_color};
                    padding: 8px 13px;
                }}
                th {{
                    background-color: {code_bg};
                    font-weight: 600;
                }}
                img {{
                    max-width: 100%;
                    height: auto;
                    display: block;
                    margin: 20px 0;
                    border-radius: 4px;
                }}
                hr {{
                    height: 0.25em;
                    padding: 0;
                    margin: 24px 0;
                    background-color: {border_color};
                    border: 0;
                }}
                a {{
                    color: {header_color};
                    text-decoration: none;
                }}
                a:hover {{
                    text-decoration: underline;
                }}
                /* Code Highlighting Fallback if Pygments is missing */
                .codehilite {{ background: {code_bg}; }}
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


if PYSIDE_GUI_AVAILABLE:
    class MarkdownHighlighter(QSyntaxHighlighter):
        """
        Syntax highlighter for Markdown text.
        Works with PySide6 QPlainTextEdit.
        """

        def __init__(self, parent=None):
            super().__init__(parent)
            self._highlighting_rules = []

            # Headers
            header_format = QTextCharFormat()
            header_format.setForeground(QColor("#2E86AB"))
            header_format.setFontWeight(QFont.Weight.Bold)
            self._highlighting_rules.append((QRegularExpression(r'^#.*$'), header_format))

            # Bold
            bold_format = QTextCharFormat()
            bold_format.setFontWeight(QFont.Weight.Bold)
            self._highlighting_rules.append((QRegularExpression(r'\*\*[^\*]+\*\*|__[^\_]+__'), bold_format))

            # Italic
            italic_format = QTextCharFormat()
            italic_format.setFontItalic(True)
            self._highlighting_rules.append((QRegularExpression(r'\*[^\*]+\*|_[^\_]+_'), italic_format))

            # Code
            code_format = QTextCharFormat()
            code_format.setForeground(QColor("#d33682"))
            code_format.setBackground(QColor("#f4f4f4"))
            self._highlighting_rules.append((QRegularExpression(r'`[^`]+`'), code_format))

            # Links/URLs
            link_format = QTextCharFormat()
            link_format.setForeground(QColor("#268bd2"))
            link_format.setFontUnderline(True)
            self._highlighting_rules.append((QRegularExpression(r'\[[^\]]+\]\([^\)]+\)'), link_format))

            # Lists
            list_format = QTextCharFormat()
            list_format.setForeground(QColor("#b58900"))
            self._highlighting_rules.append((QRegularExpression(r'^\s*[\*\-\+] |^\s*\d+\. '), list_format))

        def highlightBlock(self, text):
            for pattern, format in self._highlighting_rules:
                expression = QRegularExpression(pattern)
                iterator = expression.globalMatch(text)
                while iterator.hasNext():
                    match = iterator.next()
                    self.setFormat(match.capturedStart(), match.capturedLength(), format)
