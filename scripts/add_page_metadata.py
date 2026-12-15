"""Populate absolute sharing/canonical URLs in the deployed HTML only."""
import argparse
from html import escape
import os
from pathlib import Path
from urllib.parse import urlsplit

parser = argparse.ArgumentParser()
parser.add_argument("html_file", type=Path)
args = parser.parse_args()
base = os.environ.get("PAGES_BASE_URL", "").strip()
parts = urlsplit(base)
if parts.scheme != "https" or not parts.netloc or parts.query or parts.fragment:
    print("No valid HTTPS Pages URL; skipping optional URL metadata.")
    raise SystemExit(0)
url = escape(base.rstrip("/") + "/", quote=True)
image = url + "icons/icon-512.png"
metadata = "\n".join([
    f'<link rel="canonical" href="{url}">',
    f'<meta property="og:url" content="{url}">',
    f'<meta property="og:image" content="{image}">',
    '<meta property="og:image:type" content="image/png">',
    '<meta property="og:image:width" content="512">',
    '<meta property="og:image:height" content="512">',
    '<meta property="og:image:alt" content="USINÉE orange brand icon">',
    f'<meta name="twitter:image" content="{image}">',
    '<meta name="twitter:image:alt" content="USINÉE orange brand icon">',
])
marker = "<!-- PAGES_URL_METADATA -->"
html = args.html_file.read_text(encoding="utf-8")
if html.count(marker) != 1:
    raise SystemExit("Expected one Pages metadata marker.")
args.html_file.write_text(html.replace(marker, metadata), encoding="utf-8")
