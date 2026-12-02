#!/usr/bin/env python3
"""Checks for the built site. Run from the repository root:  python3 tests/check_site.py

Standard library only. Exits non-zero and lists every problem if anything is wrong.
"""
import glob
import json
import os
import re
import sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
PAGES = ["", "about-us/", "finalists/", "winners/", "judging-panel/", "sponsorship-options/",
         "apply-now/", "nominate/", "contact-us/"]
FORBIDDEN = ["wp-content", "wp-json", "elementor", "thegem", "casino", "1xbet", "mostbet", "1win", "pin-up", "betting"]
FILLOUT = {"contact-us/": "5fNMtwjWRAus", "nominate/": "cmWzSybjNhus"}

problems = []


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.title = ""
        self.meta = {}
        self.canonical = ""
        self.refs = []
        self.text = []
        self.imgs_without_alt = 0
        self._skip = 0
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self._skip += 1
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self._in_title = True
        if tag == "meta" and a.get("name"):
            self.meta[a["name"]] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href", "")
        if tag == "img" and "alt" not in a:
            self.imgs_without_alt += 1
        for key in ("href", "src"):
            if a.get(key):
                self.refs.append(a[key])
        if a.get("srcset"):
            self.refs.extend(p.strip().split(" ")[0] for p in a["srcset"].split(","))

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self._skip -= 1
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if not self._skip:
            self.text.append(data)


def norm(s):
    s = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", s).replace("**", "")
    s = re.sub(r"\s+", " ", s).strip().lower()
    return re.sub(r" ([.,;:!?])", r"\1", s)      # text split around a link leaves a space before punctuation


def strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in ("src", "url", "slug", "category", "script", "domain", "contact", "nominate", "w", "h", "alt"):
                continue
            yield from strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from strings(v)


def resolve(page_dir, ref):
    """Map an internal reference to a file under site/; None for external or in-page links."""
    if re.match(r"^(https?:|mailto:|tel:|data:|#)", ref):
        return None
    ref = ref.split("#")[0].split("?")[0]
    if not ref:
        return None
    path = os.path.normpath(os.path.join(SITE, ref.lstrip("/")) if ref.startswith("/") else os.path.join(page_dir, ref))
    if ref.endswith("/") or os.path.isdir(path):
        path = os.path.join(path, "index.html")
    return path


all_text = []
for rel in PAGES + ["404.html"]:
    path = os.path.join(SITE, rel if rel.endswith(".html") else rel + "index.html")
    if not os.path.isfile(path):
        problems.append(f"missing page: site/{rel}")
        continue
    html = open(path, encoding="utf-8").read()
    p = Page()
    p.feed(html)
    name = "/" + rel
    if p.h1 != 1:
        problems.append(f"{name}: expected exactly one <h1>, found {p.h1}")
    if not p.title.strip():
        problems.append(f"{name}: empty <title>")
    if rel != "404.html":
        if len(p.meta.get("description", "")) < 50:
            problems.append(f"{name}: meta description missing or too short")
        if p.canonical != "https://startupgrowthawards.ca/" + rel:
            problems.append(f"{name}: canonical is {p.canonical!r}")
    if p.imgs_without_alt:
        problems.append(f"{name}: {p.imgs_without_alt} <img> without an alt attribute")
    for ref in p.refs:
        target = resolve(os.path.dirname(path), ref)
        if target and not os.path.isfile(target):
            problems.append(f"{name}: broken reference {ref}")
    if rel in FILLOUT and FILLOUT[rel] not in html:
        problems.append(f"{name}: Fillout form id {FILLOUT[rel]} not found")
    low = html.lower()
    for word in FORBIDDEN:
        if word in low:
            problems.append(f"{name}: contains forbidden term {word!r}")
    all_text.append(norm(" ".join(p.text)))

# every string in content/*.json must appear somewhere on the built site
site_text = " \n ".join(all_text)
checked = 0
for f in sorted(glob.glob(os.path.join(ROOT, "content", "*.json"))):
    for s in strings(json.load(open(f, encoding="utf-8"))):
        t = norm(s)
        if len(t) < 3:
            continue
        checked += 1
        if t not in site_text:
            problems.append(f"{os.path.basename(f)}: text not found on the site: {t[:90]}")

for extra in ("_redirects", "_headers", "robots.txt", "sitemap.xml", "assets/css/site.css", "assets/js/site.js"):
    if not os.path.isfile(os.path.join(SITE, extra)):
        problems.append(f"missing file: site/{extra}")

if problems:
    print(f"{len(problems)} problem(s):")
    for x in problems:
        print(" -", x)
    sys.exit(1)
print(f"OK: {len(PAGES) + 1} pages, {checked} content strings, all internal links and images resolve.")
