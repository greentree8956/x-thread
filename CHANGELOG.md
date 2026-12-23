# Changelog

## Unreleased

- Expanded the offline test suite from 7 to 24 tests: mirror/oembed and
  decorated status URLs, payload shaping (`links_of`, photo-only
  `photos_of`, quoted-post shaping in `to_tweet`), candidate-ID
  extraction (primary and fallback paths), note-tweet and article
  full-text recovery, media-path extension rules, and JSON/render
  diagnostics. All tests run offline with no dependencies.
- README: added a "Running the tests" section documenting the
  dependency-free runner used by CI, plus `pytest` as an alternative.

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
