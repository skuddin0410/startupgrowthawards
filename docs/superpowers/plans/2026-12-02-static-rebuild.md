# Startup Growth Awards Static Rebuild Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the WordPress site at startupgrowthawards.ca with a static site that carries all 9 pages' content, the same URLs and brand, and a refreshed layout.

**Architecture:** `content/*.json` holds every piece of copy as data. `build.py` (Python 3 standard library only) renders `site/<slug>/index.html` from that data with shared header/footer templates. `site/` is committed and deployable as-is; `tests/check_site.py` verifies it.

**Tech Stack:** HTML, CSS, vanilla JS, Python 3 (stdlib) for the optional generator and the checks. Fonts self-hosted (Archivo variable, Instrument Serif; the first build used Red Hat Display and Nunito). Netlify-style `_redirects` / `_headers`.

**Spec:** `docs/superpowers/specs/2026-12-02-static-rebuild-design.md`

## Global Constraints

- URLs: `/`, `/about-us/`, `/finalists/`, `/winners/`, `/judging-panel/`, `/sponsorship-options/`, `/apply-now/`, `/nominate/`, `/contact-us/`.
- Brand: gold `#F6AA32`, red `#ED3237`, black; type Archivo and Instrument Serif (revised, see the spec's revision note).
- Copy is carried verbatim from the live pages; nothing from WordPress posts, theme or plugins.
- Fillout forms: contact `5fNMtwjWRAus`, nominate `cmWzSybjNhus`, domain `forms.canadiansme.ca`.
- No runtime dependencies, no CDN assets except the Fillout embed script.

## Review Focus

- A narrow phone (360px): nav must collapse to a menu, cards to one column, no horizontal scroll.
- JavaScript disabled: every page readable, nav links reachable (forms excepted, they are third-party embeds).
- Fillout script blocked or slow: the page shows a plain link to the form and the contact emails.
- Long names (the People's Choice award title, long finalist job titles): must wrap, not overflow.
- Old WordPress and spam URLs (`/2026/11/...`, `/wp-admin/`, `/wp-content/uploads/...`): must return the 404 page, not the homepage.

---

### Task 1: Content as data

**Files:** Create `content/site.json`, `home.json`, `about.json`, `categories.json`, `finalists.json`, `winners.json`, `sponsorship.json`, `nominate.json`, `contact.json`; `site/assets/img/*`; `docs/media-manifest.csv`, `docs/wp-media-library.csv`.

**Produces:** inline text uses three marks only: `**bold**`, `[label](url)`, and plain text. Categories carry `slug`, `name`, `eligibility`, `description`, `image`, `status`. Winners carry `category` (a category slug), `company`, `description[]`, `images[]`, `person`, `bio[]`, `thoughts[]`, `advice[]`. Finalists carry `category`, `entries[{name, role, url}]`.

- [ ] Extract from the saved live pages; never retype copy by hand.
- [ ] Check: every text line of each live page outline is present in the JSON (script prints 0 missing).

### Task 2: Checks first

**Files:** Create `tests/check_site.py`.

- [ ] Checks: the 10 HTML files exist; one `<h1>`, a `<title>`, meta description and canonical per page; every internal `href`/`src` resolves to a file; every string in `content/*.json` appears in the built pages; both Fillout ids present; no `wp-content`, `elementor`, `thegem`, or gambling terms anywhere under `site/`.
- [ ] Run `python3 tests/check_site.py`: expected FAIL (no site yet).

### Task 3: Generator, styles, script

**Files:** Create `build.py`, `site/assets/css/site.css`, `site/assets/js/site.js`, `site/assets/fonts/*`.

**Interfaces:** `python3 build.py` writes all pages under `site/`; `python3 build.py --base /sub/path` prefixes internal URLs for previews hosted in a subfolder.

- [ ] Shared layout: utility bar, header with nav and Apply Now, footer. One renderer per page.
- [ ] Award names are set in gold foil; the home banner shows the 2026 winners' portraits.
- [ ] Run the checks: expected PASS.

### Task 4: Hosting files and handover docs

**Files:** Create `site/404.html` (generated), `site/_redirects`, `site/_headers`, `site/robots.txt`, `site/sitemap.xml`, `netlify.toml`, `README.md`, `docs/migration-notes.md`, `scripts/fetch-wp-originals.sh`.

- [ ] Run the checks again; render desktop and 360px screenshots of every page and review them.
- [ ] Commit; push when the repository exists.
