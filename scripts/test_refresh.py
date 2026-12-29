"""Offline validation using fictional pages and records."""
import unittest, os, tempfile, copy
from unittest.mock import patch
from publish_data import *
NOW=datetime(2026,12,29,5,tzinfo=BNE)
BASE='https://nguipswich.com.au/'
sample='''<div class="listings-grid__item">
<h3 class="listings-grid__item-title">Sample home</h3>
<h3 class="listings-grid__item-title">2/3 Example Street, Sample Park</h3>
<h5 class="listings-grid__item-price">Offers Over $780,000</h5><h5 class="listings-grid__item-price">$</h5>
<span class="item-meta__area">1,200</span><span class="item-meta__bedrooms">3</span>
<span class="item-meta__bathrooms">2</span><span class="item-meta__garages">1</span>
<a href="/listing/example/"></a></div>'''
def parse(content=sample,kind='for-sale'):return parse_page(html.fromstring('<main>'+content+'</main>'),BASE,kind,1)
def listing(events='by appointment'):
    return html.fromstring('''<main>2/3 Example Street, Sample Park QLD 4305
    <span class="listing_sale_price">Offers over $780,000</span>
    3 Bedrooms 2 Bathrooms 4 Car Spaces Land: 1200m²
    <p class="listing-agent__name">Name: Sample Agent</p>
    <div class="elementor-widget-rex-listing-events">'''+events+'</div></main>')
