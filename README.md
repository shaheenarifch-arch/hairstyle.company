# hairstyle.company

Static site (GitHub Pages) for hairstyle.company, a curated edit of human hair wigs and hair care from UNice, Zlike, Allove Hair and Jumy Bee.

The HTML pages are **generated**. Edit the source files below, then rebuild:

```bash
node scripts/build.mjs
```

| What | Where |
|---|---|
| Brands, The Edit (12 curated), store products, affiliate links | `data/partners.json` |
| Amazon picks on the home page (tag `hairstylecompany-20`) | `data/amazon.json` (help text inside) |
| Site name, email, newsletter form URL, social links | `src/site.json` |
| Guides, FAQs, collections, About/Disclosure/Privacy | `src/content.mjs` |
| Theme and scripts | `src/site.css`, `src/site.js` |

**Home page:** `index.html` is edited by hand and is not rebuilt. Its look is in `assets/runway.css` and the runway in `assets/js/runway.js`; to change a shade colour, edit `body[data-look=…]`, and to change a model, edit the photo in the `cast` list.

**Inner pages:** `python3 scripts/runway_look.py` gives a page the runway look (styles in `assets/runway-pages.css`; each page's model and colour are in the `PAGES` list). `python3 scripts/no_vendor_names.py` keeps partner store names out of visible text, titles and search data; links are never changed. `python3 scripts/alt_text.py` takes sale wording out of image alt text, keeps it under 125 characters and adds missing share-image alt text (`og:image:alt`). All three run on every push. After `node scripts/build.mjs`, run all three.

Official stores: https://www.unice.com · https://zlikehair.com · https://www.allovehair.com · https://jumybee.com
