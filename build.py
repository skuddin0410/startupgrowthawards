#!/usr/bin/env python3
"""Rebuild the pages in site/ from content/*.json.

    python3 build.py                     # production build into site/ (root-relative URLs)
    python3 build.py --base /preview     # site served from a sub-folder
    python3 build.py --relative --out /tmp/preview   # portable copy with relative links

Python 3.8+, standard library only. Styles, script, fonts and images under site/assets/ are
hand-maintained and are never touched by this script (with --out they are copied across).
"""
import argparse
import html
import json
import math
import os
import re
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://startupgrowthawards.ca"


def load(name):
    with open(os.path.join(ROOT, "content", name + ".json"), encoding="utf-8") as f:
        return json.load(f)


SITE = load("site")
HOME = load("home")
ABOUT = load("about")
CATEGORIES = load("categories")
FINALISTS = load("finalists")
WINNERS = load("winners")
SPONSORSHIP = load("sponsorship")
NOMINATE = load("nominate")
CONTACT = load("contact")
JUDGING = load("judging-panel")
CAT = {c["slug"]: c for c in CATEGORIES["categories"]}

# Page titles and descriptions for search engines and link previews (written for the rebuild).
META = {
    "": ("Startup Growth Awards 2026 | Canada’s Premier Startup Awards Program",
         "The Startup Growth Business Awards is Canada’s national recognition program for innovative, impactful "
         "and inspiring startup founders. See the 2026 winners and the award categories."),
    "about-us/": ("About Us | Startup Growth Awards 2026",
                  "How the Startup Growth Business Awards began, and the team behind Canada’s national awards "
                  "program for startup founders."),
    "finalists/": ("Finalists | Startup Growth Awards 2026",
                   "The 2026 Startup Growth Awards finalists in every category, from Startup Founder of the Year "
                   "to Most Impactful Startup."),
    "winners/": ("Winners | Startup Growth Awards 2026",
                 "Meet the 2026 Startup Growth Awards winners: their companies, their thoughts on winning and "
                 "their advice for startup business owners."),
    "judging-panel/": ("Judging Panel | Startup Growth Awards 2026",
                       "The judging panel for the Startup Growth Business Awards, Canada’s national recognition "
                       "program for startup founders."),
    "sponsorship-options/": ("Sponsorship Options | Startup Growth Awards 2026",
                             "Sponsorship packages for the Startup Growth Business Awards 2026, from Presenting "
                             "Partner to Category Champion Partner."),
    "apply-now/": ("Apply Now | Startup Growth Awards 2026",
                   "The Startup Growth Awards categories and who is eligible for each. Nominations for the 2026 "
                   "awards are closed."),
    "nominate/": ("Nominate | Startup Growth Awards 2026",
                  "Nominate a Canadian founder, innovator or ecosystem builder for the Startup Growth Business "
                  "Awards. Nominations are free and judged on merit."),
    "contact-us/": ("Contact Us | Startup Growth Awards 2026",
                    "Contact the Startup Growth Business Awards team by email, on social media or through the "
                    "contact form."),
    "404.html": ("Page not found | Startup Growth Awards 2026", ""),
}

ARGS = None
CURRENT = ""        # path of the page being rendered, e.g. "winners/"


# ------------------------------------------------------------------ helpers
def e(s):
    return html.escape(str(s), quote=True)


def url(path):
    """Internal URL for a site path such as '/winners/' or '/assets/img/logo.png'."""
    if re.match(r"^(https?:|mailto:|#)", path):
        return path
    path = "/" + path.lstrip("/")
    if ARGS.relative and CURRENT != "404.html":
        up = "../" * CURRENT.count("/")
        rel = (up + path.lstrip("/")) or "./"
        if rel.endswith("/") or rel == "./":
            rel += "index.html"          # relative copies must work without a web server
        return rel.replace("/#", "/index.html#") if "/#" in rel else rel
    return ARGS.base.rstrip("/") + path


