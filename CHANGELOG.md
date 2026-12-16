# Changelog

## 0.1.0 — 2026-12-16

First public release.

- Fetch an X post and its whole author thread as a clean text digest
  (default) or structured JSON (`--json`).
- Thread reconstruction: root walk-up, author self-reply chain,
  replies by others separated, quoted posts followed recursively.
- Note-tweet (long post) full text with `t.co` links expanded.
- `--mode post` for a single post via the syndication endpoint only.
- `--media` downloads photo attachments (small variant);
  `--media-dir` / `$X_THREAD_MEDIA_DIR` choose the destination.
- Proxy environment respected; `--direct-network` bypasses it
  fail-closed.
- Offline unit tests for URL parsing and text helpers.
