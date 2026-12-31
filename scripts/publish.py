"""WorldPulse static publisher; standard library only."""
import concurrent.futures as cf
import datetime as dt
import email.utils
import html
import json
import os
from pathlib import Path
import re
import urllib.request
from urllib.parse import urlsplit, urlunsplit
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
UTC=dt.timezone.utc
IST=dt.timezone(dt.timedelta(hours=5,minutes=30))
BASE=os.getenv('SITE_URL','https://gvishesh80-arch.github.io/Worldpulse/').rstrip('/')+'/'
FEEDS=[('World','BBC','https://feeds.bbci.co.uk/news/world/rss.xml'),('Business','BBC','https://feeds.bbci.co.uk/news/business/rss.xml'),('Science','BBC','https://feeds.bbci.co.uk/news/science_and_environment/rss.xml'),('Technology','BBC','https://feeds.bbci.co.uk/news/technology/rss.xml'),('Asia','BBC','https://feeds.bbci.co.uk/news/world/asia/rss.xml'),('India','The Hindu','https://www.thehindu.com/news/national/feeder/default.rss'),('World','Al Jazeera','https://www.aljazeera.com/xml/rss/all.xml'),('Sports','BBC','https://feeds.bbci.co.uk/sport/rss.xml')]
CATS=('India','World','Asia','Business','Science','Technology','Sports','Environment','Politics','Health','Culture','Arts','Travel')
SECTIONS={'news':('News',CATS),'india':('India',('India',)),'world':('World',('World','Asia')),'sport':('Sport',('Sports',)),'business':('Business',('Business',)),'technology':('Technology',('Technology',)),'health':('Health',('Health',)),'science':('Science',('Science',)),'culture':('Culture',('Culture',)),'arts':('Arts',('Arts',)),'travel':('Travel',('Travel',)),'earth':('Earth',('Environment','Science')),'live':('Live updates',CATS)}
NAV=[('Home','index.html')]+[(label,slug+'.html') for slug,(label,_) in SECTIONS.items() if slug!='live']+[(x.title(),x+'.html') for x in ('features','audio','video','live')]
FOOT=[('Terms of use','terms'),('About WorldPulse','about'),('Privacy policy','privacy'),('Cookies','cookies'),('Accessibility','accessibility'),('Parental guidance','guidance'),('Contact','contact'),('Careers','careers'),('Newsletter','subscribe'),('Advertise with us','advertise'),('Privacy choices','privacy-choices'),('Editorial policy','editorial'),('Archive','archive')]
FEEDS += [('Health','BBC','https://feeds.bbci.co.uk/news/health/rss.xml'),('Culture','BBC','https://feeds.bbci.co.uk/news/entertainment_and_arts/rss.xml')]
def e(value): return html.escape(str(value),quote=True)
def valid_url(value):
    try:
        p=urlsplit(value); return p.scheme=='https' and bool(p.hostname) and not p.username and not p.password
    except ValueError: return False
def parse_feed(blob,category,source):
    if b'<!DOCTYPE' in blob.upper() or b'<!ENTITY' in blob.upper(): raise ValueError('DTD forbidden')
    rows=[]
    for item in ET.fromstring(blob).findall('./channel/item'):
        title=' '.join((item.findtext('title') or '').split()); link=(item.findtext('link') or '').strip()
        try:
            date=email.utils.parsedate_to_datetime(item.findtext('pubDate') or '')
            if date.tzinfo is None: date=date.replace(tzinfo=UTC)
        except (ValueError,TypeError,OverflowError): continue
        if title and valid_url(link): rows.append(dict(title=title,link=link,category=classify(title,link,category),source=source,date=date.astimezone(UTC).isoformat()))
    return rows
def classify(title,link,category):
    if category not in ('World','India','Asia'): return category
    path=urlsplit(link).path.lower(); t=title.lower()
    if '/sport' in path or re.search(r'\b(golf|nba|cricket|football|basketball|tennis|olympics|premier league)\b',t): return 'Sports'
    if re.search(r'\b(gemini ai|artificial intelligence|cyberattack|software|semiconductor)\b',t): return 'Technology'
    if re.search(r'\b(climate change|wildlife|biodiversity|deforestation|glaciers)\b',t): return 'Environment'
    if re.search(r'\b(parliament|election|voter list|delimitation)\b',t): return 'Politics'
    return category

