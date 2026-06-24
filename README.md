# mdview

A small, cross-platform terminal Markdown reader/editor implemented in Python.

## Features

- **Two Modes**: 
  - **VIEW mode**: Render Markdown beautifully in your terminal.
  - **EDIT mode**: Edit raw Markdown text using a high-quality text area.
- **File Browser**: A collapsible sidebar to navigate your files and folders.
- **Smart Navigation**: Toggle visibility of hidden (dot) files and folders.
- **Dirty State Tracking**: Never lose your work with dirty state detection and safe quit prompts.
- **Cross-platform**: Works on macOS, Linux, and Windows.

## Requirements

- Python `>=3.11`
- [uv](https://github.com/astral-sh/uv) (recommended for environment and dependency management)

## Installation

The easiest way to run `mdview` is using `uv`:

```bash
# Clone the repository (if applicable)
# cd mdview

# Run directly with uv
uv run mdview
```

To install it as a tool:

```bash
uv tool install .
```

## Usage

### Open a directory
Launch `mdview` in the current directory:
```bash
uv run mdview
```

### Open a specific file
```bash
uv run mdview README.md
```

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Ctrl+E` | Toggle Edit/View mode |
| `Ctrl+S` | Save current file |
| `Ctrl+B` | Toggle sidebar visibility |
| `Ctrl+H` | Toggle hidden files/folders |
| `Ctrl+O` | Focus sidebar |
| `Esc`    | Return focus to main pane |
| `q`      | Quit (prompts if dirty) |

## Development

### Running Tests

We use `pytest` for testing. Run them with:

```bash
uv run pytest
```

### Linting and Formatting

We use `ruff` for linting and formatting:

```bash
# Check linting
uv run ruff check .

# Format code
uv run ruff format .
```
