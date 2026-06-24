import pytest
import os
from pathlib import Path
from mdview.paths import is_hidden_path, is_markdown_file, list_children

def test_is_hidden_path():
    assert is_hidden_path(Path(".bashrc")) is True
    assert is_hidden_path(Path("README.md")) is False
    assert is_hidden_path(Path("folder/.config")) is True

def test_is_markdown_file():
    assert is_markdown_file(Path("test.md")) is True
    assert is_markdown_file(Path("test.markdown")) is True
    assert is_markdown_file(Path("test.mdown")) is True
    assert is_markdown_file(Path("test.mkd")) is True
    assert is_markdown_file(Path("test.MD")) is True
    assert is_markdown_file(Path("test.txt")) is False
    assert is_markdown_file(Path("test.py")) is False

def test_list_children_sorting(tmp_path):
    (tmp_path / "b.md").write_text("")
    (tmp_path / "a.txt").write_text("")
    (tmp_path / "folder").mkdir()
    (tmp_path / "z.md").write_text("")
    
    children = list_children(tmp_path, show_hidden=False)
    
    # Directories before files.
    # Sort alphabetically, case-insensitive.
    # Expected: folder, a.txt, b.md, z.md
    assert children[0].path.name == "folder"
    assert children[0].is_dir is True
    assert children[1].path.name == "a.txt"
    assert children[2].path.name == "b.md"
    assert children[3].path.name == "z.md"

def test_hidden_dotfiles_hidden_by_default(tmp_path):
    (tmp_path / ".hidden").mkdir()
    (tmp_path / "visible.md").write_text("")
    
    children = list_children(tmp_path, show_hidden=False)
    assert len(children) == 1
    assert children[0].path.name == "visible.md"

def test_hidden_dotfiles_shown_when_enabled(tmp_path):
    (tmp_path / ".hidden").mkdir()
    (tmp_path / "visible.md").write_text("")
    
    children = list_children(tmp_path, show_hidden=True)
    assert len(children) == 2
    names = [c.path.name for c in children]
    assert ".hidden" in names
    assert "visible.md" in names

def test_unreadable_file_is_ignored(tmp_path):
    unreadable = tmp_path / "secret.md"
    unreadable.write_text("secret", encoding="utf-8")
    os.chmod(unreadable, 0o000)
    
    try:
        children = list_children(tmp_path, show_hidden=False)
        assert all(c.path != unreadable for c in children)
    finally:
        os.chmod(unreadable, 0o644)
