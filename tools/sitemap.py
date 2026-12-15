"""
Write sitemap.xml for Google: the home page plus every product photo
(so the fabrics can show up in Google Images).

Run from the project folder after adding or changing a product:

    python3 tools/sitemap.py

(tools/product_pages.py runs it too.)
The /p/<name> pages are left out: they send visitors on to the home page,
and Google only wants pages that show their own content.
"""
import datetime
import html
import os
import re

SITE = "https://www.galoratextile.com"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    with open(os.path.join(ROOT, "index.html"), encoding="utf-8") as f:
        page = f.read()

    images = [src.strip()
              for m in re.finditer(r'<article class="product"[^>]*data-images="([^"]+)"', page)
              for src in m.group(1).split(",")]

    entries = "".join(
        f"    <image:image><image:loc>{SITE}/{html.escape(src)}</image:loc></image:image>\n"
        for src in images)
    today = datetime.date.today().isoformat()
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n'
           '        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n'
           '  <url>\n'
           f'    <loc>{SITE}/</loc>\n'
           f'    <lastmod>{today}</lastmod>\n'
           f'{entries}'
           '  </url>\n'
           '</urlset>\n')
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)
    print(f"sitemap.xml: home page + {len(images)} product photos")


if __name__ == "__main__":
    main()
