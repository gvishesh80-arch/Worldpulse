import concurrent.futures
import datetime as dt
import email.utils
import html
import pathlib
import re
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
import json

ROOT = pathlib.Path(__file__).resolve().parents[1]
FEEDS = {'World':'https://feeds.bbci.co.uk/news/world/rss.xml','Business':'https://feeds.bbci.co.uk/news/business/rss.xml','Science':'https://feeds.bbci.co.uk/news/science_and_environment/rss.xml','Technology':'https://feeds.bbci.co.uk/news/technology/rss.xml','Asia':'https://feeds.bbci.co.uk/news/world/asia/rss.xml','Europe':'https://feeds.bbci.co.uk/news/world/europe/rss.xml','India':'https://www.thehindu.com/news/national/feeder/default.rss','Global affairs':'https://www.aljazeera.com/xml/rss/all.xml'}

def fetch(pair):
    category,url=pair
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'WorldPulse RSS reader/1.0'})
        with urllib.request.urlopen(req,timeout=25) as response:
            root=ET.fromstring(response.read(4_000_000))
        source=root.findtext('./channel/title') or category
        rows=[]
        for item in root.findall('./channel/item'):
            title=(item.findtext('title') or '').strip()
            link=(item.findtext('link') or '').strip()
            date=email.utils.parsedate_to_datetime(item.findtext('pubDate') or '')
            if date.tzinfo is None: date=date.replace(tzinfo=dt.timezone.utc)
            if not title or urllib.parse.urlsplit(link).scheme not in ('https','http'): continue
            rows.append(dict(title=title,link=link,category=category,source=source,date=date.isoformat()))
        return rows
    except Exception as exc:
        print(f'{category}: {exc}'); return []

def select(rows):
    now=dt.datetime.now(dt.timezone.utc)
    seen=set(); chosen=[]
    for row in sorted(rows,key=lambda r:dt.datetime.fromisoformat(r['date']),reverse=True):
        age=now-dt.datetime.fromisoformat(row['date'])
        key=re.sub(r'[^\w]+','',row['title'].casefold())
        if age>dt.timedelta(hours=48) or age<dt.timedelta(minutes=-15) or key in seen or row['link'] in seen: continue
        seen.update((key,row['link'])); chosen.append(row)
        if len(chosen)==20: break
    return chosen

def render(rows):
    e=lambda x:html.escape(str(x),quote=True)
    stamp=dt.datetime.now(dt.timezone(dt.timedelta(hours=5,minutes=30))).strftime('%d %B %Y · %H:%M IST')
    cards=''.join(f'<article><small>{e(r["category"])} · {e(r["source"])}</small><h2><a href="{e(r["link"])}" target="_blank" rel="noopener noreferrer">{e(r["title"])}</a></h2><p>{e(dt.datetime.fromisoformat(r["date"]).strftime("%d %b %Y, %H:%M UTC"))}</p><a class="read" href="{e(r["link"])}" target="_blank" rel="noopener noreferrer">Read original report →</a></article>' for r in rows)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>WorldPulse | Global Intelligence Daily</title><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#f6f2ea;color:#171717;font-family:Georgia,serif}}header{{background:#101419;color:white;text-align:center;padding:32px 15px;border-bottom:5px solid #c41e3a}}h1{{font-size:clamp(36px,7vw,70px);margin:0;letter-spacing:-2px}}h1 span{{color:#ef5265}}header p,small,.read,footer{{font-family:system-ui,sans-serif}}header p{{letter-spacing:2px}}main{{max-width:1150px;margin:auto;padding:24px}}.edition{{border-bottom:2px solid #c41e3a;padding-bottom:12px}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}}article{{background:white;padding:22px;border-top:3px solid #c41e3a;box-shadow:0 2px 8px #0001}}article:first-child{{grid-column:span 2;background:#fffaf1}}small,.read{{color:#a51b32;font-weight:bold;font-size:12px}}h2{{font-size:22px;line-height:1.3}}a{{color:inherit;text-decoration:none}}a:hover{{text-decoration:underline}}article p{{font-size:13px;color:#666}}footer{{background:#101419;color:#ddd;padding:24px;text-align:center;font-size:13px}}@media(max-width:700px){{.grid{{grid-template-columns:1fr}}article:first-child{{grid-column:auto}}}}
    </style></head><body><header><h1>World<span>Pulse</span></h1><p>GLOBAL INTELLIGENCE DAILY</p></header><main><div class="edition"><h2>Latest news · {len(rows)} stories</h2><p>Edition updated {e(stamp)}. Headlines from external news publishers; follow links for full reporting.</p></div><div class="grid">{cards}</div></main><footer>WorldPulse · Automated news digest · Original reporting belongs to the linked publishers.</footer></body></html>'''

def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        rows=[r for batch in pool.map(fetch,FEEDS.items()) for r in batch]
    chosen=select(rows)
    if not chosen: raise SystemExit('No recent stories retrieved; preserving previous deployment.')
    docs=ROOT/'docs'; docs.mkdir(exist_ok=True)
    (docs/'index.html').write_text(render(chosen),encoding='utf-8')
    (docs/'.nojekyll').touch()
    print(f'Published {len(chosen)} recent headlines')
if __name__=='__main__': main()
