---
name: frameio-download
description: Download all videos/files from a Frame.io share link (next.frame.io/share/..., f.io) into a local folder. Use whenever the user asks to download, grab or save Frame.io videos or assets.
---

# Frame.io download

Run the script (do not click through the browser by hand):

```bash
uv run "D:/Code/frameio-downloader/frameio_dl.py" "<share-url>" "<out-dir>"
```

- Run it in the background; large shares take minutes.
- Re-running skips files already saved.
- Afterwards compare the file count and total size with what the share page shows, and ffprobe each video.
- If the page changed and nothing downloads, rerun with `--headed` and update the button labels in the script.
- Repo: `frameio-downloader` on GitHub. If missing locally, `gh repo clone frameio-downloader D:/Code/frameio-downloader`.
