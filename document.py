import tkinter as tk
from tkinter import ttk, scrolledtext
import os
import re
from PIL import Image, ImageTk
import markdown
from markdown.extensions import codehilite, tables, fenced_code
from html.parser import HTMLParser


class MarkdownProcessor:
    """
    Handles conversion of markdown text to HTML.
    Single responsibility: Only deals with markdown processing.
    """
    
    def __init__(self):
        # Configure markdown with useful extensions
        self.md = markdown.Markdown(extensions=[
            'tables',
            'fenced_code',
            'codehilite'
        ])
    
    def convert_to_html(self, markdown_text: str) -> str:
        """
        Convert markdown text to HTML.
        """
        try:
            html_content = self.md.convert(markdown_text)
            return html_content
        except Exception as e:
            print(f"Markdown conversion error: {e}")
            return f"<p>Error converting markdown: {e}</p>"


class TkinterHtmlParser(HTMLParser):
    def __init__(self, text_widget, base_path, image_references):
        super().__init__()
        self.text_widget = text_widget
        self.base_path = base_path
        self.image_references = image_references # To keep image references alive
        self.tag_stack = []
        self.list_counter = {}
        self.current_list_type = None

    def handle_starttag(self, tag, attrs):
        if tag == 'h1':
            self.text_widget.insert(tk.END, '\n')
            self.tag_stack.append('h1')
        elif tag == 'h2':
            self.text_widget.insert(tk.END, '\n')
            self.tag_stack.append('h2')
        elif tag == 'h3':
            self.text_widget.insert(tk.END, '\n')
            self.tag_stack.append('h3')
        elif tag == 'p':
            self.text_widget.insert(tk.END, '\n')
            self.tag_stack.append('p')
        elif tag == 'strong' or tag == 'b':
            self.tag_stack.append('bold')
        elif tag == 'em' or tag == 'i':
            self.tag_stack.append('italic')
        elif tag == 'code':
            self.tag_stack.append('code')
        elif tag == 'pre':
            self.text_widget.insert(tk.END, '\n')
            self.tag_stack.append('pre')
        elif tag == 'blockquote':
            self.text_widget.insert(tk.END, '\n')
            self.tag_stack.append('blockquote')
        elif tag == 'ul':
            self.text_widget.insert(tk.END, '\n')
            self.current_list_type = 'ul'
            self.list_counter['ul'] = 0
            self.tag_stack.append('ul')
        elif tag == 'ol':
            self.text_widget.insert(tk.END, '\n')
            self.current_list_type = 'ol'
            self.list_counter['ol'] = 0
            self.tag_stack.append('ol')
        elif tag == 'li':
            if self.current_list_type == 'ul':
                self.text_widget.insert(tk.END, "  • ", 'li')
            elif self.current_list_type == 'ol':
                self.list_counter['ol'] += 1
                self.text_widget.insert(tk.END, f"  {self.list_counter['ol']}. ", 'li')
            self.tag_stack.append('li')
        elif tag == 'img':
            for attr, value in attrs:
                if attr == 'src':
                    self._insert_image(value)
        elif tag == 'br':
            self.text_widget.insert(tk.END, '\n')

    def handle_endtag(self, tag):
        if tag in ['h1', 'h2', 'h3', 'p', 'blockquote', 'pre']:
            self.text_widget.insert(tk.END, '\n')
        if self.tag_stack and self.tag_stack[-1] in ['h1', 'h2', 'h3', 'p', 'bold', 'italic', 'code', 'pre', 'blockquote', 'ul', 'ol', 'li']:
            self.tag_stack.pop()
        if tag == 'ul' or tag == 'ol':
            self.current_list_type = None
            self.text_widget.insert(tk.END, '\n')

    def handle_data(self, data):
        if data.strip():
            current_tags = [t for t in self.tag_stack if t in ['h1', 'h2', 'h3', 'bold', 'italic', 'code', 'pre', 'blockquote', 'ul', 'ol', 'li']]
            self.text_widget.insert(tk.END, data, current_tags)

    def _insert_image(self, src):
        image_path = os.path.join(self.base_path, src)
        if os.path.exists(image_path):
            try:
                img = Image.open(image_path)
                max_width = self.text_widget.winfo_width() - 100
                if max_width > 0 and img.width > max_width:
                    ratio = max_width / img.width
                    new_height = int(img.height * ratio)
                    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.image_references.append(photo)
                self.text_widget.image_create(tk.END, image=photo)
                self.text_widget.insert(tk.END, '\n')
            except Exception as e:
                self.text_widget.insert(tk.END, f"[Image not loaded: {e}]\n", 'code')
        else:
            self.text_widget.insert(tk.END, f"[Image not found: {src}]\n", 'code')


