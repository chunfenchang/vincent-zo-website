"""Build using Python 3.9+, no packages. Output only into a NEW directory."""
import argparse, json, re, shutil
from collections import Counter
from pathlib import Path
from string import Template
from html import escape as esc
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
R=Path(__file__).resolve().parent
p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--origin');p.add_argument('--base-path',default='');args=p.parse_args()
prefix=args.base_path.rstrip('/')
if prefix and not re.fullmatch(r'/(?:[A-Za-z0-9._-]+)',prefix):raise ValueError('Invalid deployment path')
c=json.loads((R/'site.json').read_text());base=(args.origin or c['origin']).rstrip('/'); u=urlsplit(base)
if base and not (u.scheme=='https' and u.hostname and '.' in u.hostname and not any([u.path,u.query,u.fragment,u.username,u.password])):raise ValueError('正式網址需為 https 網域根網址')
if base:base+=prefix
out=Path(args.out).resolve();out.mkdir(exist_ok=False);shutil.copytree(R/'assets',out/'assets',ignore=shutil.ignore_patterns('.DS_Store'));cats=c['categories'];pages={}
def add(d,body,kind):
 r=d['route'];assert r not in pages and re.fullmatch(r'/(?:[a-z0-9-]+/)*',r),r
 assert d['title'] and d['description'];pages[r]=dict(d,body=body,kind=kind)
for f in sorted((R/'content').glob('*/*/page.json')):
 d=json.loads(f.read_text());kind=f.parent.parent.name
 if d.get('draft',False):continue
 body=(f.parent/'body.html').read_text()
 if kind in ('blog','services'):body=f'<main><article><h1>{esc(d["title"])}</h1>{body}</article></main>'
 add(d,body,kind)
projects=sorted((d for d in pages.values() if d['kind']=='projects'),key=lambda d:d.get('order',9999));counts=Counter(d['category'] for d in projects)
def tile(d):
 img=d.get('cover',d.get('image',''));return f'<a class="v-card" href="{esc(d["route"])}">'+(f'<img loading="lazy" src="{esc(img)}" alt="">' if img else '')+f'<h3>{esc(d.get("label",d["title"]))}</h3><p>{esc(d.get("summary",d.get("description","")))}</p></a>'
def listing(title,desc,tiles):return f'<main><p class="v-kicker">VINCENT ZO</p><h1 class="v-title">{esc(title)}</h1><p class="v-intro">{esc(desc)}</p><div class="v-list">'+''.join(tiles)+'</div></main>'
def index(route,title,desc,tiles):add(dict(route=route,title=title+'｜Vincent Zo 鄒秉軒',description=desc,image='/assets/og.png'),listing(title,desc,tiles),'index')
def fragment(name,**values):return Template((R/'templates'/name).read_text()).substitute(values)
ordered=sorted(projects,key=lambda d:d.get('portfolio_order',9999));groups=Counter();cards=[]
for i,d in enumerate(ordered,1):
 g=d.get('portfolio_group',cats[d['category']]);groups[g]+=1
 cards.append(f'<article class="card" data-kind="{esc(g)}"><a class="work-index-card" href="{esc(d["route"])}"><div class="work-index-image"><img loading="lazy" src="{esc(d["cover"])}" alt=""></div><div class="work-index-copy"><small>{i:02} · {esc(g)}</small><h3>{esc(d.get("portfolio_title",d["label"]))}</h3><p>{esc(d.get("portfolio_note",d["group"]))} <span>VIEW PROJECT ↗</span></p></div></a></article>')
collection={'/portfolio/':'全部作品',**cats}
def work_links(route):
 return ''.join('<a href="'+esc(url)+'"'+(' aria-current="page"' if url==route else '')+'>'+esc(label)+'</a>' for url,label in collection.items())
def menu(route):
 return '<details class="work-menu"><summary>作品</summary><div class="work-menu-items">'+work_links(route)+'</div></details>'
add(dict(route='/portfolio/',title='作品集｜鄒秉軒 Vincent Zo',description='依品牌策略、動態影像或概念設計瀏覽鄒秉軒參與的專案。'),fragment('portfolio.html',cards=''.join(cards),count=len(cards)),'index')
posts=sorted((d for d in pages.values() if d['kind']=='blog'),key=lambda d:d.get('date',''),reverse=True);entries=''.join(f'<article><p class="panel-label">{esc(d.get("date",""))}</p><h2><a href="{esc(d["route"])}">{esc(d["title"])}</a></h2><p>{esc(d["description"])}</p></article>' for d in posts) or '<p>目前尚無已發布的文章。</p>';add(dict(route='/blog/',title='部落格｜鄒秉軒 Vincent Zo',description='Vincent Zo 的品牌、影像與 AI 創作筆記。'),fragment('blog.html',entries=entries),'index');nav={'/portfolio/':'作品','/blog/':'部落格','/about/':'關於'};services=[d for d in pages.values() if d['kind']=='services'];cta='mailto:'+c['contact']
if services:
 index('/services/','服務與合作','瀏覽 Vincent 已公開的合作項目。',map(tile,services));cta='/services/'
