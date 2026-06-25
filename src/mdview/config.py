from dataclasses import dataclass
from pathlib import Path
from typing import Literal


@dataclass
class AppState:
    root_path: Path
    current_file: Path | None = None
    mode: Literal["view", "edit"] = "view"
    sidebar_visible: bool = True
    show_hidden: bool = False
    dirty: bool = False
