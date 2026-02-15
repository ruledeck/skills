#!/usr/bin/env python3
"""md-editor: Browser-based markdown editor for CLAUDE.md / AGENTS.md"""

import http.server
import json
import os
import pathlib
import signal
import socket
import sys
import threading
import webbrowser

DEFAULT_PORT = 8000
HOST = "localhost"

CLAUDE_MD_TEMPLATE = """\
# Project Instructions for Claude Code

## Overview

<!-- プロジェクトの概要を記述してください -->

## Coding Standards

<!-- コーディング規約やパターンを定義してください -->

## Important Rules

<!-- Claudeが従うべき重要なルールを記述してください -->
"""

AGENTS_MD_TEMPLATE = """\
# Project Instructions for AI Agents

## Overview

<!-- プロジェクトの概要を記述してください -->

## Coding Standards

<!-- コーディング規約やパターンを定義してください -->

## Important Rules

<!-- AIエージェントが従うべき重要なルールを記述してください -->
"""

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>md-editor: {{FILENAME}}</title>
<style>
  :root {
    --bg-base: #1e1e2e;
    --bg-surface: #252540;
    --bg-overlay: #2d2d44;
    --bg-editor: #1a1a2e;
    --border: #3d3d5c;
    --text-primary: #cdd6f4;
    --text-secondary: #a6adc8;
    --text-muted: #6c7086;
    --accent: #89b4fa;
    --accent-hover: #74c7ec;
    --green: #a6e3a1;
    --yellow: #f9e2af;
    --red: #f38ba8;
    --peach: #fab387;
    --font-mono: "SF Mono", "Fira Code", "JetBrains Mono", Menlo, Consolas, monospace;
    --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", system-ui, sans-serif;
  }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body {
    font-family: var(--font-sans);
    background: var(--bg-base);
    color: var(--text-primary);
    height: 100vh;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 20px;
    background: var(--bg-surface);
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  .file-badge {
    display: flex;
    align-items: center;
    gap: 8px;
    font-weight: 600;
    font-size: 15px;
    color: var(--accent);
  }
  .file-badge svg { width: 18px; height: 18px; }
  .spacer { flex: 1; }
  .status {
    font-size: 13px;
    color: var(--text-muted);
    display: flex;
    align-items: center;
    gap: 6px;
    transition: color 0.2s;
  }
  .status .dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: var(--green);
    transition: background 0.2s;
  }
  .status.unsaved .dot { background: var(--yellow); }
  .status.saving .dot { background: var(--accent); animation: pulse 0.8s infinite; }
  .status.error .dot { background: var(--red); }
  @keyframes pulse { 0%,100% { opacity: 1; } 50% { opacity: 0.3; } }
  button {
    padding: 6px 14px;
    border-radius: 6px;
    border: 1px solid var(--border);
    background: var(--bg-overlay);
    color: var(--text-primary);
    font-size: 13px;
    cursor: pointer;
    display: flex;
    align-items: center;
    gap: 6px;
    transition: all 0.15s;
  }
  button:hover { background: var(--border); }
  button.primary {
    background: var(--accent);
    color: var(--bg-base);
    border-color: var(--accent);
    font-weight: 600;
  }
  button.primary:hover { background: var(--accent-hover); border-color: var(--accent-hover); }
  button.danger { color: var(--red); border-color: var(--red); }
  button.danger:hover { background: var(--red); color: var(--bg-base); }
  .kbd {
    font-size: 11px;
    padding: 1px 5px;
    border-radius: 3px;
    background: rgba(255,255,255,0.08);
    color: var(--text-muted);
  }
  main {
    display: flex;
    flex: 1;
    overflow: hidden;
  }
  .pane {
    flex: 1;
    display: flex;
    flex-direction: column;
    overflow: hidden;
  }
  .pane + .pane { border-left: 1px solid var(--border); }
  .pane-header {
    padding: 8px 16px;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    color: var(--text-muted);
    background: var(--bg-surface);
    border-bottom: 1px solid var(--border);
    flex-shrink: 0;
  }
  #editor {
    flex: 1;
    width: 100%;
    padding: 20px;
    background: var(--bg-editor);
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: 14px;
    line-height: 1.7;
    border: none;
    outline: none;
    resize: none;
    tab-size: 2;
  }
  #preview {
    flex: 1;
    padding: 20px;
    overflow-y: auto;
    background: var(--bg-base);
    line-height: 1.7;
  }
  #preview h1 { font-size: 1.8em; margin: 0.6em 0 0.4em; color: var(--accent); border-bottom: 1px solid var(--border); padding-bottom: 0.3em; }
  #preview h2 { font-size: 1.4em; margin: 0.8em 0 0.4em; color: var(--accent-hover); }
  #preview h3 { font-size: 1.15em; margin: 0.6em 0 0.3em; color: var(--peach); }
  #preview p { margin: 0.5em 0; }
  #preview code {
    font-family: var(--font-mono);
    font-size: 0.9em;
    background: var(--bg-overlay);
    padding: 2px 6px;
    border-radius: 4px;
    color: var(--peach);
  }
  #preview pre {
    background: var(--bg-editor);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 16px;
    margin: 0.8em 0;
    overflow-x: auto;
  }
  #preview pre code { background: none; padding: 0; color: var(--text-primary); }
  #preview a { color: var(--accent); text-decoration: none; }
  #preview a:hover { text-decoration: underline; }
  #preview ul, #preview ol { padding-left: 1.5em; margin: 0.5em 0; }
  #preview li { margin: 0.2em 0; }
  #preview li::marker { color: var(--text-muted); }
  #preview hr { border: none; border-top: 1px solid var(--border); margin: 1.5em 0; }
  #preview blockquote {
    border-left: 3px solid var(--accent);
    padding: 0.5em 1em;
    margin: 0.8em 0;
    color: var(--text-secondary);
    background: var(--bg-overlay);
    border-radius: 0 6px 6px 0;
  }
  #preview strong { color: var(--yellow); }
  #preview em { color: var(--text-secondary); font-style: italic; }
  #preview table { border-collapse: collapse; width: 100%; margin: 0.8em 0; }
  #preview th, #preview td { border: 1px solid var(--border); padding: 8px 12px; text-align: left; }
  #preview th { background: var(--bg-surface); font-weight: 600; }
  .shutdown-overlay {
    position: fixed; inset: 0;
    background: rgba(0,0,0,0.8);
    display: flex; align-items: center; justify-content: center;
    z-index: 100;
  }
  .shutdown-msg {
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 40px;
    text-align: center;
  }
  .shutdown-msg h2 { margin-bottom: 8px; }
  .shutdown-msg p { color: var(--text-muted); }
  @media (max-width: 768px) {
    main { flex-direction: column; }
    .pane + .pane { border-left: none; border-top: 1px solid var(--border); }
  }
