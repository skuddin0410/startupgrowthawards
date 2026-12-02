# Startup Growth Awards: static rebuild of startupgrowthawards.ca

Date: 2 December 2026. Status: approved by the site owner in conversation (new repo; refreshed UI, same brand).

## Intent and why

The live site runs on WordPress (TheGem theme + Elementor). The owner wants it off WordPress, in a GitHub
repository a developer can take over, with the same content and either the same design or a better one.
A second reason surfaced during review: the WordPress install is publishing casino and betting spam
(399 posts, almost all spam, added most days since 1 November 2026), so a clean copy of the real content
outside WordPress is urgent.

## Goals

- All 9 real pages rebuilt with every word, image, link and form carried over:
  Home, About Us, Finalists, Winners, Judging Panel, Sponsorship Options, Apply Now, Nominate, Contact Us.
- Same URLs as today (`/winners/`, `/about-us/` ...) so existing links keep working.
- Same brand: logo, black / gold `#F6AA32` / red `#ED3237`, Red Hat Display headings, Nunito body.
- Refreshed layout: sticky header with a real mobile menu, cards for categories / finalists / winners,
  clearer sponsorship tiers, accessible markup, fast pages (no jQuery, no page-builder CSS).
- A repository a developer can deploy as-is and extend without learning a framework.

## Non-goals

- No CMS, no login, no database.
- No new copy beyond page titles, meta descriptions, alt text and one placeholder line on the empty
  Judging Panel page. Typos in the original are corrected only where they are plainly mechanical
  (a duplicated word); everything else is carried over verbatim and listed in the migration notes.
- No blog. None of the WordPress posts are migrated.
- Site search is dropped (9 pages).

## Anti-goals

- Carrying over anything from the spam posts or any WordPress theme/plugin code.
- A design that no longer reads as Startup Growth Awards.
- A build chain the developer must install before they can change a sentence.

## Constraints

- The cloud workspace could not download from the site directly; pages and images were copied through the
  desktop app's built-in browser. Images were re-encoded in the browser (WebP, longest side 1600px,
  quality 0.8); small PNG logos were copied byte for byte. Originals stay in the WordPress media library
  until it is switched off; `scripts/fetch-wp-originals.sh` downloads all of them.
- Forms are Fillout embeds served from `forms.canadiansme.ca` and are re-embedded unchanged.

## Approaches considered

1. **Hand-authored static HTML/CSS/JS, deploy folder committed (chosen).** Matches the static copy of
   startupgrowth.ca already kept in `skuddin0410/startupgrowth` (folder per URL, `assets/site.css`,
   `_redirects`, `_headers`). Nothing to install to deploy. Trade-off: header and footer repeat in every
   page, so a small optional generator (`build.py`, Python standard library only) rebuilds the pages from
   `content/*.json` to keep them in step.
2. **Component framework (Astro / Next.js).** Less repetition, but adds Node tooling and a build step the
   owner's other static sites do not have. Not worth it for 9 pages.
3. **Mirror the WordPress HTML as-is.** Keeps the exact look, but drags along 100KB+ of Elementor/TheGem
   markup per page that nobody can maintain, and risks copying injected code from a compromised install.
   Rejected.

## Design

- `site/` is the deployable site. One folder per URL with an `index.html`; shared `assets/css/site.css`
  and `assets/js/site.js`; images in `assets/img/`; self-hosted fonts in `assets/fonts/`.
- `content/*.json` holds all copy as data: site-wide (nav, footer, contacts, socials), page copy,
  12 award categories, finalists, winners, sponsorship tiers. `build.py` renders `site/**/index.html`.
- Netlify-style `_redirects` and `_headers`, `404.html`, `robots.txt`, `sitemap.xml`.
- Pages share a header (utility bar with contact emails, logo, nav, Apply Now button) and a dark footer
  (light logo, about blurb, Explore links, contact emails, social links, copyright).
- Home keeps its sections in the original order and adds the 12 categories as a grid under
  "Meet All Categories of Impact" (content already on Apply Now).

## Left to the builder

- Exact spacing, type scale, motion and card treatments.
- Meta descriptions and image alt text.

## Open items for the owner (tracked in docs/migration-notes.md)

- Judging Panel has no content on the live site.
- "Privacy Policy" in the footer has no destination on the live site.
- YouTube and Twitter are listed without links.
- WordPress should be locked down or switched off; passwords rotated.

## Revision, same day: full visual redesign

The owner rejected the first layout as dated, plain, too small and badly spaced, and chose a "gala night"
direction: dark stage, gold-foil lettering, red-carpet accents, large photographs of the real winners.
What changed against the sections above:

- Fonts are now Archivo (expanded width for headings) and Instrument Serif (statements, quotes), replacing
  Red Hat Display and Nunito. Logo and brand colours are unchanged.
- The whole site is dark. Forms sit on an ivory panel because the embedded Fillout forms are light.
- The home banner shows the winners' portraits in a slow moving row instead of a text list.
- Award names are set in gold foil; the "plaque" component is gone. A laurel wreath marks winners.
- Base text is larger (17 to 20px) and sections have roughly half as much again vertical space.

Content, URLs, data files, generator interface and checks are unchanged.

## Revision 2, same day: rebuilt to the brand guidelines

The owner liked the dark direction but found the type too large and inconsistent, and supplied the Startup
Growth Brand Guidelines (Edition 1, December 2026). The visual layer was rebuilt to that document:

- Plus Jakarta Sans and Inter only; titles 32–56px, body 17–18px, labels 13px capitals; left-aligned;
  reading columns near 70 characters. Archivo and Instrument Serif are gone.
- Brand palette (Ink, Startup Red, Paper, Coral, Awards Gold and supports). Red is limited to the main button
  and short rules; gold marks award names and winners. Gold-foil gradients, the red-carpet sections and the
  offset gold frames from revision 1 are removed.
- 8px buttons, 10px cards and photos, 16px panels. Ink with a red corner glow for banners.
- Kept: the dark page, the moving row of winners' portraits, the laurel winner mark, all content and URLs.

Differences between the carried-over content and the guide are listed in docs/migration-notes.md.
