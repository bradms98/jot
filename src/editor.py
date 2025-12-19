"""Editor mode for multi-line input."""

import os
import subprocess
import tempfile
from pathlib import Path


class EditorError(Exception):
    """Raised when editor operations fail."""
    pass


def get_editor() -> str:
    """Get the user's preferred editor from $EDITOR, fallback to nano."""
    return os.environ.get('EDITOR') or 'nano'


def open_editor_for_input() -> list[str]:
    """
    Open editor for multi-line input.
    Returns list of non-empty lines entered by user.
    Raises EditorError if editor fails.
    """
    editor = get_editor()

    # Create temp file with .md extension and secure permissions (0600 = owner read/write only)
    fd, temp_path = tempfile.mkstemp(suffix='.md', prefix='jot-')

    # Ensure file is only readable/writable by owner
    os.chmod(temp_path, 0o600)

    try:
        # Ensure file descriptor is always closed
        try:
            # Write helpful header comments
            header = """# Enter your notes and todos below
# Lines starting with # are comments and will be ignored
# Each line is treated as a separate item
#
# Examples:
#   + pick up laundry
#   todo call mom
#   server ip is 1.1.1.1
#

"""
            os.write(fd, header.encode('utf-8'))
        finally:
            os.close(fd)

        # Open editor via subprocess
        try:
            result = subprocess.run([editor, temp_path], check=True)
        except subprocess.CalledProcessError as e:
            raise EditorError(f"Editor '{editor}' failed with exit code {e.returncode}")
        except FileNotFoundError:
            raise EditorError(f"Editor '{editor}' not found. Set $EDITOR to a valid editor.")

        # Read content
        path = Path(temp_path)
        content = path.read_text()

        # Filter out comments and empty lines
        lines = []
        for line in content.split('\n'):
            stripped = line.strip()
            # Skip comments and empty lines
            if stripped and not stripped.startswith('#'):
                lines.append(stripped)

        return lines

    finally:
        # Secure cleanup: overwrite file content before deletion
        try:
            path = Path(temp_path)
            if path.exists():
                # Overwrite with random data to prevent recovery
                file_size = path.stat().st_size
                if file_size > 0:
                    with open(temp_path, 'wb') as f:
                        f.write(os.urandom(file_size))
                        f.flush()
                        os.fsync(f.fileno())

                # Delete the file
                os.unlink(temp_path)
        except OSError:
            # Best effort cleanup - still attempt deletion even if overwrite fails
            try:
                os.unlink(temp_path)
            except OSError:
                pass
