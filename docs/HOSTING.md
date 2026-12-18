# Hosting

Hosting isn't set up yet. This page explains how the old site is hosted,
compares a few options for the new one, and gives the steps for each.

Every option publishes the same thing: the `public/` folder that `make build`
creates. The whole site is about 30 MB of plain files, well within every free
plan below.

## Act soon: the old site will stop working

The old website is an Ember app served from Amazon S3, and it loads all of
its products and news from the Rails API on Heroku. **Once the Heroku app is
deleted, the old site will load but show no products or news.** The
product images, manuals and firmware are still on S3 (in the `ime-assets`
bucket) and will keep working for as long as that bucket exists, but nothing
on the old site will link to them.

So the new site should be published before, or soon after, Heroku removes the
app.

## How the old site is hosted (as of December 2026)

- **Domain and DNS:** `industrialmusicelectronics.com` uses DreamHost's name
  servers (`ns1.dreamhost.com`), so DNS records are changed in the DreamHost
  control panel.
- **Website:** `www.industrialmusicelectronics.com` is a CNAME pointing at
  an S3 website bucket:
  `www.industrialmusicelectronics.com.s3-website-us-west-2.amazonaws.com`.
  It's served over plain `http://` only; S3 website hosting has no HTTPS.
- **Files:** the S3 bucket `ime-assets`. Everything the site used is now in
  this repository, so the bucket is only needed until the new site is live.
- **API and database:** the Heroku app `industrialmusicelectronics`, which
  is scheduled for deletion. Nothing on the new site needs it.

## Options

All of these are free for a site this size, give you HTTPS, and can
publish automatically whenever changes are pushed to GitHub.

### 1. GitHub Pages: recommended if the repository can be public

The repository is already on GitHub. A small workflow file builds the site
with Hugo on each push to `main` and publishes it.

- Cost: free for **public** repositories. This repository is currently
  **private**, and GitHub Pages for private repositories needs a paid GitHub
  plan (Pro, Team or Enterprise).
- Limits: 1 GB site, 100 MB per file, about 100 GB of traffic a month.

Steps:
1. Copy `docs/examples/github-pages.yml` to `.github/workflows/github-pages.yml`
   and push it to `main`.
2. On GitHub, open the repository's **Settings → Pages** and set **Source** to
   **GitHub Actions**.
3. Wait for the workflow to finish (the **Actions** tab). The site appears at
   `https://the83.github.io/ime-static/`. Because the site's settings say its
   address is `www.industrialmusicelectronics.com`, use the custom domain
   (next step) rather than this preview address.
4. In **Settings → Pages → Custom domain**, enter
   `www.industrialmusicelectronics.com`. Then, in DreamHost, change the `www`
   CNAME record to `the83.github.io`. Tick **Enforce HTTPS** once GitHub offers it.
5. Optional: to make `industrialmusicelectronics.com` (without `www`) work,
   add the four GitHub Pages `A` records for the bare domain in DreamHost (listed at
   <https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site>).

### 2. Cloudflare Pages: recommended if the repository stays private

Connects to the GitHub repository (public or private) and builds the site
with Hugo on every push.

- Cost: free, including private repositories.
- Limits: 25 MB per file (the largest file here is 3 MB), 20,000 files,
  500 builds a month.

Steps:
1. Create a free Cloudflare account. In **Workers & Pages → Create → Pages →
   Connect to Git**, pick `the83/ime-static`.
2. Build settings:
   - Framework preset: **Hugo**
   - Build command: `hugo --gc --minify`
   - Output directory: `public`
   - Environment variable: `HUGO_VERSION` = `0.172.4` (or newer)
3. Deploy. The site appears at `https://<project>.pages.dev`.
4. Under **Custom domains**, add `www.industrialmusicelectronics.com` and
   follow the instructions to change the `www` CNAME record in DreamHost.

### 3. Netlify

Much like Cloudflare Pages. Free plan: 100 GB of traffic and 300 build
minutes a month, private repositories allowed. Use build command
`hugo --gc --minify`, publish directory `public`, and environment variable
`HUGO_VERSION` = `0.172.4`.

### 4. Keep using the existing S3 bucket

Upload the built site into the same bucket the old Ember app uses. DNS
doesn't change, so this is the smallest change, but the site stays on plain
`http://` and publishing is a manual step.

1. Install the AWS command-line tool (`brew install awscli`) and set it up with
   credentials that can write to the `www.industrialmusicelectronics.com`
   bucket (`aws configure`).
2. Build and upload:
   ```sh
   make check
   aws s3 sync public/ s3://www.industrialmusicelectronics.com/ --delete
   ```
   `--delete` removes files in the bucket that aren't in `public/`, which
   includes the old Ember app. Make a copy of the bucket first if you want one.
3. In the S3 console, under the bucket's **Properties → Static website
   hosting**, set the error document to `404.html`.

## Old addresses keep working

The old site's addresses used database numbers, such as `/products/24` and
`/news/70`. The new site has a small redirect page at each of those
addresses that sends visitors on to the new one (e.g.
`/products/kermit-mark-iii/`). This works on every host above with no extra
setup.

## Previewing on a different address

The site's address is set in `hugo.toml` (`baseURL`). Redirect pages and a
few links use the full address. To publish a test copy somewhere else, build
with that address:

```sh
make build BASE_URL=https://example.pages.dev/
```
