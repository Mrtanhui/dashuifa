"""Wikimedia Commons file descriptions and approved originals. No /w/ or /api/ calls."""
from urllib.parse import unquote, quote
from lxml import html
from common import fetch
import json
import re
import sys

def wiki(name):
    return 'https://commons.wikimedia.org/wiki/'+quote(name.replace(' ','_'),safe=":(),!-'")

def visible(node):
    return ' '.join(node.text_content().replace('\u200b', '').split())


def metadata(doc):
    """Read visible template values, keeping free-form captions as captions."""
    for node in doc.xpath('//style|//script|//*[@hidden or @style]'):
        if (node.tag in ('style', 'script') or 'hidden' in node.attrib
                or re.search(r'display\s*:\s*none\b', node.get('style',''), re.I)):
            node.drop_tree()
    info = {}
    tables = doc.xpath('//table[contains(@class,"fileinfotpl") or contains(@class,"infotemplate")]')
    for table in tables:
        for row in table.xpath('./tbody/tr|./tr'):
            cells = row.xpath('./td|./th')
            if len(cells) < 2:
                continue
            key = visible(cells[0])
            names = cells[1].xpath('.//*[@id="creator"]')
            value = ', '.join(map(visible, names)) if names else visible(cells[1])
            if key and value:
                info[key] = value[:1200]
    if 'Description' not in info:
        # Old file pages often have no information table. Only read top-level
        # description blocks, never unrelated file usage, navigation or licence text.
        blocks = doc.xpath('//*[contains(concat(" ",normalize-space(@class)," "),'
                           '" mw-parser-output ")]/*[self::ul or self::dl or '
                           '(self::div and contains(@class,"description"))]')
        caption = ' '.join(filter(None, map(visible, blocks)))
        if caption:
            info['Description'] = caption[:1200]
    return info


def parse_page(name, url, body):
    doc=html.fromstring(body,parser=html.HTMLParser(encoding='utf-8'))
    if name.startswith('Category:'):
        return sorted({unquote(a.split('/wiki/')[1]) for a in doc.xpath('//a/@href') if a.startswith(('/wiki/File:','/wiki/Category:'))})
    # The machine-readable rights labels are hidden, so extract them first.
    labels = doc.xpath('//*[contains(@class,"licensetpl_short")]')
    license_classes = list(dict.fromkeys(filter(None, map(visible, labels))))
    info = metadata(doc)
    notices = doc.xpath('//*[contains(@class,"layouttemplate") and '
                        'not(contains(@class,"commons-file-information-table")) and '
                        'not(ancestor::*[contains(@class,"layouttemplate")])]')
    rights = [visible(node)[:1800] for node in notices]
    return dict(name=name,url=url,original=doc.xpath('//*[@class="fullImageLink"]/a/@href|//*[@id="file"]/a/@href'),
        license=license_classes,info=info,
        rights=rights,rev=doc.xpath('//li[@id="t-permalink"]/a/@href'),
        rights_url=url + ('#Licensing' if doc.xpath('//*[@id="Licensing"]') else ''))


def description(name):
    url = wiki(name)
    return parse_page(name, url, fetch(url).read_bytes())

if __name__=='__main__':
    for name in sys.argv[1:]:
        try:
            print(json.dumps(description(name),ensure_ascii=False),flush=True)
        except (OSError,ValueError) as e:
            print(e,file=sys.stderr)
            if isinstance(e,PermissionError):
                break
