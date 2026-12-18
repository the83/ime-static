#!/usr/bin/env python3
"""Check that every page in the built site has its search-engine and link-preview tags.

Run by `make check` and by the publishing workflow, after Hugo has built the
site into public/. For each page it checks:

  - a <title> and a <meta name="description">
  - a canonical address (except the 404 page, which is marked noindex instead)
  - the Open Graph tags used for link previews: og:title, og:description,
    og:url, og:type, og:image, and that the image exists in the build
  - JSON-LD structured data that parses, describes the Organization, WebSite
    and the page itself, plus a Product on product pages and a BlogPosting on
    news posts

It also checks that sitemap.xml lists exactly the pages that have a canonical
address, and that robots.txt points to it.

The tags themselves are written by layouts/_partials/seo/. If this script
fails, the message names the page and what is missing.

Redirect pages (the old /products/8/-style addresses) are skipped: they only
send the visitor on to the real page.

Usage: python3 scripts/check_seo.py [public]
"""

import argparse
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ATTR = r'([\w:-]+)\s*=\s*("[^"]*"|\'[^\']*\'|[^\s"\'>]+)'


def tags(page, name):
    """Yield the attributes of every <name ...> tag on the page, as a dict."""
    for match in re.finditer(r"<%s\b([^>]*)>" % name, page, re.I):
        yield {
            key.lower(): html.unescape(value.strip("\"'"))
            for key, value in re.findall(ATTR, match.group(1))
        }


def is_redirect(page):
    """True for the pages Hugo makes for old addresses, which just redirect."""
    return bool(re.search(r'http-equiv\s*=\s*"?refresh', page, re.I))


def check_page(path, public, base_path):
    page = path.read_text(encoding="utf-8")
    if is_redirect(page):
        return []

    rel = path.relative_to(public).as_posix()
    is_404 = rel == "404.html"
    problems = []

    meta = {}
    for attrs in tags(page, "meta"):
        key = attrs.get("property") or attrs.get("name")
        if key:
            meta[key] = attrs.get("content", "")
    canonical = next(
        (a.get("href") for a in tags(page, "link") if a.get("rel") == "canonical"), None
    )

    if not re.search(r"<title>[^<]+</title>", page):
        problems.append("no <title>")
    description = meta.get("description", "")
    if not description:
        problems.append("no meta description")
    elif len(description) > 165:
        problems.append("meta description is %d characters (keep it under 160)" % len(description))

    if is_404:
        if "noindex" not in meta.get("robots", ""):
            problems.append('404 page is not marked <meta name="robots" content="noindex">')
    elif not canonical:
        problems.append("no canonical link")

    for key in ("og:title", "og:description", "og:url", "og:type", "og:image", "og:site_name"):
        if not meta.get(key):
            problems.append("no %s" % key)

    for key in ("og:url", "og:image"):
        if meta.get(key) and not urlparse(meta[key]).scheme.startswith("http"):
            problems.append("%s is not a full address: %s" % (key, meta[key]))
    if canonical and meta.get("og:url") and canonical != meta["og:url"]:
        problems.append("canonical and og:url differ")

    image_path = urlparse(meta.get("og:image", "")).path
    if image_path:
        if base_path and image_path.startswith(base_path + "/"):
            image_path = image_path[len(base_path):]
        if not (public / image_path.lstrip("/")).is_file():
            problems.append("og:image %s is not in the build" % meta["og:image"])

    blocks = re.findall(
        r'<script[^>]*type\s*=\s*"?application/ld\+json"?[^>]*>(.*?)</script>', page, re.S | re.I
    )
    if not blocks:
        return problems + ["no JSON-LD"]
    types = set()
    for block in blocks:
        try:
            data = json.loads(block)
        except ValueError as err:
            problems.append("JSON-LD does not parse: %s" % err)
            continue
        for node in data.get("@graph", [data]):
            types.add(node.get("@type"))

    required = {"Organization", "WebSite"}
    if not types & {"WebPage", "CollectionPage", "AboutPage", "ContactPage"}:
        problems.append("JSON-LD does not describe the page itself (WebPage)")
    if rel != "index.html" and not is_404:
        required.add("BreadcrumbList")
    if re.match(r"products/[^/]+/index\.html$", rel):
        required.add("Product")
    if re.match(r"news/[^/]+/index\.html$", rel):
        required.add("BlogPosting")
        if meta.get("og:type") != "article":
            problems.append('news post og:type should be "article"')
    for missing in sorted(required - types):
        problems.append("JSON-LD has no %s" % missing)

    return problems


def check_sitemap(public, pages):
    """Problems with sitemap.xml and robots.txt, as (file, problem) pairs."""
    sitemap = public / "sitemap.xml"
    if not sitemap.is_file():
        return [("sitemap.xml", 'missing (is "sitemap" in disableKinds in hugo.toml?)')]
    problems = []
    listed = set(re.findall(r"<loc>([^<]+)</loc>", sitemap.read_text(encoding="utf-8")))

    canonicals = {}
    for path in pages:
        page = path.read_text(encoding="utf-8")
        if is_redirect(page):
            continue
        for attrs in tags(page, "link"):
            if attrs.get("rel") == "canonical":
                canonicals[attrs.get("href")] = path.relative_to(public)
    for url in sorted(set(canonicals) - listed):
        problems.append((canonicals[url], "not listed in sitemap.xml"))
    for url in sorted(listed - set(canonicals)):
        problems.append(("sitemap.xml", "lists %s, which is not a page in the build" % url))

    robots = public / "robots.txt"
    if not robots.is_file():
        problems.append(("robots.txt", "missing"))
    elif not re.search(r"^Sitemap:\s*https?://\S+/sitemap\.xml\s*$", robots.read_text(), re.M):
        problems.append(("robots.txt", "has no full Sitemap: address"))
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("public", nargs="?", default="public", help="the built site (default: public)")
    parser.add_argument(
        "--base-path",
        default="",
        help="the sub-folder the site is published under, e.g. /ime-static (default: none)",
    )
    args = parser.parse_args()

    public = Path(args.public)
    pages = sorted(public.rglob("*.html"))
    if not pages:
        sys.exit("No pages found in %s/. Run `make build` first." % public)

    failures = 0
    for path in pages:
        for problem in check_page(path, public, args.base_path.rstrip("/")):
            print("%s: %s" % (path.relative_to(public), problem))
            failures += 1
    for name, problem in check_sitemap(public, pages):
        print("%s: %s" % (name, problem))
        failures += 1

    if failures:
        print("\n%d problem(s). The tags are written by layouts/_partials/seo/." % failures)
        sys.exit(1)
    print("Search-engine and link-preview tags OK on every page; sitemap.xml lists them all.")


if __name__ == "__main__":
    main()