def img_url(name):
    return url("/assets/img/" + name)


def md(text):
    """Inline text from the content files: **bold** and [label](url). Everything else is escaped."""
    out = e(text)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)

    def link(m):
        label, href = m.group(1), html.unescape(m.group(2))
        if not href:
            return label
        ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
        return f'<a href="{e(url(href))}"{ext}>{label}</a>'

    return re.sub(r"\[(.+?)\]\((.*?)\)", link, out)


def paras(items, cls=""):
    c = f' class="{cls}"' if cls else ""
    return "\n".join(f"<p{c}>{md(p)}</p>" for p in items)


def picture(im, cls="", lazy=True, sizes=None):
    attrs = f' class="{cls}"' if cls else ""
    attrs += ' loading="lazy" decoding="async"' if lazy else ' fetchpriority="high"'
    return (f'<img src="{e(img_url(im["src"]))}" alt="{e(im.get("alt", ""))}" '
            f'width="{im["w"]}" height="{im["h"]}"{attrs}>')


def button(link, cls):
    return f'<a class="btn {cls}" href="{e(url(link["url"]))}">{e(link["label"])}</a>'


def plaque(slug, tag="span", link=None):
    name = e(CAT[slug]["name"])
    if link:
        return f'<a class="plaque" href="{e(url(link))}">{name}</a>'
    return f'<{tag} class="plaque">{name}</{tag}>'


def mailto(addr):
    return f'<a href="mailto:{e(addr)}">{e(addr)}</a>'


# ------------------------------------------------------------------ shared layout
FONT_FILES = ["plus-jakarta-sans-latin-wght-normal.woff2", "inter-latin-wght-normal.woff2"]


def laurel_sprite():
    """Inline SVG sprite: a laurel wreath, the mark used wherever a winner is named."""
    leaves = []
    for i in range(9):
        t = i / 8
        ang = math.radians(100 + t * 150)
        x, y = 50 + 36 * math.cos(ang), 52 + 36 * math.sin(ang)
        rot = math.degrees(ang) + 52
        size = 8.6 - 2.6 * abs(t - 0.45)
        leaves.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{size:.1f}" ry="{size * 0.42:.1f}" '
                      f'transform="rotate({rot:.0f} {x:.1f} {y:.1f})"/>')
    branch = "".join(leaves)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" style="position:absolute" aria-hidden="true">'
            f'<symbol id="laurel" viewBox="0 0 100 100"><g fill="currentColor">{branch}'
            f'<g transform="translate(100 0) scale(-1 1)">{branch}</g></g></symbol></svg>')


LAUREL = '<svg class="laurel" aria-hidden="true" focusable="false"><use href="#laurel"/></svg>'


def head(path):
    title, desc = META[path]
    canonical = DOMAIN + "/" + path
    robots = '<meta name="robots" content="noindex">' if path == "404.html" else ""
    desc_tags = "" if not desc else f"""
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canonical)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canonical)}">
<meta property="og:image" content="{DOMAIN}/assets/img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">"""
    preloads = "\n".join(
        f'<link rel="preload" href="{e(url("/assets/fonts/" + f))}" as="font" type="font/woff2" crossorigin>'
        for f in FONT_FILES)
    return f"""<!doctype html>
<html lang="en-CA">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>{desc_tags}
{robots}
<meta name="theme-color" content="#000000">
<link rel="icon" type="image/png" href="{e(img_url('favicon.png'))}">
<link rel="apple-touch-icon" href="{e(img_url('favicon.png'))}">
{preloads}
<link rel="stylesheet" href="{e(url('/assets/css/site.css'))}">
<script>(function(d){{d.classList.add('js');if('IntersectionObserver' in window&&!(window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches))d.classList.add('motion')}})(document.documentElement)</script>
</head>"""


