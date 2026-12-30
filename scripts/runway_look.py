"""Gives every inner page the home page's runway look: header, footer, colours and photos.

Run from the repo root: python3 scripts/runway_look.py
Safe to run again: pages that already have the look are skipped. New blog posts get it automatically
(see .github/workflows/product-carousel.yml). Article text, products, partner links, search tags and page
addresses are not changed. The header, footer and newsletter form are copied from index.html, and the styles
are in assets/runway.css and assets/runway-pages.css. To change a page's model or colour, edit PAGES below.
"""
import html
import pathlib
import re
from datetime import date

V = "1"
MARK = "runway-pages.css"
# page: (hair shade that colours it, Unsplash photo, what the photo shows)
PARIS = ("1664378641015-1f0b96df1e9e", "Woman with long brown hair in front of the Eiffel Tower")
NIGHT = ("1788641818712-04b465860ef7", "Woman with long auburn hair by the Seine at night, Eiffel Tower lit behind her")
CURLS = ("1566039262729-6d0a74e80cce", "Woman with long glossy chestnut curls")
FLIP = ("1583843364289-0d1b2978874c", "Woman tossing long blonde hair across her face")
RED = ("1524550158212-33f2ff985344", "Smiling woman with long copper red hair")
PAGES = {
    "collections/blonde-hair": ("honey", "1604072366595-e75dc92d6bdc", "Woman with long golden blonde hair"),
    "collections/bob-short-wigs": ("platinum", "1656432606161-41c3071950ca", "Woman with a wavy platinum bob and a black roll-neck"),
    "collections/body-wave": ("honey", "1516018648631-0a79b7ea609c", "Woman with long blonde lengths falling down her back"),
    "collections/colored-hair": ("copper",) + NIGHT,
    "collections/curly-hair": ("chestnut", "1611590027211-b954fd027b51", "Profile of a woman with long dark curls"),
    "collections/deep-wave": ("espresso", "1613760813498-b3747bb4b90d", "Dark waves falling across a woman's face in low light"),
    "collections/glueless-wigs": ("platinum",) + FLIP,
    "collections/hair-care": ("chestnut",) + CURLS,
    "collections/hd-lace-wigs": ("espresso", "1536724289635-7eb0ab4bcab1", "Woman with very long straight dark brown hair"),
    "collections/lace-wigs": ("black", "1606330574738-53fbe36a9bb3", "Woman in a black blazer with very long black hair"),
    "collections/straight-hair": ("black", "1772631943182-40f7dd301ab1", "Woman with long sleek black hair over one shoulder"),
    "brands/index": ("chestnut",) + PARIS,
    "brands/unice": ("black", "1613498382159-0972b7b4c9f1", "Woman with a short halo of black curls"),
    "brands/zlike": ("rose", "1691313549017-12864a72b2ae", "Woman with long rose pink hair lying back on a rock"),
    "brands/allove": ("espresso", "1646589391794-566792b13cae", "Woman with long dark brown waves against a charcoal wall"),
    "brands/jumybee": ("honey", "1599425857670-b17a03c9c897", "Woman with golden waves in a dark garden"),
    "guides/index": ("platinum", "1646296142225-28436a93863a", "Platinum blonde woman in a floral dress on a Paris street"),
    "guides/best-wig-for-your-face-shape": ("chestnut", "1614204424926-196a80bf0be8", "Woman with a short brunette curly bob"),
    "guides/glueless-wigs-for-beginners": ("platinum",) + FLIP,
    "guides/hd-lace-vs-transparent-lace": ("black", "1764200298380-8456ec16bc13", "Woman with long black hair and a fringe looking back"),
    "guides/human-hair-wig-care": ("copper",) + RED,
    "guides/wig-density-and-length-guide": ("chestnut",) + CURLS,
    "holiday-wig-gift-guide": ("copper",) + NIGHT,
    "about": ("platinum", "1666079769480-1ff5a1990bb8", "Woman in a white gown by the Seine, looking up at the Eiffel Tower"),
    "contact": ("copper", "1563304870-3e6e50f6319a", "Cyclist crossing a cobbled Paris street in evening light"),
    "404": ("chestnut",) + PARIS,
    "blog/index": ("black", "1698962276999-54e555aea3df", "Someone waiting by a Metro entrance on a Paris street, in black and white"),
}
SHADES = (("rose", r"burgundy|plum|pink|grey|halloween"), ("copper", r"ginger|copper|red|auburn|holiday"), ("honey", r"honey|blonde"),
          ("chestnut", r"chestnut|highlight|balayage|p4-27|brown|curly|care"), ("black", r"black|straight|headband"), ("espresso", r"body-wave|wavy|lace"))
# layout styles of the older templates; anything else a page brings (a new product block, say) is kept
OLD_IDS = ("fs-footer-css", "hero-image-style", "gsx-css", "brand-css", "gsx-visuals-style", "mp-style")
OLD_CSS = (":root{--text:", "body{margin:0;font:17px", ".amz-post-picks", ".side-rail .pick:nth")


