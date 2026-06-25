from unittest.mock import patch

import pytest

from mdview.app import MdViewApp
from mdview.widgets.dialogs import ConfirmDialog
from mdview.widgets.preview import Preview
from mdview.widgets.sidebar import FileSelected


@pytest.mark.asyncio
async def test_initial_file_is_loaded(tmp_path):
    markdown_file = tmp_path / "start.md"
    markdown_file.write_text("# Expected", encoding="utf-8")
    app = MdViewApp(tmp_path, initial_file=markdown_file)

    async with app.run_test() as pilot:
        await pilot.pause()

        assert app.state.current_file == markdown_file
        assert app.buffer is not None
        assert app.buffer.text == "# Expected"
        assert (
            app.query_one(Preview).query_one("#markdown-content").source == "# Expected"
        )


@pytest.mark.asyncio
async def test_failed_open_preserves_current_document(tmp_path):
    current_file = tmp_path / "current.md"
    current_file.write_text("current", encoding="utf-8")
    missing_file = tmp_path / "missing.md"
    app = MdViewApp(tmp_path, initial_file=current_file)

    async with app.run_test() as pilot:
        await pilot.pause()

        assert app._open_file(missing_file) is False
        assert app.state.current_file == current_file
        assert app.buffer is not None
        assert app.buffer.path == current_file
        assert app.buffer.text == "current"


@pytest.mark.asyncio
async def test_cancel_file_switch_preserves_dirty_document(tmp_path):
    current_file = tmp_path / "current.md"
    current_file.write_text("current", encoding="utf-8")
    next_file = tmp_path / "next.md"
    next_file.write_text("next", encoding="utf-8")
    app = MdViewApp(tmp_path, initial_file=current_file)

    async with app.run_test() as pilot:
        await pilot.pause()
        assert app.buffer is not None
        app.buffer.update_text("changed")
        app.state.dirty = True

        app.on_file_selected(FileSelected(next_file))
        await pilot.pause()
        assert isinstance(app.screen, ConfirmDialog)

        assert await pilot.click("#cancel") is True
        await pilot.pause()

        assert not isinstance(app.screen, ConfirmDialog)
        assert app.state.current_file == current_file
        assert app.buffer.path == current_file
        assert app.buffer.text == "changed"


@pytest.mark.asyncio
async def test_save_before_file_switch_persists_changes(tmp_path):
    current_file = tmp_path / "current.md"
    current_file.write_text("current", encoding="utf-8")
    next_file = tmp_path / "next.md"
    next_file.write_text("next", encoding="utf-8")
    app = MdViewApp(tmp_path, initial_file=current_file)

    async with app.run_test() as pilot:
        await pilot.pause()
        assert app.buffer is not None
        app.buffer.update_text("changed")
        app.state.dirty = True

        app.on_file_selected(FileSelected(next_file))
        await pilot.pause()
        assert await pilot.click("#save") is True
        await pilot.pause()

        assert current_file.read_text(encoding="utf-8") == "changed"
        assert app.state.current_file == next_file
        assert app.buffer.path == next_file
        assert app.buffer.text == "next"


@pytest.mark.asyncio
async def test_dirty_quit_uses_dialog_result(tmp_path):
    markdown_file = tmp_path / "current.md"
    markdown_file.write_text("current", encoding="utf-8")
    app = MdViewApp(tmp_path, initial_file=markdown_file)

    async with app.run_test() as pilot:
        await pilot.pause()
        assert app.buffer is not None
        app.buffer.update_text("changed")
        app.state.dirty = True

        with patch.object(app, "exit") as exit_mock:
            app.action_quit()
            await pilot.pause()
            assert await pilot.click("#discard") is True
            await pilot.pause()

            exit_mock.assert_called_once()


@pytest.mark.asyncio
async def test_focus_shortcuts(tmp_path):
    markdown_file = tmp_path / "current.md"
    markdown_file.write_text("current", encoding="utf-8")
    app = MdViewApp(tmp_path, initial_file=markdown_file)

    async with app.run_test() as pilot:
        await pilot.pause()
        await pilot.press("ctrl+o")
        assert app.focused is not None
        assert app.focused.id == "file-tree"

        await pilot.press("escape")
        assert app.focused is not None
        assert app.focused.id == "markdown-content"
