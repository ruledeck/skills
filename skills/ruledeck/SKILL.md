---
name: ruledeck
description: >
  Edit CLAUDE.md / AGENTS.md in a browser-based markdown editor.
  Launches a local server on localhost:8000 with a live preview editor.
  Automatically detects Claude Code (edits CLAUDE.md) or other agents (edits AGENTS.md).
disable-model-invocation: true
allowed-tools: Bash(python3 *)
---

# ruledeck

Browser-based markdown editor for CLAUDE.md / AGENTS.md.

## Usage

Run the editor server in the background:

```bash
python3 $SKILL_DIR/scripts/server.py
```

The browser opens automatically. If not, access the URL shown in the terminal.

## Features

- Dark theme markdown editor with live preview
- Left pane: text editor / Right pane: markdown preview
- Save with Cmd+S (Ctrl+S)
- Tab key inserts indentation
- Unsaved changes indicator in status bar

## Stopping

- Click the "Stop" button in the UI
- Or press Ctrl+C in the terminal

## Notes

- Automatically finds an available port if 8000 is in use
- Creates a template file if CLAUDE.md / AGENTS.md doesn't exist
