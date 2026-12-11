# Galora Textile — Website

Modern minimal theme — fonts: Jost (geometric sans, matches the logo) + Instrument Serif (italic accents).

Plain HTML + CSS (a little JS for the slider, menu and filter). No build step —
open `index.html` or upload the folder to any hosting.

```
index.html          the whole page (all content is hardcoded here)
css/style.css       all styling — colours & fonts at the top under :root
js/main.js          hero slider, mobile menu, product filter, countdown
assets/logo/        SVG logos (dark + -white versions):
                      galora-logo.svg (GALORA wordmark + TEXTILE, used in header/footer)
                      galora-wordmark.svg, galora-logo-square.svg, galora-mark.svg (G only)
                      favicon.svg / favicon.png / apple-touch-icon.png (G mark)
                      old/ = previous logos (not used, can be deleted)
assets/hero/        banner & collection images (landscape, at least 1600px wide is best)
assets/products/    product photos (portrait 4:5 looks best)
```

## Replace the placeholder data

All current images, prices and contact details are **placeholders**.

| What | Where / how |
|------|-------------|
| WhatsApp number | Find & replace `923000000000` in `index.html` (country code, no `+`, no leading 0) |
| Phone / email / address | Footer → "Contact" in `index.html` |
| Instagram / Facebook | Search `aria-label="Instagram"` / `"Facebook"` and replace `href="#"` |
| Banner slides | `HERO SLIDER` section — change text, swap images in `assets/hero/` |
| Products | `PRODUCTS` section — copy one `<article class="product">` block per fabric |
| Coming Soon + countdown | `UPCOMING COLLECTION` section — launch date in `data-date="2027-01-15"` |
| Stats (20+, 500+) | `BRAND INTRO` section |
| Heading sizes | `--h-hero`, `--h-section`, `--h-big` at the top of `css/style.css` (and in the media queries) |

### Product block
Copy any `<article class="product">` in `index.html` and change:

* `data-cat` → `silk` | `raw` | `sheer` | `dupatta` (filter button counts update automatically)
* image, name, price, category text
* `product__badge` → optional ("Best Seller", or add `product__badge--new` for a black "New")
* shade dots → `<i style="--c:#7A1F2B"></i>` per colour, `<em>+18</em>` = extra shades
* the WhatsApp link text (product name)
* `.product__more` → description + specs shown in the **Quick View** popup
  (opens when someone taps the product image or name)

Product photos look best in portrait (4:5), e.g. 800 × 1000.
To add a new category, add a button in `.filters` with the same `data-cat`.

## Run locally
```bash
python3 -m http.server 8000   # open http://localhost:8000
```