class Accordion(tk.Frame):
    """Navigation sidebar with collapsible folder structure"""

    
    def __init__(self, parent, directory, on_file_select_callback):
        super().__init__(parent, bg="#005495")
        self.directory = directory
        self.on_file_select_callback = on_file_select_callback
        self.ignore_list = ["app.py", "desktop.ini", "assets", "__pycache__", ".git"]
        self.selected_button = None

        self._build_ui_recursively(self, self.directory, 0)

    def _format_name(self, name, is_file=False):
        """Format file/folder names by removing numbers and underscores"""
        if is_file:
            name, _ = os.path.splitext(name)
        name = re.sub(r'^\d+[_\-\.]*', '', name)
        name = name.replace('_', ' ').replace('-', ' ')
        # Capitalize first letter of each word
        return name.title() if len(name.split()) > 1 else name.capitalize()

    def _create_hover_button(self, parent, text, command, indent, is_file=False):
        """Create a button with modern hover effects"""
        btn_frame = tk.Frame(parent, bg="#005495")

        btn = tk.Button(
            btn_frame,
            text=text,
            command=command,
            bg="#005495",
            fg="#e0e0e0",
            activebackground="#005495",
            activeforeground="#ffffff",
            relief=tk.FLAT,
            anchor='w',
            padx=10 + (indent * 20),
            pady=8,
            font=('Segoe UI', 12, 'bold'),
            cursor="hand2",
            borderwidth=0
        )
        btn.pack(fill='x')
        
        # Hover effects
        btn.bind('<Enter>', lambda e: btn.config(bg="#005495", fg="#ffffff"))
        btn.bind('<Leave>', lambda e: btn.config(
            bg="#4a90e2" if btn == self.selected_button else "#005495",
            fg="#ffffff" if btn == self.selected_button else "#e0e0e0"
        ))
        
        return btn, btn_frame

    def _select_button(self, button):
        """Highlight the currently selected file button"""
        if self.selected_button:
            self.selected_button.config(bg="#005495", fg="#ffffff")
        self.selected_button = button
        button.config(bg="#4a90e2", fg="#ffffff")

    def _toggle_pane(self, frame, button, header_frame):
        """Toggle folder expansion/collapse"""
        is_visible = frame.winfo_ismapped()
        if is_visible:
            frame.pack_forget()
            button.config(text=button.cget("text").replace("▼", "▶"))
        else:
            frame.pack(fill="x", after=header_frame)
            button.config(text=button.cget("text").replace("▶", "▼"))

    def _build_ui_recursively(self, parent_widget, path, indent_level):
        """Recursively build the navigation tree structure"""
        try:
            items = sorted(os.listdir(path))
        except PermissionError:
            return

        for item_name in items:
            if item_name in self.ignore_list or item_name.startswith('.'):
                continue

            # Hide the .md file that has the same name as the folder
            folder_name = os.path.basename(path)
            if os.path.isfile(os.path.join(path, item_name)):
                file_name_without_ext, ext = os.path.splitext(item_name)
                if ext == '.md' and file_name_without_ext == folder_name:
                    continue

            item_path = os.path.join(path, item_name)
            display_name = self._format_name(item_name, is_file=os.path.isfile(item_path))

            if os.path.isdir(item_path):
                try:
                    contents = [f for f in os.listdir(item_path) 
                               if (f.endswith('.md') or os.path.isdir(os.path.join(item_path, f))) and f not in self.ignore_list and not f.startswith('.')]
                except PermissionError:
                    continue
                
                # Rule: If folder has only one file, make it a direct button
                if len(contents) == 1 and os.path.isfile(os.path.join(item_path, contents[0])):
                    file_path = os.path.join(item_path, contents[0])
                    btn, btn_frame = self._create_hover_button(
                        parent_widget,
                        display_name,
                        lambda p=file_path, b=None: self._on_file_click(p, b),
                        indent_level,
                        is_file=True
                    )
                    btn_frame.pack(fill='x', pady=1)
                    btn.config(command=lambda p=file_path, b=btn: self._on_file_click(p, b))
                else:
                    # Create collapsible folder
                    header_text = f"▶ {display_name}"
                    
                    header_btn, header_frame = self._create_hover_button(
                        parent_widget,
                        header_text,
                        lambda: None,
                        indent_level,
                        is_file=False
                    )
                    header_frame.pack(fill='x', pady=1)

                    content_frame = tk.Frame(parent_widget, bg="#005495")
                    
                    header_btn.config(
                        command=lambda f=content_frame, b=header_btn, hf=header_frame, p=item_path: self._on_folder_click(f, b, hf, p)
                    )
                    
                    # Recurse to build folder contents
                    self._build_ui_recursively(content_frame, item_path, indent_level + 1)
            elif item_name.endswith('.md'):
                # It's a file
                btn, btn_frame = self._create_hover_button(
                    parent_widget,
                    display_name,
                    lambda p=item_path, b=None: self._on_file_click(p, b),
                    indent_level,
                    is_file=True
                )
                btn_frame.pack(fill='x', pady=1)
                btn.config(command=lambda p=item_path, b=btn: self._on_file_click(p, b))

    def _on_file_click(self, path, button):
        """Handle file selection and button highlighting"""
        if button:
            self._select_button(button)
        self.on_file_select_callback(path)

    def _on_folder_click(self, frame, button, header_frame, path):
        """Handle folder click: toggle pane and render matching .md file."""
        self._toggle_pane(frame, button, header_frame)

        folder_name = os.path.basename(path)
        matching_md_file = os.path.join(path, f"{folder_name}.md")
        
        if os.path.exists(matching_md_file):
            self.on_file_select_callback(matching_md_file)


