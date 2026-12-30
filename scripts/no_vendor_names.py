"""Keeps partner store names out of everything visitors and search engines read on hairstyle.company.

Run from the repo root: python3 scripts/no_vendor_names.py   (also run on every push, see .github/workflows)
Safe to run again. Links are never changed: they still go to the same store and earn as before, and the affiliate
notes stay. Amazon keeps its name because the Amazon Associates rules require it.
To hide another store, add it to STORES. To word one sentence by hand, add it to EXACT.
"""
import html
import json
import pathlib
import re

STORES = {
    "unice": r"UNice(?:\s?Hair|(?!\s?Hair))", "zlike": r"Z-?like(?:\s?Hair|(?!\s?Hair))", "allove": r"Allove(?:\s?Hair|(?!\s?Hair))", "jumybee": r"Jumy\s?Bee",
    "ashimary": r"Ashimary(?:\s?Hair|(?!\s?Hair))", "amanda": r"Amanda\s?Hairs?|Amanda(?=[\s'’,.])", "kisslove": r"Kiss\s?Love(?:\s?Hair|(?!\s?Hair))",
    "hairmax": r"Hair\s?[Mm]ax", "ouai": r"OUAI", "distacart": r"Distacart", "foreo": r"FOREO",
}
ANY = r"(?:%s)" % "|".join(STORES.values())
DOMAIN = r"(?:www\.)?(?:unice|zlikehair|allovehair|jumybee|ashimaryhair|amandahairs?|kisslovehair|hairmax|theouai|distacart|foreo)\.com"
NAME = re.compile(r"(?<![\w/.@-])%s(?![\w/@]|\.com)" % ANY, re.I)
KIND = r"(?:listings?|products?|entr(?:y|ies)|options?|examples?|wigs?|styles?|units?|pieces?|picks?|items?|bobs?|articles?|bundles?|devices?)"
VERB = (r"(?:lists?|markets?|sells?|states?|says?|offers?|describes?|notes?|recommends?|provides?|positions?|names?|carries|stocks?|calls?|is|has|also|runs?|"
        r"publishes|ships?|does|groups?|supplies|advertises|claims?|shows?|gives?|separates|explains?|suggests?|rates?|sets?|keeps?|covers?|focuses|specialises|specializes)")
EXACT = {}
# sentences that need their own words, because without the name they would lose their meaning
SENTENCES = (
    ("Wig Brands Compared: UNice vs Zlike vs Allove vs Jumy Bee", "Shop Wigs by Style: Glueless, Coloured, Long Lace"),
    ("Compare UNice, Zlike, Allove Hair and Jumy Bee: what each brand is known for", "Compare wigs and hair care by style: what each one is known for"),
    ("UNice Wigs Halloween Sale Guide", "Glueless Wigs Halloween Sale Guide"), ("UNice wigs Halloween sale guide", "Glueless wigs Halloween sale guide"),
    ("Zlike Hair sells the four Zlike examples, and", "One store sells the four pre-styled and natural black examples, and"),
    ("The UNice products are sold through UNice. Its UNice glueless", "The other products are sold through a second store. Its glueless"),
    ("The Zlike entry comes first", "The short bob comes first"), ("For the UNice wig, the hair material", "For the work-shift wig, the hair material"),
    ("The Zlike retailer states its headband wig is glueless. The supplied UNice details do not", "The short bob is listed as glueless. The details supplied for the work-shift headband wig do not"),
    ("The supplied UNice details do not state a cap size", "The details supplied for the work-shift wig do not state a cap size"),
    ("The supplied UNice details give no lifespan", "The details supplied for the work-shift wig give no lifespan"),
    ("Is the UNice headband wig suitable", "Is the HookFit headband wig suitable"), ("UNice markets it for healthcare", "The retailer markets it for healthcare"),
    ("the Zlike retailer lists", "the short bob's retailer lists"), ("compared with the Zlike ones only", "compared with the more detailed ones only"),
    ("so confirm you are viewing a UNice listing specifically if that is your preference", "so check which store a listing belongs to if you have a preference"),
    ("Zlike Hair gives the fullest structured details, so it is the easiest brand", "One store gives the fullest structured details, so it is the easiest"),
    ("Several of these were not supplied, especially for the UNice listings", "Several of these were not supplied for every listing"),
    ("confirm on UNice before checkout", "confirm on the product page before checkout"),
)


def which(name):
    return next(k for k, r in STORES.items() if re.fullmatch(r, name, re.I))


def cap(old_start, new):
    return new[:1].upper() + new[1:] if old_start else new


