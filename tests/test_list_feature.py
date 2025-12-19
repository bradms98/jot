"""Tests for --list flag and config file support."""

import unittest
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cli import main
from src.config import load_config, Config
from src.file_manager import list_todos, write_master_todos


class TestConfigLoading(unittest.TestCase):
    """Tests for config.py - configuration loading."""

    def setUp(self):
        """Create a temporary directory for test vault."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.config_path = self.temp_dir / 'config.toml'

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.temp_dir)

    def test_load_config_with_missing_file(self):
        """Test that missing config file returns defaults."""
        with patch('src.config.CONFIG_PATH', self.config_path):
            config = load_config()
            self.assertEqual(config.list_limit, 10)
            self.assertEqual(config.vault_path, Path.home() / 'jot')

    def test_load_config_with_valid_toml(self):
        """Test loading valid TOML config."""
        self.config_path.write_text("""
list_limit = 20
vault_path = "~/test-vault"
""")
        
        with patch('src.config.CONFIG_PATH', self.config_path):
            config = load_config()
            self.assertEqual(config.list_limit, 20)
            self.assertEqual(config.vault_path, Path.home() / 'test-vault')

    def test_load_config_with_invalid_toml(self):
        """Test that invalid TOML falls back to defaults."""
        self.config_path.write_text("# Invalid TOML\n[[[broken")
        
        with patch('src.config.CONFIG_PATH', self.config_path):
            config = load_config()
            # Should return defaults without crashing
            self.assertEqual(config.list_limit, 10)
            self.assertEqual(config.vault_path, Path.home() / 'jot')

    def test_load_config_with_partial_settings(self):
        """Test loading config with only some settings defined."""
        self.config_path.write_text("list_limit = 15\n")
        
        with patch('src.config.CONFIG_PATH', self.config_path):
            config = load_config()
            self.assertEqual(config.list_limit, 15)
            self.assertEqual(config.vault_path, Path.home() / 'jot')  # Default

    def test_load_config_with_invalid_types(self):
        """Test that invalid types in config use defaults."""
        self.config_path.write_text("""
list_limit = "not a number"
vault_path = 123
""")
        
        with patch('src.config.CONFIG_PATH', self.config_path):
            config = load_config()
            # Should catch exception and use defaults
            self.assertIsInstance(config.list_limit, int)
            self.assertIsInstance(config.vault_path, Path)

    def test_vault_path_expansion(self):
        """Test that ~ in vault_path is expanded."""
        self.config_path.write_text('vault_path = "~/my-vault"\n')
        
        with patch('src.config.CONFIG_PATH', self.config_path):
            config = load_config()
            # Path should be expanded
            self.assertNotIn('~', str(config.vault_path))
            self.assertTrue(str(config.vault_path).startswith(str(Path.home())))


class TestListTodos(unittest.TestCase):
    """Tests for list_todos function in file_manager.py."""

    def setUp(self):
        """Create a temporary vault for testing."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.master_path = self.temp_dir / 'master-todos.md'

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.temp_dir)

    def test_list_todos_with_empty_file(self):
        """Test listing todos when master file is empty."""
        self.master_path.write_text("")
        todos = list_todos(limit=10, vault_path=self.temp_dir)
        self.assertEqual(todos, [])

    def test_list_todos_with_missing_file(self):
        """Test listing todos when master file doesn't exist."""
        todos = list_todos(limit=10, vault_path=self.temp_dir)
        self.assertEqual(todos, [])

    def test_list_todos_returns_incomplete_only(self):
        """Test that only incomplete todos are returned."""
        todos_data = [
            ('Task one', '2025-12-17', False),
            ('Task two', '2025-12-16', False),
            ('Completed task', '2025-12-15', True),
            ('Task three', '2025-12-14', False),
        ]
        write_master_todos(self.master_path, todos_data)
        
        result = list_todos(limit=10, vault_path=self.temp_dir)
        
        # Should have 3 incomplete todos
        self.assertEqual(len(result), 3)
        self.assertIn('Task one', result[0])
        self.assertIn('Task two', result[1])
        self.assertIn('Task three', result[2])
        # Completed task should not be in result
        self.assertNotIn('Completed task', str(result))

    def test_list_todos_respects_limit(self):
        """Test that limit parameter works correctly."""
        todos_data = [
            (f'Task {i}', '2025-12-17', False)
            for i in range(20)
        ]
        write_master_todos(self.master_path, todos_data)
        
        # Test limit of 5
        result = list_todos(limit=5, vault_path=self.temp_dir)
        self.assertEqual(len(result), 5)
        
        # Test limit of 15
        result = list_todos(limit=15, vault_path=self.temp_dir)
        self.assertEqual(len(result), 15)
        
        # Test limit greater than available
        result = list_todos(limit=50, vault_path=self.temp_dir)
        self.assertEqual(len(result), 20)

    def test_list_todos_format(self):
        """Test that todos are formatted correctly."""
        todos_data = [
            ('Pick up laundry', '2025-12-17', False),
        ]
        write_master_todos(self.master_path, todos_data)
        
        result = list_todos(limit=10, vault_path=self.temp_dir)
        
        self.assertEqual(len(result), 1)
        # Should have format: [ ] Text [[date]]
        self.assertEqual(result[0], '[ ] Pick up laundry [[2025-12-17]]')

    def test_list_todos_default_limit(self):
        """Test that default limit is 10."""
        todos_data = [
            (f'Task {i}', '2025-12-17', False)
            for i in range(15)
        ]
        write_master_todos(self.master_path, todos_data)
        
        result = list_todos(vault_path=self.temp_dir)  # No limit specified
        self.assertEqual(len(result), 10)


