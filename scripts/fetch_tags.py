"""Read the public theme's native Featured Tags container; fail closed."""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen

SOURCE = 'https://usinee.tumblr.com/'
RESERVED = re.compile(r'^(?:title|synopsis|premise|cover|hero|credit|og|card-title|card-subtitle|card-image|card-video|fixed-image|post-cover):', re.I)

class FeaturedParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.found = False
        self.active = False
        self.depth = 0
        self.token = None
        self.tags = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'div' and attrs.get('id') == 'tumblr-featured-tags':
            self.found = self.active = True
            self.depth = 1
        elif self.active and tag == 'div':
            self.depth += 1
        if self.active and tag == 'span' and 'featured-tag-token' in attrs.get('class', '').split():
            self.token = []

    def handle_data(self, data):
        if self.active and self.token is not None:
            self.token.append(data)

    def handle_endtag(self, tag):
        if self.active and tag == 'span' and self.token is not None:
            self.tags.append(''.join(self.token))
            self.token = None
        if self.active and tag == 'div':
            self.depth -= 1
            if self.depth == 0:
                self.active = False
                self.token = None


def extract(html):
    parser = FeaturedParser()
    parser.feed(html)
    parser.close()
    if not parser.found or parser.active:
        raise ValueError('Featured Tags container missing or incomplete')
    seen, tags = set(), []
    for raw in parser.tags:
        tag = ' '.join(raw.strip().lstrip('#').split())
        key = tag.casefold()
        if not tag or len(tag) > 200 or ',' in tag or RESERVED.match(tag) or key in ('featured', 'theme-fixed') or key in seen or '{Tag}' in tag:
            continue
        tags.append(tag)
        seen.add(key)
    return tags


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('--output', type=Path, default=Path('featured-tags.json'))
    cli.add_argument('--html', type=Path, help='Optional saved HTML for local testing')
    args = cli.parse_args()
    payload = {'status': 'unavailable', 'tags': [], 'synced_at': None}
    try:
        if args.html:
            html = args.html.read_text(encoding='utf-8')
        else:
            request = Request(SOURCE, headers={'User-Agent': 'Mozilla/5.0 (compatible; USINEE-Post-Generator/1.0)', 'Accept': 'text/html'})
            with urlopen(request, timeout=25) as response:
                if response.status != 200 or response.headers.get_content_type() != 'text/html':
                    raise ValueError('Unexpected Tumblr response')
                html = response.read(15_000_001)
                if len(html) > 15_000_000:
                    raise ValueError('Response too large')
                html = html.decode(response.headers.get_content_charset() or 'utf-8', errors='replace')
        payload = {'status': 'ok', 'tags': extract(html), 'synced_at': datetime.now(timezone.utc).isoformat()}
        print(f"Retrieved {len(payload['tags'])} Featured Tags")
    except Exception as exc:
        # A failed sync intentionally publishes no checkboxes, as requested.
        print(f'::warning::Featured Tags unavailable: {exc}', file=sys.stderr)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main()
