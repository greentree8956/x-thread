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