class PDFViewer(tk.Frame):
    """Main application frame with sidebar navigation and content viewer"""
    
    def __init__(self, parent, directory):
        super().__init__(parent, bg="#005495")
        self.directory = directory
        self.current_file = None
        self.image_references = []
        self.markdown_processor = MarkdownProcessor()

        self._setup_ui()
        self._setup_bindings()
        self.select_initial_file()

    def _setup_ui(self):
        """Initialize and configure all UI components"""
        # Main split pane
        self.paned_window = ttk.PanedWindow(self, orient=tk.HORIZONTAL)
        self.paned_window.pack(fill=tk.BOTH, expand=True)

        # Left sidebar
        self._setup_sidebar()
        
        # Right content area
        self._setup_content_area()

    def _setup_sidebar(self):
        """Create the navigation sidebar"""
        self.sidebar_frame = tk.Frame(self.paned_window, width=280, bg="#005495")
        self.paned_window.add(self.sidebar_frame, weight=0)

        # Sidebar header
        sidebar_header = tk.Frame(self.sidebar_frame, bg="#005495", height=60)
        sidebar_header.pack(fill='x', side='top')
        sidebar_header.pack_propagate(False)
        
        header_label = tk.Label(
            sidebar_header,
            text="📚 Documentation",
            bg="#009fe3",
            fg="#ffffff",
            font=('Segoe UI', 14, 'bold'),
            anchor='w',
            padx=20,
            pady=15
        )
        header_label.pack(fill='both', expand=True)

        # Scrollable navigation area
        sidebar_canvas = tk.Canvas(self.sidebar_frame, bg="#005495", highlightthickness=0)
        sidebar_scroll = ttk.Scrollbar(self.sidebar_frame, orient="vertical", command=sidebar_canvas.yview)
        sidebar_canvas.configure(yscrollcommand=sidebar_scroll.set)
        
        accordion_container = tk.Frame(sidebar_canvas, bg="#005495")
        self.accordion = Accordion(accordion_container, self.directory, self.on_file_select)
        self.accordion.pack(fill="both", expand=True)

        sidebar_canvas.create_window((0, 0), window=accordion_container, anchor="nw")
        accordion_container.bind(
            "<Configure>",
            lambda e: sidebar_canvas.configure(scrollregion=sidebar_canvas.bbox("all"))
        )

        sidebar_canvas.pack(side="left", fill="both", expand=True)
        sidebar_scroll.pack(side="right", fill="y")

    def _setup_content_area(self):
        """Create the main content display area"""
        self.main_content = tk.Frame(self.paned_window, bg="#009fe3")
        self.paned_window.add(self.main_content, weight=1)

        # Content header with title
        self.content_header = tk.Frame(self.main_content, bg="#009fe3", height=60)
        self.content_header.pack(fill='x', side='top')
        self.content_header.pack_propagate(False)
        
        self.title_label = tk.Label(
            self.content_header,
            text="Welcome to Documentation Viewer",
            bg="#f8f9fa",
            fg="#005495",
            font=('Segoe UI', 16, 'bold'),
            anchor='w',
            padx=30,
            pady=15
        )
        self.title_label.pack(fill='both', expand=True)

        # Content display container
        self.content_container = tk.Frame(self.main_content, bg="#ffffff")
        self.content_container.pack(fill=tk.BOTH, expand=True)


        # Text widget for markdown/text files
        self.text_widget = scrolledtext.ScrolledText(
            self.content_container,
            wrap=tk.WORD,
            bg="#ffffff",
            fg="#2c3e50",
            font=('Segoe UI', 11),
            padx=40,
            pady=30,
            relief=tk.FLAT,
            highlightthickness=0
        )
        
        # Configure text styling tags
        self.text_widget.tag_config('h1', font=('Segoe UI', 24, 'bold'), foreground="#2c3e50", spacing3=10)
        self.text_widget.tag_config('h2', font=('Segoe UI', 20, 'bold'), foreground="#34495e", spacing3=8)
        self.text_widget.tag_config('h3', font=('Segoe UI', 16, 'bold'), foreground="#34495e", spacing3=6)
        self.text_widget.tag_config('code', font=('Consolas', 10), background="#f8f9fa", foreground="#e74c3c")
        self.text_widget.tag_config('bold', font=('Segoe UI', 11, 'bold'))
        self.text_widget.tag_config('italic', font=('Segoe UI', 11, 'italic'))
        self.text_widget.tag_config('blockquote', foreground="#666666", font=('Segoe UI', 11, 'italic'), lmargin1=20, lmargin2=20)
        self.text_widget.tag_config('pre', font=('Consolas', 10), background="#f4f4f4", foreground="#333333", lmargin1=20, lmargin2=20)
        self.text_widget.tag_config('ul', lmargin1=20, lmargin2=40)
        self.text_widget.tag_config('ol', lmargin1=20, lmargin2=40)
        self.text_widget.tag_config('li', lmargin1=40, lmargin2=40)

    def _setup_bindings(self):
        """Setup keyboard and mouse event handlers"""
        self.bind_all("<MouseWheel>", self._on_mousewheel)
        self.bind_all("<KeyPress>", self._on_key_press)

    def _on_key_press(self, event):
        """Handle arrow key navigation"""
        scroll_amount = 0
        if event.keysym == 'Down':
            scroll_amount = 1
        elif event.keysym == 'Up':
            scroll_amount = -1
        else:
            return

        if self.text_widget.winfo_ismapped():
            self.text_widget.yview_scroll(scroll_amount, "units")

    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling"""
        x, y = self.winfo_pointerxy()
        widget = self.winfo_containing(x, y)
        
        if widget is None:
            return

        scroll_amount = int(-1 * (event.delta / 120))
        
        # Only scroll content area, not sidebar
        if self.text_widget.winfo_ismapped() and not self.sidebar_frame.winfo_containing(x, y):
            self.text_widget.yview_scroll(scroll_amount, "units")


    def select_initial_file(self):
        """Automatically open the first available documentation file"""
        possible_files = ["gemini.md", "README.md", "readme.md", "index.md"]
        
        for filename in possible_files:
            initial_file_path = os.path.join(self.directory, filename)
            if os.path.exists(initial_file_path):
                self.on_file_select(initial_file_path)
                return
        
        # If no initial file found, look for first .md file
        try:
            for item in os.listdir(self.directory):
                if item.endswith('.md') and item not in self.accordion.ignore_list:
                    self.on_file_select(os.path.join(self.directory, item))
                    return
        except:
            pass

    def on_file_select(self, item_path):
        """Handle file selection from navigation"""
        if item_path and os.path.isfile(item_path):
            self.current_file = item_path
            filename = os.path.basename(item_path)
            display_name = self.accordion._format_name(filename, is_file=True)
            self.title_label.config(text=display_name)
            
            self.display_text(item_path)
        else:
            self.clear_content_area()

    def display_text(self, file_path):
        """Display text/markdown file with basic formatting and images"""
        self.clear_content_area()
        self.text_widget.pack(fill=tk.BOTH, expand=True)
        
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                markdown_content = file.read()
            
            html_content = self.markdown_processor.convert_to_html(markdown_content)
            self._render_html_to_text_widget(html_content, file_path)
            
        except Exception as e:
            self.text_widget.config(state=tk.NORMAL)
            self.text_widget.delete('1.0', tk.END)
            self.text_widget.insert(tk.INSERT, f"Error reading file: {e}", 'code')
            self.text_widget.config(state=tk.DISABLED)

    def _render_html_to_text_widget(self, html_content, base_path):
        """Parses HTML content and renders it into the scrolledtext widget."""
        self.text_widget.config(state=tk.NORMAL)
        self.text_widget.delete('1.0', tk.END)
        self.image_references = []

        parser = TkinterHtmlParser(self.text_widget, os.path.dirname(base_path), self.image_references)
        parser.feed(html_content)
        
        self.text_widget.config(state=tk.DISABLED)



    def clear_content_area(self):
        """Clear and reset content display widgets"""
        self.text_widget.pack_forget()
        self.image_references = []


def main():
    """Initialize and run the application"""
    root = tk.Tk()
    root.title("Documentation Viewer")
    root.geometry("1400x900")
    root.minsize(1000, 600)

    # Configure modern styling
    style = ttk.Style()
    try:
        style.theme_use('clam')
    except tk.TclError:
        pass

    style.configure("TButton", padding=5, relief="flat", font=('Segoe UI', 10))
    style.configure("TPanedwindow", background="#005495")

    # Start from the "documentation structure" directory
    start_directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "documentation structure")
    
    app = PDFViewer(root, directory=start_directory)
    app.pack(fill=tk.BOTH, expand=True)

    root.mainloop()


if __name__ == "__main__":
    main()
