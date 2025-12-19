# CLAUDE.md - j

Quick note and to-do capture CLI for Obsidian.

## Project Status

- **POC**: Complete
- **MVP**: Not started
- **v1.0**: Not started

See `PRD.md` for full milestone details.

## Quick Reference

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

## Architecture

```
j                      # Bash wrapper
src/
  cli.py               # CLI entry point
  parser.py            # Smart to-do detection
  file_manager.py      # Daily notes & master list I/O
  config.py            # Config loading (POC)
  editor.py            # Editor mode (POC)
  sync.py              # Bidirectional sync (MVP)
```

## Default Vault Location

`~/jot/` with structure:
```
daily/
  2025-12-17.md
master-todos.md
config.toml          # Optional config file
```

## Smart Parsing

Detected as to-do:
- `+` at start (e.g., `+ pick up laundry`)
- `todo` keyword anywhere
- `need to`, `i need to` phrases

Everything else is a note.

## Editor Mode (POC)

Running `j` with no arguments opens `$EDITOR` for multi-line input.

Features:
- Creates temp file with `.md` extension for syntax highlighting
- Each line parsed independently (no semicolon delimiter needed)
- Lines starting with `#` are comments and ignored
- Secure temp file handling:
  - Files created with 0600 permissions (owner read/write only)
  - Content overwritten with random data before deletion
- Helpful header comments guide user on usage

## Config (POC)

Config file: `~/jot/config.toml` (optional)

Basic settings supported in POC:
```toml
list_limit = 10           # Number of todos shown by --list
vault_path = "~/jot/"     # Location of vault
```

Full config (MVP):
```toml
vault_path = "~/jot/"
list_limit = 10
editor = "$EDITOR"
delimiter = ";"
completed_retention_days = 30
```

## Development

No external dependencies for POC. Python 3.10+ required.

```bash
# Test from project directory
cd /Users/bradengberg/git/jot
./j "+ test todo ; test note"

# Check results
cat ~/jot/daily/$(date +%Y-%m-%d).md
cat ~/jot/master-todos.md
```
