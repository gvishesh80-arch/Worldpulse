"""Fail closed on unexpected public files or unsafe HTML constructs."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import re
ROOT=Path(__file__).resolve().parents[1]/'docs'
PAGES={'index.html','archive.html','about.html','contact.html','editorial.html','privacy.html','explained.html','googlec546b9ac8cd81742.html'}
FILES=PAGES|{'assets/app.js','assets/style.css','assets/favicon.svg','sitemap.xml','robots.txt','.nojekyll'}
HOSTS={'bbc.co.uk','bbc.com','thehindu.com','aljazeera.com','www.bbc.co.uk','www.bbc.com','www.thehindu.com','www.aljazeera.com','docs.github.com','policies.google.com','www.usgs.gov'}
class Check(HTMLParser):
    def __init__(self,path): super().__init__(); self.path=path
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag in {'form','iframe','object','embed','base'} or (tag=='input' and a.get('type')!='search') or (tag=='meta' and a.get('http-equiv','').lower()=='refresh') or any(k.startswith('on') for k in a): raise ValueError(f'{self.path}: unexpected {tag}')
        if tag=='script' and not (a.get('src') in ('assets/app.js','../assets/app.js') or (a.get('type')=='application/ld+json' and 'src' not in a)): raise ValueError(f'{self.path}: unexpected script')
        for k in ('href','src','action'):
            if k not in a: continue
            v=a[k]; u=urlsplit(v)
            if u.scheme or u.netloc:
                if u.scheme!='https' or u.username or u.password or (u.hostname not in HOSTS and not (u.hostname=='gvishesh80-arch.github.io' and u.path.startswith('/Worldpulse/'))): raise ValueError(f'{self.path}: unexpected URL {v}')
            elif u.path:
                target=(self.path.parent/unquote(u.path)).resolve()
                if not target.is_relative_to(ROOT.resolve()) or not target.is_file(): raise ValueError(f'{self.path}: missing or unsafe local path {v}')
def main():
    for p in ROOT.rglob('*'):
        if p.is_symlink(): raise ValueError(f'Symlink: {p}')
        if not p.is_file(): continue
        name=p.relative_to(ROOT).as_posix()
        if name not in FILES and not re.fullmatch(r'editions/\d{4}-\d{2}-\d{2}\.html',name): raise ValueError(f'Unexpected public file: {name}')
        if p.suffix=='.html': Check(p).feed(p.read_text())
    for name in FILES:
        if not (ROOT/name).is_file(): raise ValueError(f'Missing {name}')
    print('Public file and HTML checks passed')
if __name__=='__main__': main()