def header(path):
    items = []
    for n in SITE["nav"]:
        here = ' aria-current="page"' if n["url"].strip("/") == path.strip("/") else ""
        items.append(f'<li><a href="{e(url(n["url"]))}"{here}>{e(n["label"])}</a></li>')
    emails = " <span aria-hidden=\"true\">/</span> ".join(mailto(a) for a in SITE["topEmails"])
    logo = SITE["logoLight"]
    return f"""<body>
{laurel_sprite()}
<a class="skip" href="#main">Skip to main content</a>
<div class="utility"><div class="wrap">{emails}</div></div>
<header class="site-header">
<div class="wrap">
<a class="brand" href="{e(url('/'))}"><img src="{e(img_url(logo['src']))}" alt="{e(logo['alt'])}" width="{logo['w']}" height="{logo['h']}"></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
<nav id="site-nav" class="site-nav" aria-label="Main">
<ul>
{chr(10).join(items)}
</ul>
{button(SITE['applyButton'], 'btn-red')}
</nav>
</div>
</header>
<main id="main">"""


def footer():
    f = SITE["footer"]
    explore = "\n".join(f'<li><a href="{e(url(x["url"]))}">{e(x["label"])}</a></li>' for x in f["explore"])
    emails = "\n".join(f"<li>{mailto(a)}</li>" for a in f["emails"])
    social = "\n".join(
        f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["label"])}</a></li>' if s["url"]
        else f"<li>{e(s['label'])}</li>" for s in f["social"])
    legal = " ".join(f"<span>{e(x)}</span>" for x in f["legal"])
    logo = SITE["logoLight"]
    return f"""</main>
<footer class="site-footer">
<div class="wrap footer-grid">
<div class="footer-about">
<a href="{e(url('/'))}"><img src="{e(img_url(logo['src']))}" alt="{e(logo['alt'])}" width="{logo['w']}" height="{logo['h']}" loading="lazy"></a>
<p>{md(f['about'])}</p>
</div>
<nav aria-label="Explore"><h2>{e(f['exploreHeading'])}</h2><ul>
{explore}
</ul></nav>
<div><h2>{e(f['contactHeading'])}</h2><ul>
{emails}
</ul></div>
<div><h2>{e(f['socialHeading'])}</h2><ul>
{social}
</ul></div>
</div>
<div class="wrap footer-legal"><p>{e(f['copyright'])}</p><p>{legal}</p></div>
</footer>
<script src="{e(url('/assets/js/site.js'))}" defer></script>
</body>
</html>
"""


def framed(im, cls="", lazy=True):
    """A photograph with the brand's rounded corners."""
    return f'<figure class="photo {cls}">{picture(im, lazy=lazy)}</figure>'


def accented(title, word):
    """Headline with one key word picked out in Awards Gold (brand rule: one accent word at most)."""
    t = e(title)
    if word and e(word) in t:
        return t.replace(e(word), f'<span class="gold">{e(word)}</span>', 1)
    return t


def programme_actions():
    """The two main buttons and the event line that the live site repeated on several pages."""
    hero = SITE["hero"]
    return (f'<p class="actions">{button(hero["buttons"][0], "btn-red")} {button(hero["buttons"][1], "btn-outline")}</p>\n'
            f'<p class="event-line">{md(hero["event"])}</p>')


def page_head(title, programme=False, lede_text=None, after=""):
    """Title block for inner pages. programme=True repeats the awards tagline, intro and buttons,
    as the live site did on About, Judging Panel, Sponsorship and Contact."""
    hero = SITE["hero"]
    label = lede = extra = ""
    if programme:
        label = f'<p class="label">{e(hero["title"])}</p>'
        lede = f'<p class="lede">{md(hero["text"])}</p>'
        extra = programme_actions()
    elif lede_text:
        lede = f'<p class="lede">{md(lede_text)}</p>'
    return f"""<section class="page-head"><div class="wrap">
{label}
<h1>{e(title)}</h1>
{lede}
{extra}
{after}
</div></section>"""


