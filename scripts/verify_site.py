"""One post-deploy check against the custom domain, with a bounded CDN wait."""
import json, time, urllib.request, urllib.error
from pathlib import Path
from publish_data import get,require
SITE='https://ipswichopenhomes.net/'
def read(path):
    req=urllib.request.Request(SITE+path,headers={'Cache-Control':'no-cache','User-Agent':'IpswichOpenHomes/2.0 (site verification)'})
    with urllib.request.urlopen(req,timeout=20) as res:
        require(res.url.startswith(SITE),'Unexpected domain')
        return res.read().decode()
def verify_once():
    feed=json.loads(Path('office-properties.json').read_text())
    require(json.loads(read('office-properties.json'))==feed,'Waiting for public feed')
    template=Path('index.html').read_text()
    for route in ('','corey/','charli/','matt/','kevin/'):
        s=read(route)
        for field in ('P','OH_DAYS','INS'):
            require(get(s,field)==get(template,field),'Data mismatch '+route+field)
    require('data.js' in read('guide/'),'Guide data missing')
    require(read('guide/data.js').strip()==Path('guide/data.js').read_text().strip(),'Guide differs')
    require(read('feedback/'),'No feedback page')
    for path in ('john/','laney/'):
        try:read(path)
        except urllib.error.HTTPError as e:
            require(e.code==404,'Unexpected status')
        else:raise ValueError('Retired page active')
    print('VERIFIED public pages, inspection schedule and office feed',feed['publishedAt'])
def verify():
    # The feed can already be up while edge caches still serve older pages.
    for attempt in range(13):
        try:return verify_once()
        except (OSError,ValueError) as exc:
            if attempt==12:raise
            print('Waiting for public release',attempt+1,str(exc)[:100],flush=True)
            time.sleep(20)
if __name__=='__main__':verify()
