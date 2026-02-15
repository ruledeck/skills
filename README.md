# ruledeck

Browser-based markdown editor for AI agent instruction files (CLAUDE.md / AGENTS.md).

## Install

```bash
npx skills add ruledeck/ruledeck
```

## What it does

When invoked, ruledeck launches a local web server (localhost:8000) with a split-pane markdown editor:

- **Left pane**: Text editor with monospace font
- **Right pane**: Live markdown preview

It automatically detects which agent is running:

| Agent | File edited |
|:------|:------------|
| Claude Code | `CLAUDE.md` |
| Other agents (Cursor, Copilot, etc.) | `AGENTS.md` |

## Features

- Dark theme UI (Catppuccin Mocha)
- Live markdown preview (headings, lists, code blocks, tables, blockquotes)
- Save with Cmd+S / Ctrl+S
- Tab key for indentation
- Unsaved changes indicator
- Auto port detection (falls back to 8001+ if 8000 is busy)
- Template generation when file doesn't exist
- Zero external dependencies (Python stdlib only)

## Usage

After installation, invoke the skill:

```
/ruledeck
```

A browser window opens automatically. Edit your file, save, and click "Stop" when done.

## Requirements

- Python 3.10+

## License

MIT
