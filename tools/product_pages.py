"""
Build a page for every product in index.html.

Run from the project folder after adding or changing a product:

    python3 tools/product_pages.py

For each <article class="product"> it:
  1. makes a 1200x630 JPG preview image   -> assets/og/<name>.jpg
     (from the first photo, assets/products/<name>-1.webp)
  2. makes the product's own page           -> p/<name>.html
     served at https://www.galoratextile.com/p/<name>: photos, description,
     specs, WhatsApp button and more fabrics from the same collection.
     Header, footer and menu are copied from index.html, so edit them there.
     WhatsApp and Google read its title, description and preview image.
  3. links the product's name on the home page to that page, and sets its
     WhatsApp button to send the product name + link
and then rewrites sitemap.xml (tools/sitemap.py).

<name> comes from the first photo in data-images, e.g. aura-silk-1.webp -> aura-silk.
Needs Pillow:  pip install pillow
"""
import html
import json
import os
import re
import sys
from urllib.parse import quote

from PIL import Image

import sitemap

SITE = "https://www.galoratextile.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OG_W, OG_H = 1200, 630
RELATED = 4   # "More from this collection" cards

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Galora Textile">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_image}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{og_w}">
<meta property="og:image:height" content="{og_h}">
<meta property="og:image:alt" content="{name_attr}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{breadcrumbs}
</script>
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" type="image/svg+xml" href="/assets/logo/favicon.svg">
<link rel="icon" type="image/png" href="/assets/logo/favicon.png">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/assets/logo/apple-touch-icon.png">

<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Jost:wght@300;400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/css/style.css">
<link rel="stylesheet" href="/css/product.css">
<script>document.documentElement.classList.add("js")</script>
</head>

<body>
<!-- Made by tools/product_pages.py from index.html: edit the product there and run the script again. -->

{sprite}

{header}

<main class="pp">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb">
      <a href="/">Home</a><span aria-hidden="true">/</span>
      <a href="/#products">{cat_label}</a><span aria-hidden="true">/</span>
      <span aria-current="page">{name}</span>
    </nav>

    <div class="pp__grid">
      <div class="pp__gallery">
        <div class="pp__img">
          <img src="{main_src}" srcset="{main_srcset}" sizes="(min-width:900px) 56vw, 100vw" alt="{name_attr} fabric" width="1400" height="933" fetchpriority="high">
        </div>
{thumbs}
      </div>

      <div class="pp__info">
        <span class="chip">{cat_label}</span>
        <h1>{name}</h1>
        <p class="pp__price">{price}</p>
        {desc_html}
        {specs}
        <div class="pp__actions">
          <a class="btn btn--dark" href="{wa}" target="_blank" rel="noopener"><svg><use href="#i-wa"/></svg> Ask on WhatsApp</a>
        </div>
        <p class="pp__note">Rates, widths and stock are confirmed on enquiry.</p>
      </div>
    </div>
  </div>

  <section class="section pp__more" aria-labelledby="more-title">
    <div class="wrap">
      <div class="head">
        <h2 id="more-title">More <em>{cat_label_lower}</em></h2>
        <a class="btn btn--line" href="/#products">All fabrics <svg><use href="#i-arrow"/></svg></a>
      </div>
      <div class="products">
{related}
      </div>
    </div>
  </section>
</main>

{footer}

{wa_float}

{drawer}

