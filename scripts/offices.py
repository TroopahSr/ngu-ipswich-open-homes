"""Public office pages only. No login, private inputs or CRM writes."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urljoin,urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from lxml import html
import json,re,time,hashlib,sys,threading

BNE=timezone(timedelta(hours=10))
OFFICES=dict(zip(('nguipswich','nguipswichcentral','ngubooval','ngukaralee','ngubrisbanewest'),
 ('NGU Ipswich','NGU Ipswich Central','NGU Booval','NGU Karalee','NGU Brisbane West (Forest Lake)')))
HOSTS={x+'.com.au' for x in OFFICES}
CDN='au-crm.cdns.rexsoftware.com'
HOLD=re.compile(r'\b(under\s*(?:offer|contract)|unconditional|withdrawn|sold|leased|off[ -]?market|deposit taken)\b',re.I)
STREET=r'Street(?: West| East| North| South)?|Road|Avenue|Place|Lane|Drive|Close|Court|Grove|Way|Crescent|Cresent|Parade|Circuit|Terrace|Rise|Boulevard|Esplanade|Highway|Mews|Walk|View|Trail|Chase|Link|Vista|Pass|Square|Promenade|Gardens|Green|Outlook|Retreat|Crossing|Parkway|Approach|Ridge|Heights|Alley|Bend|Corner|Loop|Cove|St|Rd|Dr|Ct|Cct|Pl|Ave|Cres|Pde'
def require(ok,reason):
    if not ok:raise ValueError(reason)
def compact(s):return ' '.join(str(s or '').split())
def places(el,cls):return el.xpath('.//*[contains(concat(" ",normalize-space(@class)," ")," '+cls+' ")]')
def txt(el):return compact(' '.join(el.itertext()))
def fields(el,cls):return [txt(x) for x in places(el,cls) if txt(x)]
def field(el,cls):return next(iter(fields(el,cls)),'')
def identity(x):return compact(x['street']+'|'+x['suburb']).lower().replace('–','-').replace('.','')
def allowed(url):
    u=urlsplit(url)
    return u.scheme=='https' and u.netloc in HOSTS|{CDN} and not re.search(r'[\s<>\\"]',url) and not u.query and not u.fragment
class Guard(HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):
        require(allowed(newurl) and urlsplit(newurl).netloc==urlsplit(req.full_url).netloc,'Untrusted redirect')
        return super().redirect_request(req,fp,code,msg,headers,newurl)
# Sequential per host. Honour server backoff and stop a blocked office early.
_next={}
_budget=threading.Lock()
def wait_turn(host,image):
    # Limit combined traffic even when office domains share infrastructure.
    with _budget:
        now=time.monotonic()
        t=max(_next.get(host,0),_next.get('*',0),now)
        _next['*']=t+(1 if image else 5.0)
        _next[host]=t+(1 if image else 14)
    time.sleep(max(t-time.monotonic(),0))
def pause(url,seconds):
    host=urlsplit(url).netloc
    _next[host]=max(_next.get(host,0),time.monotonic()+seconds)
def fetch(url,image=False):
    require(allowed(url),'Invalid source')
    for i in range(3):
        try:
            host=urlsplit(url).netloc
            wait_turn(host,image)
            with build_opener(Guard()).open(Request(url,headers={'User-Agent':'IpswichOpenHomes/2.0 (+https://ipswichopenhomes.net/)'}),timeout=25) as r:
                require(allowed(r.url) and urlsplit(r.url).path.rstrip('/')==urlsplit(url).path.rstrip('/'),'Redirected listing')
                raw=r.read(9000001)
                require(0<len(raw)<=9000000,'Unexpected source size')
                if image:return raw
                require('html' in r.headers.get('Content-Type','').lower(),'Not HTML')
                return html.fromstring(raw.decode('utf-8','replace'))
        except Exception as exc:
            if getattr(exc,'code',0)==429:
                retry=exc.headers.get('Retry-After','')
                if i>=2 or (retry and (not retry.isdigit() or int(retry)>300)):raise
                delay=max((100,185)[i],int(retry or 0))
                print('REPORT',host,'rate limited, waiting',delay,'seconds',flush=True)
                time.sleep(delay)
            if i==2 or getattr(exc,'code',0) in (401,403,404):raise
def days(now):
    sun=now.date()+timedelta(days=(6-now.weekday())%7)
    return [(sun-timedelta(days=1)).isoformat(),sun.isoformat()]
def address(label):
    label=re.sub(r'\s+(?:QLD\s*)?\d{4}$','',compact(label),flags=re.I).strip(' ,')
    m=re.match(r'^((?:Lot |Unit )?\d[^,]*?),\s*([^,]+)$',label,re.I) or re.match(r'^((?:Lot |Unit )?\d.+?\s(?:'+STREET+r'))\s+(.+)$',label,re.I)
    if m and all(0<len(v)<100 for v in m.groups()):return m.groups()
    return None
def area(s):
    m=re.fullmatch(r'([\d.]+)\s*(ha|m2|m²|sqm)?',s.replace(',','').strip(),re.I)
    if not m:return None
    n=float(m[1])
    if (m[2] or '').lower()=='ha':n*=10000
    if not m[2] and n<50:return None
    return round(n) or None
def count(v):return int(v) if re.fullmatch('[1-9][0-9]?',v) else None
def parse_page(doc,base,kind,page):
    cards=places(doc,'listings-grid__item')
    if not cards:
        anchors=doc.xpath('//a[contains(@href,"/listing/")]')
        cards=[a.getparent() for a in anchors if places(a.getparent(),'listings-grid__item-title')]
    require(cards,'Missing office listing grid '+base+kind+' page '+str(page)+' '+compact(doc.xpath('string(//title)'))[:100])
    rows=[]
    for c in cards:
        links=c.xpath('.//a[contains(@href,"/listing/")]/@href')
        require(links,'Missing detail link')
        url=urljoin(base,links[0])
        require(allowed(url) and url.startswith(base+'listing/') and len(url)<600,'Invalid detail destination')
        labels=fields(c,'listings-grid__item-title')
        price=field(c,'listings-grid__item-price')
        badge=field(c,'listings-grid__item-badge')
        if kind=='for-sale' and HOLD.search(badge+' '+price):continue
        if kind=='sold' and re.search(r'under (contract|offer)',badge,re.I):continue
        pair=next((address(t) for t in reversed(labels) if address(t)),None)
        if not pair and kind=='sold':continue
        if not pair and labels and re.fullmatch(r"[A-Za-z '.-]+(?: QLD \d{4})?",labels[-1]):
            # Suburb-only public card. Respect withheld addresses.
            rows.append(dict(source='withheld',url=url))
            continue
        require(pair,'Cannot verify active address at '+url+' '+str(labels)[:105])
        props=[count(field(c,'item-meta__'+s)) for s in ('bedrooms','bathrooms','garages')]
        row=dict(street=pair[0],suburb=pair[1],url=url,source='sold' if kind=='sold' else 'listing',
                 beds=props[0],baths=props[1],cars=props[2],land=area(field(c,'item-meta__area')))
        if kind=='for-sale':
            for src in c.xpath('.//img/@src|.//img/@data-src'):
                cover=urljoin(base,src.split('?')[0])
                if allowed(cover) and urlsplit(cover).netloc==CDN and re.fullmatch(r'/app/livestore/accounts/\d+/listings/\d+/images/[\w.-]+\.(?:jpg|jpeg|webp|png)',urlsplit(cover).path,re.I):
                    row['cover']=cover
                    break
            require(price and price!='$' and len(price)<=180,'Missing asking wording '+url)
            row['asking']=price
        rows.append(row)
    links=doc.xpath('//a[@href and (contains(concat(" ",normalize-space(@class)," ")," next ") or @rel="next" or contains(@href,"/page/"))]/@href')
    nxt=base+kind+'/page/'+str(page+1)+'/'
    more=any(urljoin(base,x).rstrip('/')==nxt.rstrip('/') for x in links)
    require(more or not any(re.search('/'+kind+r'/page/(\d+)/?',x) and int(re.search(r'/page/(\d+)',x)[1])>page for x in links),'Pagination gap')
    return rows,nxt if more else None
def sessions(doc,now):
    box=places(doc,'elementor-widget-rex-listing-events') or places(doc,'listing-details__open-days')
    require(box,'No inspection component')
    out=set()
    for parent in box:
        label=txt(parent)
        if not re.search(r'\d',label):
            require(re.search(r'appointment|no (?:scheduled |upcoming )?(?:inspection|open)|contact|enquire|arrange',label,re.I),'Unrecognised inspection status')
            continue
        for item in (places(parent,'listing-details__open-item') or [parent]):
            s=txt(item).replace('.','').replace(',',' ')
            s=re.sub(r'(\d)(?:st|nd|rd|th)\b',r'\1',s,flags=re.I)
            d=re.search(r'\b([0-3]?\d)\s+([A-Za-z]{3,9})(?:\s+(20\d\d))?\b',s)
            monthfirst=re.search(r'(?i)\b(Jan[a-z]*|Feb[a-z]*|Mar[a-z]*|Apr[a-z]*|May|Jun[a-z]*|Jul[a-z]*|Aug[a-z]*|Sep[a-z]*|Oct[a-z]*|Nov[a-z]*|Dec[a-z]*)\s+([0-3]?\d)\s+(20\d\d)\b',s)
            iso=re.search(r'\b(20\d\d)-(\d\d)-(\d\d)\b',s)
            numeric=re.search(r'\b(\d{1,2})/(\d{1,2})/(20\d\d)\b',s)
            clock=re.findall(r'(?<!\d)(\d{1,2}):(\d\d)\s*(am|pm)?',s,re.I)
            require((d or iso or numeric or monthfirst) and len(clock)==2,'Ambiguous inspection date or time: '+s[:95])
            if iso:date=iso[0]
            elif monthfirst:date=datetime(int(monthfirst[3]),datetime.strptime(monthfirst[1][:3],'%b').month,int(monthfirst[2])).date().isoformat()
            elif numeric:date=datetime.strptime(numeric[0],'%d/%m/%Y').date().isoformat()
            else:
                month=datetime.strptime(d[2][:3],'%b').month
                year=int(d[3]) if d[3] else now.year+int(now.month==12 and month==1)
                date=datetime(year,month,int(d[1])).date().isoformat()
            if date not in days(now):continue
            day=datetime.fromisoformat(date)
            dow=re.search(r'\b(mon|tue|wed|thu|fri|sat|sun)[a-z]*\b',s,re.I)
            require(not dow or dow[1].lower()==day.strftime('%a').lower(),'Inspection weekday conflict')
            def stamp(t):
                h,m,ap=t
                h=int(h)
                if ap:
                    require(1<=h<=12,'Bad hour')
                    h=h%12+12*(ap.lower()=='pm')
                return day.replace(hour=h,minute=int(m),tzinfo=BNE)
            start,end=map(stamp,clock)
            require(0< (end-start).total_seconds()<=10800 and start.hour>=6 and end.hour<22,'Invalid inspection interval')
            if end>now:out.add((date,start.strftime('%H:%M'),end.strftime('%H:%M')))
    require(len(out)==len({(d,s) for d,s,e in out}),'Conflicting end times')
    return sorted(out)
def norm(s):
    return re.sub(r'\s*([/&-])\s*',r'\1',compact(s).replace('–','-').replace('’',"'").lower())
def detail(r,doc,now):
    for node in doc.xpath('//script|//style|//noscript'):node.drop_tree()
    body=txt(doc)
    require(norm(r['street']) in norm(body) and norm(r['suburb']) in norm(body),'Address disagrees with listing '+r['url'])
    if HOLD.search(field(doc,'listing-details__badge')+' '+field(doc,'listing_sale_price')):return None
    show=field(doc,'listing_sale_price') or field(doc,'sale_price')
    if show and '$' in show and '$' in r['asking']:
        require(re.sub(r'\D','',show)==re.sub(r'\D','',r['asking']),'Price conflict '+r['url'])
    for k,n in [('beds','Bedrooms?'),('baths','Bathrooms?'),('cars','Car Spaces?')]:
        m=re.search(r'\b(\d{1,2})\s+'+n+r'\b',body[:6500],re.I)
        if m:r[k]=count(m[1])
    ar=re.search(r'Land:\s*([\d,.]+\s*(?:m²|m2|ha|sqm))',body[:6500],re.I)
    if ar:r['land']=area(ar[1])
    r['slots']=sessions(doc,now)
    r['agents']=fields(doc,'listing-agent__name')
    r['office']=OFFICES[urlsplit(r['url']).hostname.split('.')[0]]
    m=re.search(re.escape(r['suburb'])+r',?\s+QLD\s+(\d{4})',body,re.I)
    r['postcode']=m[1] if m else ''
    r['media']={}
    for gal in places(doc,'elementor-widget-rex-listing-gallery') or places(doc,'listing-details__gallery'):
        for url in gal.xpath('.//img/@src|.//img/@data-src|.//a/@href'):
            m=re.fullmatch(r'(?:https:)?(//au-crm\.cdns\.rexsoftware\.com/app/livestore/accounts/\d+/listings/(\d+)/images/)([\w.-]+\.(?:jpg|jpeg|png|webp))(?:\?.*)?',url,re.I)
            if not m:continue
            media=r['media']
            name=re.sub(r'_\d+x\d+(?=\.)','',m[3])
            if not media:media.update(id=m[2],gb='https:'+m[1],gn=[])
            if media['id']==m[2] and name not in media['gn']:media['gn'].append(name)
    return r
def inventory(office):
    base='https://'+office+'.com.au/'
    data={}
    for kind in ('for-sale','sold'):
        url=base+kind+'/'
        for page in range(1,31):
            page_doc=fetch(url)
            if not places(page_doc,'listings-grid') and not places(page_doc,'listings-grid__item'):
                print('REPORT',office,kind,page,'unexpected format',compact(page_doc.xpath('string(//title)'))[:90],flush=True)
            batch,url=parse_page(page_doc,base,kind,page)
            for row in batch:
                if row['url'] in data and data[row['url']]!=row:raise ValueError('Source status changed during read')
                data[row['url']]=row
            if not url or (kind=='sold' and page>=6):break
        else:raise ValueError('Office pagination limit')
    active=[x for x in data.values() if x['source']=='listing']
    sold=[x for x in data.values() if x['source']=='sold']
    require(active and sold,'Missing listing or sold data '+office)
    print('REPORT',office,len(active),'advertised',len(sold),'sold cards',flush=True)
    return list(data.values())
def crawl(office,now):
    if Path('office-cards.json').exists():data=json.loads(Path('office-cards.json').read_text())[office]
    else:data=inventory(office)
    full=[];sold=[r for r in data if r['source']=='sold']
    for row in data:
        if row['source']=='sold':continue
        doc=fetch(row['url'])
        if row['source']=='withheld':
            require(not sessions(doc,now),'Public inspection without a published street')
            continue
        try:result=detail(row,doc,now)
        except Exception as exc:
            raise ValueError(row['street']+' '+str(exc)[:180]) from exc
        if result:full.append(result)
    require(full,'No available homes at '+office)
    print('REPORT',office,len(full),'current',len(sold),'sold',sum(len(x['slots']) for x in full),'sessions',flush=True)
    return full,sold
def same_wording(rows):
    return len({re.sub(r'[,\s]+','',r.get('asking','')).lower() for r in rows})==1
def collect(now):
    found={};sold={};held=set()
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs={o:pool.submit(crawl,o,now) for o in OFFICES}
        results=[]
        for office,future in jobs.items():
            try:results.append(future.result())
            except Exception as exc:print('REPORT',office,'failed:',str(exc)[:230],flush=True)
    require(len(results)==len(OFFICES),'Missing verified office results')
    # A smaller office may syndicate all of its listings to a regional site.
    # Keep its own link on duplicate addresses, after checking for conflicts.
    results.sort(key=lambda output:len(output[0]))
    for active,history in results:
        for x in active:
            k=identity(x)
            if k in found:
                prev=found[k]
                if not same_wording([prev,x]) and not prev['slots'] and not x['slots'] and prev['url']!=x['url']:
                    print('REPORT excluding duplicate with disputed price and no inspections',k)
                    held.add(k)
                    continue
                require(prev['slots']==x['slots'] and same_wording([prev,x]),'Conflicting office copies '+k)
                for key in ['beds','baths','cars','land']:
                    require(not prev[key] or not x[key] or prev[key]==x[key],'Conflicting features '+k)
                    if not prev[key]:prev[key]=x[key]
                prev['agents']=sorted(set(prev['agents']+x['agents']))
            else:found[k]=x
        for x in history:sold.setdefault(identity(x),x)
    for key in found:sold.pop(key,None)
    for key in held:
        require(not found[key]['slots'],'Disputed advertised inspection')
        found.pop(key)
    return dict(at=now.isoformat(),active=list(found.values()),sold=list(sold.values()))
def cards(now):
    from publish_data import js,get
    with ThreadPoolExecutor(max_workers=5) as pool:
        jobs={o:pool.submit(inventory,o) for o in OFFICES}
        sources={}
        for office,future in jobs.items():
            try:sources[office]=future.result()
            except Exception as exc:print('REPORT',office,'failed:',str(exc)[:230],flush=True)
    require(len(sources)==5,'Missing verified office grids')
    Path('office-cards.json').write_text(js(sources))
    rows=[r for source in sources.values() for r in source if r['source']!='withheld']
    active={identity(r) for r in rows if r['source']=='listing'}
    require(len(active)>=.60*len(get(Path('index.html').read_text(),'P')),'Office counts below safe threshold')
    def unique(group,k):
        return {r[k] for r in group if r.get(k)}
    entries=[]
    for key in sorted({identity(r) for r in rows}):
        group=[r for r in rows if identity(r)==key and (r['source']=='listing')==(key in active)]
        group.sort(key=lambda r:len(sources[urlsplit(r['url']).hostname.split('.')[0]]))
        row=group[0].copy()
        if not same_wording(group):
            print('REPORT held advertised price',key,[r.get('asking','') for r in group],flush=True)
            row.pop('asking',None)
        if len({urlsplit(r['url']).path for r in group})>1 and len({r['url'] for r in group})>1:
            print('REPORT distinct adverts',key,flush=True)
            if key in active:
                # Exclude ambiguous simultaneous adverts from this feed.
                continue
        for k in ('beds','baths','cars','land'):
            values=unique(group,k)
            row[k]=next(iter(values)) if len(values)==1 else None
        entries.append(row)
    require(len({urlsplit(r['url']).hostname for r in entries if r['source']=='listing'})==5,'Incomplete office links')
    Path('office-properties.json').write_text(js(dict(publishedAt=now.isoformat(),entries=entries))+'\n')
    active_count=sum(1 for r in entries if r['source']=='listing')
    print('VERIFIED office feed',active_count,'active',len(entries)-active_count,'sold')
if __name__=='__main__':
    if '--cards' in sys.argv:
        cards(datetime.now(BNE).replace(microsecond=0))
        sys.exit(0)
    data=collect(datetime.now(BNE).replace(microsecond=0))
    Path('office-run.json').write_text(json.dumps(data,ensure_ascii=False))
    print('RESULT',len(data['active']),len(data['sold']))
