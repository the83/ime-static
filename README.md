# Industrial Music Electronics website

The source for [industrialmusicelectronics.com](http://www.industrialmusicelectronics.com/):
products, news, dealers, about and contact pages, plus every product image,
manual and firmware file.

It is a **static site** built with [Hugo](https://gohugo.io/). You edit plain
text files in this folder, Hugo turns them into a folder of finished web pages
(`public/`), and that folder is uploaded to a web host. There is no database,
server program, admin login or upload form. To change the site, you change
the files and publish again.

> This replaces an older setup (a Rails API and Postgres database on Heroku,
> an Ember app, and files on Amazon S3). How the content was moved over is
> described in [docs/MIGRATION.md](docs/MIGRATION.md).

---

## Contents

- [Quick start](#quick-start)
- [Commands](#commands)
- [How the files are organized](#how-the-files-are-organized)
- [Adding or editing a product](#adding-or-editing-a-product)
- [Adding a news post](#adding-a-news-post)
- [Editing About, Contact, Dealers and the menu](#editing-about-contact-dealers-and-the-menu)
- [Search engines and link previews](#search-engines-and-link-previews)
- [Changing the look](#changing-the-look)
- [Publishing](#publishing)
- [Troubleshooting](#troubleshooting)

---

## Quick start

You need **Hugo 0.172 or newer** and `make` (built into macOS and Linux).

1. Install Hugo.
   - macOS: `brew install hugo`
   - Windows, Linux or other: see <https://gohugo.io/installation/>
2. Get this repository and open the folder in a terminal:
   ```sh
   git clone git@github.com:the83/ime-static.git
   cd ime-static
   ```
3. Start the preview:
   ```sh
   make serve
   ```
4. Open <http://localhost:1313> in a browser. While `make serve` runs, every
   change you save shows up in the browser right away. Press `Ctrl+C` in the
   terminal to stop it.

## Commands

Run these from the top folder of the repository. `make` on its own lists them.

| Command | What it does |
|---|---|
| `make serve` | Preview the site at <http://localhost:1313>; reloads as you edit. |
| `make new-product NAME="Hertz Donut Mark IV"` | Create a folder and starter file for a new product. |
| `make new-post TITLE="Firmware 2.0 released"` | Create a folder and starter file for a news post dated today. |
| `make build` | Build the finished site into `public/`. This is what gets published. |
| `make check` | Build, then check every page for broken links, missing images and missing search/link-preview tags. Run before publishing. |
| `make clean` | Delete `public/` and Hugo's cache. |
| `make setup` | Check that Hugo is installed and new enough. |

`make check` needs `python3` (included with macOS).

## How the files are organized

```
content/                 ← the words and files on the site (this is where most edits happen)
  _index.md                homepage (its layout is in layouts/home.html)
  about.md                 About page
  contact.md               Contact page
  dealers.md               Dealers page
  products/
    kermit-mark-iii/       one folder per product…
      index.md               …its text and settings
      kermitmk3_.png         …its pictures
      kermitmk3manual_1.pdf  …its manuals
      kermitmk3fw15.zip      …its firmware
  news/
    2025-11-04-store-update/   one folder per news post, named by date
      index.md
static/                  ← files copied to the site exactly as they are
  images/                  homepage slideshow, "not found" picture, contact photo, default product picture
  css/site.css             the site's colors and styles (safe to edit)
  css/vendor/              Bootstrap stylesheet (don't edit)
  js/site.js               picks the random Featured Products on the homepage
  js/vendor/               jQuery, Tether and Bootstrap scripts (don't edit)
layouts/                 ← HTML templates that decide how pages look (see comments in each file)
archetypes/              ← starter files used by make new-product / make new-post
hugo.toml                ← site settings: address, title, navigation menu
scripts/                 ← link and search-tag checkers, and the one-time export from the old database
archive/                 ← old data kept for reference; NOT published (see docs/MIGRATION.md)
docs/                    ← hosting and migration notes
.github/workflows/       ← the automatic publishing to GitHub Pages
public/                  ← built site (created by make build; not stored in git)
```

The address of each page comes from its folder name. For example,
`content/products/kermit-mark-iii/` becomes `/products/kermit-mark-iii/`.

### About the text format

Each `index.md` file has two parts:

1. **Front matter**: the settings between the two `---` lines at the top,
   written as `name: value`, in a format called YAML. Text values go in
   "double quotes", and lists are lines starting with `- `. Indentation matters.
   Use spaces, not tabs.
2. **Body**: everything after the second `---`, written in
   [Markdown](https://www.markdownguide.org/basic-syntax/). Leave a blank line
   between paragraphs, use `**bold**` for bold, and `[link text](https://example.com)`
   for links. HTML works too.

Products and posts moved over from the old site have their text in HTML,
inside a `<div class="legacy-html">…</div>`, because that's how the old
database stored it. When editing those, keep the text inside the `<div>`, and
don't leave blank lines inside it: a blank line ends the HTML and the rest is
read as Markdown, which can change how it looks. Line breaks are `<br />`. If
you'd rather, you can rewrite a migrated page in plain Markdown: delete the
`<div>` lines and the `<br />` tags, and separate paragraphs with blank lines.

## Adding or editing a product

1. Create the product:
   ```sh
   make new-product NAME="Hertz Donut Mark IV"
   ```
   This creates `content/products/hertz-donut-mark-iv/index.md`.
2. Copy the product's pictures, manuals and firmware files into that folder.
   Keep file names simple: no spaces, nothing but letters, numbers, `-`, `_`
   and `.`.
3. Open `index.md` and fill it in. A complete example:

   ```yaml
   ---
   title: "Hertz Donut Mark IV"          # product name, shown as the page heading
   model_number: "IME9791-4"             # shown as "MODEL IME9791-4"
   tagline: "3-operator FM oscillator"   # one line under the picture on the Products page
   date: 2027-03-01T12:00:00-08:00       # Products page lists newest first by this date

   images:                               # pictures in this folder, in order;
     - "donut4-front.jpg"                #   the first is used on the Products page;
     - "donut4-side.jpg"                 #   two or more make a slideshow

   manuals:                              # Manual tab: "name" is the link text,
     - name: "Hertz Donut Mark IV manual"  #   "file" is the file in this folder
       file: "donut4-manual.pdf"

   firmware:                             # Firmware tab, same format.
     - name: "Firmware v1.0"             #   Use  firmware: []  for none.
       file: "donut4-fw-v1.0.zip"

   specs: |-                             # Specs tab. Markdown or HTML.
     - Three operators                   #   Keep every line indented by two spaces.
     - 1V/octave tracking
   ---

   The Description tab: as many paragraphs of Markdown as you like.
   ```

4. Run `make serve` and look at the product at
   <http://localhost:1313/products/>.

**To add a firmware update to an existing product**, copy the new file into
the product's folder and add it to the `firmware:` list (put it first if it
should be listed first). You can delete the old file and its two lines, or
keep them so older versions stay downloadable.

**To remove a product**, delete its folder.

If `index.md` names a file that isn't in the folder, `make serve` and
`make build` stop with an error that names the file. That way a broken
download link can't be published.

**File sizes:** GitHub won't accept a single file over 100 MB, and warns above
50 MB. All the current files are under 3 MB. If something bigger ever needs
publishing (a long video, say), host it elsewhere and link to it.

## Adding a news post

1. Create the post:
   ```sh
   make new-post TITLE="Kermit firmware 2.0 released"
   ```
   This creates `content/news/<today's date>-kermit-firmware-2-0-released/index.md`.
2. Write the post below the second `---`, in Markdown.
3. To show a picture above the post, copy it into the post's folder and list it:
   ```yaml
   images:
     - "kermit-fw2.jpg"
   ```
4. Check it with `make serve`. Posts appear newest first on both the homepage
   and the News page.

To link from a post to a product, give the product's folder name to
`relref`:

```markdown
[Kermit Mark III]({{< relref "/products/kermit-mark-iii" >}})
```

In a post written in HTML, it goes inside `href`:
`<a href="{{< relref "/products/kermit-mark-iii" >}}">Kermit Mark III</a>`.
`relref` produces the right address wherever the site is published, and the
build stops with an error if the product doesn't exist (for example, after a
folder is renamed). Don't paste full `http://www.industrialmusicelectronics.com/...`
addresses: `make check` rejects them, because they skip these checks and the
old site used different, numbered addresses.

To link to a firmware file or manual, link to the product page instead; the
downloads are in its Firmware and Manual tabs.

## Editing About, Contact, Dealers and the menu

- **About, Contact, Dealers**: edit `content/about.md`, `content/contact.md`
  and `content/dealers.md`. Region headings on the Dealers page are lines
  starting with `#####`; each dealer is a line like
  `- [Shop name (City)](https://shop.example.com)`.
- **A new plain page** (e.g. "Warranty"): create `content/warranty.md` with a
  `title:` in its front matter, and add it to the menu.
- **Navigation menu**: the `[menus]` section of `hugo.toml`. Each item has a
  name, a page (`pageRef`) or outside address (`url`), and a `weight` (lower
  numbers appear further left).
- **Homepage slideshow**: the pictures are in `static/images/`. The list of
  pictures is in `layouts/home.html`.
- **Number of Featured Products** on the homepage: `featuredProducts` in
  `hugo.toml`. A different random set is shown on each visit.

## Search engines and link previews

Every page gets these automatically; there is nothing to do when you add a
product or post:

- **A description** (`<meta name="description">`), shown under the page's
  title in search results.
- **Open Graph tags**, which make a link pasted into Facebook, Slack,
  iMessage, Discord, X, etc. show a title, description and picture.
- **JSON-LD structured data**, which tells search engines what the page is:
  the company, each product (name, model number, pictures), each news post
  (headline, date), and the breadcrumb trail.
- **A canonical address**, so search engines treat the old addresses
  (`/products/8/`) and the new ones as the same page.

The site also gets a **sitemap** (`/sitemap.xml`, every page with the date
it last changed) and a `robots.txt` that points search engines to it. Both
are built automatically; `robots.txt` comes from `layouts/robots.txt`. Once
the domain is switched over, submitting
`https://www.industrialmusicelectronics.com/sitemap.xml` in
[Google Search Console](https://search.google.com/search-console) (and Bing
Webmaster Tools, if you like) gets new pages indexed faster and shows how the
site is doing in search.

Where each piece comes from:

| | Where it comes from |
| --- | --- |
| Description | `description:` in the front matter if present; for a product, its title, model number, `tagline` and the start of its text; otherwise the start of the page's text; otherwise `description` in `hugo.toml`. Cut off at 160 characters. |
| Picture | The first of the page's `images`; or `image:` (Contact); otherwise `socialImage` in `hugo.toml`. Pictures bigger than 1200 pixels are shrunk for previews. |
| Company facts | `[params.organization]` in `hugo.toml` (former name, founding year). |
| Page type | Worked out automatically; `schema_type:` in the front matter overrides it (About uses `AboutPage`, Contact `ContactPage`). |

To write a description by hand, add a line to any page's front matter:

```yaml
description: "One or two sentences, under 160 characters."
```

`make check` (and the publishing workflow) fails if a page is missing any of
these, or is missing from the sitemap. To see what a page will look like when shared, paste its published
address into <https://www.opengraph.xyz/>; to check the structured data, use
<https://validator.schema.org/> or Google's
<https://search.google.com/test/rich-results>. The templates are in
`layouts/_partials/seo/`.

## Changing the look

- Colors, spacing and fonts: `static/css/site.css`. The main colors are named
  at the top of the file.
- Page structure (what appears where): the HTML templates in `layouts/`.
  - `baseof.html`: the frame around every page (head, menu, footer)
  - `home.html`: the homepage
  - `products/section.html` and `products/page.html`: the Products page and each product
  - `news/section.html` and `news/page.html`: the News page and each post
  - `page.html`: About, Contact, Dealers
  - `404.html`: the "not found" page
  - `_partials/`: pieces used on several pages (menu, footer, product tile, news card, slideshow)
  - `_partials/seo/`: search-engine and link-preview tags (see below)

  The templates use Hugo's template language; see
  <https://gohugo.io/templates/introduction/>.

The site uses an early version of the Bootstrap CSS framework (4.0.0-alpha.2,
the same as the old site), which is where class names like `col-md-6` and
`pull-sm-right` come from. Its documentation is archived at
<https://v4-alpha.getbootstrap.com/>.

## Publishing

**Pushing to the `main` branch on GitHub publishes the site.** A GitHub
Actions workflow (`.github/workflows/github-pages.yml`) builds it, checks
for broken links and missing search tags, and publishes it to GitHub Pages, usually within a couple
of minutes. You can follow each run in the repository's **Actions** tab. If
a run fails (for example, because of a missing file), the live site stays as
it was. Open the failed run to see the error.

So the usual routine is:

```sh
make check                     # build and check locally first
git add -A
git commit -m "Add Kermit firmware 1.6"
git push                       # publishes
```

Until the domain is switched over, the site is at
<https://the83.github.io/ime-static/>. Setup details, switching the domain,
and other hosting options are in [docs/HOSTING.md](docs/HOSTING.md).

## Troubleshooting

- **`hugo: command not found`**: Hugo isn't installed. See [Quick start](#quick-start).
- **"Hugo … is too old"**: run `brew upgrade hugo`, or download a newer
  release from <https://github.com/gohugoio/hugo/releases>.
- **`ERROR … is listed in the front matter but is not in the product's folder`**:
  a file named in `images:`, `manuals:` or `firmware:` is missing, or its name
  is spelled differently (capital letters count).
- **`ERROR … failed to unmarshal YAML`**: the front matter has a formatting
  mistake. Check for a missing closing quote, a tab instead of spaces, or a
  line in a list that isn't indented like its neighbors.
- **A change doesn't show up in the preview**: stop `make serve` with
  `Ctrl+C`, run `make clean`, and start it again.
- **Page looks broken after editing old (HTML) text**: you probably left a
  blank line inside the `<div class="legacy-html">` block. See
  [About the text format](#about-the-text-format).
