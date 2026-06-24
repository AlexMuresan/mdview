from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, Static
from textual.containers import Horizontal, Vertical
from textual.binding import Binding
from pathlib import Path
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
    #sidebar {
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
        height: 10;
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
        Binding("q", "quit", "Quit"),
    ]

    def __init__(self, root_path: Path):
        super().__init__()
        self.state = AppState(root_path=root_path)
        self.buffer: MarkdownBuffer | None = None

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            with Sidebar(id="sidebar") as sidebar:
                yield sidebar
            with Vertical(id="main-pane"):
                yield Preview(id="preview-pane")
                yield Editor(id="editor-pane")
        yield Static(self.get_status_text(), id="status-bar")
        yield Footer()

    def on_mount(self) -> None:
        self.query_one(Sidebar).refresh(self.state.root_path, self.state.show_hidden)
        self.update_view_visibility()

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
        return f"Status: {mode} | {file_name} | {dirty} | Ctrl+E edit/view | Ctrl+S save"

    def action_toggle_sidebar(self) -> None:
        self.state.sidebar_visible = not self.state.sidebar_visible
        sidebar = self.query_one("#sidebar")
        sidebar.display = self.state.sidebar_visible

    def action_toggle_hidden(self) -> None:
        self.state.show_hidden = not self.state.show_hidden
        self.query_one(Sidebar).refresh(self.state.root_path, self.state.show_hidden)
        self.query_one("#status-bar").update(self.get_status_text())

    def action_toggle_mode(self) -> None:
        if self.state.mode == "view":
            self.state.mode = "edit"
            # Sync editor with buffer
            if self.buffer:
                self.query_one("#editor-pane", Editor).update_content(self.buffer.text)
        else:
            self.state.mode = "view"
            # Sync preview with buffer (or editor if buffer is dirty)
            if self.buffer:
                # If dirty, we should take text from editor
                if self.state.dirty:
                    self.buffer.update_text(self.query_one("#editor-pane", Editor).get_content())
                self.query_one("#preview-pane", Preview).update_content(self.buffer.text)
        
        self.update_view_visibility()
        self.query_one("#status-bar").update(self.get_status_text())

    def action_save_file(self) -> None:
        if self.buffer:
            if self.state.mode == "edit":
                self.buffer.update_text(self.query_one("#editor-pane", Editor).get_content())
            self.buffer.save()
            self.state.dirty = False
            self.query_one("#status-bar").update(self.get_status_text())
            if self.state.mode == "view":
                self.query_one("#preview-pane", Preview).update_content(self.buffer.text)

    async def on_file_selected(self, message: FileSelected) -> None:
        if self.state.dirty:
            result = await self.push_screen(ConfirmDialog())
            if result == "cancel":
                return
            elif result == "discard":
                # Discard changes in buffer
                if self.buffer:
                    self.buffer = None
                self.state.dirty = False
            elif result == "save":
                # Save changes in buffer
                if self.buffer:
                    if self.state.mode == "edit":
                        self.buffer.update_text(self.query_one("#editor-pane", Editor).get_content())
                    self.buffer.save()
                self.state.dirty = False

        self.state.current_file = message.path
        self.buffer = MarkdownBuffer.load(message.path)
        self.state.dirty = False
        
        self.query_one("#preview-pane", Preview).update_content(self.buffer.text)
        if self.state.mode == "edit":
            self.query_one("#editor-pane", Editor).update_content(self.buffer.text)
            
        self.query_one("#status-bar").update(self.get_status_text())

    def on_content_changed(self, message: ContentChanged) -> None:
        if self.state.mode == "edit" and self.buffer:
            new_text = self.query_one("#editor-pane", Editor).get_content()
            if self.buffer.text != new_text:
                self.buffer.update_text(new_text)
                self.state.dirty = True
                self.query_one("#status-bar").update(self.get_status_text())

    async def action_quit(self) -> None:
        if self.state.dirty:
            result = await self.push_screen(ConfirmDialog())
            if result == "save":
                self.action_save_file()
                self.exit()
            elif result == "discard":
                self.exit()
            else:  # cancel
                pass
        else:
            self.exit()

if __name__ == "__main__":
    import sys
    from pathlib import Path
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
    app = MdViewApp(root)
    app.run()