</style>
</head>
<body>

<header>
  <div class="file-badge">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/>
      <polyline points="14 2 14 8 20 8"/>
    </svg>
    <span id="filename">{{FILENAME}}</span>
  </div>
  <div class="spacer"></div>
  <div class="status" id="status">
    <span class="dot"></span>
    <span class="label">Saved</span>
  </div>
  <button class="primary" id="btn-save" title="Save">
    Save <span class="kbd">&#8984;S</span>
  </button>
  <button class="danger" id="btn-stop" title="Stop Server">Stop</button>
</header>

<main>
  <div class="pane">
    <div class="pane-header">Editor</div>
    <textarea id="editor" spellcheck="false" placeholder="Start writing..."></textarea>
  </div>
  <div class="pane">
    <div class="pane-header">Preview</div>
    <div id="preview"></div>
  </div>
</main>

<script>
const editor = document.getElementById('editor');
const preview = document.getElementById('preview');
const statusEl = document.getElementById('status');
const statusLabel = statusEl.querySelector('.label');
const btnSave = document.getElementById('btn-save');
const btnStop = document.getElementById('btn-stop');

let originalContent = '';
let debounceTimer = null;

function setStatus(state, text) {
  statusEl.className = 'status ' + state;
  statusLabel.textContent = text;
}

