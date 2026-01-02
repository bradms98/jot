"""CLI entry point for jot."""

import sys

from .parser import parse_input, parse_item
from .file_manager import add_items, list_todos
from .editor import open_editor_for_input, EditorError
from .config import load_config

HELP_TEXT = """\
j - Quick note and to-do capture for Obsidian

Usage:
  j                         Open editor for multi-line input
  j <text>                  Add note or to-do
  j --list [n]              Show top n incomplete to-dos (default: 10)
  j --help, -h              Show this help message

Syntax:
  j + pick up laundry       To-do (+ prefix)
  j todo call mom           To-do (todo keyword)
  j need to fix bug         To-do (need to phrase)
  j server ip is 1.1.1.1    Note (no to-do markers)

Multiple items (use semicolon delimiter):
  j "+ task one ; note text ; todo task two"

Editor mode:
  Running j with no arguments opens $EDITOR for multi-line input.
  Each line is parsed independently. Lines starting with # are ignored.

Config: ~/jot/config.toml (optional)
  list_limit = 10           Number of to-dos shown by --list
  vault_path = "~/jot/"     Location of vault
"""


def main() -> int:
    """Main entry point."""
    # Check for --help/-h flag
    if len(sys.argv) >= 2 and sys.argv[1] in ('--help', '-h'):
        print(HELP_TEXT, end='')
        return 0

    # Check for --list flag
    if len(sys.argv) >= 2 and sys.argv[1] == '--list':
        config = load_config()
        limit = config.list_limit

        # Check if user provided custom limit
        if len(sys.argv) >= 3:
            try:
                limit = int(sys.argv[2])
            except ValueError:
                print(f'Error: Invalid limit "{sys.argv[2]}". Must be a number.')
                return 1

        # Get todos from master list
        todos = list_todos(limit=limit, vault_path=config.vault_path)

        if not todos:
            print('No incomplete to-dos found.')
            return 0

        # Print numbered list
        for i, todo in enumerate(todos, start=1):
            print(f'{i}. {todo}')

        return 0

    # If no arguments, open editor mode
    if len(sys.argv) < 2:
        try:
            lines = open_editor_for_input()
        except EditorError as e:
            print(f'Error: {e}')
            return 1

        if not lines:
            print('No items entered.')
            return 0

        # Parse each line independently (no semicolon delimiter needed)
        items = [parse_item(line) for line in lines]
    else:
        # Join all args (in case user didn't quote)
        text = ' '.join(sys.argv[1:])

        # Parse input with semicolon delimiter
        items = parse_input(text, delimiter=';')

    # Filter out empty items
    items = [item for item in items if item.content]

    if not items:
        print('No items to add.')
        return 0

    # Add to vault
    todos_added, notes_added = add_items(items)

    # Report what was added
    from datetime import date
    today = date.today().isoformat()

    parts = []
    if todos_added:
        parts.append(f'{todos_added} to-do{"s" if todos_added != 1 else ""}')
    if notes_added:
        parts.append(f'{notes_added} note{"s" if notes_added != 1 else ""}')

    if parts:
        print(f'Added {" and ".join(parts)} to {today}')
    else:
        print('No new items added (may be duplicates).')

    return 0


if __name__ == '__main__':
    sys.exit(main())
