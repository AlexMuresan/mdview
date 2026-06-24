# mdview Implementation Plan

A small cross-platform terminal Markdown reader/editor implemented in Python.

## Goal

Build a terminal app called `mdview` that can:

- Open Markdown files from the current working directory.
- Switch between **VIEW** mode and **EDIT** mode.
- Render Markdown nicely in VIEW mode.
- Show raw editable Markdown text in EDIT mode.
- Save edited files.
- Show a collapsible file/folder sidebar.
- Toggle visibility of hidden files and folders.
- Run on macOS, Linux, and Windows, in that priority order.
- Use `uv` for environment and dependency management.
- Include `pytest` tests for core behavior.

## Recommended stack

Use:

- Python `>=3.11`
- `uv` for environment/project management
- `Textual` for the TUI
- `pytest` for tests
- `ruff` for linting/formatting

Textual is a better fit than raw `curses` because it provides:

- `TextArea` for multiline editing
- Markdown rendering widgets
- tree/directory widgets
- cross-platform terminal UI behavior
- CSS-like layout support

## Proposed app name

```text
mdview
```

## Basic usage

Launch in the current directory:

```bash
uv run mdview
```

Open a specific file:

```bash
uv run mdview README.md
```

## Core layout

```text
┌────────────────────────────── mdview ──────────────────────────────┐
│ [sidebar] file tree          │ [main pane] editor or rendered view  │
│                             │                                      │
│ docs/                       │ # Current file                       │
│   intro.md                  │                                      │
│ README.md                   │ Rendered markdown or raw text        │
│ .hidden.md  optional        │                                      │
└────────────────────────────────────────────────────────────────────┘
Status: VIEW | README.md | modified: no | Ctrl+E edit/view | Ctrl+S save
```

## Modes

### VIEW mode

- Displays rendered Markdown.
- Allows scrolling.
- Allows file selection from sidebar.
- Shows current file and dirty state in the status bar.

### EDIT mode

- Displays raw Markdown text in an editable multiline text area.
- Allows editing the current file.
- Tracks dirty state.
- Saves with `Ctrl+S`.
- Toggles back to VIEW mode with `Ctrl+E`.

## Keyboard shortcuts

```text
Ctrl+E    toggle edit/view mode
Ctrl+S    save current file
Ctrl+B    toggle sidebar
Ctrl+H    toggle hidden files
Ctrl+O    focus sidebar
Esc       return focus to main pane
q         quit, but confirm if dirty
```

Avoid stealing too many normal editing shortcuts from the text editor.

## Project structure

```text
mdview/
  pyproject.toml
  README.md
  src/
    mdview/
      __init__.py
      app.py
      cli.py
      config.py
      file_browser.py
      markdown_buffer.py
      paths.py
      widgets/
        __init__.py
        editor.py
        preview.py
        sidebar.py
        status_bar.py
  tests/
    test_markdown_buffer.py
    test_paths.py
    test_file_browser.py
    test_app_state.py
```

## Data model

Create a small app state model:

```python
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

@dataclass
class AppState:
    root_path: Path
    current_file: Path | None
    mode: Literal["view", "edit"]
    sidebar_visible: bool
    show_hidden: bool
    dirty: bool
```

Create a document/buffer abstraction:

```python
from dataclasses import dataclass
from pathlib import Path

@dataclass
class MarkdownBuffer:
    path: Path | None
    text: str
    dirty: bool = False

    @classmethod
    def load(cls, path: Path) -> "MarkdownBuffer":
        ...

    def update_text(self, text: str) -> None:
        ...

    def save(self) -> None:
        ...
```

This keeps file editing logic testable without launching the full TUI.

## File browser rules

Implement file listing separately from the UI.

Rules:

- Root is the directory where the app was opened.
- Hidden files/folders are hidden by default.
- On macOS/Linux, hidden means the name starts with `"."`.
- On Windows, first version can also treat dotfiles as hidden.
- Windows hidden file attributes can be added later.
- Directories appear before files.
- Sort alphabetically, case-insensitive.
- Only open readable files.
- Markdown files are preferred:
  - `.md`
  - `.markdown`
  - `.mdown`
  - `.mkd`
- Optionally allow `.txt`.

Testable function:

```python
def list_children(path: Path, show_hidden: bool) -> list[FileEntry]:
    ...
```

## Implementation phases

### Phase 1 — uv project skeleton

Acceptance criteria:

- `uv` project exists.
- Package imports successfully.
- `pytest` runs.
- `ruff` can format/check.
- App entry point exists.

Commands:

```bash
uv init mdview --app
cd mdview
uv add textual
uv add --dev pytest pytest-asyncio ruff
```

Add script entry point in `pyproject.toml`:

```toml
[project.scripts]
mdview = "mdview.cli:main"
```

Run:

```bash
uv run mdview
uv run pytest
uv run ruff check .
uv run ruff format .
```

### Phase 2 — buffer and path logic

Implement:

- `MarkdownBuffer.load`
- `MarkdownBuffer.save`
- `MarkdownBuffer.update_text`
- `is_hidden_path`
- `is_markdown_file`
- `list_children`

Tests:

- Loading a file preserves content.
- Saving writes changes.
- Dirty flag changes on edit.
- Dotfiles are hidden by default.
- Dotfiles are shown when `show_hidden=True`.
- Directories are sorted before files.
- Markdown detection works case-insensitively.

Do not add TUI complexity yet.

### Phase 3 — minimal Textual shell

Create the app layout:

- Header.
- Sidebar placeholder.
- Main pane placeholder.
- Footer/status bar.

Acceptance criteria:

- App launches on macOS/Linux/Windows terminals.
- Status bar shows mode.
- `Ctrl+B` hides/shows sidebar.
- `q` exits.

