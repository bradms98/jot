# jot

Quick note and to-do capture CLI for Obsidian.

## Quick Start

```bash
# Run from project directory
./j "+ task ; note text ; todo another task"

# Or after symlinking to ~/.local/bin
j "+ pick up laundry ; server ip is 1.1.1.1"

# No quotes needed for single items without ;
j + pick up laundry
j todo call mom

# Editor mode (opens $EDITOR for multi-line input)
j                 # Each line parsed independently, # lines are comments

# List todos
j --list          # Show top 10 (or config limit)
j --list 5        # Show top 5
```

## Installation

1. Clone or download the repository
2. Make the wrapper executable: `chmod +x j`
3. Optionally symlink to your PATH: `ln -s /path/to/jot/j ~/.local/bin/j`

## Customizing Your Obsidian Vault Path

By default, jot stores notes in `~/jot/`. To use a different Obsidian vault:

### Option 1: Config File (Recommended)

Create `~/jot/config.toml`:

```toml
vault_path = "/Users/yourname/Library/Mobile Documents/com~apple~CloudDocs/Obsidian Vault"
list_limit = 10
```

Replace the path with your actual Obsidian vault location.

### Option 2: Environment Variable

Set the `JOT_VAULT_PATH` environment variable before running:

```bash
export JOT_VAULT_PATH="/path/to/your/vault"
j "+ my note"
```

### Finding Your Obsidian Vault Path

1. Open Obsidian and go to Settings → About
2. Look for "Vault folder" which shows the absolute path
3. Or use Finder: Open Obsidian, then in the menu bar select "Show vault in Finder" to see the path

## Vault Structure

jot expects this structure in your vault:

```
your-vault/
  daily/
    2026-02-27.md
    2026-02-28.md
    ...
  master-todos.md
  config.toml          # Optional config file
```

Daily notes are created automatically with the format `YYYY-MM-DD.md`.

## Smart Parsing

Items are automatically detected as to-dos based on:
- `+` at start (e.g., `+ pick up laundry`)
- `todo` keyword anywhere
- `need to`, `i need to` phrases

Everything else is treated as a note.

## Editor Mode

Running `j` with no arguments opens your `$EDITOR` for multi-line input:

- Each line is parsed independently (no semicolon needed)
- Lines starting with `#` are treated as comments and ignored
- Temp files are securely deleted with content overwritten

## Configuration

Create `~/jot/config.toml` (or in your custom vault path) for these options:

```toml
vault_path = "~/jot/"           # Location of your vault
list_limit = 10                 # Number of todos shown by --list
editor = "$EDITOR"              # Editor to use for multi-line input
delimiter = ";"                 # Delimiter for splitting multiple items
completed_retention_days = 30   # Keep completed items for N days
```

## Architecture

```
j                      # Bash wrapper
src/
  cli.py               # CLI entry point
  parser.py            # Smart to-do detection
  file_manager.py      # Daily notes & master list I/O
  config.py            # Config loading
  editor.py            # Editor mode
  sync.py              # Bidirectional sync (coming soon)
```

## Requirements

Python 3.10 or higher. No external dependencies for the POC.

## Project Status

- **POC**: Complete
- **MVP**: Not started
- **v1.0**: Not started

See `PRD.md` for full milestone details.

## Development

```bash
# Test from project directory
cd /path/to/jot
./j "test note ; + test todo"

# Check results
cat ~/jot/daily/$(date +%Y-%m-%d).md
cat ~/jot/master-todos.md
```
