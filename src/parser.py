"""Smart parsing to detect to-dos vs notes."""

import re
from dataclasses import dataclass


@dataclass
class ParsedItem:
    """A parsed item - either a to-do or a note."""
    content: str
    is_todo: bool
    is_completed: bool = False


# Patterns that indicate a to-do item
TODO_PATTERNS = [
    r'^\+\s*',                # + at start (todo marker)
    r'\btodo\b',              # "todo" anywhere
    r'\bto-do\b',             # "to-do" anywhere
    r'\bneed to\b',           # "need to" anywhere
    r'\bi need to\b',         # "i need to" anywhere
]

# Compiled patterns for efficiency
TODO_REGEX = [re.compile(p, re.IGNORECASE) for p in TODO_PATTERNS]

# Patterns for completed todos (none for now - completion happens in Obsidian)
COMPLETED_PATTERNS = []
COMPLETED_REGEX = [re.compile(p, re.IGNORECASE) for p in COMPLETED_PATTERNS]


def is_todo(text: str) -> bool:
    """Check if text should be classified as a to-do."""
    return any(pattern.search(text) for pattern in TODO_REGEX)


def is_completed(text: str) -> bool:
    """Check if a to-do is marked as completed."""
    return any(pattern.search(text) for pattern in COMPLETED_REGEX)


def clean_todo_text(text: str) -> str:
    """Remove to-do markers from text to get clean content."""
    # Remove + marker at start
    text = re.sub(r'^\+\s*', '', text)
    # Remove "todo:" or "to-do:" prefix
    text = re.sub(r'^\s*(todo|to-do)\s*:?\s*', '', text, flags=re.IGNORECASE)
    # Remove "i need to" or "need to" prefix (keep rest of sentence)
    text = re.sub(r'^\s*i?\s*need to\s+', '', text, flags=re.IGNORECASE)
    return text.strip()


def parse_item(text: str) -> ParsedItem:
    """Parse a single item and classify it."""
    text = text.strip()
    if not text:
        return ParsedItem(content='', is_todo=False)

    if is_todo(text):
        completed = is_completed(text)
        content = clean_todo_text(text)
        return ParsedItem(content=content, is_todo=True, is_completed=completed)
    else:
        return ParsedItem(content=text, is_todo=False)


def parse_input(text: str, delimiter: str = ';') -> list[ParsedItem]:
    """Parse input text into a list of items.

    Args:
        text: Raw input text, may contain multiple items
        delimiter: Character to split multiple items (default: ';')

    Returns:
        List of ParsedItem objects
    """
    items = []

    # Split by delimiter
    parts = text.split(delimiter)

    for part in parts:
        part = part.strip()
        if part:
            items.append(parse_item(part))

    return items
