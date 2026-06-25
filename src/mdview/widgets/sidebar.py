from textual.app import ComposeResult
from textual.widgets import Tree
from textual.message import Message
from textual.containers import Vertical
from pathlib import Path
from mdview.paths import list_children, is_markdown_file


class FileSelected(Message):
    def __init__(self, path: Path) -> None:
        super().__init__()
        self.path = path


class Sidebar(Vertical):
    def compose(self) -> ComposeResult:
        yield Tree("Files", id="file-tree")

    def refresh(
        self, root_path: Path | None = None, show_hidden: bool | None = None, **kwargs
    ) -> None:
        if root_path is not None and show_hidden is not None:
            self.show_hidden = show_hidden
            self.root_path = root_path
            tree = self.query_one("#file-tree", Tree)
            tree.clear()
            root_node = tree.root
            root_node.set_label(root_path.name)
            root_node.data = root_path
            self._populate_node(root_node, root_path, show_hidden)
        super().refresh(**kwargs)

    def _populate_node(self, node, current_path: Path, show_hidden: bool) -> None:
        children = list_children(current_path, show_hidden)
        for entry in children:
            child_node = node.add(entry.path.name, expand=False)
            child_node.data = entry.path
            if not entry.is_dir:
                child_node.expandable = False

    def _handle_path(self, path: Path) -> None:
        if path.is_file():
            if is_markdown_file(path):
                self.post_message(FileSelected(path))
            else:
                self.app.notify(
                    f"Not a markdown file: {path.name}", severity="information"
                )
        elif path.is_dir():
            self.app.notify(f"Selected directory: {path.name}", severity="information")
        else:
            self.app.notify(f"Unknown type for: {path.name}", severity="error")

    def on_tree_expanded(self, event: Tree.Expanded) -> None:
        node = event.node
        path = node.data
        if path:
            if not isinstance(path, Path):
                path = Path(path)
            if path.is_dir():
                if not node.children:
                    self._populate_node(node, path, self.show_hidden)
            else:
                self._handle_path(path)

    def on_tree_selected(self, event: Tree.Selected) -> None:
        path = event.node.data
        if path:
            if not isinstance(path, Path):
                path = Path(path)
            self._handle_path(path)
