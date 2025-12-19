"""File operations for daily notes and master to-do list."""

import os
import re
from datetime import date
from pathlib import Path

from .parser import ParsedItem


def get_vault_path() -> Path:
    """Get the vault path. For POC, hardcoded to ~/jot/."""
    return Path.home() / 'jot'


def ensure_vault_exists(vault_path: Path) -> None:
    """Create vault and daily directory if they don't exist."""
    daily_path = vault_path / 'daily'
    daily_path.mkdir(parents=True, exist_ok=True)


def get_daily_note_path(vault_path: Path, note_date: date) -> Path:
    """Get path to daily note file."""
    return vault_path / 'daily' / f'{note_date.isoformat()}.md'


def get_master_todo_path(vault_path: Path) -> Path:
    """Get path to master to-do list."""
    return vault_path / 'master-todos.md'


def read_daily_note(path: Path) -> tuple[list[str], list[str]]:
    """Read existing daily note and return (todos, notes).

    Returns empty lists if file doesn't exist.
    """
    if not path.exists():
        return [], []

    content = path.read_text()
    todos = []
    notes = []

    current_section = None
    for line in content.split('\n'):
        if line.strip() == '## To-Dos':
            current_section = 'todos'
        elif line.strip() == '## Notes':
            current_section = 'notes'
        elif line.startswith('- ') and current_section == 'todos':
            todos.append(line[2:].strip())  # Remove "- " prefix
        elif line.startswith('- ') and current_section == 'notes':
            notes.append(line[2:].strip())

    return todos, notes


def write_daily_note(path: Path, note_date: date, todos: list[str], notes: list[str]) -> None:
    """Write daily note file with todos and notes sections."""
    lines = []

    if todos:
        lines.append('## To-Dos')
        for todo in todos:
            # Ensure proper checkbox format
            if not todo.startswith('['):
                todo = f'[ ] {todo}'
            lines.append(f'- {todo}')
        lines.append('')

    if notes:
        lines.append('## Notes')
        for note in notes:
            lines.append(f'- {note}')
        lines.append('')

    path.write_text('\n'.join(lines))


def read_master_todos(path: Path) -> list[tuple[str, str, bool]]:
    """Read master to-do list.

    Returns list of (todo_text, date_str, is_completed).
    """
    if not path.exists():
        return []

    content = path.read_text()
    todos = []

    # Match lines like: - [ ] Task text [[2025-12-17]]
    pattern = r'^- \[([ x])\] (.+?) \[\[(\d{4}-\d{2}-\d{2})\]\]'

    for line in content.split('\n'):
        match = re.match(pattern, line, re.IGNORECASE)
        if match:
            is_completed = match.group(1).lower() == 'x'
            text = match.group(2).strip()
            date_str = match.group(3)
            todos.append((text, date_str, is_completed))

    return todos


def write_master_todos(path: Path, todos: list[tuple[str, str, bool]]) -> None:
    """Write master to-do list.

    Args:
        path: Path to master-todos.md
        todos: List of (todo_text, date_str, is_completed)
    """
    lines = []

    # Separate incomplete and completed
    incomplete = [(t, d, c) for t, d, c in todos if not c]
    completed = [(t, d, c) for t, d, c in todos if c]

    for text, date_str, _ in incomplete:
        lines.append(f'- [ ] {text} [[{date_str}]]')

    if completed:
        lines.append('')
        lines.append('## Recently Completed')
        for text, date_str, _ in completed:
            lines.append(f'- [x] {text} [[{date_str}]]')

    lines.append('')
    path.write_text('\n'.join(lines))


def list_todos(limit: int = 10, vault_path: Path | None = None) -> list[str]:
    """Return top n incomplete todos from master-todos.md.

    Args:
        limit: Maximum number of todos to return
        vault_path: Optional vault path override

    Returns:
        List of todo strings in format "[ ] Text [[date]]"
    """
    if vault_path is None:
        vault_path = get_vault_path()

    master_path = get_master_todo_path(vault_path)

    if not master_path.exists():
        return []

    # Read master todos and filter for incomplete ones
    all_todos = read_master_todos(master_path)
    incomplete = [(text, date_str) for text, date_str, is_completed in all_todos if not is_completed]

    # Return first 'limit' items formatted
    result = []
    for text, date_str in incomplete[:limit]:
        result.append(f'[ ] {text} [[{date_str}]]')

    return result


def add_items(items: list[ParsedItem], vault_path: Path | None = None) -> tuple[int, int]:
    """Add parsed items to daily note and master to-do list.

    Args:
        items: List of ParsedItem from parser
        vault_path: Optional vault path override

    Returns:
        Tuple of (todos_added, notes_added)
    """
    if vault_path is None:
        vault_path = get_vault_path()

    ensure_vault_exists(vault_path)

    today = date.today()
    daily_path = get_daily_note_path(vault_path, today)
    master_path = get_master_todo_path(vault_path)

    # Read existing content
    existing_todos, existing_notes = read_daily_note(daily_path)
    master_todos = read_master_todos(master_path)

    # Extract just the todo text for duplicate checking
    existing_todo_texts = set(
        re.sub(r'^\[[ x]\]\s*', '', t, flags=re.IGNORECASE)
        for t in existing_todos
    )

    todos_added = 0
    notes_added = 0

    for item in items:
        if not item.content:
            continue

        if item.is_todo:
            # Check for duplicates
            if item.content not in existing_todo_texts:
                checkbox = '[x]' if item.is_completed else '[ ]'
                existing_todos.append(f'{checkbox} {item.content}')
                existing_todo_texts.add(item.content)

                # Add to master list
                master_todos.append((item.content, today.isoformat(), item.is_completed))
                todos_added += 1
        else:
            existing_notes.append(item.content)
            notes_added += 1

    # Write updated content
    write_daily_note(daily_path, today, existing_todos, existing_notes)
    write_master_todos(master_path, master_todos)

    return todos_added, notes_added