function renderMarkdown(src) {
  let html = src;

  // code blocks
  html = html.replace(/```(\w*)\n([\s\S]*?)```/g, (_, lang, code) => {
    const escaped = code.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
    return '<pre><code class="lang-' + lang + '">' + escaped + '</code></pre>';
  });

  // inline code
  html = html.replace(/`([^`\n]+)`/g, '<code>$1</code>');

  // blockquote
  html = html.replace(/^>\s?(.*$)/gm, '<blockquote><p>$1</p></blockquote>');

  // headings
  html = html.replace(/^#### (.*$)/gm, '<h4>$1</h4>');
  html = html.replace(/^### (.*$)/gm, '<h3>$1</h3>');
  html = html.replace(/^## (.*$)/gm, '<h2>$1</h2>');
  html = html.replace(/^# (.*$)/gm, '<h1>$1</h1>');

  // horizontal rule
  html = html.replace(/^---$/gm, '<hr>');

  // bold + italic
  html = html.replace(/\*\*\*([^*]+)\*\*\*/g, '<strong><em>$1</em></strong>');
  html = html.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
  html = html.replace(/\*([^*]+)\*/g, '<em>$1</em>');

  // links
  html = html.replace(/\[([^\]]+)\]\(([^)]+)\)/g, '<a href="$2" target="_blank">$1</a>');

  // images
  html = html.replace(/!\[([^\]]*)\]\(([^)]+)\)/g, '<img src="$2" alt="$1" style="max-width:100%">');

  // tables
  html = html.replace(/^(\|.+\|)\n(\|[-| :]+\|)\n((?:\|.+\|\n?)*)/gm, (_, header, sep, body) => {
    const ths = header.split('|').filter(c => c.trim()).map(c => '<th>' + c.trim() + '</th>').join('');
    const rows = body.trim().split('\n').map(row => {
      const tds = row.split('|').filter(c => c.trim()).map(c => '<td>' + c.trim() + '</td>').join('');
      return '<tr>' + tds + '</tr>';
    }).join('');
    return '<table><thead><tr>' + ths + '</tr></thead><tbody>' + rows + '</tbody></table>';
  });

  // unordered list
  html = html.replace(/^[\-\*] (.*$)/gm, '<li>$1</li>');
  html = html.replace(/((?:<li>.*<\/li>\n?)+)/g, '<ul>$1</ul>');

  // ordered list
  html = html.replace(/^\d+\. (.*$)/gm, '<li>$1</li>');

  // paragraphs
  html = html.replace(/\n{2,}/g, '\n</p><p>\n');
  html = '<p>' + html + '</p>';

  // cleanup empty paragraphs
  html = html.replace(/<p>\s*<(h[1-4]|pre|ul|ol|table|blockquote|hr)/g, '<$1');
  html = html.replace(/<\/(h[1-4]|pre|ul|ol|table|blockquote)>\s*<\/p>/g, '</$1>');
  html = html.replace(/<p>\s*<hr>\s*<\/p>/g, '<hr>');
  html = html.replace(/<p>\s*<\/p>/g, '');

  // HTML comments
  html = html.replace(/<!--[\s\S]*?-->/g, '<span style="color:var(--text-muted);font-style:italic">$&</span>');

  return html;
}

function updatePreview() {
  preview.innerHTML = renderMarkdown(editor.value);
}

async function loadContent() {
  try {
    const res = await fetch('/api/content');
    const data = await res.json();
    editor.value = data.content;
    originalContent = data.content;
    document.getElementById('filename').textContent = data.filename;
    document.title = 'md-editor: ' + data.filename;
    updatePreview();
    setStatus('', 'Saved');
  } catch (e) {
    setStatus('error', 'Load failed');
  }
}

async function saveContent() {
  setStatus('saving', 'Saving...');
  try {
    const res = await fetch('/api/content', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ content: editor.value }),
    });
    if (res.ok) {
      originalContent = editor.value;
      setStatus('', 'Saved');
    } else {
      setStatus('error', 'Save failed');
    }
  } catch (e) {
    setStatus('error', 'Save failed');
  }
}

async function stopServer() {
  try {
    await fetch('/api/shutdown');
  } catch {}
  document.body.innerHTML = `
    <div class="shutdown-overlay">
      <div class="shutdown-msg">
        <h2>Server Stopped</h2>
        <p>md-editor server has been shut down. You can close this tab.</p>
      </div>
    </div>`;
}

editor.addEventListener('input', () => {
  if (editor.value !== originalContent) {
    setStatus('unsaved', 'Unsaved changes');
  } else {
    setStatus('', 'Saved');
  }
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(updatePreview, 300);
});

editor.addEventListener('keydown', (e) => {
  if (e.key === 'Tab') {
    e.preventDefault();
    const start = editor.selectionStart;
    const end = editor.selectionEnd;
    editor.value = editor.value.substring(0, start) + '  ' + editor.value.substring(end);
    editor.selectionStart = editor.selectionEnd = start + 2;
    editor.dispatchEvent(new Event('input'));
  }
});

document.addEventListener('keydown', (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key === 's') {
    e.preventDefault();
    saveContent();
  }
});

btnSave.addEventListener('click', saveContent);
btnStop.addEventListener('click', () => {
  if (editor.value !== originalContent) {
    if (!confirm('Unsaved changes will be lost. Stop server?')) return;
  }
  stopServer();
});

loadContent();
</script>
</body>
</html>"""


def detect_target_file(project_root: pathlib.Path) -> pathlib.Path:
    is_claude = (
        os.environ.get("CLAUDECODE") == "1"
        or os.environ.get("CLAUDE_CODE_ENTRYPOINT") is not None
    )
    if is_claude:
        return project_root / "CLAUDE.md"
    return project_root / "AGENTS.md"


def ensure_file_exists(filepath: pathlib.Path) -> None:
    if not filepath.exists():
        template = CLAUDE_MD_TEMPLATE if filepath.name == "CLAUDE.md" else AGENTS_MD_TEMPLATE
        filepath.write_text(template, encoding="utf-8")


def read_file(filepath: pathlib.Path) -> str:
    return filepath.read_text(encoding="utf-8")


def write_file(filepath: pathlib.Path, content: str) -> None:
    filepath.write_text(content, encoding="utf-8")


def find_available_port(start: int = DEFAULT_PORT, attempts: int = 10) -> int:
    for offset in range(attempts):
        port = start + offset
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((HOST, port))
                return port
            except OSError:
                continue
    print(f"Error: Ports {start}-{start + attempts - 1} are all in use.", file=sys.stderr)
    sys.exit(1)


class EditorHandler(http.server.BaseHTTPRequestHandler):
    target_file: pathlib.Path

    def do_GET(self):
        if self.path == "/":
            html = HTML_TEMPLATE.replace("{{FILENAME}}", self.target_file.name)
            self._respond(200, "text/html", html)
        elif self.path == "/api/content":
            content = read_file(self.target_file)
            self._respond_json(200, {
                "content": content,
                "filename": self.target_file.name,
                "filepath": str(self.target_file),
            })
        elif self.path == "/api/shutdown":
            self._respond_json(200, {"status": "shutting_down"})
            threading.Thread(target=self.server.shutdown, daemon=True).start()
        else:
            self._respond(404, "text/plain", "Not Found")

    def do_POST(self):
        if self.path == "/api/content":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length))
            write_file(self.target_file, body["content"])
            self._respond_json(200, {"status": "saved"})
        else:
            self._respond(404, "text/plain", "Not Found")

    def _respond(self, code, content_type, body):
        self.send_response(code)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(body.encode("utf-8"))

    def _respond_json(self, code, data):
        self._respond(code, "application/json", json.dumps(data, ensure_ascii=False))

    def log_message(self, format, *args):
        pass


def main():
    no_browser = "--no-browser" in sys.argv
    project_root = pathlib.Path.cwd()
    target_file = detect_target_file(project_root)
    ensure_file_exists(target_file)

    port = find_available_port()
    EditorHandler.target_file = target_file

    server = http.server.HTTPServer((HOST, port), EditorHandler)
    url = f"http://{HOST}:{port}"

    print(f"md-editor: Editing {target_file.name}")
    print(f"md-editor: {url}")
    print(f"md-editor: Press Ctrl+C to stop")

    if not no_browser:
        webbrowser.open(url)

    def shutdown_handler(sig, frame):
        print("\nmd-editor: Shutting down...")
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGINT, shutdown_handler)
    signal.signal(signal.SIGTERM, shutdown_handler)

    try:
        server.serve_forever()
    finally:
        server.server_close()
        print("md-editor: Server stopped.")


if __name__ == "__main__":
    main()
