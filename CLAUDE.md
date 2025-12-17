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
```

## Architecture

```
j                      # Bash wrapper
src/
  cli.py               # CLI entry point
  parser.py            # Smart to-do detection
  file_manager.py      # Daily notes & master list I/O
  config.py            # Config loading (MVP)
  editor.py            # Editor mode (MVP)
  sync.py              # Bidirectional sync (MVP)
```

## Default Vault Location

`~/jot/` with structure:
```
daily/
  2025-12-17.md
master-todos.md
```

## Smart Parsing

Detected as to-do:
- `+` at start (e.g., `+ pick up laundry`)
- `todo` keyword anywhere
- `need to`, `i need to` phrases

Everything else is a note.

## Config (MVP)

Config file: `~/.config/jot/config.toml`

```toml
vault_path = "~/jot/"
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
