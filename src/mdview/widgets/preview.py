from textual.app import ComposeResult
from textual.widgets import Markdown
from textual.containers import Vertical

class Preview(Vertical):
    def compose(self) -> ComposeResult:
        yield Markdown("# Welcome to mdview", id="markdown-content")

    def update_content(self, content: str) -> None:
        self.query_one("#markdown-content", Markdown).update(content)