def form_embed(form_id, label):
    f = SITE["forms"]
    emails = " or ".join(mailto(a) for a in SITE["topEmails"])
    return f"""<div class="panel">
<div class="form-embed">
<div style="width:100%;height:500px;" data-fillout-id="{e(form_id)}" data-fillout-embed-type="standard" data-fillout-inherit-parameters data-fillout-dynamic-resize data-fillout-domain="{e(f['domain'])}"></div>
<script src="{e(f['script'])}"></script>
</div>
<p class="form-help">{e(label)} not loading? <a href="https://{e(f['domain'])}/t/{e(form_id)}" target="_blank" rel="noopener">Open it in a new tab</a>, or email {emails}.</p>
</div>"""


# ------------------------------------------------------------------ pages
def parade_cards(hidden=False):
    """The winners' portraits that move across the home page."""
    extra = ' tabindex="-1"' if hidden else ""
    out = []
    for w in WINNERS["winners"]:
        im = dict(w["images"][0])
        if hidden:
            im["alt"] = ""
        out.append(
            f'<li><a class="portrait" href="{e(url("/winners/#" + w["category"]))}"{extra}>'
            f'{picture(im, lazy=False)}'
            f'<span class="portrait-plate"><span class="portrait-award">{e(CAT[w["category"]]["name"])}</span>'
            f'<span class="portrait-name">{e(w["company"])}</span></span></a></li>')
    return "\n".join(out)


def page_home():
    hero, what, why = SITE["hero"], HOME["what"], HOME["why"]
    counters = "\n".join(
        f'<div class="figure"><dt>{e(c["label"])}</dt><dd data-count="{e(c["value"])}">{e(c["value"])}</dd></div>'
        for c in what["counters"])
    outcomes = "\n".join(f"<li><p>{md(o)}</p></li>" for o in why["outcomes"])
    categories = "\n".join(
        f'<li><a href="{e(url("/apply-now/#" + c["slug"]))}">{e(c["name"])}</a></li>'
        for c in CATEGORIES["categories"])
    return f"""<section class="hero">
<div class="wrap hero-grid">
<div class="hero-copy">
<h1>{accented(hero['title'], hero.get('titleAccent'))}</h1>
<p class="lede">{md(hero['text'])}</p>
{programme_actions()}
</div>
{framed(what['images'][1], 'hero-photo', lazy=False)}
</div>
<div class="parade" role="group" aria-labelledby="parade-title">
<div class="wrap"><h2 id="parade-title" class="label">{e(SITE['year'])} winners</h2></div>
<div class="parade-track">
<ul>
{parade_cards()}
</ul>
<ul aria-hidden="true">
{parade_cards(hidden=True)}
</ul>
</div>
</div>
</section>

<section class="section">
<div class="wrap split">
<div class="prose">
<h2>{e(what['heading'])}</h2>
{paras(what['text'])}
<p class="callout">{md(what['tagline'])}</p>
</div>
{framed(what['image'])}
</div>
<div class="wrap">
<dl class="figures">
{counters}
</dl>
</div>
</section>

<section class="section band">
<div class="wrap split">
<div class="prose">
<h2>{e(why['heading'])}</h2>
<p class="subhead">{md(why['subheading'])}</p>
{paras(why['text'])}
</div>
{framed(what['images'][0])}
</div>
<div class="wrap">
<ol class="outcomes">
{outcomes}
</ol>
<p class="callout">{md(why['closing'])}</p>
</div>
</section>

<section class="section">
<div class="wrap index">
<div class="index-head">
<h2>{e(HOME['categories']['heading'])}</h2>
<p class="actions">{button(HOME['categories']['button'], 'btn-outline')}</p>
</div>
<ul class="index-list">
{categories}
</ul>
</div>
</section>

{nominate_cta()}"""


def nominate_cta():
    """The closing "nominate" panel, shared by the home and About pages."""
    nom = HOME["nominate"]
    return f"""<section class="section section-last">
<div class="wrap">
<div class="cta">
<div class="prose">
<h2>{e(nom['heading'])}</h2>
<p>{md(nom['text'])}</p>
<p class="actions">{button(nom['button'], 'btn-red')}</p>
<p class="cta-note">{md(nom['tagline'])}</p>
</div>
{framed(nom['image'])}
</div>
</div>
</section>"""


