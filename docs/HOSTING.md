# Hosting

The site is live at **<https://www.industrialmusicelectronics.com/>**,
published with **GitHub Pages**. Pushing to `main` publishes it (see
"Publishing" in the [README](../README.md)).

What gets published is the `public/` folder that `make build` creates: about
30 MB of plain files.

## How it's set up (as of December 2026)

- **GitHub Pages:** the repository is public, so Pages is free. The workflow
  `.github/workflows/github-pages.yml` builds the site with Hugo on every push
  to `main`, checks it for broken links and missing search tags, and publishes
  it. You can watch it run, or start it by hand, in the repository's
  **Actions** tab. If a run fails, the live site stays as it was.
  - Limits: 1 GB site, 100 MB per file, about 100 GB of traffic a month.
  - In **Settings → Pages**: **Source** is **GitHub Actions**, **Custom
    domain** is `www.industrialmusicelectronics.com`, and **Enforce HTTPS** is
    ticked.
- **Domain and DNS:** IME controls `industrialmusicelectronics.com`. Its DNS
  is at DreamHost (`ns1.dreamhost.com`), so records are changed in the
  DreamHost control panel. The records for the site:

  | Name | Type | Value |
  | --- | --- | --- |
  | `www.industrialmusicelectronics.com` | CNAME | `the83.github.io` |
  | `industrialmusicelectronics.com` | A | `185.199.108.153` |
  | `industrialmusicelectronics.com` | A | `185.199.109.153` |
  | `industrialmusicelectronics.com` | A | `185.199.110.153` |
  | `industrialmusicelectronics.com` | A | `185.199.111.153` |

  The `A` addresses are GitHub's, listed at
  <https://docs.github.com/pages/configuring-a-custom-domain-for-your-github-pages-site>.
- **HTTPS:** GitHub issues and renews the certificate (from Let's Encrypt)
  by itself. It covers both `www.industrialmusicelectronics.com` and
  `industrialmusicelectronics.com`.
- **Redirects:** GitHub sends `http://` to `https://`, the bare domain to
  `www`, and the old preview address (`https://the83.github.io/ime-static/`)
  to `www`.

The workflow takes the site's address from the custom domain in GitHub's
Pages settings, not from `hugo.toml`. If the custom domain changes, re-run
the workflow so every link and redirect uses the new address.

## If you change the custom domain

These are lessons from the switch-over in December 2026:

- **Enter `www.industrialmusicelectronics.com`, not the bare domain.** GitHub
  sends every visitor to whatever is entered here. Entering the bare domain
  before it had DNS records took the whole site offline until `www` was
  entered again.
- **Set the domain and change the DNS at the same time.** As soon as a custom
  domain is saved, the github.io address redirects to it, so the domain must
  already point at GitHub.
- **Re-run the workflow afterwards** (Actions tab → latest **Publish to GitHub
  Pages** run → **Re-run all jobs**). Until then, the site is built for the
  old address and its links and pictures break.
- **A yellow "improperly configured" warning about the bare domain is not an
  error** when `www` is the custom domain. It only means the bare domain
  doesn't point at GitHub. With the `A` records above it goes away.
- **The certificate lags behind DNS.** After a DNS change, GitHub can take a
  while to issue a certificate that covers the new name. Until it does, that
  name shows a certificate warning in the browser. **Settings → Pages** shows
  "TLS certificate is being provisioned" while it works on it. If nothing
  happens for a day, click **Remove**, enter
  `www.industrialmusicelectronics.com` again, save, and re-tick **Enforce
  HTTPS** when it's offered.

To stop publishing to GitHub Pages, delete
`.github/workflows/github-pages.yml` and turn Pages off in **Settings → Pages**.

## Search engines

The site has a sitemap at
<https://www.industrialmusicelectronics.com/sitemap.xml>, and `robots.txt`
points to it. To get new pages indexed faster and see how the site does in
search, add the site to
[Google Search Console](https://search.google.com/search-console) (and Bing
Webmaster Tools, if you like) and submit that sitemap address.

## Old addresses keep working

The old site's addresses used database numbers, such as `/products/24` and
`/news/70`. The new site has a small redirect page at each of those
addresses that sends visitors on to the new one (e.g.
`/products/kermit-mark-iii/`). This needs no extra setup.

## The old hosting (no longer used)

Before December 2026, the site was an Ember app that loaded its products and
news from a Rails API. None of this is needed by the new site:

- **Website:** the S3 website bucket
  `www.industrialmusicelectronics.com` (`us-west-2`), which the `www` CNAME
  used to point at. Plain `http://` only.
- **Files:** the S3 bucket `ime-assets`, which held the images, manuals and
  firmware. Everything in it that the site used is now in this repository
  (see [MIGRATION.md](MIGRATION.md)).
- **API and database:** the Heroku app `industrialmusicelectronics`,
  scheduled for deletion by Heroku. A backup of its database was taken before
  the migration.

The two S3 buckets can be deleted whenever IME is ready to stop paying for
them. Download a copy first if you want one.

## Previewing on a different address

The site's address is set in `hugo.toml` (`baseURL`). Redirect pages and a
few links use the full address. To build a copy for a different address, pass
that address:

```sh
make build BASE_URL=https://test.example.com/
```
