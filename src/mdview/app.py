from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
from textual.containers import Horizontal, Vertical
from textual.binding import Binding
from pathlib import Path
from typing import Literal
from mdview.config import AppState
from mdview.widgets.sidebar import Sidebar, FileSelected
from mdview.widgets.editor import Editor, ContentChanged
from mdview.widgets.preview import Preview
from mdview.markdown_buffer import MarkdownBuffer
from mdview.widgets.dialogs import ConfirmDialog


class MdViewApp(App):
    CSS = """
    Horizontal {
        height: 1fr;
    }
    #sidebar-container {
        width: 30;
        border-right: solid $primary;
        background: $surface;
    }
    #main-pane {
        width: 1fr;
    }
    #status-bar {
        height: 1;
        background: $accent;
        color: $text;
    }
    #dialog-container {
        align: center middle;
        width: 50;
        height: auto;
        background: $panel;
        border: thick $primary;
        padding: 1;
    }
    #dialog-text {
        width: 100%;
        content-align: center middle;
        margin-bottom: 1;
    }
    """

    BINDINGS = [
        Binding("ctrl+b", "toggle_sidebar", "Toggle Sidebar"),
        Binding("ctrl+h", "toggle_hidden", "Toggle Hidden"),
        Binding("ctrl+e", "toggle_mode", "Toggle Edit/View"),
        Binding("ctrl+s", "save_file", "Save"),
        Binding("ctrl+o", "focus_sidebar", "Focus Sidebar"),
        Binding("escape", "focus_main", "Focus Main Pane"),
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, root_path: Path, initial_file: Path | None = None):
        super().__init__()
        self.state = AppState(root_path=root_path)
        self.buffer: MarkdownBuffer | None = None
        self.initial_file = initial_file

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Vertical(id="sidebar-container"):
                yield Sidebar()
            with Vertical(id="main-pane"):
                yield Preview(id="preview-pane")
                yield Editor(id="editor-pane")
        yield Static(self.get_status_text(), id="status-bar")
        yield Footer()

    def on_mount(self) -> None:
        self.call_after_refresh(self._initial_setup)

    def _initial_setup(self) -> None:
        self.query_one(Sidebar).refresh(self.state.root_path, self.state.show_hidden)
        self.update_view_visibility()
        if self.initial_file is not None:
            self._open_file(self.initial_file)
        self.query_one("#status-bar").update(self.get_status_text())

    def update_view_visibility(self) -> None:
        preview = self.query_one("#preview-pane", Preview)
        editor = self.query_one("#editor-pane", Editor)
        if self.state.mode == "view":
            preview.display = True
            editor.display = False
        else:
            preview.display = False
            editor.display = True

    def get_status_text(self) -> str:
        mode = self.state.mode.upper()
        file_name = self.state.current_file.name if self.state.current_file else "None"
        dirty = "modified: yes" if self.state.dirty else "modified: no"
        return (
            f"Status: {mode} | {file_name} | {dirty} | Ctrl+E edit/view | Ctrl+S save"
        )

    def action_toggle_sidebar(self) -> None:
        self.state.sidebar_visible = not self.state.sidebar_visible
        sidebar = self.query_one("#sidebar-container")
        sidebar.display = self.state.sidebar_visible

    def action_toggle_hidden(self) -> None:
        self.state.show_hidden = not self.state.show_hidden
        self.query_one(Sidebar).refresh(self.state.root_path, self.state.show_hidden)
        self.query_one("#status-bar").update(self.get_status_text())

    def action_focus_sidebar(self) -> None:
        self.query_one("#file-tree").focus()

    def action_focus_main(self) -> None:
        if self.state.mode == "edit":
            self.query_one("#text-area").focus()
        else:
            self.query_one("#markdown-content").focus()

    def action_toggle_mode(self) -> None:
        if self.state.mode == "view":
            self.state.mode = "edit"
            if self.buffer:
                self.query_one("#editor-pane", Editor).update_content(self.buffer.text)
        else:
            self.state.mode = "view"
            if self.buffer:
                if self.state.dirty:
                    self.buffer.update_text(
                        self.query_one("#editor-pane", Editor).get_content()
                    )
                self.query_one("#preview-pane", Preview).update_content(
                    self.buffer.text
                )

        self.update_view_visibility()
        self.query_one("#status-bar").update(self.get_status_text())

    def action_save_file(self) -> bool:
        if self.buffer:
            try:
                if self.state.mode == "edit":
                    self.buffer.update_text(
                        self.query_one("#editor-pane", Editor).get_content()
                    )
                self.buffer.save()
            except OSError as error:
                self.notify(f"Error saving file: {error}", severity="error")
                return False

            self.state.dirty = False
            self.query_one("#status-bar").update(self.get_status_text())
            if self.state.mode == "view":
                self.query_one("#preview-pane", Preview).update_content(
                    self.buffer.text
                )
            return True
        return False

    def _open_file(self, path: Path) -> bool:
        try:
            new_buffer = MarkdownBuffer.load(path)
        except (OSError, UnicodeError) as error:
            self.notify(f"Error loading file: {error}", severity="error")
            return False

        self.state.current_file = path
        self.buffer = new_buffer
        self.state.dirty = False
        self.query_one("#preview-pane", Preview).update_content(new_buffer.text)
        if self.state.mode == "edit":
            self.query_one("#editor-pane", Editor).update_content(new_buffer.text)
        self.query_one("#status-bar").update(self.get_status_text())
        return True

    def on_file_selected(self, message: FileSelected) -> None:
        if self.state.dirty:
            self.push_screen(
                ConfirmDialog(
                    "You have unsaved changes. Save before opening another file?"
                ),
                callback=lambda result: self._handle_file_confirmation(
                    result, message.path
                ),
            )
            return
        self._open_file(message.path)

    def _handle_file_confirmation(
        self, result: Literal["save", "discard", "cancel"] | None, path: Path
    ) -> None:
        if result == "save" and not self.action_save_file():
            return
        if result in {"save", "discard"}:
            self._open_file(path)

    def on_content_changed(self, message: ContentChanged) -> None:
        if self.state.mode == "edit" and self.buffer:
            new_text = self.query_one("#editor-pane", Editor).get_content()
            if self.buffer.text != new_text:
                self.buffer.update_text(new_text)
                self.state.dirty = True
                self.query_one("#status-bar").update(self.get_status_text())

    def action_quit(self) -> None:
        if self.state.dirty:
            self.push_screen(ConfirmDialog(), callback=self._handle_quit_confirmation)
        else:
            self.exit()

    def _handle_quit_confirmation(
        self, result: Literal["save", "discard", "cancel"] | None
    ) -> None:
        if result == "save" and not self.action_save_file():
            return
        if result in {"save", "discard"}:
            self.exit()


if __name__ == "__main__":
    import sys
    from pathlib import Path

    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    app = MdViewApp(root)
    app.run()