def page_about():
    story, team, mag, values, glance = ABOUT["story"], ABOUT["team"], ABOUT["magazine"], ABOUT["values"], ABOUT["glance"]
    members = "\n".join(
        f'<li class="member">{framed(m["image"])}<h3>{e(m["name"])}</h3><p>{e(m["role"])}</p></li>'
        for m in team["members"])
    im = story["images"]
    pillars = "\n".join(f'<li class="card"><h3>{e(x["name"])}</h3><p>{md(x["text"])}</p></li>' for x in mag["pillars"])
    traits = "\n".join(f'<li class="card"><h3>{e(x["name"])}</h3><p>{md(x["text"])}</p></li>' for x in values["traits"])
    counts = {"categories": len(CATEGORIES["categories"]),
              "finalists": sum(len(g["entries"]) for g in FINALISTS["groups"]),
              "winners": len(WINNERS["winners"])}
    stats = "\n".join(
        f'<li><a class="stat" href="{e(url(x["url"]))}"><span class="stat-number" data-count="{counts[x["count"]]}">{counts[x["count"]]}</span>'
        f'<span class="stat-label">{e(x["label"])}</span></a></li>' for x in glance["items"])
    return f"""{page_head(ABOUT['title'], programme=True)}
<section class="section">
<div class="wrap split split-top">
<div class="prose">
<p class="label">{e(story['subheading'])}</p>
<h2>{e(story['heading'])}</h2>
{paras(story['text'])}
</div>
<div class="collage">
{framed(im[0], 'wide')}
{framed(im[1])}
{framed(im[2])}
</div>
</div>
</section>
<section class="section band">
<div class="wrap">
<div class="prose">
<h2>{e(mag['heading'])}</h2>
<p class="subhead">{e(mag['tagline'])}</p>
{paras(mag['text'])}
<p class="callout">{md(mag['missionLine'])}</p>
</div>
<ul class="cards cards-3">
{pillars}
</ul>
</div>
</section>
<section class="section">
<div class="wrap">
<h2>{e(values['heading'])}</h2>
<ul class="cards cards-4">
{traits}
</ul>
</div>
<div class="wrap glance">
<h2>{e(glance['heading'])}</h2>
<ul class="stats">
{stats}
</ul>
</div>
</section>
<section class="section band">
<div class="wrap">
<h2>{e(team['heading'])}</h2>
<ul class="team">
{members}
</ul>
</div>
</section>
{nominate_cta()}"""


def winner_key(company):
    """Lower-case company name without brackets, punctuation or 'Inc', for matching finalists."""
    s = re.sub(r"\(.*?\)", "", company.lower())
    s = re.sub(r"\binc\b", "", s)
    return re.sub(r"[^a-z0-9 ]", "", s).strip()


def page_finalists():
    won = {w["category"]: winner_key(w["company"]) for w in WINNERS["winners"]}
    groups = []
    for g in FINALISTS["groups"]:
        c = CAT[g["category"]]
        if g["entries"]:
            rows = []
            for x in g["entries"]:
                flat = re.sub(r"[^a-z0-9 ]", "", (x["name"] + " " + x["role"]).lower())
                is_winner = bool(won.get(g["category"])) and won[g["category"]] in flat
                tag = (f'<a class="won" href="{e(url("/winners/#" + g["category"]))}">{LAUREL}<span>Winner</span></a>'
                       if is_winner else "")
                role = f'<span class="role">{e(x["role"])}</span>' if x["role"] else ""
                rows.append(
                    f'<li{" class=is-winner" if is_winner else ""}><a class="finalist" href="{e(x["url"])}" target="_blank" rel="noopener">'
                    f'<span class="name">{e(x["name"])}</span>{role}</a>{tag}</li>')
            inner = '<ul class="finalists">\n' + "\n".join(rows) + "\n</ul>"
        else:
            inner = (f'<p class="eligibility">{md(c["eligibility"])}</p>\n<p>{md(c["description"])}</p>\n'
                     f'<p><span class="status">{e(c["status"])}</span></p>')
        groups.append(
            f'<section class="group" id="{e(c["slug"])}">\n<h2 class="award">{e(c["name"])}</h2>\n{inner}\n</section>')
    return f"""{page_head(FINALISTS['title'])}
<section class="section">
<div class="wrap groups">
{chr(10).join(groups)}
</div>
</section>"""


