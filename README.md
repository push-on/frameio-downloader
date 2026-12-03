# frameio-downloader

Downloads every file from a public Frame.io (`next.frame.io/share/...`) link.

```powershell
uv run frameio_dl.py "<share-url>" "<out-dir>"
```

- Needs `uv` and Google Chrome. Dependencies install on first run.
- Uses the share page's own **Download All > Download in Browser** buttons, so the share must allow downloads.
- Files that already exist in the output folder are skipped, so re-running resumes.
- `--list` prints the file names without saving; `--match TEXT` saves only matching names.
- `--headed` shows the browser window.
- Subfolder structure is not preserved.

## Claude Code skill

Copy `skill/SKILL.md` to `~/.claude/skills/frameio-download/SKILL.md`.
