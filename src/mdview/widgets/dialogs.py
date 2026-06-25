from textual.app import ComposeResult
from textual.screen import ModalScreen
from textual.widgets import Button, Static
from textual.containers import Vertical


class ConfirmDialog(ModalScreen):
    def __init__(
        self, prompt: str = "You have unsaved changes. Save before quitting?"
    ) -> None:
        super().__init__()
        self.prompt = prompt

    def compose(self) -> ComposeResult:
        with Vertical(id="dialog-container"):
            yield Static(self.prompt, id="dialog-text")
            yield Button("Save", variant="primary", id="save")
            yield Button("Discard", variant="error", id="discard")
            yield Button("Cancel", variant="default", id="cancel")

    def on_button_pressed(self, event: any) -> None:
        if event.button.id == "save":
            self.dismiss("save")
        elif event.button.id == "discard":
            self.dismiss("discard")
        elif event.button.id == "cancel":
            self.dismiss("cancel")