class TestListCLI(unittest.TestCase):
    """Tests for --list flag in CLI."""

    def setUp(self):
        """Create a temporary vault for testing."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.master_path = self.temp_dir / 'master-todos.md'
        self.config_path = self.temp_dir / 'config.toml'

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.temp_dir)

    def test_list_flag_with_no_todos(self):
        """Test --list when there are no todos."""
        # Create empty master file
        self.master_path.write_text("")
        
        with patch('sys.argv', ['j', '--list']):
            with patch('src.cli.load_config', return_value=Config(vault_path=self.temp_dir)):
                with patch('builtins.print') as mock_print:
                    result = main()
        
        self.assertEqual(result, 0)
        mock_print.assert_called_once_with('No incomplete to-dos found.')

    def test_list_flag_with_todos(self):
        """Test --list displays todos correctly."""
        todos_data = [
            ('Task one', '2025-12-17', False),
            ('Task two', '2025-12-16', False),
            ('Task three', '2025-12-15', False),
        ]
        write_master_todos(self.master_path, todos_data)
        
        with patch('sys.argv', ['j', '--list']):
            with patch('src.cli.load_config', return_value=Config(list_limit=10, vault_path=self.temp_dir)):
                with patch('builtins.print') as mock_print:
                    result = main()
        
        self.assertEqual(result, 0)
        # Should print 3 numbered items
        self.assertEqual(mock_print.call_count, 3)
        
        # Check format: "1. [ ] Task one [[2025-12-17]]"
        calls = [str(call) for call in mock_print.call_args_list]
        self.assertIn('1. [ ] Task one [[2025-12-17]]', calls[0])
        self.assertIn('2. [ ] Task two [[2025-12-16]]', calls[1])
        self.assertIn('3. [ ] Task three [[2025-12-15]]', calls[2])

    def test_list_flag_with_custom_limit(self):
        """Test --list with custom limit argument."""
        todos_data = [
            (f'Task {i}', '2025-12-17', False)
            for i in range(10)
        ]
        write_master_todos(self.master_path, todos_data)
        
        with patch('sys.argv', ['j', '--list', '3']):
            with patch('src.cli.load_config', return_value=Config(vault_path=self.temp_dir)):
                with patch('builtins.print') as mock_print:
                    result = main()
        
        self.assertEqual(result, 0)
        # Should print exactly 3 items
        self.assertEqual(mock_print.call_count, 3)

    def test_list_flag_with_invalid_limit(self):
        """Test --list with invalid limit shows error."""
        with patch('sys.argv', ['j', '--list', 'abc']):
            with patch('src.cli.load_config', return_value=Config(vault_path=self.temp_dir)):
                with patch('builtins.print') as mock_print:
                    result = main()
        
        self.assertEqual(result, 1)  # Error exit code
        mock_print.assert_called_once()
        error_msg = str(mock_print.call_args)
        self.assertIn('Invalid limit', error_msg)
        self.assertIn('abc', error_msg)

    def test_list_flag_uses_config_limit(self):
        """Test --list uses limit from config file."""
        todos_data = [
            (f'Task {i}', '2025-12-17', False)
            for i in range(20)
        ]
        write_master_todos(self.master_path, todos_data)
        
        # Config sets limit to 7
        with patch('sys.argv', ['j', '--list']):
            with patch('src.cli.load_config', return_value=Config(list_limit=7, vault_path=self.temp_dir)):
                with patch('builtins.print') as mock_print:
                    result = main()
        
        self.assertEqual(result, 0)
        # Should print 7 items (from config)
        self.assertEqual(mock_print.call_count, 7)

    def test_list_flag_custom_limit_overrides_config(self):
        """Test that command-line limit overrides config."""
        todos_data = [
            (f'Task {i}', '2025-12-17', False)
            for i in range(20)
        ]
        write_master_todos(self.master_path, todos_data)
        
        # Config says 7, but command line says 3
        with patch('sys.argv', ['j', '--list', '3']):
            with patch('src.cli.load_config', return_value=Config(list_limit=7, vault_path=self.temp_dir)):
                with patch('builtins.print') as mock_print:
                    result = main()
        
        self.assertEqual(result, 0)
        # Should print 3 items (from command line, not config)
        self.assertEqual(mock_print.call_count, 3)


class TestEdgeCases(unittest.TestCase):
    """Edge case tests for --list functionality."""

    def setUp(self):
        """Create a temporary vault for testing."""
        self.temp_dir = Path(tempfile.mkdtemp())
        self.master_path = self.temp_dir / 'master-todos.md'

    def tearDown(self):
        """Clean up temporary directory."""
        shutil.rmtree(self.temp_dir)

    def test_list_with_zero_limit(self):
        """Test --list with limit of 0 returns empty list."""
        todos_data = [
            ('Task one', '2025-12-17', False),
        ]
        write_master_todos(self.master_path, todos_data)
        
        result = list_todos(limit=0, vault_path=self.temp_dir)
        # With limit 0, should return empty list
        self.assertEqual(len(result), 0)

    def test_list_with_negative_limit(self):
        """Test --list with negative limit (edge case in Python slicing)."""
        todos_data = [
            ('Task one', '2025-12-17', False),
            ('Task two', '2025-12-16', False),
        ]
        write_master_todos(self.master_path, todos_data)
        
        # Python list slicing with negative indices has special behavior
        # This documents actual behavior (may want to add validation in future)
        result = list_todos(limit=-1, vault_path=self.temp_dir)
        # list[:- 1] returns all but the last element
        self.assertEqual(len(result), 1)

    def test_list_with_very_large_limit(self):
        """Test --list with extremely large limit."""
        todos_data = [
            ('Task one', '2025-12-17', False),
            ('Task two', '2025-12-16', False),
        ]
        write_master_todos(self.master_path, todos_data)
        
        result = list_todos(limit=99999, vault_path=self.temp_dir)
        # Should return only available todos (2)
        self.assertEqual(len(result), 2)

    def test_list_with_special_characters_in_todos(self):
        """Test --list with special characters in todo text."""
        todos_data = [
            ('Task with "quotes"', '2025-12-17', False),
            ("Task with 'apostrophes'", '2025-12-16', False),
            ('Task with emojis 🎉', '2025-12-15', False),
            ('Task with [brackets]', '2025-12-14', False),
        ]
        write_master_todos(self.master_path, todos_data)
        
        result = list_todos(limit=10, vault_path=self.temp_dir)
        
        self.assertEqual(len(result), 4)
        # All special characters should be preserved
        self.assertIn('"quotes"', result[0])
        self.assertIn("'apostrophes'", result[1])
        self.assertIn('🎉', result[2])
        self.assertIn('[brackets]', result[3])

    def test_list_with_malformed_master_file(self):
        """Test --list with malformed master-todos.md."""
        # Write some malformed content
        self.master_path.write_text("""
Not a valid todo line
- This is missing checkbox
[x] This is missing dash
- [x] Valid complete todo [[2025-12-17]]
- [ ] Valid incomplete todo [[2025-12-16]]
Random text
""")
        
        result = list_todos(limit=10, vault_path=self.temp_dir)
        
        # Should only parse valid lines
        self.assertEqual(len(result), 1)
        self.assertIn('Valid incomplete todo', result[0])

    def test_list_with_only_completed_todos(self):
        """Test --list when all todos are completed."""
        todos_data = [
            ('Completed one', '2025-12-17', True),
            ('Completed two', '2025-12-16', True),
        ]
        write_master_todos(self.master_path, todos_data)
        
        with patch('sys.argv', ['j', '--list']):
            with patch('src.cli.load_config', return_value=Config(vault_path=self.temp_dir)):
                with patch('builtins.print') as mock_print:
                    result = main()
        
        self.assertEqual(result, 0)
        mock_print.assert_called_once_with('No incomplete to-dos found.')


if __name__ == '__main__':
    unittest.main()
