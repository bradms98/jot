"""Integration tests for CLI with editor mode."""

import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cli import main
from src.parser import ParsedItem


class TestCLIEditorMode(unittest.TestCase):
    """Tests for CLI editor mode integration."""

    def test_no_args_triggers_editor(self):
        """Test that calling CLI with no args opens editor."""
        mock_content = "+ task one\nnote text"

        with patch('sys.argv', ['j']):
            with patch('src.editor.get_editor', return_value='nano'):
                with patch('subprocess.run'):
                    with patch('pathlib.Path.read_text', return_value=mock_content):
                        with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                            with patch('os.write'):
                                with patch('os.close'):
                                    with patch('os.unlink'):
                                        with patch('src.cli.add_items', return_value=(1, 1)):
                                            result = main()

        self.assertEqual(result, 0)

    def test_editor_error_returns_exit_code(self):
        """Test that EditorError causes non-zero exit."""
        from src.editor import EditorError

        with patch('sys.argv', ['j']):
            with patch('src.editor.open_editor_for_input', side_effect=EditorError('test error')):
                with patch('builtins.print'):
                    result = main()

        self.assertEqual(result, 1)

    def test_empty_editor_returns_zero(self):
        """Test that empty editor content returns 0 (no error)."""
        mock_content = "# only comments\n\n"

        with patch('sys.argv', ['j']):
            with patch('src.editor.get_editor', return_value='nano'):
                with patch('subprocess.run'):
                    with patch('pathlib.Path.read_text', return_value=mock_content):
                        with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                            with patch('os.write'):
                                with patch('os.close'):
                                    with patch('os.unlink'):
                                        with patch('builtins.print'):
                                            result = main()

        self.assertEqual(result, 0)

    def test_args_triggers_normal_mode(self):
        """Test that providing args doesn't trigger editor."""
        with patch('sys.argv', ['j', '+ task']):
            with patch('src.cli.add_items', return_value=(1, 0)):
                with patch('builtins.print'):
                    result = main()

        self.assertEqual(result, 0)

    def test_editor_lines_parsed_independently(self):
        """Test that each editor line is parsed independently (no semicolon splitting)."""
        mock_content = "+ task one\nnote with ; semicolon\n+ task two"
        mock_add_items = MagicMock(return_value=(2, 1))

        with patch('sys.argv', ['j']):
            with patch('src.editor.get_editor', return_value='nano'):
                with patch('subprocess.run'):
                    with patch('pathlib.Path.read_text', return_value=mock_content):
                        with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                            with patch('os.write'):
                                with patch('os.close'):
                                    with patch('os.unlink'):
                                        with patch('src.cli.add_items', mock_add_items):
                                            with patch('builtins.print'):
                                                result = main()

        # Check that add_items was called
        mock_add_items.assert_called_once()
        items = mock_add_items.call_args[0][0]

        # Should have 3 items (no semicolon splitting in editor mode)
        self.assertEqual(len(items), 3)

        # The note should contain the semicolon
        note_item = items[1]
        self.assertFalse(note_item.is_todo)
        self.assertIn(';', note_item.content)

    def test_editor_mode_filtering(self):
        """Test that editor mode filters comments and empty lines before parsing."""
        mock_content = """# This is a comment
+ task one
# Another comment

note text
"""
        mock_add_items = MagicMock(return_value=(1, 1))

        with patch('sys.argv', ['j']):
            with patch('src.editor.get_editor', return_value='nano'):
                with patch('subprocess.run'):
                    with patch('pathlib.Path.read_text', return_value=mock_content):
                        with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                            with patch('os.write'):
                                with patch('os.close'):
                                    with patch('os.unlink'):
                                        with patch('src.cli.add_items', mock_add_items):
                                            with patch('builtins.print'):
                                                result = main()

        items = mock_add_items.call_args[0][0]
        self.assertEqual(len(items), 2)  # Only 2 items, comments filtered


if __name__ == '__main__':
    unittest.main()
