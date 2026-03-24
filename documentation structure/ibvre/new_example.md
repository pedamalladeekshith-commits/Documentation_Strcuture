# Complete Markdown Features — Example File

_A friendly, exhaustive example showing many Markdown features and common variants._

---

## Table of contents

1. Headings
2. Emphasis
3. Lists
4. Code
5. Links & Images
6. Tables
7. Blockquotes
8. Horizontal rules
9. Footnotes
10. Definition lists (Markdown Extra)
11. Task lists (GFM)
12. Strikethrough (GFM)
13. Inline HTML
14. YAML front matter
15. Math (LaTeX)
16. References, anchors, and autolinks
17. Other notes and variants

---

# 1. Headings

Use `#` for headings. More `#` means smaller heading.

```markdown
# H1
## H2
### H3
#### H4
##### H5
###### H6
```

# 2. Emphasis

*Italic* or _italic_.

**Bold** or __bold__.

***Bold + italic***.

Use `~~strike~~` for strikethrough (GFM).

# 3. Lists

## Unordered lists

- Item one
- Item two
  - Nested item
  - Nested item 2
- Item three

## Ordered lists

1. First
2. Second
   1. Sub-item A
   2. Sub-item B
3. Third

## Mixed lists

1. Start
   - a bullet
   - another bullet
2. Continue

# 4. Code

## Inline code

Use `inline code` in a sentence.

## Fenced code blocks (with language)

```python
# Python example
def hello(name):
    print(f"Hello, {name}")

hello("World")
```

## Indented code block

    This is an indented code block (less common in modern use).

## Syntax highlighting

Fenced blocks can specify the language for highlighting (e.g., `js`, `html`, `bash`).

# 5. Links & Images

## Inline links

This is a link to [OpenAI](https://openai.com).

## Reference-style links

Here's a reference link to [Google][google-link].

[google-link]: https://www.google.com "Google Home"

## Images

Inline image:

![Sample image](https://via.placeholder.com/300 "Placeholder image")

Reference-style image:

![Ref image][img-ref]

[img-ref]: https://via.placeholder.com/120

## Autolinks

<https://example.com> will become a link automatically.

# 6. Tables (GFM)

| Column A | Column B | Column C |
|---|:---:|---:|
| Left text | Center | Right text |
| Row 2 | 123 | `code` |

Note: Tables are a GitHub Flavored Markdown feature (CommonMark core does not define tables).

# 7. Blockquotes

> This is a blockquote. You can nest lists and code inside it.
>
> - A bullet inside quote
> - Another bullet
>
> ```js
> // Code inside a blockquote
> console.log("hello")
> ```

# 8. Horizontal rules

Use three or more `-`, `*`, or `_` on a line by themselves:

---

***

___

# 9. Footnotes (Markdown Extra / some renderers)

Here is a statement with a footnote.[^1]

[^1]: This is the footnote text. Some renderers show this at the bottom.

# 10. Definition lists (Markdown Extra)

Term 1
:   Definition of term 1. This is a multi-line definition that can also include *formatting*.

Term 2
:   Definition 2.

# 11. Task lists (GFM)

- [x] Completed task
- [ ] Incomplete task
- [ ] Another task

# 12. Strikethrough (GFM)

This ~~text~~ is crossed out.

# 13. Inline HTML

You can embed raw HTML. This is useful when Markdown lacks a feature.

<div style="border:1px solid #ccc; padding:8px;">
<p><strong>HTML box:</strong> You can write HTML here.</p>
</div>

Be careful: some renderers sanitize HTML for security.

# 14. YAML Front Matter (for static-site generators)

```yaml
---
title: "My Post Title"
date: 2025-10-23
tags: [markdown, example]
---
```

This appears at the top of a Markdown file and is used by tools like Jekyll.

# 15. Math (LaTeX) — supported in some renderers

Inline math: $e^{i\pi} + 1 = 0$.

Block math:

$$
\nabla \cdot \mathbf{E} = \frac{\rho}{\varepsilon_0}
$$

Note: Math works when the renderer supports MathJax or KaTeX.

# 16. References, anchors, and mentions

## Anchor links (auto-generated in many systems)

You can link to `#headings` inside the same document. For example: [Jump to tables](#6-tables-gfm).

## Mentions and issue refs (GFM)

- Mention a user: `@username` (works on GitHub/GitLab).
- Reference an issue: `#123` (project context).

# 17. Other notes and variants

- **CommonMark** is a specification for a core Markdown syntax.
- **GitHub Flavored Markdown (GFM)** adds tables, task lists, strikethrough, autolinks, and more.
- **Markdown Extra** (by PHP Markdown Extra) adds footnotes, definition lists, and fenced divs.
- **Pandoc Markdown** has many extensions: citations, tables, footnotes, definition lists, smart quotes, and more.
- **R Markdown** mixes R code and Markdown for reports.

## Smart punctuation

Some renderers convert `--` to an en-dash and `---` to an em-dash. Others do not.

## Admonitions (not standard)

Some tools support callout blocks like:

> **Note**: This is an important note.

Or using fenced admonition syntax (Sphinx/Admonition, MkDocs, etc.).

## Raw HTML comments

<!-- This is an HTML comment. It will not show in rendered output. -->

---

# Example: Full small document

```markdown
---
title: "Short Demo"
---

# Hello

This is **bold** text and this is `inline code`.

- [ ] Finish task

| Name | Age |
|------|-----|
| Alex | 30  |
```

---

# End notes

This file shows many Markdown features and common extensions. Some features work only with certain renderers (GitHub, Pandoc, Jekyll, MkDocs, etc.).

If you want, I can also:

- produce a version tailored to GitHub (GFM)
- produce a Pandoc-enabled version with citation examples
- produce an R Markdown (.Rmd) example


*Last updated: 2025-10-23.*

