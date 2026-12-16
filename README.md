# Galora Textile — Website

Modern minimal theme — fonts: Jost (geometric sans, matches the logo) + Instrument Serif (italic accents).

Plain HTML + CSS (a little JS for the slider, menu and filter). No build step —
open `index.html` or upload the folder to any hosting.

```
index.html          the whole page (all content is hardcoded here)
css/style.css       all styling — colours & fonts at the top under :root
js/main.js          hero slider, mobile menu, product filter, quick view
p/<name>.html       a page per product: made by tools/product_pages.py, don't edit by hand
css/product.css     extra styling for the product pages
js/product.js       product pages: menu + photo gallery
sitemap.xml         for Google: made by tools/product_pages.py (or tools/sitemap.py)
assets/logo/        SVG logos (dark + -white versions):
                      galora-logo.svg (GALORA wordmark + TEXTILE, used in header/footer)
                      galora-wordmark.svg, galora-logo-square.svg, galora-mark.svg (G only)
                      favicon.svg / favicon.png / apple-touch-icon.png (G mark)
                      old/ = previous logos (not used, can be deleted)
assets/hero/        banner & collection images, WebP (landscape, at least 1600px wide is best)
assets/products/    product photos (<name>-1/2/3.webp, 1400px wide, WebP q78) + small/ card copies
```

## Replace the placeholder data

All current images, prices and contact details are **placeholders**.

| What | Where / how |
|------|-------------|
| WhatsApp number | Find & replace `923230506060` in `index.html` (country code, no `+`, no leading 0) |
| Phone / email / address | Footer → "Contact" in `index.html` |
| Instagram / Facebook | Search `aria-label="Instagram"` / `"Facebook"` and replace `href="#"` |
| Banner slides | `HERO SLIDER` section — change text, swap images in `assets/hero/` |
| Products | `PRODUCTS` section — copy one `<article class="product">` block per fabric |
| Stats (4 collections, 11 silks) | `BRAND INTRO` section — numbers with `data-count` are counted from the product cards automatically |
| Heading sizes | `--h-hero`, `--h-section`, `--h-big` at the top of `css/style.css` (and in the media queries) |

### Product block
Copy any `<article class="product">` in `index.html` and change:

* `data-cat` → `silk` | `crinkle` | `sheer` | `poly` (filter button counts update automatically)
* `data-images` → the full-size photos shown in the **Quick View** gallery, comma separated
  (e.g. `assets/products/aura-silk-1.webp,assets/products/aura-silk-2.webp,assets/products/aura-silk-3.webp`)
* card image → small copy in `assets/products/small/` (800px wide, keeps the page fast)
* name, price (`Ask for rate` or e.g. `Rs 2,450<small>/m</small>`), category text, photo count
* `product__badge` → optional ("Best Seller", or add `product__badge--new` for a black "New")
* `.product__more` → description + specs shown in the **Quick View** popup
  (opens when someone taps the product image or name; thumbnails switch the photo,
  arrow keys and swipe work too)

Photo names: `<fabric-name>-1.webp`, `-2.webp`, `-3.webp` in `assets/products/`.
To add a new category, add a button in `.filters` with the same `data-cat`.

### Product pages — run after adding or changing a product
```bash
python3 tools/product_pages.py
```
For every product this makes its own page `p/<name>.html`, served at
`https://www.galoratextile.com/p/<name>` (photos, description, specs, WhatsApp button and
more fabrics from the same collection), plus a preview photo `assets/og/<name>.jpg`
that WhatsApp shows when the link is shared. It also links the product's name on the home
page to its page, sets its WhatsApp button to send the name + link, and rewrites `sitemap.xml`.
The header, footer and menu of the product pages are copied from `index.html`: change
them there and run the script again.
`<name>` comes from the first photo (`aura-silk-1.webp` → `aura-silk`). Needs Pillow.

## Run locally
```bash
python3 -m http.server 8000   # open http://localhost:8000
```
Product pages: open `http://localhost:8000/p/<name>.html` (the live site drops the `.html`).
