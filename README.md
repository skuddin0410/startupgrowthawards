# Startup Growth Awards website

Static rebuild of [startupgrowthawards.ca](https://startupgrowthawards.ca), moved off WordPress in December 2026.
Plain HTML, CSS and a little JavaScript. Nothing to install, nothing to compile.

## What is in here

| Path | What it is |
|---|---|
| `site/` | **The website.** Deploy this folder as-is. One folder per URL (`site/winners/index.html` is `/winners/`). |
| `site/assets/` | `css/site.css`, `js/site.js`, self-hosted fonts, and every image used on the pages. |
| `content/` | All the copy as JSON: page text, the 12 award categories, finalists, winners, sponsorship tiers. |
| `build.py` | Optional generator: rebuilds `site/**/index.html` from `content/`. Python 3 standard library only. |
| `tests/check_site.py` | Checks the built site: pages, links, images, content, forms. |
| `docs/migration-notes.md` | What moved, what changed, what was left behind, and open questions for the owner. **Read this first.** |
| `docs/media-manifest.csv` | Each image in `site/assets/img/` mapped to its original WordPress URL. |
| `docs/wp-media-library.csv` | The whole WordPress media library (122 files) with original URLs. |
| `scripts/fetch-wp-originals.sh` | Downloads the full-size originals of those 122 files. Run before WordPress is switched off. |

## Look at it locally

```bash
python3 -m http.server 8000 --directory site
```

Then open http://localhost:8000.

## Change something

Two ways. Pick one per change and stick to it.

1. **Edit the content, rebuild (recommended).** Change the text in `content/*.json`, then:

   ```bash
   python3 build.py
   python3 tests/check_site.py
   ```

   Inline text supports two marks: `**bold**` and `[label](https://link)`.
   The header, footer and page layouts live in `build.py` (one function per page).

2. **Edit the HTML directly** in `site/`. Fine for a one-off, but `build.py` will overwrite hand edits to
   `index.html` files the next time it runs. Styles (`site.css`), script (`site.js`), fonts and images are
   never touched by `build.py`.

Common jobs:

- **Reopen nominations:** set `"status"` for each category in `content/categories.json`, and point the
  Apply Now cards at the form you want.
- **Add judges:** the Judging Panel page is a placeholder. Add a list to `content/judging-panel.json` and a
  renderer in `page_judging()` (the team grid on About Us is a ready-made pattern).
- **New year:** winners and finalists are data. Replace `content/winners.json` and `content/finalists.json`;
  the homepage winners list and the "Winner" tags on Finalists follow automatically.

## Deploy

Any static host works. The repo is set up for Netlify:

- `netlify.toml` publishes `site/` with no build command.
- `site/_redirects` sends old WordPress and spam URLs to the 404 page; `site/_headers` sets caching.

On Vercel or Cloudflare Pages, set the output directory to `site` and port the two rules files.
To preview from a sub-folder (GitHub Pages project sites), build a copy with a base path:

```bash
python3 build.py --base /startupgrowthawards --out /tmp/preview
```

### Going live

1. Run `bash scripts/fetch-wp-originals.sh` and archive the result.
2. Deploy `site/` and check it on the host's preview URL.
3. Point the `startupgrowthawards.ca` DNS at the new host.
4. Take WordPress offline (see the security section of the migration notes).
5. In Google Search Console, submit `https://startupgrowthawards.ca/sitemap.xml`.

## Forms

Contact Us and Nominate embed the existing Fillout forms (`forms.canadiansme.ca`). The ids are in
`content/site.json` under `forms`. Submissions keep going wherever Fillout sends them today.

## Design in one paragraph

"Gala night": the site is staged like an awards evening. A black stage lit by warm spotlights, gold-foil
headings, a red carpet for calls to action, and photographs in thin offset gold frames. The 2026 winners'
portraits move across the homepage banner, and a laurel wreath marks a winner wherever one is named.
Brand colours are the logo's gold `#F6AA32` and red `#ED3237` on black. Type is Archivo (headings use its
expanded width) with Instrument Serif for statements and quotes; both are self-hosted in
`site/assets/fonts/`. Tokens are CSS variables at the top of `site/assets/css/site.css`.
