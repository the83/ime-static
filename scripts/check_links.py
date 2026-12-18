#!/usr/bin/env python3
"""Check the built site for broken internal links.

Reads every .html file in public/ (run `make build` first), finds every
href="..." and src="..." that points inside the site, and checks that the
file it points at exists in public/. Links to other websites are not checked.

Exits with status 1 and lists the problems if anything is broken.

Usage:  python3 scripts/check_links.py [public-dir] [--base-path /sub-folder]

--base-path is for a site built to live in a sub-folder of its domain, such
as https://the83.github.io/ime-static/ (base path /ime-static). Links must
then start with that sub-folder.
"""

import argparse
import re
import sys
import urllib.parse
from pathlib import Path

# Matches href=/src= values with double, single or no quotes (minified HTML
# leaves quotes off).
ATTR = re.compile(r"""\b(?:href|src)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))""", re.IGNORECASE)


def target_exists(public, url):
    path = urllib.parse.unquote(urllib.parse.urlsplit(url).path)
    candidate = public / path.lstrip("/")
    if path.endswith("/"):
        return (candidate / "index.html").is_file()
    return candidate.is_file() or (candidate / "index.html").is_file()


def main():
    ap = argparse.ArgumentParser(description="Check the built site for broken internal links.")
    ap.add_argument("public", nargs="?", default="public", help="built site folder (default: public)")
    ap.add_argument("--base-path", default="", help="sub-folder the site is published under, e.g. /ime-static")
    args = ap.parse_args()
    public = Path(args.public).resolve()
    site_base = "/" + args.base_path.strip("/") if args.base_path.strip("/") else ""
    if not public.is_dir():
        sys.exit(f"{public} does not exist: run `make build` first.")

    pages = sorted(public.rglob("*.html"))
    broken, checked = [], 0
    for page in pages:
        rel_dir = str(page.parent.relative_to(public)).strip(".")
        base = site_base + "/" + (rel_dir + "/" if rel_dir else "")
        for groups in ATTR.findall(page.read_text(errors="replace")):
            url = next((g for g in groups if g), "")
            parts = urllib.parse.urlsplit(url)
            if parts.scheme or url.startswith(("//", "#", "mailto:", "tel:", "data:")):
                continue
            if not parts.path:
                continue
            absolute = urllib.parse.urljoin(base, parts.path)
            checked += 1
            if site_base and not (absolute + "/").startswith(site_base + "/"):
                broken.append(f"{page.relative_to(public)}: {url} (outside {site_base}/)")
                continue
            if not target_exists(public, absolute[len(site_base):] or "/"):
                broken.append(f"{page.relative_to(public)}: {url}")

    print(f"Checked {checked} internal links on {len(pages)} pages.")
    if broken:
        print(f"{len(broken)} broken:")
        print("\n".join("  " + b for b in broken))
        return 1
    print("No broken links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