def page_winners():
    jump = "\n".join(
        f'<li><a href="#{e(w["category"])}">{e(CAT[w["category"]]["name"])}</a></li>' for w in WINNERS["winners"])
    blocks = []
    for w in WINNERS["winners"]:
        photos = "\n".join(f'<span class="photo">{picture(i)}</span>' for i in w["images"])
        caption = f"<figcaption>{e(w['person'])}</figcaption>" if w["person"] else ""
        bio = paras(w["bio"]) if w["bio"] else ""
        thoughts = (f"<h3>{e(w['thoughtsHeading'])}</h3>\n<blockquote>\n{paras(w['thoughts'])}\n</blockquote>"
                    if w["thoughts"] else "")
        advice = (f"<h3>{e(w['adviceHeading'])}</h3>\n<blockquote>\n{paras(w['advice'])}\n</blockquote>"
                  if w["advice"] else "")
        blocks.append(f"""<article class="winner" id="{e(w['category'])}">
<figure class="winner-photo">
{photos}
{caption}
</figure>
<div class="winner-body">
<p class="winner-award">{LAUREL}<span>{e(CAT[w['category']]['name'])}</span></p>
<h2>{e(w['company'])}</h2>
<div class="prose">
{paras(w['description'], 'big')}
{bio}
{thoughts}
{advice}
</div>
</div>
</article>""")
    return f"""{page_head(WINNERS['title'])}
<nav class="jump" aria-label="Award categories"><div class="wrap"><ul>
{jump}
</ul></div></nav>
<section class="section section-flush">
<div class="wrap winners">
{chr(10).join(blocks)}
</div>
</section>"""


def page_judging():
    return f"""{page_head(JUDGING['title'], programme=True)}
<section class="section">
<div class="wrap">
<p class="callout">{e(JUDGING['placeholder'])}</p>
</div>
</section>"""


def page_sponsorship():
    s = SPONSORSHIP
    photos = "\n".join(framed(i) for i in s["images"])
    tiers = []
    for t in s["tiers"]:
        flag = f' <span class="flag">{e(t["flag"])}</span>' if t["flag"] else ""
        benefits = "\n".join(f"<li>{md(b)}</li>" for b in t["benefits"])
        tiers.append(f"""<article class="tier{' tier-lead' if t['flag'] else ''}">
<div class="tier-summary">
<h3>{e(t['name'])}{flag}</h3>
<p class="price">{e(t['price'])}</p>
<p>{md(t['description'])}</p>
<p>{button(t['button'], 'btn-red')}</p>
</div>
<div class="tier-benefits">
<h4>{e(t['benefitsHeading'])}</h4>
<ul>
{benefits}
</ul>
</div>
</article>""")
    return f"""{page_head(s['title'], programme=True)}
<section class="section">
<div class="wrap">
<h2>{e(s['deliversHeading'])}</h2>
<div class="photo-row">
{photos}
</div>
</div>
</section>
<section class="section band">
<div class="wrap">
<h2>{e(s['packagesHeading'])}</h2>
<div class="tiers">
{chr(10).join(tiers)}
</div>
</div>
</section>"""


