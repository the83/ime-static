#!/usr/bin/env python3
"""Check the built site for broken internal links.

Reads every .html file in public/ (run `make build` first), finds every
href="..." and src="..." that points inside the site, and checks that the
file it points at exists in public/. Links to other websites are not checked.

Exits with status 1 and lists the problems if anything is broken.

Usage:  python3 scripts/check_links.py [public-dir]
"""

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
    public = Path(sys.argv[1] if len(sys.argv) > 1 else "public").resolve()
    if not public.is_dir():
        sys.exit(f"{public} does not exist: run `make build` first.")

    pages = sorted(public.rglob("*.html"))
    broken, checked = [], 0
    for page in pages:
        base = "/" + str(page.parent.relative_to(public)).strip(".") + "/"
        for groups in ATTR.findall(page.read_text(errors="replace")):
            url = next((g for g in groups if g), "")
            parts = urllib.parse.urlsplit(url)
            if parts.scheme or url.startswith(("//", "#", "mailto:", "tel:", "data:")):
                continue
            if not parts.path:
                continue
            absolute = urllib.parse.urljoin(base, parts.path)
            checked += 1
            if not target_exists(public, absolute):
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