def fetch(feed):
    category,source,url=feed
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'WorldPulse/4.0 RSS reader'}),timeout=25) as r: blob=r.read(4_000_001)
        if len(blob)>4_000_000: raise ValueError('Feed too large')
        return parse_feed(blob,category,source)
    except Exception as exc:
        print(f'Feed unavailable: {source}/{category}: {type(exc).__name__}'); return []
def select(rows,now,limit=20):
    seen=set(); out=[]
    for row in sorted(rows,key=lambda r:r['date'],reverse=True):
        age=now-dt.datetime.fromisoformat(row['date']); p=urlsplit(row['link']); key=urlunsplit((p.scheme,p.netloc,p.path,'','')); title=re.sub(r'[^\w]','',row['title'].casefold())
        if not -dt.timedelta(minutes=10)<=age<=dt.timedelta(hours=48) or key in seen or title in seen: continue
        seen.update((key,title)); out.append(row)
        if len(out)==limit: break
    return out
def write(path,text):
    path.parent.mkdir(parents=True,exist_ok=True); path.write_text(text,encoding='utf-8')
def page(title,body,relative='',description='WorldPulse: sourced news and science explainers.'):
    prefix='../'*relative.count('/'); url=BASE+relative
    nav=''.join(f'<a href="{prefix}{path}">{label}</a>' for label,path in NAV)
    foot=' · '.join(f'<a href="{prefix}{slug}.html">{label}</a>' for label,slug in FOOT)
    schema=json.dumps({'@context':'https://schema.org','@type':'WebSite','name':'WorldPulse','url':BASE}).replace('<','\\u003c')
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(title)} | WorldPulse</title><meta name="description" content="{e(description)}"><link rel="canonical" href="{e(url)}"><meta property="og:type" content="website"><meta property="og:site_name" content="WorldPulse"><meta property="og:title" content="{e(title)} | WorldPulse"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(url)}"><script type="application/ld+json">{schema}</script><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/style.css"><script defer src="{prefix}assets/app.js"></script><script type="module" src="{prefix}assets/account.js"></script></head><body><a class="skip" href="#main">Skip to content</a><header><div class="top"><span>INDEPENDENT NEWS DIGEST</span><div class="account-links"><button id="theme" type="button">◐ Theme</button><a href="{prefix}notifications.html" aria-label="Notifications">♧ Notifications</a><a data-account-link href="{prefix}login.html">Sign in</a><a class="subscribe-link" href="{prefix}subscribe.html">Subscribe free</a></div></div><a class="brand" href="{prefix}index.html">WORLD<span>PULSE</span></a><p>Beyond headlines. Understand the world.</p><nav aria-label="Main navigation">{nav}</nav></header><main id="main">{body}</main><footer><strong>WorldPulse</strong><p>Founded by Vishesh Gupta · Founder &amp; Editor-in-Chief</p><p>Source-linked news • Read original reporting at the publisher.</p>{foot} · <button id="privacy-settings">Privacy settings</button><p>Copyright © {dt.datetime.now(IST).year} WorldPulse. External publishers are responsible for their own content.</p></footer><section id="wp-consent-banner" hidden aria-label="Analytics preferences"><h2>Your privacy matters</h2><p>Optional analytics helps us understand readership. Accept or decline without affecting access. <a href="{prefix}privacy.html">Privacy policy</a>.</p><div class="consent-actions"><button id="wp-consent-accept">Accept analytics</button><button id="wp-consent-decline">Decline analytics</button></div></section></body></html>'''
def cards(rows):
    return ''.join(f'''<article data-category="{e(r['category'])}"><div class="art {e(r['category'].lower())}" aria-hidden="true"><span>{e(r['category'])}</span><b>WP</b></div><div class="inside"><small>{e(r['category'])} / {e(r['source'])}</small><h2><a href="{e(r['link'])}" rel="noopener noreferrer">{e(r['title'])}</a></h2><time datetime="{e(r['date'])}">{e(dt.datetime.fromisoformat(r['date']).astimezone(IST).strftime('%d %b · %H:%M IST'))}</time><div class="actions"><a href="{e(r['link'])}" rel="noopener noreferrer">Original report →</a><button class="share" data-url="{e(BASE)}" data-title="{e(r['title'])}">Share WorldPulse</button></div></div></article>''' for r in rows)
def edition(rows,day):
    options=''.join(f'<option>{e(c)}</option>' for c in CATS)
    ticker=''.join(f'<a href="{e(r["link"])}">{e(r["title"])}</a>' for r in rows[:4])
    return f'''<div class="ticker"><strong>LATEST</strong><div tabindex="0" aria-label="Recent headlines">{ticker}</div><button type="button" class="ticker-next" aria-label="Next headline">›</button></div><section class="intro"><small>DAILY BRIEFING / {e(day)}</small><h1>Today’s top stories</h1><p>{len(rows)} recent stories from named publishers. Read the original reporting for full details.</p></section><div class="filters"><label>Search headlines <input id="search" type="search" placeholder="Search news"></label><label>Category <select id="category"><option value="">All topics</option>{options}</select></label></div><p id="count" aria-live="polite"></p><section class="grid" id="stories">{cards(rows)}</section><p id="empty" hidden>No matching stories in this edition.</p>'''
def build(rows,now,docs,section_rows=None):
    if not rows: raise ValueError('No recent news; refusing to replace previous edition')
    day=now.astimezone(IST).date().isoformat()
    write(docs/'index.html',page('Daily briefing',edition(rows,day)))
    write(docs/'editions'/f'{day}.html',page(day,edition(rows,day),f'editions/{day}.html',f'WorldPulse source-linked news briefing for {day}.'))
    dates=sorted((docs/'editions').glob('*.html'),reverse=True)
    write(docs/'archive.html',page('Archive','<h1>Daily editions</h1><div class="archive">'+''.join(f'<p><a href="editions/{e(p.name)}">{e(p.stem)} →</a></p>' for p in dates)+'</div>','archive.html'))
    for name in sorted(p.stem for p in (ROOT/'content').glob('*.html')):
        body=(ROOT/'content'/f'{name}.html').read_text(encoding='utf-8')
        if name=='privacy' and 'Google Analytics' not in body: body+='<section><h2>Optional analytics</h2><p>Google Analytics may process device, approximate location and interaction data after you accept. Advertising personalization is disabled. Change your choice in Privacy settings. See <a href="https://policies.google.com/privacy">Google privacy policy</a>.</p></section>'
        write(docs/f'{name}.html',page(name.title(),body,f'{name}.html'))
    for slug,(label,categories) in SECTIONS.items():
        selected=[r for r in (section_rows or rows) if r['category'] in categories][:20]
        body=f'<section class="intro"><h1>{e(label)}</h1><p>Source-linked recent headlines. Live updates are periodic, not continuous.</p></section><section class="grid">{cards(selected)}</section>' if selected else f'<h1>{e(label)}</h1><p>No recent stories in this section. Check back later.</p>'
        write(docs/f'{slug}.html',page(label,body,f'{slug}.html'))
    for name in ('style.css','app.js','favicon.svg','account.js','account-config.js'): write(docs/'assets'/name,(ROOT/'assets'/name).read_text(encoding='utf-8'))
    write(docs/'.nojekyll','')
    verification=ROOT/'googlec546b9ac8cd81742.html'
    if verification.is_file(): write(docs/verification.name,verification.read_text(encoding='utf-8'))
    paths=['','archive.html']+[p.name for p in sorted((ROOT/'content').glob('*.html'))]+[slug+'.html' for slug in SECTIONS]+['editions/'+p.name for p in dates]
    write(docs/'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{e(BASE+p)}</loc></url>' for p in paths)+'</urlset>')
    write(docs/'robots.txt',f'User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n')
def main():
    with cf.ThreadPoolExecutor(max_workers=8) as pool: rows=[r for batch in pool.map(fetch,FEEDS) for r in batch]
    now=dt.datetime.now(UTC); chosen=select(rows,now); build(chosen,now,ROOT/'docs',select(rows,now,500)); print(f'Published {len(chosen)} stories')
if __name__=='__main__': main()
