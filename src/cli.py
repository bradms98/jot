"""CLI entry point for jot."""

import sys

from .parser import parse_input, parse_item
from .file_manager import add_items, list_todos
from .editor import open_editor_for_input, EditorError
from .config import load_config


def main() -> int:
    """Main entry point."""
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
