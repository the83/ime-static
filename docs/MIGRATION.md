# How this site was migrated (December 2026)

A record of how the old site was turned into this one. You don't need to
read this to edit the site.

## The old site

- **Backend:** a Rails JSON API (`harvestman-backend`) on Heroku, app
  `industrialmusicelectronics`, with a Heroku Postgres database. The products
  and news were edited through an admin login.
- **Files:** images, manuals and firmware were uploaded through the admin
  pages to the Amazon S3 bucket `ime-assets` (via CarrierWave), under
  `uploads/<image|manual|firmware>/<same>/<database id>/<file name>`.
- **Frontend:** an Ember.js app (`harvestman-frontend`), compiled and served
  from the S3 website bucket `www.industrialmusicelectronics.com`. It fetched
  everything from the API in the visitor's browser.
- **About, Contact, Dealers** were written directly into the Ember app's
  templates rather than stored in the database.

## What was done

1. **Database:** a fresh Heroku backup was taken on 2026-12-18 and restored
   into a local Postgres 15 database. The backup itself (`.dump`) is stored
   outside this repository, because it contains the admin login table.
2. **Products and news:** `scripts/export_from_database.py` turned each
   product and post into a folder under `content/products/` and
   `content/news/`. It downloaded each file the database referred to from
   S3 into the folder of its product or post. 23 products, 36 posts and 64
   files.
   - The text was stored as HTML. It's kept as HTML inside a
     `<div class="legacy-html">` so it displays exactly as before (see
     "About the text format" in the README).
   - The old site turned every run of line breaks in descriptions and posts
     into a single `<br />`; the export did the same.
   - Specs (the database's `features` column) are stored in each product's
     `specs:` field.
   - Products are ordered by their original creation date, as before.
     Post dates are shown in Pacific time, as before.
3. **About, Contact, Dealers** were copied from the Ember templates into
   Markdown files in `content/`.
4. **Look and feel:** the stylesheet was taken from the live site's compiled
   CSS. The Bootstrap 4.0.0-alpha.2 part (built with IME's fonts and colors)
   is `static/css/vendor/`. The site's own rules were rewritten as readable
   CSS in `static/css/site.css` from the Ember app's `app.scss`. jQuery
   2.2.4, Tether 1.4.7 and Bootstrap 4.0.0-alpha.2's JavaScript come from
   their npm packages and are used for the slideshows, product tabs and mobile
   menu.
5. **Checking:** pages were screenshotted on both the live site and the new
   site at desktop and phone widths. The homepage, News, Products, product
   pages, news posts and the "not found" page look the same. The links on
   every page were checked with `scripts/check_links.py`.

## Old addresses

Products and posts were addressed by database number. Each now has a
readable address, and the old ones redirect:

- `/products/24` → `/products/kermit-mark-iii/`
- `/news/70` → `/news/2025-11-04-store-update/`
- News posts also had a "permalink" (e.g. `/news/morphingpresets`), which also
  redirects.

These redirects are listed under `aliases:` in each `index.md`.

## Differences from the old site

- The **Featured Products** on the homepage are still a random 5 on each
  visit. The random choice now happens in the browser (`static/js/site.js`)
  instead of in the database.
- Email addresses on the Contact page are now clickable `mailto:` links.
- A stray "k" before "Analogue Zone" on the Dealers page was removed.
- Each page's browser tab title now includes the page name (e.g. "Kermit Mark
  III | Industrial Music Electronics").
- The footer year is the year the site was last built.
- 17 links in news posts pointed at the old site's numbered product
  addresses (`http://www.industrialmusicelectronics.com/products/18`). They
  now point at the product pages here, using `relref`. One of them (in the
  July 2020 Hertz Donut / Piston Honda post) was missing a quote mark, which
  was also fixed.
- The admin login, edit and new pages are gone: the site is edited through the
  files in this repository instead.

## What was left out

- **Users:** the admin accounts (`users` table). Not needed, and they
  contain password hashes.
- **Tags:** the `tags` and `taggings` tables were empty.
- **Instruments and pages:** the `instruments` and `pages` tables were empty.
- **Products' `manual` text column:** empty or unused for every product (the
  site used the separate manuals table).

## The `archive/` folder

Kept for reference. **Hugo doesn't publish anything in `archive/`.**

- `archive/database/`: JSON copies of the content tables (products, posts,
  images, firmwares, manuals, and the empty pages and instruments tables),
  as exported. Login data isn't included.
- `archive/unused-uploads/`: 9 images that were still in S3 but no longer
  attached to any product or post (older product photos replaced by newer
  ones, and images from deleted posts). Each file name starts with its old
  database ID.
- `archive/frontend-public-unused/`: `about.jpg`, which was in the Ember app
  but not shown on any page.

## Re-running the export

You shouldn't need to: the content is now maintained here. If you do,
restore the database backup into a local Postgres and run:

```sh
python3 scripts/export_from_database.py --database <local database name>
```

**This overwrites `content/products/` and `content/news/`**, so any edits made
since will be lost. It doesn't delete product or post folders that aren't in
the database.