<script src="/js/product.js"></script>
</body>
</html>
"""

THUMB = """          <button type="button"{active} aria-label="{name_attr} photo {n}" data-src="{big}" data-srcset="{srcset}"><img src="{small}" alt="" width="800" height="533" loading="lazy"></button>"""

CARD = """        <a class="product" href="/p/{slug}">
          <div class="product__img"><img src="/{small}" alt="{name_attr} fabric" width="{w}" height="{h}" loading="lazy"></div>
          <div class="product__info">
            <div class="product__row"><h3>{name}</h3><p class="product__price">{price}</p></div>
            <div class="product__row"><span class="product__cat">{cat_label}</span><span class="product__pics">{pics}</span></div>
          </div>
        </a>"""


def text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


def small_of(src):
    return src.replace("assets/products/", "assets/products/small/", 1)


def make_og_image(src, dst):
    im = Image.open(src).convert("RGB")
    scale = max(OG_W / im.width, OG_H / im.height)            # cover, then centre-crop
    im = im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    left, top = (im.width - OG_W) // 2, (im.height - OG_H) // 2
    im = im.crop((left, top, left + OG_W, top + OG_H))
    # WhatsApp may skip previews over ~300 KB: lower the quality for busy textures (e.g. net)
    for quality in (80, 72, 64, 56):
        im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)
        if os.path.getsize(dst) <= 250 * 1024:
            break


def shared_parts(page):
    """Icon sprite, header, footer, floating WhatsApp and mobile menu from index.html,
    with links made absolute so they work from /p/<name>."""
    def grab(pattern):
        m = re.search(pattern, page, re.S)
        if not m:
            sys.exit(f"index.html: could not find {pattern!r}")
        part = m.group(0)
        part = part.replace('href="#home"', 'href="/"')
        part = part.replace('href="#', 'href="/#').replace('href="/#"', 'href="#"')
        part = re.sub(r'(src|href)="assets/', r'\1="/assets/', part)
        return part.replace('href="/#i-', 'href="#i-')   # icon references stay in-page
    return {
        "sprite": grab(r'<svg width="0" height="0"[^>]*aria-hidden="true">.*?\n</svg>'),
        "header": grab(r'<header class="header">.*?</header>'),
        "footer": grab(r'<footer class="footer".*?</footer>'),
        "wa_float": grab(r'<a class="wa-float".*?</a>'),
        "drawer": grab(r'<div class="drawer".*?\n</div>'),
    }


def read_product(block, images):
    """Everything a product page needs, from one <article class="product"> block."""
    first = images[0]
    found = re.search(r"([^/]+)-1\.webp$", first)
    name_m = re.search(r"<h3[^>]*>(.*?)</h3>", block, re.S)
    wa_m = re.search(r'class="product__wa" href="https://wa\.me/(\d+)[^"]*"', block)
    if not (found and name_m and wa_m):
        return None
    more_m = re.search(r'class="product__more"[^>]*>(.*?)</div>\s*</article>', block, re.S)
    more = more_m.group(1) if more_m else ""
    desc_m = re.search(r"<p>(.*?)</p>", more, re.S)
    dl_m = re.search(r"<dl>.*?</dl>", more, re.S)
    cat_m = re.search(r'class="product__cat"[^>]*>(.*?)<', block)
    price_m = re.search(r'class="product__price"[^>]*>(.*?)</p>', block, re.S)
    card_img_m = re.search(r'<img src="(assets/products/small/[^"]+)"[^>]*width="(\d+)" height="(\d+)"', block)
    return {
        "slug": found.group(1),
        "name": text(name_m.group(1)),
        "number": wa_m.group(1),
        "wa_match": wa_m.group(0),
        "desc_html": desc_m.group(1).strip() if desc_m else "",
        "dl": dl_m.group(0) if dl_m else "",
        "cat": text(cat_m.group(1)) if cat_m else "",
        "price": price_m.group(1).strip() if price_m else "Ask for rate",
        "images": images,
        "card": card_img_m.groups() if card_img_m else (small_of(first), "800", "533"),
    }


def build_page(p, catalogue, parts, data_cat):
    name, slug = p["name"], p["slug"]
    url = f"{SITE}/p/{slug}"
    specs = dict((text(k), text(v)) for k, v in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", p["dl"], re.S))
    extra = [p["cat"] + " collection" if p["cat"] else "",
             "Width " + specs["Width"] if specs.get("Width") else "",
             specs.get("Supply", "")]
    # e.g. "Soft, glowing silk… Silk collection · Width 40–44 inches · Wholesale & retail"
    desc = " ".join(x for x in [text(p["desc_html"]), " · ".join(x for x in extra if x)] if x)

    imgs = p["images"]
    srcset = lambda src: f"/{small_of(src)} 800w, /{src} 1400w"
    thumbs = ""
    if len(imgs) > 1:
        thumbs = '        <div class="pp__thumbs" role="group" aria-label="Product photos">\n' + "\n".join(
            THUMB.format(active=' class="is-active" aria-pressed="true"' if i == 0 else ' aria-pressed="false"',
                         name_attr=html.escape(name), n=i + 1, big="/" + src, srcset=srcset(src),
                         small="/" + small_of(src))
            for i, src in enumerate(imgs)) + "\n        </div>"

    # more from the same collection, starting after this product so neighbours differ
    same = [q for q in catalogue if q["data_cat"] == data_cat]
    at = next(i for i, q in enumerate(same) if q["slug"] == slug)
    others = (same[at + 1:] + same[:at])[:RELATED]
    related = "\n".join(
        CARD.format(slug=q["slug"], small=q["card"][0], w=q["card"][1], h=q["card"][2],
                    name=html.escape(q["name"]), name_attr=html.escape(q["name"]), price=q["price"],
                    cat_label=html.escape(q["cat"]),
                    pics=f'{len(q["images"])} photo{"s" if len(q["images"]) != 1 else ""}')
        for q in others)

    breadcrumbs = json.dumps({
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": p["cat"], "item": SITE + "/#products"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url},
        ],
    }, ensure_ascii=False, indent=2).replace("</", "<\\/")

    return PAGE.format(
        title=html.escape(f"{name} Fabric — Galora Textile"), desc=html.escape(desc), url=url,
        og_image=f"{SITE}/assets/og/{slug}.jpg", og_w=OG_W, og_h=OG_H,
        name=html.escape(name), name_attr=html.escape(name), breadcrumbs=breadcrumbs,
        cat_label=html.escape(p["cat"]), cat_label_lower=html.escape(p["cat"].lower()),
        main_src="/" + imgs[0], main_srcset=srcset(imgs[0]), thumbs=thumbs,
        price=p["price"], desc_html=f'<p class="pp__desc">{p["desc_html"]}</p>' if p["desc_html"] else "",
        specs=p["dl"].replace("<dl>", '<dl class="pp__specs">', 1),
        wa=html.escape(wa_link(p)), related=related, **parts)


def wa_link(p):
    message = f"Hi Galora Textile! I'm interested in {p['name']}.\n{SITE}/p/{p['slug']}"
    return f"https://wa.me/{p['number']}?text={quote(message, safe='')}"


def main():
    index_path = os.path.join(ROOT, "index.html")
    with open(index_path, encoding="utf-8") as f:
        page = f.read()
    os.makedirs(os.path.join(ROOT, "assets", "og"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "p"), exist_ok=True)
    parts = shared_parts(page)

    article_re = re.compile(r'<article class="product" data-cat="([^"]*)"[^>]*data-images="([^"]+)".*?</article>', re.S)
    catalogue, problems = [], []
    for m in article_re.finditer(page):
        images = [s.strip() for s in m.group(2).split(",")]
        p = read_product(m.group(0), images)
        if not p:
            problems.append(images[0])
        elif not os.path.exists(os.path.join(ROOT, images[0])):
            problems.append(images[0] + " (photo not found)")
        else:
            p["data_cat"] = m.group(1)
            catalogue.append(p)
    by_first = {p["images"][0]: p for p in catalogue}

    def update(m):
        """Home page card: WhatsApp link with the page URL, name linked to the page."""
        block = m.group(0)
        p = by_first.get(m.group(2).split(",")[0].strip())
        if not p:
            return block
        block = block.replace(p["wa_match"], f'class="product__wa" href="{html.escape(wa_link(p))}"', 1)
        return re.sub(r"<h3>.*?</h3>", f'<h3><a href="/p/{p["slug"]}">{html.escape(p["name"])}</a></h3>', block, count=1)

    for p in catalogue:
        og = os.path.join(ROOT, "assets", "og", p["slug"] + ".jpg")
        make_og_image(os.path.join(ROOT, p["images"][0]), og)
        with open(os.path.join(ROOT, "p", p["slug"] + ".html"), "w", encoding="utf-8") as f:
            f.write(build_page(p, catalogue, parts, p["data_cat"]))
        print(f"  {p['slug']:32} preview {os.path.getsize(og) // 1024} KB")

    page = article_re.sub(update, page)
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(page)

    print(f"{len(catalogue)} product pages done.")
    sitemap.main()
    if problems:
        print("Skipped (check data-images / name / WhatsApp link):", *problems, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
