"""CLI entry point for jot."""

import sys

from .parser import parse_input
from .file_manager import add_items


def main() -> int:
    """Main entry point."""
    # For POC: simple one-liner mode only
    # Collect all arguments as the input text
    if len(sys.argv) < 2:
        print('Usage: jot "<notes and todos separated by ;>"')
        print('Example: jot "[] pick up laundry ; server ip is 1.1.1.1"')
        return 1

    # Join all args (in case user didn't quote)
    text = ' '.join(sys.argv[1:])

    # Parse input
    items = parse_input(text, delimiter=';')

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