def clean(t):
    """One piece of text, without store names."""
    if not (re.search(ANY, t, re.I) or re.search(DOMAIN, t, re.I)):
        return t
    key = re.sub(r"\s+", " ", t).strip()
    if key in EXACT:
        return t.replace(t.strip(), EXACT[key])
    for a, b in SENTENCES:
        t = t.replace(a, b)
    N = NAME.pattern
    t = re.sub(r"Brand Name (?:%s) (?=Hair )" % N, "", t, flags=re.I)
    t = re.sub(r"^(\s*)(?:%s): (.* product page)" % N, r"\1\2", t, flags=re.I)
    LIST = r"%s(?:(?:,\s*(?:and\s+)?|\s+and\s+|\s*&\s*|,?\s+or\s+)%s)+" % (N, N)
    t = re.sub(r"\s*[-–|]\s*(?:%s)\s*$" % ANY, "", t, flags=re.I)
    t = re.sub(r"\bthe official (?:%s|%s)(?: store)?\b" % (N, DOMAIN), "the official store", t, flags=re.I)
    t = re.sub(r"\bsold by (?:%s) on its official store, %s" % (N, DOMAIN), "sold by the brand's own official store", t, flags=re.I)
    t = re.sub(r"(official (?:brand )?stores)(?: of|:) (?:%s)" % LIST, r"\1", t, flags=re.I)
    t = re.sub(r"\s*\((?:%s)\)" % LIST, "", t, flags=re.I)
    t = re.sub(r"\s*\(\s*%s\s*\)|\s*·\s*%s" % (DOMAIN, DOMAIN), "", t, flags=re.I)
    t = re.sub(DOMAIN, "the official store", t, flags=re.I)
    t = re.sub(r"This (article|guide|page) includes .*?Amazon links\.", r"This \1 includes affiliate links to official stores and Amazon.", t)
    t = re.sub(r"This (article|guide|page) includes (?:%s|%s) links\." % (LIST, N), r"This \1 includes affiliate links to official stores.", t, flags=re.I)
    t = re.sub(r"(Products and (?:list )?prices from )[^.]*?(?:%s)[^.]*?(, checked on)" % N, r"\1the official stores\2", t, flags=re.I)
    t = re.sub(r"title-only (?:%s) entries" % LIST, "title-only entries", t, flags=re.I)
    begins = lambda m: not t[:m.start()].strip() or t[:m.start()].rstrip()[-1:] in ".?!"
    t = re.sub(r"\b(?:from|at|by)\s+(?:%s)(?= stores?\b)" % LIST, "from the official", t, flags=re.I)
    t = re.sub(r"(?:\bthe )?(?:%s) (?=(?:cap |product |fuller )?(?:listings?|entries|details?|pages?|wigs|products|titles)\b)" % LIST, lambda m: cap(begins(m), "the official stores' "), t, flags=re.I)
    t = re.sub(r"(?:\bthe )?(?:%s)" % LIST, lambda m: cap(begins(m), "our official stores"), t, flags=re.I)
    seen = []

    def store(m, poss=False):
        k = which(m)
        if k not in seen:
            seen.append(k)
        n = len({which(x) for x in NAME.findall(t0)})
        words = ("one store", "another store", "a third store", "a fourth store") if n > 1 else ("the store",) * 4
        return words[min(seen.index(k), 3)] + ("'s" if poss else "")

    out = []
    for part in re.split(r"(?<=[.?!;:])(\s+)", t):
        t0, seen, p = part, [], part
        start = lambda m: m.start() == 0
        # "every Zlike listing" keeps its meaning: "every listing from one store"
        p = re.sub(r"\b(every|all(?: \w+)?|several|some|most|many|both|other|no|these|those|two|three|four|five|six) (%s)((?: [a-z-]+){0,2}?) (%s)\b" % (N, KIND),
                   lambda m: "%s%s %s from %s" % (m.group(1), m.group(3), m.group(4), "one store" if len(NAME.findall(t0)) == 1 else store(m.group(2))), p, flags=re.I)
        p = re.sub(r"\b(the) (%s) (listings|products|entries|options|styles|wigs)\b" % N, lambda m: "%s %s from %s" % (m.group(1), m.group(3), "one store" if len(NAME.findall(t0)) == 1 else store(m.group(2))), p, flags=re.I)
        p = re.sub(r"(%s)-branded" % ANY, "store-branded", p, flags=re.I)
        # "UNice's Bye-Bye Slip" / "at UNice" / "UNice lists"
        p = re.sub(r"(%s)(?:'s|’s)" % N, lambda m: cap(start(m), store(m.group(1), True)), p, flags=re.I)
        p = re.sub(r"\b(at|by|from|through|via|with|to|and|or|on|for|of|as|while|but|that|which|when|if|than|because|where) (%s)(?=\s*(?:$|[.,;:?!)↗→–—]|\s(?:%s|and|or|if|in|on|for|for|product pages?|page|site|store|because|with|to|the)\b))" % (N, VERB),
                   lambda m: "%s %s" % (m.group(1), store(m.group(2))), p, flags=re.I)
        p = re.sub(r"\b(at|by|from|through|via) (%s)(?=\s+(?!(?:%s)\b)(?-i:[a-z]))" % (N, KIND), lambda m: "%s %s" % (m.group(1), store(m.group(2))), p, flags=re.I)
        p = re.sub(r"^(\W*)(%s)(?= %s\b)" % (N, VERB), lambda m: m.group(1) + cap(True, store(m.group(2))), p, flags=re.I)
        # a name that only decorates a product: "Zlike Ready Go", "the UNice bob"
        p = re.sub(r"\b(a|an) (?:%s) (\w)" % N, lambda m: ("a" if m.group(1).islower() else "A") + ("n " if m.group(2).lower() in "aeio" else " ") + m.group(2), p, flags=re.I)
        p = re.sub(r"(?:%s)\s+(?!(?:and|or|with|for|in|on|to|from|that|which|who|at|as|but)\b)(?=[\w\[(&#\"“$'-])" % N, "", p, flags=re.I)
        p = NAME.sub(lambda m: cap(not p[:m.start()].strip(), store(m.group(0))), p)
        p = re.sub(r"\b(the|a) (the|one|another|a third) (store|official)", r"\2 \3", p, flags=re.I)
        p = re.sub(r"\bthe store (page|site|store)\b", r"the store's \1", p).replace("store's store", "store").replace("official stores stores", "official stores")
        if part[:1].isupper() and p[:1].islower():
            p = p[0].upper() + p[1:]
        out.append(p)
    new = "".join(out)
    lead = re.match(r"\s*", new).end()
    if t.strip()[:1].isupper() and new[lead:lead + 1].islower():
        new = new[:lead] + new[lead].upper() + new[lead + 1:]
    return re.sub(r"(?<=\S)  +", " ", new)