def cut(s, a, b):
    i = s.index(a)
    return s[i:s.index(b, i) + len(b)]


home = pathlib.Path("index.html").read_text(encoding="utf-8")
HEADER = cut(home, '<header class="top">', "</header>").replace('href="#', 'href="/#')
FOOTER = cut(home, '<footer class="site-footer">', "</footer>").replace('href="#', 'href="/#')
FORM = cut(home, '<form class="nl-form"', "</form>")
LETTER = ('<section class="rp-letter" id="newsletter"><div><h2>Save me a seat</h2><p>One email a month with new arrivals, brand sales and our '
          'latest how-tos.</p></div><div class="nl-side">' + FORM + '<p class="nl-note">By subscribing you agree to our <a href="/privacy.html">'
          'privacy policy</a>. Unsubscribe anytime.</p><p class="nl-msg" role="status" aria-live="polite"></p></div></section>')
TOP = '<button class="to-top" type="button" aria-label="Back to top" data-top>↑</button>'
SITE_JS = '<script src="/assets/site.js?v=2026-10-30-theme" defer></script>'


def photo(pid, alt):
    u = lambda w, h: html.escape("https://images.unsplash.com/photo-%s?auto=format&fit=crop&crop=faces,entropy&q=72&w=%d&h=%d" % (pid, w, h))
    return ('<figure class="rp-pic"><img src="%s" srcset="%s 640w, %s 1100w" sizes="(max-width:900px) 100vw, 40vw" width="640" height="720" '
            'alt="%s" fetchpriority="high" decoding="async"></figure>' % (u(640, 720), u(640, 720), u(1100, 1238), html.escape(alt)))


def shade(slug):
    return next((k for k, r in SHADES if re.search(r, slug)), "platinum")


def shop(main, key):
    """Wig, brand, guide, about and policy pages: a model beside the heading."""
    pic = photo(*PAGES[key][1:]) if key in PAGES else ""
    if '<header class="page-hero">' in main:
        main = main.replace('<header class="page-hero">', '<header class="page-hero%s">%s' % ("" if pic else " plain", pic), 1)
    elif key == "404":
        main = main.replace('<section class="section">', '<section class="page-hero">' + pic, 1)
    # one newsletter form a page, in the home page's words
    return re.sub(r'<section class="wrap" id="newsletter".*?</section>', "", main, flags=re.S)


def lead_photo(slug):
    p = pathlib.Path("blog/%s.html" % slug)
    m = p.exists() and re.search(r'<figure class="[^"]*hero-image[^"]*"[^>]*>.*?<img[^>]*?\ssrc="([^"]+)"', p.read_text(encoding="utf-8"), re.S)
    return m.group(1).replace("https://hairstyle.company/", "/") if m else html.escape(
        "https://images.unsplash.com/photo-%s?auto=format&fit=crop&crop=faces&q=72&w=800&h=420" % PAGES["brands/allove"][1])


def blog_list(main):
    art = re.search(r"<article[^>]*>(.*)</article>", main, re.S).group(1)
    head, rest = re.match(r"(.*?</h1>)(.*)", art, re.S).groups()
    top, items, tail = re.match(r"(.*?)<h2>All guides</h2>\s*<p>[^<]*</p>\s*<ul>(.*?)</ul>(.*)", rest, re.S).groups()
    paras, before = re.match(r"(.*?)(<h2>.*)", top, re.S).groups()
    first, others = re.match(r"\s*(<p>.*?</p>)(.*)", paras, re.S).groups()
    cards = []
    for n, m in enumerate(re.finditer(r'<li><a href="([^"]+)">(.*?)</a>(?:\s*<br\s*/?>\s*<span class="meta">([\d-]+)</span>)?\s*(.*?)</li>', items, re.S)):
        href, title, day, text = m.groups()
        d = date.fromisoformat(day) if day else None
        when = '<time datetime="%s">%s %d, %d</time>' % (day, d.strftime("%B"), d.day, d.year) if d else ""
        cards.append('<li><a href="%s"><img src="%s" alt="" width="800" height="420" loading="%s" decoding="async"><b>%s</b>%s<span>%s</span></a></li>'
                     % (href, lead_photo(href.split("/")[-1].replace(".html", "")), "eager" if n < 2 else "lazy", title, when, text.strip()))
    if len(cards) != items.count("<li>"):
        raise ValueError("a guide in the list could not be read")
    return ('<main id="main"><header class="page-hero">%s<div class="wrap">%s%s</div></header><ul class="rp-list">%s</ul>'
            '<div class="rp-about"><div>%s</div><div>%s</div></div>%s</main>'
            % (photo(*PAGES["blog/index"][1:]), head, first.replace("<p>", '<p class="lead">', 1), "\n".join(cards), others, before, tail))