nav[cta]='合作洽談 ↗'
layout=Template((R/'templates/layout.html').read_text());counts_fmt=lambda n:f'{n:02d} PROJECT'+('S' if n!=1 else '')
def card(d):return f'<a class="work-index-card" href="{esc(d["route"])}"><div class="work-index-image"><img loading="lazy" src="{esc(d["cover"])}" alt="{esc(d["label"])}"></div><div class="work-index-copy"><small>{esc(d.get("tag",""))}</small><h3>{esc(d["label"])}</h3><p>{esc(d.get("media",""))} <span>VIEW PROJECT ↗</span></p></div></a>'
for route,d in pages.items():
 body=d['body']; body=re.sub(r'\{\{count:(.*?)\}\}',lambda m:counts_fmt(counts[m[1]]),body)
 if route in cats:
  for item in projects:
   if item['category']==route:assert '{{group:'+item['group']+'}}' in body, item['group']
  body=re.sub(r'\{\{group:(.*?)\}\}',lambda m:''.join(card(x) for x in projects if x['category']==route and x['group']==m[1]),body);body=re.sub(r'ARCHIVE · \d+ PROJECTS?', 'ARCHIVE · '+counts_fmt(counts[route]),body)
 if route in collection:
  body=body.replace('</header>','</header><nav class="work-tabs" aria-label="作品分類">'+work_links(route)+'</nav>',1)
 if d['kind']=='projects':
  cat=d['category'];crumb='<nav class="work-crumb" aria-label="所在位置"><a href="/portfolio/">作品總覽</a><span aria-hidden="true">›</span><a href="'+esc(cat)+'">'+esc(cats[cat])+'</a><span aria-hidden="true">›</span><span aria-current="page">'+esc(d['label'])+'</span></nav>';body=re.sub(r'<nav class="work-detail-nav">.*?</nav>',lambda _:crumb,body,count=1,flags=re.S)
 body=re.sub(r'href="(/[^"#?]*)([?#][^"]*)?"',lambda m:'href="'+(m[1].rstrip('/')+'/' if m[1].rstrip('/')+'/' in pages else m[1])+(m[2] or '')+'"',body)
 title,desc=map(esc,(d['title'],d['description']));image=d.get('image') or '/assets/og.png';image=base+image if image.startswith('/') else image
 seo=f'<title>{title}</title><meta name="description" content="{desc}"><meta property="og:locale" content="zh_TW"><meta property="og:type" content="'+('article' if d['kind']=='blog' else 'website')+f'"><meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="{esc(image)}"><meta name="twitter:card" content="summary_large_image">'
 typ={'projects':'CreativeWork','blog':'BlogPosting','services':'Service','index':'CollectionPage'}.get(d['kind'],'ProfilePage' if route=='/about/' else 'WebPage');schema={'@context':'https://schema.org','@type':typ,'name':d['title'],'description':d['description'],'inLanguage':'zh-Hant'} if typ!='Service' else {'@context':'https://schema.org','@type':typ,'name':d['title'],'description':d['description']}
 if typ=='ProfilePage':schema['mainEntity']={'@type':'Person','name':'鄒秉軒','alternateName':'Vincent Zo'}
 if base:
  schema['url']=base+route;seo+=f'<link rel="canonical" href="{esc(base+route)}"><meta property="og:url" content="{esc(base+route)}">'
 else:seo+='<meta name="robots" content="noindex,follow">'
 seo+='<script type="application/ld+json">'+json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')+'</script>';links=''.join(menu(route) if k=='/portfolio/' else '<a href="'+esc(k)+'"'+(' class="contact"' if k==cta else '')+(' aria-current="page"' if k==route else '')+'>'+esc(v)+'</a>' for k,v in nav.items());dest=out/route.strip('/');dest.mkdir(exist_ok=True,parents=True);html=layout.substitute(seo=seo,body=body,nav=links,email=esc(c["contact"]))
 if prefix:html=re.sub(r'( (?:href|src|poster|content)=")/(?!/)',lambda m:m[1]+prefix+'/',html)
 (dest/'index.html').write_text(html)
if base:
 sm=ET.Element('urlset',xmlns='http://www.sitemaps.org/schemas/sitemap/0.9');
 for route in sorted(pages):ET.SubElement(ET.SubElement(sm,'url'),'loc').text=base+route
 ET.ElementTree(sm).write(out/'sitemap.xml',encoding='utf-8',xml_declaration=True)
(out/'robots.txt').write_text('User-agent: *\nAllow: /\n'+('Sitemap: '+base+'/sitemap.xml\n' if base else ''));print(f'{len(pages)} pages → {out} | '+(base or 'preview: noindex'))