def clean_json(x, key=""):
    if isinstance(x, dict):
        return {k: clean_json(v, k) for k, v in x.items() if not (k in ("brand", "seller", "manufacturer") and NAME.search(json.dumps(v)))}
    if isinstance(x, list):
        return [clean_json(v, key) for v in x if not (isinstance(v, dict) and set(v) <= {"@type", "name", "url", "sameAs"} and NAME.fullmatch(str(v.get("name", ""))))]
    if isinstance(x, str) and not re.match(r"(?:https?:|/|mailto:)", x):
        return html.escape(clean(html.unescape(x)), quote=False) if "&amp;" in x else clean(x)
    return x


def esc(s, old):
    """Escape like the original did, so untouched characters stay the same."""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") if "&" in old or "&" in s else s


def page(s):
    keep = []

    def hold(m):
        block = m.group(0)
        ld = re.match(r"(<script[^>]*ld\+json[^>]*>)(.*?)(</script>)", block, re.S)
        if ld and re.search(ANY, re.sub(r"\"(?:https?:|/)[^\"]*\"", "", ld.group(2)), re.I):
            block = ld.group(1) + json.dumps(clean_json(json.loads(ld.group(2))), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ld.group(3)
        keep.append(block)
        return "\0%d\0" % (len(keep) - 1)

    s = re.sub(r"<(script|style)\b.*?</\1>", hold, s, flags=re.S)

    def attr(m):
        if re.match(r"\s*(?:https?:|/)", m.group(2)):
            return m.group(0)
        v = html.unescape(m.group(2))
        n = clean(v)
        return m.group(0) if n == v else m.group(1) + html.escape(n) + '"'

    s = re.sub(r"<[^>]+>", lambda t: re.sub(r'(\b(?:alt|title|aria-label|content|placeholder)=")([^"]*)"', attr, t.group(0)), s)

    def text(m):
        v = html.unescape(m.group(1))
        n = clean(v)
        return m.group(0) if n == v else ">" + esc(n, m.group(1)) + "<"

    s = re.sub(r">([^<>]+)<", text, s)
    return re.sub("\0(\\d+)\0", lambda m: keep[int(m.group(1))], s)


def run():
    n = 0
    for p in sorted(pathlib.Path(".").rglob("*.html")):
        if p.parts[0] in ("src", "node_modules") or p.parts[0].startswith("."):
            continue
        s = p.read_text(encoding="utf-8")
        new = page(s)
        if new != s:
            p.write_text(new, encoding="utf-8")
            n += 1
    f = pathlib.Path("search.json")
    if f.exists():
        old = json.loads(f.read_text(encoding="utf-8"))
        new = [{k: (v if k in ("u", "i") else clean(v)) for k, v in e.items()} for e in old]
        if new != old:
            f.write_text(json.dumps(new, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            n += 1
    print("files with store names removed:", n)


if __name__ == "__main__":
    run()
