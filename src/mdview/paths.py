from pathlib import Path
import os
from dataclasses import dataclass
from typing import List


@dataclass
class FileEntry:
    path: Path
    is_dir: bool
    is_markdown: bool


def is_hidden_path(path: Path) -> bool:
    return path.name.startswith(".")


def is_markdown_file(path: Path) -> bool:
    markdown_extensions = {".md", ".markdown", ".mdown", ".mkd"}
    return path.suffix.lower() in markdown_extensions


def list_children(path: Path, show_hidden: bool) -> List[FileEntry]:
    entries = []
    try:
        for item in path.iterdir():
            if not show_hidden and is_hidden_path(item):
                continue

            if item.is_file() and not os.access(item, os.R_OK):
                continue

            entries.append(
                FileEntry(
                    path=item,
                    is_dir=item.is_dir(),
                    is_markdown=item.is_file() and is_markdown_file(item),
                )
            )
    except PermissionError:
        pass

    # Directories appear before files.
    # Sort alphabetically, case-insensitive.
    entries.sort(key=lambda x: (not x.is_dir, x.path.name.lower()))
    return entries
