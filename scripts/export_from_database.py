#!/usr/bin/env python3
"""One-time export of the old Rails/Postgres site into Hugo content.

THIS HAS ALREADY BEEN RUN. Its output is committed under content/ and
archive/. You do not need to run it again to work on the site, and running it
again OVERWRITES content/products/ and content/news/ (any edits made since
would be lost). It is kept so there is a record of exactly how the content
was migrated.

What it does:
  1. Reads products, news posts, images, firmware and manuals from a Postgres
     database restored from the Heroku backup (see docs/MIGRATION.md).
  2. Writes one Hugo "page bundle" folder per product and per post:
       content/products/<slug>/index.md
       content/news/<date>-<slug>/index.md
     The text is the old site's HTML, wrapped in a <div> so Markdown leaves it
     alone, with YAML front matter on top holding the structured fields.
  3. Downloads every image, manual and firmware file from the old S3 bucket
     into the bundle folder of the product or post it belongs to.
  4. Saves files no longer attached to any product or post to
     archive/unused-uploads/, and a JSON copy of the content tables to
     archive/database/.

Requirements: Python 3.9+, the `psql` command, and a local database restored
from the backup. No Python packages are needed.

Usage:
  python3 scripts/export_from_database.py --database harvestman_restore_test
"""

import argparse
import json
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
S3_BASE = "https://ime-assets.s3.amazonaws.com/uploads"
SITE_TZ = ZoneInfo("America/Los_Angeles")

# Every column we export. The users table (logins and password hashes) is
# deliberately left out.
QUERY = """
select json_build_object(
  'products',  (select coalesce(json_agg(t order by t.created_at, t.id), '[]') from products t),
  'posts',     (select coalesce(json_agg(t order by t.created_at, t.id), '[]') from posts t),
  'images',    (select coalesce(json_agg(t order by t.created_at, t.id), '[]') from images t),
  'firmwares', (select coalesce(json_agg(t order by t.created_at, t.id), '[]') from firmwares t),
  'manuals',   (select coalesce(json_agg(t order by t.created_at, t.id), '[]') from manuals t),
  'pages',     (select coalesce(json_agg(t order by t.id), '[]') from pages t),
  'instruments', (select coalesce(json_agg(t order by t.id), '[]') from instruments t)
)
"""


def load(database, psql):
    out = subprocess.run(
        [psql, "-X", "-At", "-d", database, "-c", QUERY],
        check=True, capture_output=True, text=True,
    ).stdout
    return json.loads(out)


def slugify(text, limit=60):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:limit].rstrip("-")


def parse_utc(value):
    # Rails stored timestamps in UTC without a zone.
    return datetime.fromisoformat(value).replace(tzinfo=timezone.utc)


def expand_linebreaks(text):
    # The Ember app turned every run of line breaks into one <br />
    # (helpers/expand-linebreaks.js). Do the same so pages look identical,
    # but keep a real newline after each <br /> so the file stays readable.
    return re.sub(r"[\r\n]+", "<br />\n", text or "").strip()


