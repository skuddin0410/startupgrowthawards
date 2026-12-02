# Migration notes: WordPress to static

Source: https://startupgrowthawards.ca as it stood on 2 December 2026 (WordPress, TheGem theme, Elementor).
Pages and images were copied through a browser session; text was extracted by script, not retyped.
A line-by-line comparison found all 380 lines of text from the nine live pages on the matching new page.

## Pages

| URL | Status |
|---|---|
| `/` | Migrated. |
| `/about-us/` | Migrated. |
| `/finalists/` | Migrated: 46 entries in 10 categories; two categories show eligibility and "Nominations Closed", as live. |
| `/winners/` | Migrated: 10 winners with descriptions, bios, "Thoughts on Winning" and "Advice" statements. |
| `/judging-panel/` | Migrated. **The live page has no judges on it**, only the shared banner. A one-line placeholder was added. |
| `/sponsorship-options/` | Migrated: 5 packages. |
| `/apply-now/` | Migrated: 12 categories, every one marked "Nominations Closed", as live. |
| `/nominate/` | Migrated, Fillout form `cmWzSybjNhus` embedded. |
| `/contact-us/` | Migrated, Fillout form `5fNMtwjWRAus` embedded. |

## Left behind on purpose

- **All 399 WordPress posts.** Apart from the default "Hello world" and a test post, the post list is casino
  and betting spam in many languages, published most days from 1 November 2026 up to the day of the copy.
  None of it was opened or copied.
- Site search (nine pages do not need it).
- All theme and plugin code. The new pages total about 115 KB of HTML against 1.1 MB before.
- 83 media library files that no page uses. They are listed in `docs/wp-media-library.csv`.

## Changed

- Redesigned to the Startup Growth Brand Guidelines (Edition 1, December 2026) on a dark, Ink background,
  as the owner asked: Plus Jakarta Sans and Inter replace the old site's Red Hat Display and Nunito, and the
  palette, buttons, labels and corner radii follow the guide. Logo, page order and wording kept.
- Three mechanical fixes to copy: "community acknowledgment acknowledgment" (Community Partner benefits) is
  now "community acknowledgment"; the winners heading "D2Type Health Inc.," lost its trailing comma;
  "Nomination Instructions :" lost the stray space and colon.
- The footer showed two copyright lines ("Startup Growth..." and "StartUP Growth..."). One is kept.
- Images re-encoded as WebP (longest side 1600px). File names now say what the image is.

## Added

- Homepage: the 2026 winners' portraits moving across the banner, and the 12 categories as a plain linked list under
  "Meet All Categories of Impact". Both use content that was already on other pages.
- Finalists: a "Winner" tag on the entry that won each category, linking to the Winners page.
- Page titles, meta descriptions, link-preview image, image alt text, a 404 page.
- Animation, added on the owner's request: entrances on load, sections easing in on scroll, counting
  figures, a reading-progress line under the header, the current award marked on the Winners page, hover
  responses, and a cross-fade between pages in browsers that support it. All of it is skipped when the
  visitor's device asks for reduced motion.
- A "form not loading?" line under each embedded form, and an "Email" heading on Contact Us.
- Judging Panel: "The judging panel has not been published on this page yet."
- About Us, added on the owner's request (2 December 2026). Nothing here was written from scratch:
  - "About Startup Growth Magazine": the tagline, the "who we are" paragraph, the mission line and the
    Mission / Platform / Promise statements, word for word from the brand guidelines (pages 3 and 4).
  - "What We Stand For": the four brand traits and their one-line descriptions (brand guidelines, page 6).
  - "The 2026 Awards at a Glance": counts of categories, finalists and winners, calculated from the data
    files and linked to those pages. They update themselves when the data changes.
  - The "Nominate a Canadian Startup Leader" panel from the home page, repeated at the foot of the page.

## Questions for the owner

1. **Judging Panel**: who are the judges? The page has been empty since it was created.
2. **Privacy Policy** appears in the footer but links nowhere on the live site. There is no such page.
3. **YouTube and Twitter** are listed under Social Links with no addresses.
4. **How many categories?** The homepage says 12 and lists 12; the Category Champion package says
   "one of our ten award categories".
5. **People's Choice** is titled "People Choice award for most innovative startup of the year." (lower case,
   trailing full stop) while its description says "People's Choice Award". Carried over as written.
6. **YEDI's winner statement** says "Being recognized as a finalist for the Ecosystem Builder Award".
7. The statement headings read "Thoughts on Winning the Startup Growth National Business Award" for every
   category. Carried over as written.
8. Several photos show the "CanadianSME National Business Awards 2024" backdrop, and one magazine cover
   image reads "STARUP GROWTH". Carried over as supplied.
9. Apply Now has no way to apply while every category is closed. Decide what it should say between cycles.

## Security: the WordPress site

The spam posts mean someone other than the team can publish on the WordPress site, most often through a
stolen administrator login or a vulnerable plugin. Until it is switched off:

- Change the WordPress administrator password, the hosting control panel password, and the database and
  FTP/SFTP passwords. Remove any administrator account nobody recognises.
- Do not reuse anything from that server (theme files, plugin folders, `wp-config.php`) in the new site.
  Nothing in this repository came from the server's file system.
- After the domain points at the new host, the spam addresses (`/2026/11/...`, `/2024/01/...`) return the
  404 page. Search engines drop them over the following weeks; Search Console's Removals tool speeds it up.
- `forms.canadiansme.ca` (Fillout) is separate from WordPress and is not affected.

## Where the site and the brand guidelines still differ

These are content decisions, so they were left for the owner rather than changed silently.

1. **Headline case.** The guide asks for sentence case ("How to raise your first round"). The page headings
   carried over from the live site are title case ("Why the Awards Matter"). Wording was not edited.
2. **Category images.** The guide says to avoid generic stock and light-bulb metaphors. Several of the 12
   category images carried over from the live site are exactly that.
3. **Event name.** The guide calls the event "CanadianSME Startup Growth Awards"; the site copy says
   "Startup Growth Business Awards" throughout.
4. **Paper and Ink balance.** The guide suggests mostly Paper with Ink second. The owner asked to keep the
   site black, so it is Ink throughout.
5. **Logo files.** The logos are the PNGs from the live site. Swap in the master files when available.
6. **Photo credits.** The guide asks for a credit under every borrowed image. The live site has none.
