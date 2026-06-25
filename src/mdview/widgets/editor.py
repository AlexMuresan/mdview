from textual.app import ComposeResult
from textual.widgets import TextArea
from textual.containers import Vertical
from textual.message import Message


class ContentChanged(Message):
    def __init__(self) -> None:
        super().__init__()


class Editor(Vertical):
    def compose(self) -> ComposeResult:
        yield TextArea(id="text-area")

    def update_content(self, content: str) -> None:
        self.query_one("#text-area", TextArea).text = content

    def get_content(self) -> str:
        return self.query_one("#text-area", TextArea).text

    def on_text_area_changed(self, event: any) -> None:
        self.post_message(ContentChanged())
