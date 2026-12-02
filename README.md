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

## Design, and the brand rules it follows

The site is built to the **Startup Growth Brand Guidelines, Edition 1 (December 2026)**. Ask the Startup
Growth team for the PDF before changing anything visual. What the stylesheet takes from it:

| Rule | In `site/assets/css/site.css` |
|---|---|
| Two typefaces only | Plus Jakarta Sans for headlines, numbers, buttons and labels; Inter for reading text. Self-hosted in `site/assets/fonts/`. |
| Type scale | Titles 32–56px, subheads 20–24px, body 17–18px at 1.6, captions 14px, labels 13px capitals. Headlines track at -1.5%. |
| Layout | Left-aligned text; reading columns stop near 70 characters (`--measure`). |
| Palette | Ink `#111114`, Startup Red `#D7262E`, Paper `#F6F4F0`, Deep Red `#8E1A20`, Graphite `#3D3D44`, Stone `#E4E1DB`, Coral `#FF6B70`, Awards Gold `#E8A23A`. |
| Red is an accent | Main button and short rules only. Red text on Ink switches to Coral. |
| Awards Gold | Award names, winner marks and the one accent word in the home headline. Ink text on gold, never white. |
| Corners | 8px buttons, 10px cards and photos, 16px large panels, fully round pills. |
| Dark surfaces | Ink with a soft red glow from one corner for the banner, page titles and the closing panel. |
| Motion | One system: blocks rise 20px and fade in over 0.6s. The banner comes in on load, sections as they are scrolled to, figures count up, the red rule under a heading draws itself. Off for visitors who ask for reduced motion; the site is complete without JavaScript. Rules are in the "motion" block of the stylesheet; the triggers are in `site/assets/js/site.js`. |

The owner asked for the site to stay dark, so Ink is the page colour throughout and Paper is used only for
the form panels. The 2026 winners' portraits move across the home page; a laurel marks a winner.
