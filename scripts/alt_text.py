"""Keeps image descriptions (alt text) clean on every page, including new blog posts.

Run from the repo root: python3 scripts/alt_text.py
Runs on every push (see .github/workflows/product-carousel.yml). Safe to run again: clean pages are skipped.
  1. Takes sale wording ("Flash Sale", "Buy 1 Get 1 Free", "24H Fast Shipping", "( Not valid if...") out of alt text.
  2. Shortens alt text over 125 characters at a whole word.
  3. Adds og:image:alt (the share image's description) where it is missing. It copies the alt text the same
     picture already has on the site, or uses the page's share title if it has none.
Blank alt="" (decorative pictures), links and visible text are never changed.
To strip another phrase, add it to SALE. Help: https://www.w3.org/WAI/tutorials/images/
"""
import collections
import html
import pathlib
import re

LIMIT = 125
SALE = re.compile(r"""
    \(\s*not\ valid\b.*$                                          # cut-off small print
  | \bbuy\ (?:1|one),?\ get\ (?:1|one)(?:\ free)?\b | \bbogo(?:\ free)?\b
  | \b(?:\d+\s*h(?:rs?|ours?)?\s+)?(?:fast|free)\ shipping\b
  | \bflash\ sale\b(?:-\w+\b)?
  | \b(?:up\ to\ )?\d+%\ off\b | \bclearance\ sale\b
""", re.I | re.X)
# code blocks are matched first so that pictures written inside scripts are left alone
IMG = re.compile(r"<(?:script|style)\b.*?</(?:script|style)>|<img\b[^>]*>", re.I | re.S)
ALT = re.compile(r"""(\salt=)(["'])(.*?)\2""", re.I | re.S)
SRC = re.compile(r"""\ssrc=(["'])(.*?)\1""", re.I | re.S)
META = re.compile(r"<meta\b[^>]*>", re.I)


def shorten(t):
    if len(t) <= LIMIT:
        return t
    return re.sub(r"[\s,;:|(&-]+$", "", t[:LIMIT + 1].rsplit(" ", 1)[0])


def clean(alt):
    t = SALE.sub(" ", alt)
    if t != alt:
        t = re.sub(r"\s+", " ", t)
        t = re.sub(r"^[\s,;:|!-]+|[\s,;:|(-]+$", "", t)
    return shorten(t) or alt


def key(url):
    return re.sub(r"^https?://hairstyle\.company", "", html.unescape(url)).split("?")[0]


def meta(page, name):
    """(tag match, content) of a meta tag, whatever order its attributes are in."""
    for m in META.finditer(page):
        if re.search(r"""property=["']%s["']""" % re.escape(name), m.group(), re.I):
            c = re.search(r"""content=(["'])(.*?)\1""", m.group(), re.I | re.S)
            if c:
                return m, html.unescape(c[2]).strip()
    return None, ""


def fix_images(page):
    def img(m):
        if not m.group().lower().startswith("<img"):
            return m.group()
        def alt(a):
            old = html.unescape(a[3])
            new = clean(old)
            return a[0] if new == old else a[1] + '"' + html.escape(new, quote=True) + '"'
        return ALT.sub(alt, m.group(), count=1)
    return IMG.sub(img, page)


def descriptions(page):
    for tag in IMG.findall(page):
        if not tag.lower().startswith("<img"):
            continue
        a, s = ALT.search(tag), SRC.search(tag)
        if a and s and a[3].strip():
            text = re.sub(r"^(?:product photo|featured image for):?\s*", "", html.unescape(a[3]).strip(), flags=re.I)
            if text and not text.endswith("…"):
                yield key(s[2]), text


def main():
    files = [p for p in sorted(pathlib.Path(".").rglob("*.html"))
             if p.parts[0] != "src" and not any(x.startswith(".") or x == "node_modules" for x in p.parts)]
    old = {p: p.read_bytes().decode("utf-8", "surrogateescape") for p in files}
    new = {p: fix_images(s) for p, s in old.items()}
    site = collections.defaultdict(collections.Counter)
    for s in new.values():
        for k, text in descriptions(s):
            site[k][text] += 1
    changed = 0
    for p, s in new.items():
        tag, image = meta(s, "og:image")
        if tag and image and not meta(s, "og:image:alt")[1]:
            title = meta(s, "og:title")[1]
            known = [t for t, _ in site[key(image)].most_common() if t != title]
            text = shorten(clean(known[0] if known else title))
            if text:
                s = s[:tag.end()] + '<meta property="og:image:alt" content="%s">' % html.escape(text, quote=True) + s[tag.end():]
        if s != old[p]:
            p.write_bytes(s.encode("utf-8", "surrogateescape"))
            changed += 1
    print("pages with alt text fixed:", changed)


if __name__ == "__main__":
    main()
