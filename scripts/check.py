"""Check generated page structure, local resources, and fragment destinations."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__(convert_charrefs=True)
        self.path=path;self.ids=set();self.links=[];self.elements=[];self.h1=0;self.main=0
        self.feed(path.read_text())
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        self.elements.append((tag,a))
        if 'id' in a:
            assert a['id'] not in self.ids,f'Duplicate ID {a["id"]} in {self.path.name}'
            self.ids.add(a['id'])
        if tag=='h1':self.h1+=1
        if tag=='main':self.main+=1
        if tag=='html':assert a.get('lang')=='en'
        if tag=='img':assert 'alt' in a and (a['alt'] or a.get('aria-hidden')=='true'),f'Missing image description: {self.path.name}'
        for attr in ['href','src']:
            if a.get(attr):self.links.append(a[attr])
pages={p.resolve():Page(p) for p in OUT.rglob('*.html')}
assert len(list(OUT.glob('*.html')))==4,'Expected three portfolio pages and the publications redirect'
checked=0
for path,page in pages.items():
    assert page.h1==1 and page.main==1,f'Page landmark structure: {path.name}'
    for href in page.links:
        url=urlsplit(href)
        if url.scheme or url.netloc:continue
        assert not url.path.startswith('/'),'Links must support GitHub project subpaths'
        target=(path.parent/unquote(url.path)).resolve() if url.path else path
        if target.is_dir():target=(target/'index.html').resolve()
        assert target.is_relative_to(OUT.resolve()),'Link leaves deploy directory'
        assert target.is_file(),f'Broken local resource: {path.name}: {href}'
        if url.fragment and target in pages:
            assert unquote(url.fragment) in pages[target].ids,f'Broken fragment: {href}'
        checked+=1
for path in (OUT/'assets').rglob('*.svg'):ET.parse(path)
pubs=json.loads((ROOT/'content/publications.json').read_text())
assert len({p['id'] for p in pubs})==len(pubs)
for p in pubs:
    assert (OUT/'assets/citations'/f'{p["id"]}.bib').read_text().strip()==p['bibtex']
home=pages[(OUT/'index.html').resolve()]
articles=[a for tag,a in home.elements if tag=='article' and 'publication' in a.get('class','').split()]
assert [a['id'] for a in articles]==[p['id'] for p in pubs],'All publications must appear once on About'
details=[a for tag,a in home.elements if tag=='details']
assert len(details)==2*len(pubs) and all('open' not in a for a in details),'Abstracts and citations must start collapsed'
assert len([a for tag,a in home.elements if tag=='button' and 'copy-citation' in a.get('class','').split()])==len(pubs)
for p in pubs:
    figure=p.get('publication_figure',p)
    assert any(tag=='img' and urlsplit(a.get('src','')).path=='assets/'+figure['image'] for tag,a in home.elements),'Use the latest publication figures'
assert any(tag=='a' and a.get('href')=='assets/publications.bib' and 'download' in a for tag,a in home.elements)
assert not any(tag=='input' and a.get('type')=='search' for tag,a in home.elements)
for name in ['index.html','cv.html','projects.html']:
    page=pages[(OUT/name).resolve()]
    nav=[a for tag,a in page.elements if tag=='a' and a.get('href')=='index.html#publications']
    assert nav and all('target' not in a for a in nav),'Publication navigation must stay in the same tab'
    assert not any(urlsplit(url).path=='publications.html' for url in page.links),'Remove links to the discontinued page'
redirect=pages[(OUT/'publications.html').resolve()]
assert not any(tag=='article' for tag,a in redirect.elements),'The old page must not duplicate publications'
assert any(tag=='meta' and a.get('http-equiv')=='refresh' and a.get('content')=='0;url=index.html#publications' for tag,a in redirect.elements)
assert any(tag=='link' and a.get('rel')=='canonical' and a.get('href')=='index.html#publications' for tag,a in redirect.elements)
assert (OUT/'assets/Denisa-Qosja-CV.pdf').read_bytes().startswith(b'%PDF-')
print(f'PASS: {len(pages)} pages; {checked} local links, anchors, and assets; SVGs, citations, and CV.')
