from textual.app import ComposeResult
from textual.widgets import Markdown
from textual.containers import Vertical


class FocusableMarkdown(Markdown, can_focus=True):
    pass


class Preview(Vertical):
    def compose(self) -> ComposeResult:
        yield FocusableMarkdown("# Welcome to mdview", id="markdown-content")

    def update_content(self, content: str) -> None:
        markdown = self.query_one("#markdown-content", FocusableMarkdown)
        markdown.update(content)
