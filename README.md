# x-thread

Fetch an X (Twitter) post and its whole author thread as clean text —
no browser, no login, no API key. Built for AI agents and scripts that
need to *read* a post someone linked, not scrape a timeline.

```bash
x-thread https://x.com/awilkinson/status/2127434438682542350
x-thread 2127434438682542350 --json
x-thread <url> --mode post        # single post only, no page fetch
x-thread <url> --media            # also download photo attachments
```

## What it does

Given any post in a thread, it reconstructs the conversation:

1. **Whole tree** — walks up via `in_reply_to_status_id_str` to the root,
   then extends down along the author's self-reply chain.
2. **Replies by others** — collected and printed separately from the
   thread body, so the author's argument stays readable.
3. **Quoted posts** — followed recursively until no new quote appears.
4. **Note tweets (long posts)** — full text recovered, `t.co` links
   expanded. Article bodies embedded in X Articles are not exposed by
   the public endpoints and are not fetched.

Output is a plain-text digest by default (designed to be pasted into an
LLM context), or structured JSON with `--json`.

## How it works

Plain HTTPS only, standard library only (Python 3.10+):

- `cdn.syndication.twimg.com/tweet-result` for post bodies (the public
  embed endpoint, no auth).
- Unauthenticated `x.com` status pages only as an ID index and as the
  source for note-tweet full text. Raw HTML never leaves the script.
- Respects `http_proxy` / `https_proxy` environment variables.
  `--direct-network` bypasses the proxy fail-closed (exit 4, never
  silently falls back).

Exit codes: `0` ok, `2` bad target, `3` start post unavailable,
`4` fetch failed.

## Install

```bash
pip install x-thread        # once published
# or run it directly — it is a single file with no dependencies:
python3 x_thread.py <status-url>
```

## Running the tests

The test suite is fully offline — no network, no fixtures on disk —
and uses plain functions, so it runs with the dependency-free runner
below (the same one CI uses) or under `pytest` if you have it:

```bash
python3 -c "
import tests.test_x_thread as t
for name in sorted(dir(t)):
    if name.startswith('test_'):
        getattr(t, name)(); print('PASS', name)
"
# or: python3 -m pytest tests/
```

It covers URL parsing (x/twitter, mirror and oembed forms), payload
shaping (links, photo-only media filtering, quoted posts), candidate-ID
extraction from page HTML, note-tweet and article full-text recovery,
and the JSON diagnostics.

## Limitations

- Public posts only. Protected, deleted, or age-gated posts are
  unavailable, and that is reported, not worked around.
- The reply list shows only what the public page exposes without a
  login, so its count is a floor, not a total.
- Videos and GIFs are not downloaded; `--media` fetches photo
  attachments (small variant) only.
- This uses public embed endpoints. Respect X's terms and rate limits;
  it is a reader for links you already have, not a bulk scraper.

## Attribution

Python port of [nyanshiba](https://github.com/nyanshiba)'s OpenCode
plugin `x-thread` (harness-bonsai, MIT), maintained as a standalone CLI
by Zheng He. The thread-reconstruction logic originates with the
original plugin; this port adds JSON output, media download, proxy and
direct-network handling, and packaging.

## License

MIT — see [LICENSE](LICENSE). The original plugin's copyright notice is
preserved there.
