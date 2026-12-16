# Usage examples

## Read a thread someone linked you

```bash
x-thread https://x.com/awilkinson/status/2127434438682542350
```

Prints the author's thread in order, then replies by others, then any
quoted posts. Paste the digest straight into an LLM context.

## Feed an agent pipeline

```bash
x-thread <url> --json | jq '.posts[] | .text'
```

## Single post, fastest path

```bash
x-thread <url> --mode post
```

Syndication endpoint only, no page fetch. Long posts may be truncated
in this mode; the CLI says so when it happens.

## Keep the photos

```bash
x-thread <url> --media --media-dir ~/x-media
```

Downloads photo attachments (small variant) under
`<media-dir>/<post-id>/` and lists the saved paths in the output.

## Behind a proxy / no proxy

`http_proxy` / `https_proxy` are respected automatically. To force a
direct connection that fails closed instead of falling back:

```bash
x-thread <url> --direct-network
```
