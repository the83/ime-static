# Hosting

The site is published with **GitHub Pages**. The domain hasn't been switched
over yet. This page explains how publishing works, how to switch the domain,
and how the old site is hosted.

What gets published is the `public/` folder that `make build` creates: about
30 MB of plain files.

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

## GitHub Pages

The repository is public, so GitHub Pages is free. The workflow
`.github/workflows/github-pages.yml` builds the site with Hugo on every push
to `main`, checks it for broken links and missing search tags, and publishes
it. You can watch it run, or start it by hand, in the repository's
**Actions** tab.

- Limits: 1 GB site, 100 MB per file, about 100 GB of traffic a month.
- The workflow takes the site's address from GitHub's Pages settings, so it
  works at the preview address now and at the real domain later, with no
  changes to the files.

One-time setup (already done):
1. On GitHub, open the repository's **Settings → Pages** and set **Source** to
   **GitHub Actions**.
2. In the **Actions** tab, open the latest **Publish to GitHub Pages** run and
   click **Re-run all jobs**. (Runs before step 1 fail at the publish step.)
3. When it finishes, the site is at `https://the83.github.io/ime-static/`.

Switching the domain over (coordinate with IME, who control the DNS):
1. In DreamHost, change the `www` CNAME record for
   `industrialmusicelectronics.com` from the S3 address to `the83.github.io`.
2. In **Settings → Pages → Custom domain**, enter
   `www.industrialmusicelectronics.com` and save. **Do this at the same time
   as step 1, not before:** once a custom domain is set, the github.io address
   redirects to it, and until DNS changes, the domain still shows the old site.
3. Re-run the workflow (as above), so the site is rebuilt with the new address.
4. Tick **Enforce HTTPS** once GitHub offers it (this can take up to a day).
5. Optional: to make `industrialmusicelectronics.com` (without `www`) work,
   add the four GitHub Pages `A` records for the bare domain in DreamHost (listed at
   <https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site>).
6. Optional but recommended: add the site to
   [Google Search Console](https://search.google.com/search-console) and submit
   `https://www.industrialmusicelectronics.com/sitemap.xml`, so Google picks up
   the new addresses quickly. Until the domain switch, `robots.txt` isn't at
   the root of a domain, so search engines won't find the sitemap on their own.

To stop publishing to GitHub Pages, delete
`.github/workflows/github-pages.yml` and turn Pages off in **Settings → Pages**.

## Old addresses keep working

The old site's addresses used database numbers, such as `/products/24` and
`/news/70`. The new site has a small redirect page at each of those
addresses that sends visitors on to the new one (e.g.
`/products/kermit-mark-iii/`). This needs no extra setup.

## Previewing on a different address

The site's address is set in `hugo.toml` (`baseURL`). Redirect pages and a
few links use the full address. To build a copy for a different address, pass
that address:

```sh
make build BASE_URL=https://test.example.com/
```
