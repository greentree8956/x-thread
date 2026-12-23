"""Offline unit tests: URL parsing and text helpers (no network)."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import x_thread as xt


def test_status_target_x_url():
    assert xt.status_target("https://x.com/awilkinson/status/2127434438682542350") == (
        "awilkinson",
        "2127434438682542350",
    )


def test_status_target_twitter_and_mobile():
    assert xt.status_target("https://twitter.com/jack/status/20")[1] == "20"
    assert xt.status_target("https://mobile.twitter.com/jack/statuses/20")[1] == "20"


def test_status_target_bare_id():
    author, pid = xt.status_target("2127434438682542350")
    assert pid == "2127434438682542350"


def test_status_target_rejects_garbage():
    assert xt.status_target("https://example.com/not-a-post") is None
    assert xt.status_target("hello") is None


def test_id_cmp_key_orders_by_length_then_lexically():
    ids = ["999", "1000", "20", "2127434438682542350"]
    assert sorted(ids, key=xt.id_cmp_key) == ["20", "999", "1000", "2127434438682542350"]


def test_expand_links_replaces_tco():
    links = [{"tco": "https://t.co/abc", "url": "https://example.com/page"}]
    assert xt.expand_links("see https://t.co/abc now", links) == "see https://example.com/page now"


def test_norm_collapses_whitespace():
    assert xt.norm("a  b\n\n c ") == "a b c"


# --- status_target: mirror / oembed / decorated URLs -------------------------

def test_status_target_mirror_hosts():
    assert xt.status_target("https://fxtwitter.com/jack/status/20") == ("jack", "20")
    assert xt.status_target("https://api.vxtwitter.com/jack/status/20") == ("jack", "20")
    assert xt.status_target("https://vxtwitter.com/jack/statuses/20") == ("jack", "20")


def test_status_target_oembed_url():
    url = (
        "https://publish.twitter.com/?query=&url="
        "https%3A%2F%2Ftwitter.com%2Fjack%2Fstatus%2F20"
    )
    assert xt.status_target(url) == ("jack", "20")


def test_status_target_decorated_x_url():
    assert xt.status_target("https://x.com/jack/status/20?s=46&t=xyz") == ("jack", "20")
    assert xt.status_target("https://x.com/jack/status/20/photo/1") == ("jack", "20")
    assert xt.status_target("https://x.com/jack/status/abc") is None


# --- payload shaping ----------------------------------------------------------

def _sample_payload():
    return {
        "id_str": "100",
        "user": {"screen_name": "alice"},
        "text": "hi https://t.co/x",
        "created_at": "Wed Dec 16 00:00:00 +0000 2026",
        "favorite_count": 5,
        "in_reply_to_status_id_str": "99",
        "entities": {
            "urls": [{"url": "https://t.co/x", "expanded_url": "https://example.com"}],
            "media": [{"url": "https://t.co/m",
                       "media_url_https": "https://pbs.twimg.com/media/1.jpg"}],
        },
        "mediaDetails": [
            {"type": "photo", "media_url_https": "https://pbs.twimg.com/media/1.jpg",
             "original_info": {"width": 10, "height": 20}},
            {"type": "video", "media_url_https": "https://video.twimg.com/v.mp4",
             "original_info": {"width": 1, "height": 1}},
            {"type": "animated_gif", "media_url_https": "https://pbs.twimg.com/g.gif",
             "original_info": {"width": 1, "height": 1}},
        ],
        "quoted_tweet": {
            "id_str": "98", "user": {"screen_name": "bob"}, "text": "quoted",
            "favorite_count": 3,
        },
    }


def test_links_of_skips_malformed_and_uses_media_fallback():
    j = {"entities": {"urls": [{"url": "https://t.co/a"}, "junk", None],
                      "media": [{"url": "https://t.co/m",
                                 "media_url_https": "https://pbs.twimg.com/m.jpg"}]}}
    assert xt.links_of(j) == [
        {"tco": "https://t.co/m", "url": "https://pbs.twimg.com/m.jpg"}
    ]
    assert xt.links_of(None) == []
    assert xt.links_of({}) == []


def test_photos_of_keeps_photos_only():
    media = xt.photos_of(_sample_payload())
    assert media == [
        {"url": "https://pbs.twimg.com/media/1.jpg", "width": 10, "height": 20}
    ]


def test_to_tweet_shapes_post_and_quote():
    p = xt.to_tweet(_sample_payload())
    assert p["id"] == "100" and p["author"] == "alice"
    assert p["parent"] == "99"
    assert p["favorite_count"] == 5
    assert p["is_note"] is False and p["is_article"] is False
    assert len(p["links"]) == 2 and len(p["media"]) == 1
    assert p["quotes"] == [{
        "id": "98", "author": "bob", "favorite_count": 3, "text": "quoted",
        "links": [], "media": [],
    }]


def test_expand_links_longest_tco_first():
    links = [
        {"tco": "https://t.co/ab", "url": "https://example.com/short"},
        {"tco": "https://t.co/abc", "url": "https://example.com/long"},
    ]
    out = xt.expand_links("see https://t.co/abc and https://t.co/ab", links)
    assert out == "see https://example.com/long and https://example.com/short"


# --- candidate ID extraction ---------------------------------------------------

def test_candidates_in_primary_dedup_order_and_filters():
    html = (
        r'{\"rest_id\":\"2000000000000000002\"} '
        r'{\"rest_id\":\"2000000000000000001\"} '
        "conversationthread-2000000000000000003 "
        r'{\"rest_id\":\"2000000000000000002\"}'
    )
    got = xt.candidates_in(html, {"2000000000000000001"}, "2000000000000000000")
    assert got == ["2000000000000000002", "2000000000000000003"]


def test_candidates_in_fallback_when_no_primary():
    html = "ids 2000000000000000009 and 2000000000000000008 and 2000000000000000009"
    assert xt.candidates_in(html, set(), "0") == [
        "2000000000000000008", "2000000000000000009",
    ]


# --- note / article full-text extraction ---------------------------------------

def test_note_key_strips_trailing_tco_and_ellipsis():
    assert xt.note_key("hello world https://t.co/abc") == "hello world"
    assert xt.note_key("hello world…") == "hello world"


def test_note_full_text_from_compact_json_page():
    truncated = "Hello world this is a truncated note"
    full = truncated + " with much more content following here yes"
    page = '{"text":"%s"}' % full
    assert xt.note_full_text(page, truncated) == full
    # No longer candidate on the page -> None, never a guess.
    assert xt.note_full_text('{"text":"unrelated"}', truncated) is None
    assert xt.note_full_text("", truncated) is None


def test_links_from_html_dedups_and_requires_tco():
    page = (
        r'{\"expanded_url\":\"https://example.com/page\",\"display_url\":\"example.com\",'
        r'\"url\":\"https://t.co/xyz\"} '
        r'{\"expanded_url\":\"https://example.com/page\",\"display_url\":\"example.com\",'
        r'\"url\":\"https://t.co/xyz\"} '
        r'{\"expanded_url\":\"https://example.com/other\",\"display_url\":\"x\",'
        r'\"url\":\"https://example.com/not-tco\"}'
    )
    assert xt.links_from_html(page) == [
        {"tco": "https://t.co/xyz", "url": "https://example.com/page"}
    ]


def test_article_full_text_blocks_headers_and_title():
    import json as _json
    blocks = [
        {"type": "unstyled", "text": "Intro preview text here"},
        {"type": "header-one", "text": "Heading"},
        {"type": "atomic", "text": ""},
        {"type": "unstyled", "text": "Body after code"},
    ]
    page = _json.dumps({"content_state": {"blocks": blocks}})
    out = xt.article_full_text(page, "My Title", "Intro preview text here")
    assert out == "# My Title\n\nIntro preview text here\n\n## Heading\n\nBody after code"
    # Preview that does not match the blocks -> refuse, do not fabricate.
    assert xt.article_full_text(page, "T", "some other preview") is None
    assert xt.article_full_text("no content_state here", "T", "p") is None


def test_extract_json_array_handles_brackets_in_strings():
    arr = xt._extract_json_array('["a[b]", {"x": "]"}, 3] trailing', 0)
    assert arr == ["a[b]", {"x": "]"}, 3]
    assert xt._extract_json_array("[unclosed", 0) is None


# --- media paths / JSON rendering ----------------------------------------------

def test_media_path_extension_rules():
    import os as _os
    assert xt._media_path("123", 1, "https://pbs.twimg.com/media/A.png").endswith(
        _os.path.join("123", "1-small.png"))
    assert xt._media_path("123", 2, "https://pbs.twimg.com/media/A").endswith(
        _os.path.join("123", "2-small.jpg"))
    assert xt._media_path("123", 3, "https://pbs.twimg.com/media/A.bmp").endswith(
        _os.path.join("123", "3-small.jpg"))


def test_to_json_diagnostics_flag_broken_chain():
    t = xt.Thread("100")
    first = xt.to_tweet(_sample_payload())
    first["parent"] = None
    second = xt.to_tweet(_sample_payload())
    second["id"] = "101"
    second["parent"] = "555"  # gap: parent is not among the thread posts
    t.posts = [first, second]
    d = xt.to_json(t)
    assert d["root_id"] == "100" and d["author"] == "alice"
    assert d["diagnostics"]["chain_ok"] is False
    assert d["diagnostics"]["start_included"] is True
    assert d["posts"][0]["text"] == "hi https://example.com"


def test_render_warns_when_start_page_missing():
    t = xt.Thread("100")
    t.posts = [xt.to_tweet(_sample_payload())]
    t.start_page_ok = False
    out = xt.render(t)
    assert "could not be fetched" in out
    assert out.startswith("[x-thread] @alice / 1 posts")
