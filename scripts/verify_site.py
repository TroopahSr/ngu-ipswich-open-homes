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
def verify():
    feed=json.loads(Path('office-properties.json').read_text())
    for n in range(12):
        try:
            if json.loads(read('office-properties.json'))==feed:break
        except (OSError,ValueError):pass
        time.sleep(20)
    else:raise ValueError('No matching public feed after deployment')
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
if __name__=='__main__':verify()
