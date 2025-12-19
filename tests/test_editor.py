"""Tests for editor module."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, MagicMock, mock_open
import subprocess

# Add parent directory to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.editor import get_editor, open_editor_for_input, EditorError


class TestGetEditor(unittest.TestCase):
    """Tests for get_editor() function."""

    def test_get_editor_with_env_var(self):
        """Test get_editor returns $EDITOR when set."""
        with patch.dict(os.environ, {'EDITOR': 'vim'}):
            self.assertEqual(get_editor(), 'vim')

    def test_get_editor_with_custom_editor(self):
        """Test get_editor with various editors."""
        test_editors = ['emacs', 'code', 'subl', 'atom']
        for editor in test_editors:
            with patch.dict(os.environ, {'EDITOR': editor}):
                self.assertEqual(get_editor(), editor)

    def test_get_editor_without_env_var(self):
        """Test get_editor returns nano when $EDITOR not set."""
        with patch.dict(os.environ, {}, clear=True):
            self.assertEqual(get_editor(), 'nano')

    def test_get_editor_with_empty_env_var(self):
        """Test get_editor with empty $EDITOR."""
        with patch.dict(os.environ, {'EDITOR': ''}):
            # Empty string is falsy, should return nano
            self.assertEqual(get_editor(), 'nano')


class TestOpenEditorForInput(unittest.TestCase):
    """Tests for open_editor_for_input() function."""

    def test_basic_input(self):
        """Test basic editor input with simple lines."""
        mock_content = """# Enter your notes and todos below
+ pick up laundry
todo call mom
server ip is 1.1.1.1
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run') as mock_run:
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        expected = ['+ pick up laundry', 'todo call mom', 'server ip is 1.1.1.1']
        self.assertEqual(result, expected)

    def test_filters_comments(self):
        """Test that lines starting with # are filtered out."""
        mock_content = """# This is a comment
+ task one
# Another comment
note text
## Markdown heading should be filtered
regular line
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        self.assertNotIn('# This is a comment', result)
        self.assertNotIn('# Another comment', result)
        self.assertNotIn('## Markdown heading should be filtered', result)
        self.assertEqual(result, ['+ task one', 'note text', 'regular line'])

    def test_filters_empty_lines(self):
        """Test that empty lines are filtered out."""
        mock_content = """+ task one

note text


another note
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        self.assertEqual(result, ['+ task one', 'note text', 'another note'])
        self.assertEqual(len(result), 3)

    def test_strips_whitespace(self):
        """Test that lines are stripped of leading/trailing whitespace."""
        mock_content = """  + task with leading space
trailing space here   
	tab prefixed line
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        self.assertEqual(result, [
            '+ task with leading space',
            'trailing space here',
            'tab prefixed line'
        ])

    def test_empty_editor_content(self):
        """Test editor with no content returns empty list."""
        mock_content = """# Enter your notes and todos below
# All comments
# Nothing to see here
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        self.assertEqual(result, [])

    def test_editor_not_found(self):
        """Test EditorError raised when editor not found."""
        with patch('src.editor.get_editor', return_value='nonexistent-editor'):
            with patch('subprocess.run', side_effect=FileNotFoundError()):
                with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                    with patch('os.write'):
                        with patch('os.close'):
                            with patch('os.unlink'):
                                with self.assertRaises(EditorError) as ctx:
                                    open_editor_for_input()

        self.assertIn('not found', str(ctx.exception))
        self.assertIn('nonexistent-editor', str(ctx.exception))

    def test_editor_fails_with_exit_code(self):
        """Test EditorError raised when editor exits with error code."""
        error = subprocess.CalledProcessError(1, 'vim')
        with patch('src.editor.get_editor', return_value='vim'):
            with patch('subprocess.run', side_effect=error):
                with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                    with patch('os.write'):
                        with patch('os.close'):
                            with patch('os.unlink'):
                                with self.assertRaises(EditorError) as ctx:
                                    open_editor_for_input()

        self.assertIn('failed', str(ctx.exception))
        self.assertIn('vim', str(ctx.exception))

    def test_temp_file_cleanup(self):
        """Test that temp file is cleaned up even on error."""
        mock_content = "+ task"
        mock_unlink = MagicMock()

        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink', mock_unlink):
                                    result = open_editor_for_input()

        mock_unlink.assert_called_once_with('/tmp/test.md')

    def test_temp_file_cleanup_on_error(self):
        """Test temp file cleanup happens even when editor fails."""
        mock_unlink = MagicMock()
        error = subprocess.CalledProcessError(1, 'vim')

        with patch('src.editor.get_editor', return_value='vim'):
            with patch('subprocess.run', side_effect=error):
                with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                    with patch('os.write'):
                        with patch('os.close'):
                            with patch('os.unlink', mock_unlink):
                                with self.assertRaises(EditorError):
                                    open_editor_for_input()

        mock_unlink.assert_called_once_with('/tmp/test.md')

    def test_unicode_content(self):
        """Test handling of Unicode characters in editor content."""
        mock_content = """+ task with emoji 🎉
note with unicode café
chinese characters 你好
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        self.assertEqual(result, [
            '+ task with emoji 🎉',
            'note with unicode café',
            'chinese characters 你好'
        ])

    def test_mixed_line_endings(self):
        """Test handling of different line ending styles."""
        # Unix (LF) style - this is what split('\n') expects
        mock_content = "+ task one\nnote two\n+ task three"

        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        self.assertEqual(result, ['+ task one', 'note two', '+ task three'])

    def test_comment_mid_line(self):
        """Test that # mid-line doesn't filter the line."""
        mock_content = """use server #3 for testing
C# programming note
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        self.assertIn('use server #3 for testing', result)
        self.assertIn('C# programming note', result)

    def test_temp_file_has_md_extension(self):
        """Test that temp file is created with .md extension."""
        mock_mkstemp = MagicMock(return_value=(1, '/tmp/jot-test.md'))
        mock_content = "+ task"

        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', mock_mkstemp):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    result = open_editor_for_input()

        # Check that mkstemp was called with .md suffix
        call_kwargs = mock_mkstemp.call_args[1]
        self.assertEqual(call_kwargs['suffix'], '.md')
        self.assertEqual(call_kwargs['prefix'], 'jot-')


class TestEditorIntegrationWithParser(unittest.TestCase):
    """Test editor integration with parser module."""

    def test_editor_lines_parsed_correctly(self):
        """Test that editor output integrates with parser correctly."""
        from src.parser import parse_item

        mock_content = """# Comments should be ignored
+ pick up laundry
todo call mom
server ip is 1.1.1.1
need to buy milk
"""
        with patch('src.editor.get_editor', return_value='nano'):
            with patch('subprocess.run'):
                with patch('pathlib.Path.read_text', return_value=mock_content):
                    with patch('tempfile.mkstemp', return_value=(1, '/tmp/test.md')):
                        with patch('os.write'):
                            with patch('os.close'):
                                with patch('os.unlink'):
                                    lines = open_editor_for_input()

        # Parse each line
        items = [parse_item(line) for line in lines]

        self.assertEqual(len(items), 4)
        self.assertTrue(items[0].is_todo)  # + pick up laundry
        self.assertTrue(items[1].is_todo)  # todo call mom
        self.assertFalse(items[2].is_todo)  # server ip
        self.assertTrue(items[3].is_todo)  # need to buy milk


if __name__ == '__main__':
    unittest.main()
