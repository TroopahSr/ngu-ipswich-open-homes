"""Launch only the verified advertised stock. Never reset or re-date inspections."""
from publish_data import *
def canonical(st,sub):return norm(st)+'|'+norm(sub)
def check(feed):
    stamp=datetime.fromisoformat(feed['publishedAt'])
    require(timedelta(0)<=datetime.now(BNE)-stamp<timedelta(minutes=45),'Outside publication window')
    rows=[r for r in feed['entries'] if r['source']=='listing']
    require(set(urlsplit(r['url']).netloc for r in rows)==HOSTS,'Missing grid')
    require(all(allowed(r['url']) and '/listing/' in r['url'] and r.get('asking') and not HOLD.search(r['asking']) for r in rows),'Unverified inventory')
    require(len({canonical(r['street'],r['suburb']) for r in rows})==len(rows),'Address collision')
    return rows
def apply(feed):
    rows=check(feed)
    root=Path('index.html').read_text()
    old=get(root,'P')
    require(len(rows)>=len(old)*.6,'Incomplete inventory')
    lookup={canonical(r[1],r[2]):r for r in old}
    images=get(root,'PHOTOS')
    media=get(root,'MEDIA')
    latest=max([int(k) for k in images if k.isdigit()]+[p[0] for p in old]+[999])
    master=[];photos={};library={};chosen={}
    for x in sorted(rows,key=lambda x:(x['suburb'],x['street'])):
        key=canonical(x['street'],x['suburb'])
        prev=lookup.get(key)
        if not prev:latest+=1
        num=prev[0] if prev else latest
        sid=str(num)
        same=prev and prev[10].split('/listing/')[-1].rstrip('/')==x['url'].split('/listing/')[-1].rstrip('/')
        # Continue using the current campaign's images when it moves from
        # another portal to an office page with the same address and configuration.
        portal=prev and (not prev[10] or prev[10].startswith(('ngurealestate.com.au/', 'www.realestate.com.au/')))
        if same or (portal and prev[4:6]==[x.get('beds'),x.get('baths')]):
            row=prev[:]
            if images.get(sid):photos[sid]=images[sid]
            md=dict(media.get(sid,{}))
        else:
            land=x.get('land') or 0
            if '/' not in x['street'] and 10000<=land<1000000:land/=10000
            elif '/' not in x['street'] and land<100:land=0
            row=[num,x['street'],x['suburb'],'',x.get('beds') or 0,x.get('baths') or 0,0,land,None,None,'','',0,0,[],'']
            md={}
        cover=x.get('cover','')
        if sid not in photos and allowed(cover) and urlsplit(cover).netloc==CDN and re.fullmatch(r'/app/livestore/accounts/\d+/listings/\d+/images/[\w.-]+\.(?:jpg|jpeg|webp|png)',urlsplit(cover).path,re.I):
            md['g']=[dict(s=cover,t=cover,l=cover)]
        row[3]=x['asking']
        row[10]=x['url'][8:]
        md['url']=x['url']
        library[sid]=md
        master.append(row)
        chosen[key]=x
    # A release must not orphan a future inspection or guess its price.
    byid={p[0]:p for p in master}
    require(len(byid)==len(master),'Conflicting display numbers')
    schedule=get(root,'INS')
    oldbyid={p[0]:p for p in old}
    for date,start,end,num in schedule:
        if datetime.fromisoformat(date+'T'+end+':00+10:00')>datetime.now(BNE):
            require(num in byid and oldbyid[num][3:8]==byid[num][3:8],'Pending inspection data must be reconciled before catalogue replacement')
    retained=[i for i in schedule if i[3] in byid]
    releases={}
    for page in ['home',*AGENTS]:
        path=Path('index.html') if page=='home' else Path(page,'index.html')
        raw=path.read_text()
        keep={k:v for k,v in get(raw,'PHOTOS').items() if k.startswith('s')}
        s=raw
        for key,value in [('P',master),('INS',retained),('MEDIA',library),('PHOTOS',{**keep,**photos})]:
            s=edit(s,key,value)
        if page!='home':
            var=page.upper()+'_FEED'
            agent=get(raw,var)
            previous=agent['rows']
            matches=[]
            for item in previous:
                x=chosen.get(canonical(item['street'],item['suburb']))
                if x and item.get('url','').split('/listing/')[-1].rstrip('/')==x['url'].split('/listing/')[-1].rstrip('/'):
                    matches.append(dict(item,price=x['asking'],url=x['url']))
                else:matches.append(item)
            if matches and len(matches)*2>=len(previous):
                agent['rows']=matches
                s=edit(s,var,agent)
            else:print('::warning::Kept previous verified agent stock for',page)
        require(get(s,'P')==master and get(s,'INS')==retained and get(s,'OH_DAYS')==get(raw,'OH_DAYS'),'Inventory readback mismatch')
        for block in re.findall(r'<script(?:\\s[^>]*)?>(.*?)</script>',s,re.S|re.I):
            if 'const P=' in block:subprocess.run(['node','--check'],input=block,text=True,capture_output=True,check=True)
        releases[path]=s
    for path,s in releases.items():path.write_text(s)
    print('VERIFIED',len(master),'advertised homes on all five pages, preserved inspection dates and guide')
if __name__=='__main__':
    feed=json.loads(Path('office-properties.json').read_text())
    apply(feed)
