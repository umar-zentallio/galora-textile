"""
Build the WhatsApp link previews for every product in index.html.

Run from the project folder after adding or changing a product:

    python3 tools/product_pages.py

For each <article class="product"> it:
  1. makes a 1200x630 JPG preview image   -> assets/og/<name>.jpg
     (from the first photo, assets/products/<name>-1.webp)
  2. makes a small page with link-preview tags -> p/<name>.html
     (WhatsApp reads it to show the photo, name and description;
      a visitor who opens it is sent on to the site with that product open)
  3. sets the product's WhatsApp button to send the product name + link
     https://www.galoratextile.com/p/<name>
and then rewrites sitemap.xml (tools/sitemap.py).

<name> comes from the first photo in data-images, e.g. aura-silk-1.webp -> aura-silk.
Needs Pillow:  pip install pillow
"""
import html
import os
import re
import sys
from urllib.parse import quote

from PIL import Image

import sitemap

SITE = "https://www.galoratextile.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OG_W, OG_H = 1200, 630

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/svg+xml" href="/assets/logo/favicon.svg">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Galora Textile">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="{w}">
<meta property="og:image:height" content="{h}">
<meta property="og:image:alt" content="{name}">
<meta name="twitter:card" content="summary_large_image">
<script>location.replace("/#{slug}");</script>
<style>body{{font-family:system-ui,sans-serif;max-width:640px;margin:40px auto;padding:0 20px;color:#111}}img{{width:100%;border-radius:12px}}a{{color:#111}}</style>
</head>
<body>
<img src="{image}" alt="{name}" width="{w}" height="{h}">
<h1>{name}</h1>
<p>{desc}</p>
<p><a href="/#{slug}">View {name} on Galora Textile</a></p>
</body>
</html>
"""


def text(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()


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


def main():
    index_path = os.path.join(ROOT, "index.html")
    with open(index_path, encoding="utf-8") as f:
        page = f.read()
    os.makedirs(os.path.join(ROOT, "assets", "og"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "p"), exist_ok=True)

    article_re = re.compile(r'<article class="product"[^>]*data-images="([^"]+)".*?</article>', re.S)
    done, problems = [], []

    def update(m):
        block = m.group(0)
        first = m.group(1).split(",")[0].strip()
        found = re.search(r"([^/]+)-1\.webp$", first)
        name_m = re.search(r"<h3[^>]*>(.*?)</h3>", block, re.S)
        wa_m = re.search(r'class="product__wa" href="https://wa\.me/(\d+)[^"]*"', block)
        if not (found and name_m and wa_m):
            problems.append(first)
            return block
        slug, name, number = found.group(1), text(name_m.group(1)), wa_m.group(1)
        desc_m = re.search(r'class="product__more"[^>]*>\s*<p>(.*?)</p>', block, re.S)
        cat_m = re.search(r'class="product__cat"[^>]*>(.*?)<', block)
        desc = text(desc_m.group(1)) if desc_m else ""
        cat = text(cat_m.group(1)) if cat_m else ""
        # e.g. "Soft, glowing silk… Silk collection · Width 40–44 inches · Wholesale & retail"
        specs = dict((text(k), text(v)) for k, v in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", block, re.S))
        extra = [cat + " collection" if cat else "",
                 "Width " + specs["Width"] if specs.get("Width") else "",
                 specs.get("Supply", "")]
        desc = " ".join(x for x in [desc, " · ".join(x for x in extra if x)] if x)

        src = os.path.join(ROOT, first)
        og = os.path.join(ROOT, "assets", "og", slug + ".jpg")
        if not os.path.exists(src):
            problems.append(first + " (photo not found)")
            return block
        make_og_image(src, og)

        url = f"{SITE}/p/{slug}"
        with open(os.path.join(ROOT, "p", slug + ".html"), "w", encoding="utf-8") as f:
            f.write(PAGE.format(
                title=html.escape(f"{name} — Galora Textile"), name=html.escape(name),
                desc=html.escape(desc), url=url, slug=slug,
                image=f"{SITE}/assets/og/{slug}.jpg", w=OG_W, h=OG_H))

        message = f"Hi Galora Textile! I'm interested in {name}.\n{url}"
        new_href = f'class="product__wa" href="https://wa.me/{number}?text={quote(message, safe="")}"'
        done.append((slug, os.path.getsize(og) // 1024))
        return block.replace(wa_m.group(0), new_href, 1)

    page = article_re.sub(update, page)
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(page)

    for slug, kb in done:
        print(f"  {slug:32} preview {kb} KB")
    print(f"{len(done)} products done.")
    sitemap.main()
    if problems:
        print("Skipped (check data-images / name / WhatsApp link):", *problems, sep="\n  ")
        sys.exit(1)


if __name__ == "__main__":
    main()