def page_apply():
    cats = CATEGORIES["categories"]
    # When every category has the same status, say it once under the title instead of twelve times.
    statuses = {c["status"] for c in cats}
    shared = statuses.pop() if len(statuses) == 1 else ""
    after = f'<p class="page-status"><span class="status">{e(shared)}</span></p>' if shared else ""
    rows = []
    for c in cats:
        own = "" if shared else f'\n<p><span class="status">{e(c["status"])}</span></p>'
        rows.append(f"""<article class="category" id="{e(c['slug'])}">
{framed(c['image'])}
<h2 class="award">{e(c['name'])}</h2>
<div class="category-body">
<p class="eligibility">{md(c['eligibility'])}</p>
<p>{md(c['description'])}</p>{own}
</div>
</article>""")
    return f"""{page_head(CATEGORIES['title'], after=after)}
<section class="section section-flush">
<div class="wrap categories">
{chr(10).join(rows)}
</div>
</section>"""


def page_nominate():
    n = NOMINATE
    steps = "\n".join(f"<li><p>{md(s)}</p></li>" for s in n["steps"])
    return f"""{page_head(n['heading'], lede_text=n['intro'])}
<section class="section">
<div class="wrap split split-top">
<div>
<h2>{e(n['stepsHeading'])}</h2>
<ol class="steps">
{steps}
</ol>
</div>
{framed(n['image'])}
</div>
</section>
<section class="section band">
<div class="wrap narrow">
{form_embed(SITE['forms']['nominate'], 'Nomination form')}
</div>
</section>"""


def page_contact():
    emails = "\n".join(f"<li>{mailto(a)}</li>" for a in SITE["footer"]["emails"])
    social = "\n".join(
        f'<li><a href="{e(s["url"])}" target="_blank" rel="noopener">{e(s["label"])}</a></li>' if s["url"]
        else f"<li>{e(s['label'])}</li>" for s in CONTACT["social"])
    return f"""{page_head(CONTACT['title'], programme=True)}
<section class="section">
<div class="wrap contact">
<div class="contact-details">
<h2>Email</h2>
<ul class="contact-emails">
{emails}
</ul>
<h2>{e(SITE['footer']['socialHeading'])}</h2>
<ul class="contact-social">
{social}
</ul>
</div>
{form_embed(SITE['forms']['contact'], 'Contact form')}
</div>
</section>"""


def page_404():
    links = "\n".join(f'<li><a href="{e(url(n["url"]))}">{e(n["label"])}</a></li>' for n in SITE["nav"])
    return f"""{page_head('Page not found', lede_text='This address is not part of the Startup Growth Awards site. Try one of these pages.')}
<section class="section">
<div class="wrap">
<ul class="contact-emails">
{links}
</ul>
</div>
</section>"""


PAGES = {
    "": page_home,
    "about-us/": page_about,
    "finalists/": page_finalists,
    "winners/": page_winners,
    "judging-panel/": page_judging,
    "sponsorship-options/": page_sponsorship,
    "apply-now/": page_apply,
    "nominate/": page_nominate,
    "contact-us/": page_contact,
    "404.html": page_404,
}


def main():
    global ARGS, CURRENT
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="", help="URL prefix when the site is served from a sub-folder")
    ap.add_argument("--relative", action="store_true", help="write relative links (portable preview copy)")
    ap.add_argument("--out", default=os.path.join(ROOT, "site"), help="output folder (default: site/)")
    ARGS = ap.parse_args()
    out = os.path.abspath(ARGS.out)
    if out != os.path.join(ROOT, "site"):
        shutil.copytree(os.path.join(ROOT, "site", "assets"), os.path.join(out, "assets"), dirs_exist_ok=True)
    for path, render in PAGES.items():
        CURRENT = path
        target = os.path.join(out, path if path.endswith(".html") else path + "index.html")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        page = head(path) + "\n" + header(path) + "\n" + render() + "\n" + footer()
        with open(target, "w", encoding="utf-8") as f:
            f.write(page)
    print(f"Built {len(PAGES)} pages into {out}")


if __name__ == "__main__":
    main()