def post(main):
    """Blog posts and the author page: a heading band, the photo across its edge, contents at the side."""
    tag = re.search(r"<article[^>]*>", main)
    inner = main[tag.end():main.rindex("</article>")]
    before = re.sub(r"^<main[^>]*>", "", main[:tag.start()]).strip()
    after = main[main.rindex("</article>") + 10:].replace("</main>", "").strip()
    health = re.search(r'<p class="health-note">.*?</p>', inner, re.S)
    if health:
        inner = inner.replace(health.group(0), "", 1)
    end = re.search(r'</h1>(\s*<p class="(?:lede|gv-meta)".*?</p>)*', inner, re.S).end()
    head, body = before + inner[:end], inner[end:]
    note = health.group(0) if health else ""
    fig = re.match(r'\s*<figure class="[^"]*hero-image.*?</figure>', body, re.S)
    if fig:
        body = body[:fig.end()] + note + body[fig.end():]
    else:
        body = note + body
    return ('<main id="main"><article class="story-page%s"><div class="po-h%s">%s</div>%s</article>%s</main>'
            % ("" if re.search(r'class="[^"]*\btoc\b', body) else " solo", "" if fig else " bare", head, body, after))


def convert(path):
    s = path.read_text(encoding="utf-8")
    if MARK in s or 'http-equiv="refresh"' in s or "<main" not in s:
        return False
    key = path.as_posix().replace(".html", "")
    main = cut(s, "<main", "</main>")
    a, z = s.index("<body"), s.index("</main>") + 7
    head, tail = s[:a], s[z:]
    # the store widget goes under the page's own products instead of above them
    store = '<div class="chambelli-store" role="region" aria-label="Shop Chambelli picks" style="max-width:1200px;margin:0 auto;padding:0 16px">%s</div>'
    widget = re.search(r'<script[^>]*chambelli\.getservices\.ai/widget\.js[^>]*>\s*</script>', main + tail)
    main = re.sub(r'\s*<script[^>]*chambelli\.getservices\.ai/widget\.js[^>]*>\s*</script>', "", main)
    tail = re.sub(r'<div class="chambelli-store".*?</div>', "", tail, flags=re.S)
    tail = re.sub(r'<script[^>]*chambelli\.getservices\.ai/widget\.js[^>]*>\s*</script>', "", tail)
    if key == "blog/index":
        new = blog_list(main)
    elif key.startswith(("blog/", "author/")):
        new = post(main)
    else:
        new = shop(main, key)
    head = re.sub(r"<style([^>]*)>(.*?)</style>\s*", lambda m: "" if any(i in m.group(1) for i in OLD_IDS) or m.group(2).strip().startswith(OLD_CSS) or OLD_CSS[3] in m.group(2) else m.group(0), head, flags=re.S)
    new = re.sub(r"<style([^>]*)>(.*?)</style>\s*", lambda m: "" if any(i in m.group(1) for i in OLD_IDS) or any(k in m.group(2) for k in OLD_CSS) else m.group(0), new, flags=re.S)
    head = re.sub(r'<link rel="stylesheet" href="/assets/site\.css[^>]*>\s*', "", head)
    head = re.sub(r'(<meta name="theme-color" content=")[^"]*', r"\g<1>#1b1416", head)
    head = head.replace("</head>", '<link rel="preload" href="/assets/fonts/ysabeau.woff2" as="font" type="font/woff2" crossorigin>\n'
                        '<link rel="stylesheet" href="/assets/runway.css?v=3"><link rel="stylesheet" href="/assets/runway-pages.css?v=%s">\n</head>' % V, 1)
    tail = re.sub(r"<footer.*?</footer>", "", tail, flags=re.S)
    tail = re.sub(r'(<!-- gs-powered-by -->\s*)?<div class="gs-powered-by".*?</div>', "", tail, flags=re.S)
    tail = re.sub(r'<button class="to-top".*?</button>|<script id="w3f-handler">.*?</script>|<script src="/assets/site\.js[^>]*></script>', "", tail, flags=re.S)
    look = PAGES[key][0] if key in PAGES else shade(key.split("/")[-1])
    path.write_text(head + '<body class="rp" data-look="%s">\n<a class="skip" href="#main">Skip to the page</a>\n' % look + HEADER + "\n" + new + "\n"
                    + (store % widget.group(0) + "\n" if widget else "") + LETTER + "\n" + FOOTER + "\n" + TOP + "\n" + SITE_JS + tail.strip() + "\n", encoding="utf-8")
    return True


if __name__ == "__main__":
    done = 0
    for p in sorted(pathlib.Path(".").rglob("*.html")):
        if p.as_posix() == "index.html" or p.parts[0] in ("src", "node_modules") or p.parts[0].startswith("."):
            continue
        try:
            done += convert(p)
        except Exception as e:  # leave a page it cannot read exactly as it was
            print("::warning::left as it was:", p, "-", e)
    print("pages given the runway look:", done)
