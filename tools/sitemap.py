"""
Write sitemap.xml for Google: the home page and every product page
(/p/<name>), each product page with its photos so the fabrics can show up
in Google Images too.

Run from the project folder after adding or changing a product:

    python3 tools/sitemap.py

(tools/product_pages.py runs it too.)
"""
import datetime
import html
import os
import re

SITE = "https://www.galoratextile.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def url_entry(loc, lastmod, images=()):
    pics = "".join(f"    <image:image><image:loc>{SITE}/{html.escape(src)}</image:loc></image:image>\n"
                   for src in images)
    return f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{lastmod}</lastmod>\n{pics}  </url>\n"


def main():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        page = f.read()

    today = datetime.date.today().isoformat()
    entries = [url_entry(f"{SITE}/", today)]
    for m in re.finditer(r'<article class="product"[^>]*data-images="([^"]+)"', page):
        images = [src.strip() for src in m.group(1).split(",")]
        slug = re.search(r"([^/]+)-1\.webp$", images[0])
        if slug and os.path.exists(os.path.join(ROOT, "p", slug.group(1) + ".html")):
            entries.append(url_entry(f"{SITE}/p/{slug.group(1)}", today, images))

    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
           '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
           + "".join(entries) + '</urlset>\n')
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"sitemap.xml: home page + {len(entries) - 1} product pages")


if __name__ == "__main__":
    main()
