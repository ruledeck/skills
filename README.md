# ruledeck

Browser-based markdown editor for AI agent instruction files.

Edit your `CLAUDE.md` or `AGENTS.md` in a split-pane editor with live markdown preview — right from your terminal.

## Quick Start

### 1. Install

```bash
npx skills add ruledeck/skills
```

Select your agents when prompted (Claude Code, Cursor, Copilot, etc.).

### 2. Use

In your AI agent, invoke the skill:

```
/ruledeck
```

A browser window opens at `http://localhost:8000` with the editor.

### 3. Edit & Save

- Edit your markdown in the left pane
- See live preview in the right pane
- Press **Cmd+S** (or **Ctrl+S**) to save
- Click **Stop** when done

## How it works

```
You type /ruledeck
       ↓
Agent detects environment
       ↓
┌──────────────────────┐
│ Claude Code?         │
│   → edits CLAUDE.md  │
│ Other agent?         │
│   → edits AGENTS.md  │
└──────────────────────┘
       ↓
localhost:8000 opens in browser
       ↓
┌─────────────────────────────────┐
│  CLAUDE.md          │ Preview   │
│                     │           │
│  # My Rules         │ My Rules  │
│  ## Standards        │ Standards │
│  - Use TypeScript    │ • Use ... │
│                     │           │
│         [Save ⌘S]  [Stop]      │
└─────────────────────────────────┘
```

## Features

- **Auto-detection**: Claude Code → `CLAUDE.md`, other agents → `AGENTS.md`
- **Live preview**: Headings, lists, code blocks, tables, blockquotes, bold, italic, links
- **Dark theme**: Catppuccin Mocha color scheme
- **Keyboard shortcuts**: Cmd+S / Ctrl+S to save, Tab for indent
- **Status indicator**: Shows saved / unsaved / saving state
- **Smart port**: Falls back to 8001+ if 8000 is busy
- **Template generation**: Creates a starter file if none exists
- **Zero dependencies**: Python 3 standard library only

## Requirements

- Python 3.10+

## Manual usage (without skill invocation)

```bash
# Claude Code
python3 .claude/skills/ruledeck/scripts/server.py

# Other agents
python3 .agents/skills/ruledeck/scripts/server.py
```

## License

MIT