def as_html_block(html):
    # The old site stored HTML, not Markdown. Wrapping it in a <div> with no
    # blank lines inside makes Markdown pass it through unchanged (a CommonMark
    # "HTML block" only ends at a blank line). In HTML, blank lines mean
    # nothing, so dropping them doesn't change how the text looks.
    lines = [line.rstrip() for line in (html or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")]
    body = "\n".join(line for line in lines if line.strip())
    if not body:
        return ""
    return '<div class="legacy-html">\n' + body + "\n</div>"


def yaml_str(value):
    # JSON strings are valid YAML double-quoted strings.
    return json.dumps(value or "", ensure_ascii=False)


def yaml_block(value, indent="  "):
    text = (value or "").replace("\r\n", "\n").replace("\r", "\n").strip("\n")
    if not text.strip():
        return ' ""'
    lines = [indent + line.rstrip() if line.strip() else "" for line in text.split("\n")]
    return " |-\n" + "\n".join(lines)


def download(kind, record_id, filename, dest):
    url = f"{S3_BASE}/{kind}/{kind}/{record_id}/{urllib.parse.quote(filename)}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=60) as resp:
        dest.write_bytes(resp.read())
    return url


def unique_name(name, record_id, used):
    if name not in used:
        used.add(name)
        return name
    name = f"{record_id}-{name}"
    used.add(name)
    return name


def file_list(entries, kind, record_key):
    lines = []
    for e in entries:
        lines.append(f"  - name: {yaml_str(e['label'])}")
        lines.append(f"    file: {yaml_str(e['file'])}")
    return "\n".join(lines) if lines else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--database", default="harvestman_restore_test")
    ap.add_argument("--psql", default="psql")
    ap.add_argument("--skip-downloads", action="store_true", help="write content only")
    args = ap.parse_args()

    data = load(args.database, args.psql)
    products = {p["id"]: p for p in data["products"]}
    posts = {p["id"]: p for p in data["posts"]}

    attached = {("Product", i): [] for i in products} | {("Post", i): [] for i in posts}
    unused = []
    for img in data["images"]:
        key = (img["imageable_type"], img["imageable_id"])
        (attached[key] if key in attached else unused).append(("image", img["id"], img["image"], None))
    for kind, col in (("firmware", "firmware"), ("manual", "manual")):
        for f in data[kind + "s"]:
            key = ("Product", f["product_id"])
            (attached[key] if key in attached else unused).append((kind, f["id"], f[col], f.get("name")))

    downloads = []  # (kind, id, filename, dest)

    # ---- products -------------------------------------------------------
    for p in products.values():
        slug = slugify(p["name"])
        bundle = ROOT / "content" / "products" / slug
        bundle.mkdir(parents=True, exist_ok=True)
        used = set()
        images, manuals, firmware = [], [], []
        for kind, fid, fname, label in attached[("Product", p["id"])]:
            local = unique_name(fname, fid, used)
            downloads.append((kind, fid, fname, bundle / local))
            if kind == "image":
                images.append(local)
            else:
                entry = {"label": label or fname, "file": local}
                (manuals if kind == "manual" else firmware).append(entry)

        created = parse_utc(p["created_at"]).astimezone(SITE_TZ)
        fm = ["---",
              f"title: {yaml_str(p['name'])}",
              f"model_number: {yaml_str(p['model_number'])}",
              f"tagline: {yaml_str(p['brief_description'])}",
              f"date: {created.isoformat()}",
              "images:" + ("".join(f"\n  - {yaml_str(i)}" for i in images) if images else " []"),
              "manuals:" + ("\n" + file_list(manuals, "manual", "manual") if manuals else " []"),
              "firmware:" + ("\n" + file_list(firmware, "firmware", "firmware") if firmware else " []"),
              "specs:" + yaml_block(as_html_block(p["features"])),
              "aliases:",
              f"  - /products/{p['id']}/",
              "---", ""]
        (bundle / "index.md").write_text("\n".join(fm) + as_html_block(expand_linebreaks(p["description"])) + "\n")

    # ---- news posts -----------------------------------------------------
    for p in posts.values():
        created = parse_utc(p["created_at"]).astimezone(SITE_TZ)
        slug = f"{created:%Y-%m-%d}-{slugify(p['title'], 50)}"
        bundle = ROOT / "content" / "news" / slug
        bundle.mkdir(parents=True, exist_ok=True)
        used = set()
        images = []
        for kind, fid, fname, _ in attached[("Post", p["id"])]:
            local = unique_name(fname, fid, used)
            downloads.append((kind, fid, fname, bundle / local))
            images.append(local)
        aliases = [f"/news/{p['id']}/"]
        if p["permalink"] and p["permalink"] != str(p["id"]):
            aliases.append(f"/news/{p['permalink']}/")
        fm = ["---",
              f"title: {yaml_str(p['title'])}",
              f"date: {created.isoformat()}",
              "images:" + ("".join(f"\n  - {yaml_str(i)}" for i in images) if images else " []"),
              "aliases:" + "".join(f"\n  - {a}" for a in aliases),
              "---", ""]
        (bundle / "index.md").write_text("\n".join(fm) + as_html_block(expand_linebreaks(p["content"])) + "\n")

    # ---- archive ----------------------------------------------------------
    for kind, fid, fname, _ in unused:
        downloads.append((kind, fid, fname, ROOT / "archive" / "unused-uploads" / kind / f"{fid}-{fname}"))
    dbdir = ROOT / "archive" / "database"
    dbdir.mkdir(parents=True, exist_ok=True)
    for table, rows in data.items():
        (dbdir / f"{table}.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False) + "\n")

    if not args.skip_downloads:
        for kind, fid, fname, dest in downloads:
            download(kind, fid, fname, dest)
            print(f"downloaded {kind} {fid}: {dest.relative_to(ROOT)}")

    print(f"{len(products)} products, {len(posts)} posts, "
          f"{len(downloads) - len(unused)} attached files, {len(unused)} unused files")


if __name__ == "__main__":
    sys.exit(main())
