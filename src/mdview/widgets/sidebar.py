from textual.app import ComposeResult
from textual.widgets import Tree
from textual.message import Message
from textual.containers import Vertical
from pathlib import Path
from mdview.paths import list_children

class FileSelected(Message):
    def __init__(self, path: Path) -> None:
        super().__init__()
        self.path = path

class Sidebar(Vertical):
    def compose(self) -> ComposeResult:
        yield Tree("Files", id="file-tree")

    def refresh(self, root_path: Path, show_hidden: bool) -> None:
        self.show_hidden = show_hidden
        self.root_path = root_path
        tree = self.query_one("#file-tree", Tree)
        tree.clear()
        root_node = tree.root
        root_node.set_label(root_path.name)
        root_node.set_data(root_path)
        self._populate_node(root_node, root_path, show_hidden)

    def _populate_node(self, node, current_path: Path, show_hidden: bool) -> None:
        children = list_children(current_path, show_hidden)
        for entry in children:
            child_node = node.add(entry.path.name, expand=False)
            child_node.set_data(entry.path)
            if entry.is_dir:
                # We don't populate subdirectories immediately.
                # We'll do it when the node is expanded.
                pass

    def on_tree_expanded(self, event: any) -> None:
        node = event.node
        path = node.data
        if path and path.is_dir():
            # Check if already populated to avoid duplicates
            if not node.children:
                self._populate_node(node, path, self.show_hidden)

    def on_tree_selected(self, event: any) -> None:
        path = event.node.data
        if path and path.is_file():
            from mdview.paths import is_markdown_file
            if is_markdown_file(path):
                self.post_message(FileSelected(path))
            else:
                # For now, just ignore.
                pass