class Source(unittest.TestCase):
    def test_units(self):
        self.assertEqual(norm('4/49 Sample Street'),norm('4 / 49 Sample Street'))
        self.assertNotEqual(norm('4/49 Sample Street'),norm('49 Sample Street'))
        r=parse()[0][0];self.assertEqual(r['street'],'2/3 Example Street')
        self.assertEqual(r['land'],1200)
        self.assertEqual(detail(r,listing(),NOW)['cars'],4)
        self.assertEqual(address('49 Sample Road North Ipswich'),('49 Sample Road','North Ipswich'))
    def test_pagination(self):
        self.assertEqual(parse(sample+'<a href="/for-sale/page/2/">Next</a>')[1],BASE+'for-sale/page/2/')
        with self.assertRaises(ValueError):parse(sample+'<a href="/for-sale/page/3/">Next</a>')
    def test_invalid(self):
        for s in ['<main>Error</main>',sample.replace('/listing/example/','https://example.org/listing/other/'),sample.replace('2/3 Example Street','Unnamed')]:
            with self.assertRaises(ValueError):parse(s)
        with self.assertRaises(ValueError):detail(dict(parse()[0][0],asking='$700,000'),listing(),NOW)
    def test_under_contract(self):
        for label in ['Under contract','UNDER OFFER','Sold','Withdrawn','Off-market']:
            self.assertFalse(parse(sample.replace('Offers Over',label))[0])
    def test_sold(self):
        self.assertNotIn('asking',parse(sample,'sold')[0][0])
    def test_weekend(self):
        self.assertEqual(days(NOW),['2027-01-02','2027-01-03'])
        self.assertEqual(days(NOW+timedelta(days=5)),days(NOW))
        self.assertEqual(days(NOW+timedelta(days=6)),['2027-01-09','2027-01-10'])
    def test_times(self):
        a='<div class="listing-details__open-item">Saturday 2nd January 2027 11:30 am – 12:00 pm</div>'
        self.assertEqual(sessions(listing(a+a),NOW),[('2027-01-02','11:30','12:00')])
        self.assertEqual(sessions(listing(a),datetime(2027,1,2,12,tzinfo=BNE)),[])
        for v in [a.replace('Saturday','Monday'),a.replace('12:00 pm','11:10 am'),a.replace('12:00 pm','TBA'),a+a.replace('12:00 pm','12:30 pm'),'TBA']:
            with self.assertRaises(ValueError):sessions(listing(v),NOW)
    def test_data_only(self):
        s='const PHOTOS={"1":"example.webp"};const OTHER=1;'
        self.assertTrue(edit(s,'PHOTOS',{}).endswith(';const OTHER=1;'))
        self.assertNotIn('<',js('</script>'))
    def test_no_publication_on_failure(self):
        with patch('offices.crawl',side_effect=ValueError('office failed')):
            with self.assertRaises(ValueError):collect(NOW)
    def test_syndication(self):
        def office(o,now):
            r=detail(parse()[0][0],listing(),NOW)
            return [dict(r,office=OFFICES[o],agents=[o])],[dict(r,source='sold')]
        with patch('offices.crawl',side_effect=office):
            data=collect(NOW)
            self.assertEqual(len(data['active']),1)
            self.assertEqual(set(data['active'][0]['agents']),set(OFFICES))
            self.assertEqual(len(data['sold']),0)
        def conflict(o,now):
            active,sold=office(o,now)
            if o=='ngubooval':active[0]['asking']='Offers over $890,000'
            return active,sold
        with patch('offices.crawl',side_effect=conflict):
            with self.assertRaises(ValueError):collect(NOW)
    def test_month_first(self):
        self.assertEqual(sessions(listing('Open home: January 2, 2027 10:00 am - 10:30 am'),NOW),[('2027-01-02','10:00','10:30')])
        self.assertEqual(sessions(listing('Open home: December 19, 2026 12:10 pm - 12:40 pm'),NOW),[])
    def test_inventory(self):
        cwd=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                Path('index.html').write_text('const P=[];')
                def items(o):
                    i=list(OFFICES).index(o)
                    row=dict(parse()[0][0],street=str(i+1)+' Example Road',url='https://'+o+'.com.au/listing/mock/')
                    sold=dict(row,street=str(i+100)+' Example Road',source='sold',url=row['url']+'past/')
                    sold.pop('asking')
                    return [row,sold]
                with patch('offices.inventory',side_effect=items):cards(NOW)
                output=Path('office-properties.json').read_text()
                self.assertEqual(len(json.loads(output)['entries']),10)
                with patch('offices.inventory',side_effect=ValueError('test outage')):
                    with self.assertRaises(ValueError):cards(NOW)
                self.assertEqual(Path('office-properties.json').read_text(),output)
            finally:os.chdir(cwd)
    def test_render(self):
        cwd=Path.cwd()
        with tempfile.TemporaryDirectory() as tmp:
            os.chdir(tmp)
            try:
                Path('guide').mkdir()
                Path('guide/data.js').write_text('window.GUIDE='+js(dict(offices=list(OFFICES.values()),properties=[],pdf='expired.pdf'))+';')
                for n in ['home',*AGENTS]:
                    path=Path('index.html') if n=='home' else Path(n,'index.html')
                    path.parent.mkdir(exist_ok=True)
                    script='<script>\nconst P=[];\nconst PHOTOS={};\nconst MEDIA={};\nconst INS=[];\nconst OH_DAYS=[];\n'
                    script+=('const LEIGH=new Set([]);' if n=='home' else 'const '+n.upper()+'_FEED={"rows":[]};')
                    path.write_text('<html>'+script+'\n</script></html>')
                rows=[]
                for i,o in enumerate(OFFICES):
                    r=detail(parse()[0][0],listing(),NOW)
                    r.update(office=OFFICES[o],url='https://'+o+'.com.au/listing/mock/',street=str(i+1)+' Example Street',agents=[['Leigh Johnson',*AGENTS.values()][i]])
                    rows.append(r)
                data=dict(active=rows,sold=[],at=NOW.isoformat())
                update(data)
                self.assertEqual(get(Path('index.html').read_text(),'INS'),[])
                rows[0].update(slots=[('2027-01-02','11:30','12:00')],media=dict(id='12',gb='https://au-crm.cdns.rexsoftware.com/app/livestore/accounts/1/listings/12/images/',gn=['mock.jpg']))
                Path('photos').mkdir()
                Image.new('RGB',(640,480)).save('photos/mock.webp')
                with patch('publish_data.local_picture',return_value='mock.webp'):update(data)
                for path in Path().glob('**/index.html'):self.assertEqual(len(get(path.read_text(),'INS')),1)
                self.assertTrue(Path('guide/media/12/thumb.webp').is_file())
                self.assertNotIn('expired.pdf',Path('guide/data.js').read_text())
                raw=Path('office-properties.json').read_text()
                self.assertNotIn('agents',raw)
                self.assertNotIn('sessions',raw)
                self.assertNotIn('Leigh',raw)
                old=Path('index.html').read_text()
                data['active'].pop()
                with self.assertRaises(ValueError):update(data)
                self.assertEqual(Path('index.html').read_text(),old)
            finally:os.chdir(cwd)
if __name__=='__main__':unittest.main()
