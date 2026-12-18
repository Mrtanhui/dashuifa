"""Render an offline, rights-aware contact sheet, using only locally approved files."""
from pathlib import Path
from html import escape as esc
import base64
from sources_report import ROOT, DOCS, read, validate

def link(href, text):
    return '<a href="'+esc(href)+'" target="_blank" rel="noopener noreferrer">'+esc(text)+'</a>'

def figure(r):
    thumb=base64.b64encode((ROOT/r['thumbnail']).read_bytes()).decode()
    title=esc(r['title'])
    alt=''.join(link(v['url'],'同作异版') for v in r.get('alternate_assets',[]))
    return f'''<article data-group="{r['type']}">
    <button class="pic" type="button" aria-label="放大{title}"><img alt="{title}" src="data:image/jpeg;base64,{thumb}"></button>
    <div class="num">{esc(r['id'])}　/　{r['width']} × {r['height']} px</div>
    <h2>{title}</h2>
    <div>{esc(r['date_created'])} · {esc(r['creator'])}</div>
    <p>{esc(r['notes'])}</p>
    <footer>{link(r['url'],'Commons 来源 ↗')} {link(r['rights_url'],'公有领域 · PD')} {link(r['file_url'],'原图 ↗')} {alt}</footer></article>'''

def render():
    rows=read()
    validate(rows)
    images=[r for r in rows if r['usable_in_product'] and r['evidence_level']=='B' and r['type'] in ('engraving','photo')]
    if not all(r['license']=='public_domain' for r in images):
        raise ValueError('Update labels to include attribution for newly licensed images.')
    pages=''.join(figure(r) for r in images)
    content=(Path(__file__).with_name('gallery.html.in').read_text()
             .replace('@@items@@',pages).replace('@@total@@',str(len(images))))
    (DOCS/'gallery.html').write_text(content)
if __name__=='__main__':render()
