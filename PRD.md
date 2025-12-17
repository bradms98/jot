# Jot - Product Requirements Document

## Product Overview

**Jot** is a command-line tool for quick capture of notes and to-dos into an Obsidian-compatible vault. It uses smart parsing to automatically detect to-do items and organizes content by date with a master to-do list aggregating all incomplete tasks.

### Problem Statement

Capturing quick thoughts, notes, and tasks requires too much friction:
- Opening Obsidian, navigating to the right file, formatting correctly
- Losing context when switching between terminal work and note-taking
- No easy way to see all pending to-dos across multiple days

### Solution

A single `jot` command that:
1. Accepts natural language input with smart to-do detection
2. Automatically organizes content into date-based files
3. Maintains a master to-do list with bidirectional sync

---

## Milestones

### POC (Proof of Concept)

**Goal:** Validate core functionality works end-to-end.

**Scope:**
- One-liner CLI mode with semicolon delimiter
- Smart parsing to detect to-dos vs notes
- Create/append to daily note files
- Create/update basic master to-do list
- Hardcoded vault path (`~/jot/`) for simplicity

**Features:**
| Feature | Description |
|---------|-------------|
| One-liner input | `jot "[] task ; note text"` |
| Smart parsing | Detect `todo`, `[]`, `need to`, etc. |
| Daily notes | Create `daily/YYYY-MM-DD.md` with To-Dos and Notes sections |
| Master list | Create `master-todos.md` with all incomplete items |
| Date linking | `[[YYYY-MM-DD]]` links in master list |

**Out of Scope for POC:**
- Config file
- Editor mode (no-args)
- `--vault` and `--here` flags
- Bidirectional sync
- Recently completed section
- AppleScript hotkey

**Success Criteria:**
```bash
$ jot "[] pick up laundry ; server ip is 1.1.1.1"
Added 1 to-do and 1 note to 2025-12-17
```
- Creates `~/jot/daily/2025-12-17.md` with correct sections
- Creates/updates `~/jot/master-todos.md` with the to-do

**Deliverables:**
- `src/parser.py` - Smart parsing logic
- `src/file_manager.py` - Daily notes and master list I/O
- `src/cli.py` - CLI entry point
- `jot` - Bash wrapper script

---

### MVP (Minimum Viable Product)

**Goal:** Full-featured CLI ready for daily personal use.

**Scope:**
- Everything from POC, plus:
- Config file support (TOML)
- Editor mode for multi-line input
- Vault path customization via flags
- Bidirectional sync for completions
- Recently completed section with auto-purge

**Features:**
| Feature | Description |
|---------|-------------|
| Config file | `~/.config/jot/config.toml` |
| Editor mode | `jot` (no args) opens configured editor |
| `--vault` flag | Override vault path for single run |
| `--here` flag | Use current directory as vault |
| `--sync` command | Sync completions from master to daily notes |
| Recently completed | Completed items move to separate section |
| Auto-purge | Remove completed items older than N days |

**Config Options:**
```toml
vault_path = "~/jot/"
editor = "$EDITOR"
delimiter = ";"
completed_retention_days = 30
```

**Success Criteria:**
- Config file is read and applied
- `jot` opens editor, parses saved content
- `jot --vault /path "note"` writes to specified vault
- `jot --here "note"` writes to current directory
- `jot --sync` updates daily notes from master list edits
- Completed items auto-purge after retention period

**Deliverables:**
- `src/config.py` - Config file loading
- `src/editor.py` - Editor integration
- `src/sync.py` - Bidirectional sync logic
- `config.example.toml` - Example config file

---

### v1.0 (Release)

**Goal:** Polished tool ready for sharing/distribution.

**Scope:**
- Everything from MVP, plus:
- AppleScript hotkey for GUI capture
- Installation script (symlink)
- Full documentation
- Error handling and edge cases

**Features:**
| Feature | Description |
|---------|-------------|
| AppleScript dialog | Multi-line text entry popup |
| Hotkey setup | Documentation for System Settings |
| Symlink installer | Script to install `jot` to PATH |
| README | Full usage documentation |
| Error handling | Graceful failures with helpful messages |

**Success Criteria:**
- Hotkey triggers text dialog, commits to vault
- `./install.sh` creates `/usr/local/bin/jot` symlink
- README covers installation, usage, config
- Invalid input, missing files, etc. handled gracefully

**Deliverables:**
- `hotkey/jot-dialog.applescript` - AppleScript dialog
- `hotkey/README.md` - Hotkey setup instructions
- `install.sh` - Installation script
- `README.md` - Full documentation

---

## Future Enhancements (Post v1.0)

These are out of scope for v1.0 but documented for future consideration:

| Feature | Description |
|---------|-------------|
| Web/MCP access | Capture from Claude web via MCP server |
| Raycast extension | Native Raycast integration for macOS |
| Swift app | Native macOS menu bar app |
| Tags | `#tag` support for categorization |
| Search | `jot --search "keyword"` |
| Due dates | `todo by Friday: task` parsing |
| Recurring todos | `todo weekly: review PRs` |

---

## Technical Specifications

### Smart Parsing Rules

**Detected as To-Do (case-insensitive):**
- Contains: `todo`, `to-do`
- Contains: `need to`, `i need to`
- Starts with: `[]`, `[ ]`, `[x]`, `[X]`, `- [ ]`, `- [x]`

**Everything else:** Note

### File Formats

**Daily Note (`daily/YYYY-MM-DD.md`):**
```markdown
# YYYY-MM-DD

## To-Dos
- [ ] Task from today

## Notes
- Note from today
```

**Master To-Do (`master-todos.md`):**
```markdown
# Master To-Do List

- [ ] Incomplete task [[YYYY-MM-DD]]

## Recently Completed
- [x] Completed task [[YYYY-MM-DD]] (completed: YYYY-MM-DD)
```

### Directory Structure

```
~/jot/                    # Default vault
  daily/
    2025-12-17.md
  master-todos.md

~/.config/jot/
  config.toml             # User configuration

/Users/bradengberg/git/jot/   # Project source
  jot                     # Executable
  src/
    cli.py
    parser.py
    file_manager.py
    config.py
    editor.py
    sync.py
  hotkey/
    jot-dialog.applescript
    README.md
  config.example.toml
  README.md
  PRD.md                  # This file
```

---

## Revision History

| Date | Version | Changes |
|------|---------|---------|
| 2025-12-17 | 0.1 | Initial PRD created |
