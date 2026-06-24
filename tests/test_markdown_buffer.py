import pytest
from pathlib import Path
from mdview.markdown_buffer import MarkdownBuffer

def test_load_existing_markdown_file(tmp_path):
    file = tmp_path / "test.md"
    content = "# Hello\nWorld"
    file.write_text(content, encoding="utf-8")
    
    buffer = MarkdownBuffer.load(file)
    assert buffer.path == file
    assert buffer.text == content
    assert buffer.dirty is False

def test_update_marks_dirty(tmp_path):
    file = tmp_path / "test.md"
    file.write_text("original", encoding="utf-8")
    buffer = MarkdownBuffer.load(file)
    
    buffer.update_text("new content")
    assert buffer.dirty is True
    assert buffer.text == "new content"

def test_update_no_change_no_dirty(tmp_path):
    file = tmp_path / "test.md"
    file.write_text("original", encoding="utf-8")
    buffer = MarkdownBuffer.load(file)
    
    buffer.update_text("original")
    assert buffer.dirty is False

def test_save_clears_dirty(tmp_path):
    file = tmp_path / "test.md"
    file.write_text("original", encoding="utf-8")
    buffer = MarkdownBuffer.load(file)
    
    buffer.update_text("changed")
    assert buffer.dirty is True
    
    buffer.save()
    assert buffer.dirty is False
    assert file.read_text(encoding="utf-8") == "changed"
