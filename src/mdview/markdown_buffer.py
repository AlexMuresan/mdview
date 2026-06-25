from dataclasses import dataclass
from pathlib import Path


@dataclass
class MarkdownBuffer:
    path: Path | None
    text: str
    dirty: bool = False

    @classmethod
    def load(cls, path: Path) -> "MarkdownBuffer":
        content = path.read_text(encoding="utf-8")
        return cls(path=path, text=content, dirty=False)

    def update_text(self, text: str) -> None:
        if self.text != text:
            self.text = text
            self.dirty = True

    def save(self) -> None:
        if self.path and self.dirty:
            self.path.write_text(self.text, encoding="utf-8")
            self.dirty = False