Do not implement editing yet.

### Phase 4 — file sidebar

Implement sidebar using Textual's tree/directory widget or a custom tree widget.

Acceptance criteria:

- Current directory appears in sidebar.
- Selecting a Markdown file loads it.
- `Ctrl+H` toggles hidden files.
- `Ctrl+B` collapses sidebar.
- Unsupported files show a readable warning or are ignored.

Tests should remain mostly non-UI by testing `list_children`.

### Phase 5 — view mode

Implement rendered Markdown display.

Acceptance criteria:

- Opening `README.md` displays rendered Markdown.
- Headings, lists, and code blocks render nicely.
- Scrolling works.
- Status bar shows file path and VIEW mode.

Use Textual's basic Markdown widget first. Move to a richer Markdown viewer only if needed later.

### Phase 6 — edit mode

Implement editable raw Markdown.

Acceptance criteria:

- `Ctrl+E` toggles VIEW → EDIT.
- Editor shows raw Markdown.
- Typing changes buffer.
- Dirty flag updates.
- `Ctrl+S` saves.
- `Ctrl+E` toggles EDIT → VIEW and preview updates.

Use Textual's `TextArea`.

### Phase 7 — dirty-state and safe quit

Acceptance criteria:

- If dirty, status bar shows modified state.
- Opening another file while dirty prompts save/discard/cancel.
- Quitting while dirty prompts save/discard/cancel.

Keep dialogs simple.

### Phase 8 — cross-platform polish

Test on:

1. macOS Terminal/iTerm2
2. Linux terminal
3. Windows Terminal / PowerShell

Verify:

- Path separators display nicely.
- Unicode box drawing works.
- Ctrl shortcuts work.
- Terminal resize works.
- File encoding defaults to UTF-8.
- Newline handling does not corrupt files.

## Testing strategy

Prioritize logic tests first, UI tests second.

### Unit tests

Suggested test files:

```text
tests/test_markdown_buffer.py
tests/test_paths.py
tests/test_file_browser.py
```

Example cases:

- `test_load_existing_markdown_file`
- `test_update_marks_dirty`
- `test_save_clears_dirty`
- `test_hidden_dotfiles_hidden_by_default`
- `test_hidden_dotfiles_shown_when_enabled`
- `test_directories_sorted_before_files`
- `test_markdown_extensions_supported`
- `test_nonexistent_file_error_is_clean`

### UI smoke tests

Add UI tests later, after the core logic is stable.

Useful smoke tests:

- App mounts successfully.
- Initial mode is VIEW.
- Pressing `Ctrl+B` toggles sidebar state.
- Pressing `Ctrl+H` toggles hidden state.
- Opening a file updates `current_file`.
- Toggling edit/view preserves text.

### Manual acceptance test

Create this sample folder:

```text
sample/
  README.md
  notes.md
  .hidden.md
  docs/
    intro.md
  .private/
    secret.md
```

Manual checklist:

```text
uv run mdview sample
sidebar shows README.md, notes.md, docs/
.hidden.md and .private/ are hidden
Ctrl+H shows hidden files
open README.md
Ctrl+E enters edit mode
type text
Ctrl+S saves
Ctrl+E shows rendered output
Ctrl+B collapses sidebar
q quits
```

## First-version non-goals

Do not implement these in v1:

- Full Markdown editor like VS Code
- Syntax highlighting in edit mode
- Mouse drag resizing
- Multiple tabs
- Search
- Command palette
- Live split preview
- Git integration
- Remote file support
- Windows hidden file attributes beyond dotfiles

These are useful later, but they will blow up the scope.

## Full v1 acceptance criteria

The app is done when:

- `uv run mdview` launches from any directory.
- Sidebar lists current directory.
- Hidden files are hidden by default.
- Hidden files can be toggled visible.
- Sidebar can collapse/expand.
- Markdown files can be opened.
- VIEW mode renders Markdown nicely.
- EDIT mode shows raw Markdown in an editable text area.
- `Ctrl+E` toggles between VIEW and EDIT.
- `Ctrl+S` saves edits.
- Dirty state is visible.
- Quitting/opening another file while dirty is handled safely.
- `uv run pytest` passes.
- `uv run ruff check .` passes.
- `uv run ruff format --check .` passes.

## Agent prompt

Use this prompt with OpenCode, Pi, Hermes, or another coding agent:

```text
Build a small cross-platform Python terminal Markdown reader/editor called mdview.

Use uv for environment management and Textual for the TUI.

Requirements:
- Two modes: VIEW and EDIT.
- VIEW mode renders Markdown nicely.
- EDIT mode shows raw Markdown in an editable multiline text area.
- Ctrl+E toggles between VIEW and EDIT.
- Ctrl+S saves the current file.
- A collapsible sidebar shows files/folders under the directory where the app was opened.
- Ctrl+B collapses/expands the sidebar.
- Hidden dotfiles/dotfolders are hidden by default.
- Ctrl+H toggles hidden files/folders.
- It should run on macOS, Linux, and Windows, in that priority order.
- Use pytest for tests.
- Keep logic testable outside the TUI.

Implement in phases:
1. Create uv project structure, package, CLI entry point, pytest, ruff.
2. Implement MarkdownBuffer and file listing/path logic with tests.
3. Implement minimal Textual app shell.
4. Implement sidebar with hidden-file toggle and collapse.
5. Implement Markdown view mode.
6. Implement raw text edit mode.
7. Implement save, dirty state, and safe quit/open behavior.
8. Run pytest, ruff check, and ruff format --check.

Important:
- Do not implement extra features before v1.
- Keep code simple.
- Do not edit tests just to make them pass.
- After each phase, run the relevant tests and summarize changed files.
```

