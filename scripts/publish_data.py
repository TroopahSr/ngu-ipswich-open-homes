"""Replace only the existing site's data declarations. No changes to design or enquiry routing."""
from offices import *
from io import BytesIO
from PIL import Image,ImageOps
import subprocess
AGENTS={'corey':'Corey Athanates','charli':'Charli Grace','kevin':'Kevin Rozynski','matt':'Matt Drayton'}
def js(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026').replace('\u2028',r'\u2028').replace('\u2029',r'\u2029')
def span(s,k):
    start=list(re.finditer('^const '+k+'=',s,re.M))
    require(len(start)==1,'Missing or repeated declaration '+k)
    i=start[0].end()
    val,j=json.JSONDecoder().raw_decode(s,i)
    require(s[j:j+1]==';','Invalid data block '+k)
    return val,i,j
def get(s,k):return span(s,k)[0]
def edit(s,k,val):
    _,i,j=span(s,k)
    return s[:i]+js(val)+s[j:]
def team(x,name):
    return any(re.search(r'\b'+re.escape(name)+r'\b',a,re.I) for a in x['agents'])
def rowkey(p):return identity({'street':p[1],'suburb':p[2]})
def local_picture(media):
    if not media.get('gn'):return None
    name=media['gn'][0]
    root=Path('photos')
    token=hashlib.sha256((media['gb']+name).encode()).hexdigest()[:20]
    target=root/('oh-'+token+'.webp')
    if not target.exists():
        raw=fetch(media['gb']+name,True)
        im=Image.open(BytesIO(raw))
        require(100<=im.width<=11000 and 100<=im.height<=11000,'Invalid listing image')
        im=ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((1000,750))
        im.save(target,'WEBP',quality=84,exif=b'')
    return target.name
def update(data):
    now=datetime.fromisoformat(data['at']).astimezone(BNE)
    calendar=days(now)
    live=data['active']
    require(len({identity(r) for r in live})==len(live),'Duplicate active property')
    require({r['office'] for r in live}==set(OFFICES.values()),'Incomplete office set')
    root=Path('index.html').read_text()
    former=get(root,'P')
    prev={rowkey(p):p for p in former}
    require(len(live)>=len(former)*.60,'Office counts below safe threshold')
    old_media=get(root,'MEDIA')
    old_photos=get(root,'PHOTOS')
    guidepath=Path('guide/data.js')
    guide=json.loads(guidepath.read_text().strip().removeprefix('window.GUIDE=').rstrip(';'))
    require(guide['offices']==list(OFFICES.values()),'Unexpected guide offices')
    last_guide=guide['properties']
    guide.update(days=calendar,coverageVerified=True,updatedAt=data['at'],properties=[])
    master=[];photos={};media={};ins=[];ids=set();guideids=set()
    latest=max([int(k) for k in old_photos if k.isdigit()]+[p[0] for p in former]+[999])
    for r in sorted(live,key=lambda r:(r['suburb'],r['street'])):
        require(r['asking'] and not HOLD.search(r['asking']),'Unavailable home in active data')
        require(allowed(r['url']) and r['url'].startswith('https://'+next(o for o in OFFICES if OFFICES[o]==r['office'])+'.com.au/listing/'),'Invalid public listing')
        past=prev.get(identity(r))
        if past:
            num=past[0]
        else:
            latest+=1
            num=latest
        require(num not in ids,'Duplicate listing number')
        ids.add(num)
        sid=str(num)
        prior=old_media.get(sid,{}) if past else {}
        current=r['media']
        same=bool(past and (prior.get('url')==r['url'] or past[10]==r['url'][8:]) and (not current or str(prior.get('id'))==current.get('id')))
        md={**(prior if same else {}),**current,'url':r['url']}
        if current:md.pop('g',None)
        pic=old_photos.get(sid) if same else None
        if not pic:
            try:pic=local_picture(md)
            except Exception as exc:
                if r['slots']:raise
                print('Photo unavailable',num,type(exc).__name__)
        if pic:photos[sid]=pic
        media[sid]=md
        land=r['land'] or 0
        if 10000<=land<1000000 and '/' not in r['street']:land=land/10000
        elif land<100 and '/' not in r['street']:land=0
        p=[num,r['street'],r['suburb'],r['asking'],r['beds'] or 0,r['baths'] or 0,r['cars'] or 0,land,md.get('lat'),md.get('lng'),r['url'][8:],'',int(bool(md.get('plan'))),len(md.get('gn',[])),[],md.get('d','')]
        if same:p[11:13]=past[11:13];p[14:]=past[14:]
        master.append(p)
        r['number']=num
        if not r['slots']:continue
        rid=str(md.get('id',''))
        require(rid.isdigit() and rid not in guideids and md.get('gn') and pic,'Unverified guide media or duplicate identity')
        guideids.add(rid)
        require(re.fullmatch(r'[A-Za-z0-9_.-]+',pic) and (Path('photos')/pic).is_file(),'No verified guide cover')
        thumb=Path('guide/media',rid,'thumb.webp')
        thumb.parent.mkdir(parents=True,exist_ok=True)
        with Image.open(Path('photos')/pic) as src:
            src.thumbnail((480,400))
            src.convert('RGB').save(thumb,'WEBP',quality=86,exif=b'')
        slots=[]
        for date,st,en in r['slots']:
            require(date in calendar and st<en and datetime.fromisoformat(date+'T'+en+':00+10:00')>now,'Expired inspection')
            ins.append([date,st,en,num])
            slots.append(dict(date=date,start=date+'T'+st+':00+10:00',end=date+'T'+en+':00+10:00'))
        plans=[{'u':'media/'+rid+'/'+v.name} for v in sorted(Path('guide/media',rid).glob('plan-*.webp'))]
        guide['properties'].append(dict(id=rid,streetAddress=r['street'],suburb=r['suburb'],postcode=r['postcode'],priceDisplay=r['asking'],beds=p[4],baths=p[5],cars=p[6],
            land=(f"{r['land']:,} m²" if r['land'] else ''),office=r['office'],listingUrl=r['url'],sessions=slots,
            media=dict(plans=plans,gb=md['gb'],gn=md['gn']),headline=md.get('h',''),description=md.get('d',''),lat=md.get('lat'),lng=md.get('lng')))
    ins.sort()
    require(len({(a,b,n) for a,b,c,n in ins})==len(ins),'Duplicate inspection')
    guide['properties'].sort(key=lambda p:p['sessions'][0]['start'])
    for i,p in enumerate(guide['properties'],1):p['number']=i
    # Never serve a brochure for different inspections.
    if guide['properties']!=last_guide:guide['pdf']=''
    files={}
    for name in ['home',*AGENTS]:
        path=Path('index.html') if name=='home' else Path(name,'index.html')
        s=path.read_text()
        keep={k:v for k,v in get(s,'PHOTOS').items() if k.startswith('s')}
        for key,val in [('P',master),('INS',ins),('OH_DAYS',calendar),('MEDIA',media),('PHOTOS',{**keep,**photos})]:
            s=edit(s,key,val)
        if name=='home':
            names=[r['street'] for r in live if team(r,'Leigh Johnson')]
            require(names,'No verified principal listings')
            s,n=re.subn(r'^const LEIGH=new Set\(.*?\);$',lambda _: 'const LEIGH=new Set('+js(names)+');',s,flags=re.M)
            require(n==1,'Principal data block missing')
            if 'data-coverage-verified=' not in s:s=s.replace('<html ','<html data-coverage-verified="true" ',1)
        else:
            k=name.upper()+'_FEED'
            feed=get(s,k)
            selected=[r for r in live if team(r,AGENTS[name])]
            if not selected or len(selected)*2<len(feed['rows']):
                print('::warning::Hold agent listings for '+name+' ('+str(len(selected))+' verified), keeping previous agent data')
                # Keep the agent-specific catalogue and sales untouched. Update
                # only the common weekend schedule and its supporting records.
                files[path]=s
                continue
            feed['rows']=[dict(id=r['number'],street=r['street'],suburb=r['suburb'],price=r['asking'],beds=r['beds'],baths=r['baths'],cars=r['cars'],land=next(p[7] for p in master if p[0]==r['number']),url=r['url'],media=media[str(r['number'])],photo=photos.get(str(r['number']),''),label='Listed with '+AGENTS[name]) for r in selected]
            s=edit(s,k,feed)
        require(get(s,'INS')==ins and get(s,'P')==master and get(s,'OH_DAYS')==calendar,'Page data mismatch')
        for block in re.findall(r'<script(?:\s[^>]*)?>(.*?)</script>',s,re.S|re.I):
            if 'const P=' in block:
                subprocess.run(['node','--check'],input=block,text=True,capture_output=True,check=True)
        files[path]=s
    # Only already advertised addresses, public links and feature values.
    entries=[{k:r[k] for k in ('source','street','suburb','beds','baths','cars','land','url','asking') if k in r} for r in live+data['sold']]
    require(all(allowed(r['url']) and '/listing/' in r['url'] for r in entries),'Unsafe property link')
    files[Path('office-properties.json')]=js(dict(publishedAt=data['at'],entries=entries))+'\n'
    files[guidepath]='window.GUIDE='+js(guide)+';\n'
    require(len(guide['properties'])==len({x[3] for x in ins}),'Inspection mismatch')
    for path,s in files.items():path.write_text(s)
    print('VERIFIED',len(live),'listings',len(ins),'inspections',len(data['sold']),'public sold records',calendar)
if __name__=='__main__':update(json.loads(Path('office-run.json').read_text()))
