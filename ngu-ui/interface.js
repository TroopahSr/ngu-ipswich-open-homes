/* Lucide icons
ISC License

Copyright (c) 2026 Lucide Icons and Contributors

Permission to use, copy, modify, and/or distribute this software for any
purpose with or without fee is hereby granted, provided that the above
copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

---

The following Lucide icons are derived from the Feather project:

airplay, alert-circle, alert-octagon, alert-triangle, aperture, arrow-down-circle, arrow-down-left, arrow-down-right, arrow-down, arrow-left-circle, arrow-left, arrow-right-circle, arrow-right, arrow-up-circle, arrow-up-left, arrow-up-right, arrow-up, at-sign, calendar, cast, check, chevron-down, chevron-left, chevron-right, chevron-up, chevrons-down, chevrons-left, chevrons-right, chevrons-up, circle, clipboard, clock, code, columns, command, compass, corner-down-left, corner-down-right, corner-left-down, corner-left-up, corner-right-down, corner-right-up, corner-up-left, corner-up-right, crosshair, database, divide-circle, divide-square, dollar-sign, download, external-link, feather, frown, hash, headphones, help-circle, info, italic, key, layout, life-buoy, link-2, link, loader, lock, log-in, log-out, maximize, meh, minimize, minimize-2, minus-circle, minus-square, minus, monitor, moon, more-horizontal, more-vertical, move, music, navigation-2, navigation, octagon, pause-circle, percent, plus-circle, plus-square, plus, power, radio, rss, search, server, share, shopping-bag, sidebar, smartphone, smile, square, table-2, tablet, target, terminal, trash-2, trash, triangle, tv, type, upload, x-circle, x-octagon, x-square, x, zoom-in, zoom-out

The MIT License (MIT) (for the icons listed above)

Copyright (c) 2013-present Cole Bemis

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
*/

/* NGU Real Estate · Shared screen presentation. The existing pages own listings, enquiries and detail views. */
;(()=>{
 'use strict'
 const q=(s,p=document)=>p.querySelector(s)
 const many=(s,p=document)=>[...p.querySelectorAll(s)]
 const node=(tag,cls,content)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(content!=null)el.textContent=content;return el}
 const link=(to,text,cls='ngu-link')=>{const el=node('a',cls,text);el.href=to;return el}
 const action=(cls,txt,fn)=>{const el=node('button',cls,txt);el.type='button';el.addEventListener('click',fn);return el}
 const art={"House":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M15 21v-8a1 1 0 0 0-1-1h-4a1 1 0 0 0-1 1v8\"></path><path d=\"M3 10a2 2 0 0 1 .709-1.528l7-6a2 2 0 0 1 2.582 0l7 6A2 2 0 0 1 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z\"></path></svg>","Search":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m21 21-4.34-4.34\"></path><circle cx=\"11\" cy=\"11\" r=\"8\"></circle></svg>","CalendarDays":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M8 2v3\"></path><path d=\"M16 2v3\"></path><rect x=\"3\" y=\"3\" width=\"18\" height=\"18\" rx=\"2\"></rect><path d=\"M3 9h18\"></path><path d=\"M8 13h.01\"></path><path d=\"M12 13h.01\"></path><path d=\"M16 13h.01\"></path><path d=\"M8 17h.01\"></path><path d=\"M12 17h.01\"></path><path d=\"M16 17h.01\"></path></svg>","Tag":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M12.586 2.586A2 2 0 0 0 11.172 2H4a2 2 0 0 0-2 2v7.172a2 2 0 0 0 .586 1.414l8.704 8.704a2.426 2.426 0 0 0 3.42 0l6.58-6.58a2.426 2.426 0 0 0 0-3.42z\"></path><circle cx=\"7.5\" cy=\"7.5\" r=\".5\" fill=\"currentColor\"></circle></svg>","ClipboardList":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><rect width=\"8\" height=\"4\" x=\"8\" y=\"2\" rx=\"1\" ry=\"1\"></rect><path d=\"M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2\"></path><path d=\"M12 11h4\"></path><path d=\"M12 16h4\"></path><path d=\"M8 11h.01\"></path><path d=\"M8 16h.01\"></path></svg>","Phone":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M13.832 16.568a1 1 0 0 0 1.213-.303l.355-.465A2 2 0 0 1 17 15h3a2 2 0 0 1 2 2v3a2 2 0 0 1-2 2A18 18 0 0 1 2 4a2 2 0 0 1 2-2h3a2 2 0 0 1 2 2v3a2 2 0 0 1-.8 1.6l-.468.351a1 1 0 0 0-.292 1.233 14 14 0 0 0 6.392 6.384\"></path></svg>","ChevronDown":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m6 9 6 6 6-6\"></path></svg>","ChevronRight":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m9 18 6-6-6-6\"></path></svg>","Clock3":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"12\" r=\"10\"></circle><path d=\"M12 6v6h4\"></path></svg>","SlidersHorizontal":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"M10 5H3\"></path><path d=\"M12 19H3\"></path><path d=\"M14 3v4\"></path><path d=\"M16 17v4\"></path><path d=\"M21 12h-9\"></path><path d=\"M21 19h-5\"></path><path d=\"M21 5h-7\"></path><path d=\"M8 10v4\"></path><path d=\"M8 12H3\"></path></svg>","ArrowDownUp":"<svg xmlns=\"http://www.w3.org/2000/svg\" width=\"20\" height=\"20\" viewBox=\"0 0 24 24\" fill=\"none\" stroke=\"currentColor\" stroke-width=\"1.75\" stroke-linecap=\"round\" stroke-linejoin=\"round\" aria-hidden=\"true\"><path d=\"m3 16 4 4 4-4\"></path><path d=\"M7 20V4\"></path><path d=\"m21 8-4-4-4 4\"></path><path d=\"M17 4v16\"></path></svg>"}
 const icon=k=>{const el=node('span','ngu-symbol');el.setAttribute('aria-hidden','true');el.innerHTML=art[k];return el}
 const nav=[['home','Home','House'],['for-sale','For sale','Search'],['open-homes','Open homes','CalendarDays'],['sold','Sold','Tag'],['buyer-brief','Buyer brief','ClipboardList']]
 const kind=document.documentElement.dataset.ngu
 const mobileNav=()=>{const bar=node('nav','ngu-tabs');bar.setAttribute('aria-label','Main on mobile')
  for(const [url,txt,img] of nav.slice(0,4)){const a=link('../#'+url,txt,'ngu-tab');a.prepend(icon(img));if(url==='open-homes')a.setAttribute('aria-current','page');bar.append(a)}
  return bar
 }
 function header(){
  const top=node('header','ngu-top'),inside=node('div','ngu-shell'),brand=link('../#home','','ngu-brand')
  const logo=node('img');logo.src='../guide/assets/ngu-logo-black.png';logo.alt='NGU Real Estate';logo.width=60;logo.height=29
  brand.append(logo,node('b','','Leigh Johnson'))
  const desktop=node('nav','ngu-main');desktop.setAttribute('aria-label','Main')
  for(const [url,txt] of nav){const a=link('../#'+url,txt,'ngu-menu');if(url==='open-homes')a.setAttribute('aria-current','page');desktop.append(a)}
  const call=link('tel:0422852439','','ngu-phone');call.setAttribute('aria-label','Call Leigh on 0422 852 439')
  call.append(icon('Phone'),node('span','ngu-short','Contact'),node('span','ngu-long','0422 852 439'))
  inside.append(brand,desktop,call);top.append(inside);const old=q('.masthead')
  if(old)old.replaceWith(top);else document.body.prepend(top)
  document.body.append(mobileNav())
 }
 function replacePicture(el,ref,id){
  if(!ref||String(id)!=='5346691'||!el)return
  const backup=el.getAttribute('src'),alternate=el.getAttribute('data-alternate')
  el.removeAttribute('srcset')
  el.addEventListener('error',()=>{if(backup)el.src=backup;else if(alternate)el.src=alternate},{once:true})
  el.src=ref
 }
 function formGroup(form,fields,container){
  const items=fields.map(s=>q(s,form)).filter(Boolean)
  if(!items.length)return
  const d=node('details','ngu-optional'),summary=node('summary',null,'More details')
  summary.append(node('span','','Optional'),icon('ChevronDown'));d.append(summary)
  for(const entry of items)d.append(entry)
  form.insertBefore(d,container)
  const revealInvalid=()=>{if(!d.open&&q('[aria-invalid=true]',d))d.open=true}
  d.addEventListener('invalid',()=>{d.open=true},true)
  new MutationObserver(revealInvalid).observe(d,{attributes:true,subtree:true,attributeFilter:['aria-invalid']})
  form.addEventListener('submit',()=>{
   if(many('input,select,textarea',d).some(el=>typeof fieldBad==='function'&&fieldBad(el)))d.open=true
  },true)
 }
 function makeNav(){
  const top=q('header.top .nav'),desktop=q('.tabs',top),right=q('.nav-r',top),originalTel=q('a[href^="tel:"]',desktop)
  if(!originalTel||!right)return
  const home=link('#home','Home','ngu-menu');home.dataset.v='home'
  desktop.prepend(home)
  function active(){if(!q('#v-home').hidden)home.setAttribute('aria-current','page');else home.removeAttribute('aria-current')}
  active();window.addEventListener('hashchange',active)
  const tel=originalTel.textContent.trim()
  const direct=originalTel.getAttribute('href')
  const button=action('ngu-phone','',e=>typeof openCall==='function'?openCall(e.currentTarget):location.assign(direct))
  button.setAttribute('aria-label','Contact Leigh on '+tel)
  button.append(icon('Phone'),node('span','ngu-short','Contact'),node('span','ngu-long',tel))
  originalTel.remove();right.replaceChildren(button)
  const bar=q('nav.tabbar')
  q('.call-tab',bar)?.remove()
  for(const [url,,sym] of nav){const a=q('[data-v="'+url+'"]',bar);if(a){q('svg',a)?.remove();a.prepend(icon(sym))}}
  bar.classList.add('ngu-tabs');desktop.classList.add('ngu-main');q('.top').classList.add('ngu-top')
  top.classList.add('ngu-shell');q('.brand',top).classList.add('ngu-brand')
 }
 function feature(){
  const wrap=q('.hero .wrap'),portrait=q('.stage img',wrap),reviews=q('.proof a[href="#reviews"]',wrap)
  if(!wrap||!portrait||!reviews||typeof P==='undefined'||typeof INSP==='undefined')return
  const intro=node('div','ngu-intro')
  const ctas=node('div','ngu-ctas')
  ctas.append(link('#price-update','Get my price update','ngu-main-action'),link('#for-sale','Browse homes'))
  reviews.className='ngu-proof';portrait.alt='Leigh Johnson'
  const face=node('span','ngu-face');face.append(portrait);reviews.prepend(face)
  intro.append(node('h1','','Selling in Ipswich?'),node('p','lead','Get a free price update based on your home and recent sales nearby.'),ctas,reviews)
  const slot=node('div','ngu-feature')
  wrap.replaceChildren(intro,slot);wrap.classList.add('ngu-hero')
  const byId=new Map(P.map(p=>[String(p[0]),p]))
  const available=p=>p&&p[1]&&!/\boff[\s-]?market\b|under contract|\bsold\b/i.test(p[3])&&typeof PHOTOS!=='undefined'&&PHOTOS[p[0]]
  const mine=P.filter(p=>available(p)&&typeof LEIGH!=='undefined'&&LEIGH.has(p[1]))
  const at=(d,t)=>Date.parse(d+'T'+t+':00+10:00')
  let timer=0,previous=''
  function refresh(){
   clearTimeout(timer)
   const now=Date.now()
   const upcoming=INSP.filter(i=>available(byId.get(String(i.n)))&&at(i.d,i.e)>now&&at(i.d,i.s)<at(i.d,i.e)).sort((a,b)=>at(a.d,a.s)-at(b.d,b.s))
   const next=upcoming[0]
   const live=!!next&&at(next.d,next.s)<=now
   if(next){const boundary=at(next.d,live?next.e:next.s);timer=setTimeout(refresh,Math.max(250,Math.min(boundary-now+80,2147483600)))}
   const p=next?byId.get(String(next.n)):mine[0]||P.find(available)
   const state=p?[p[0],next?.d,next?.s,live].join(':'):'none'
   if(state===previous)return
   previous=state
   if(!p){slot.hidden=true;wrap.classList.add('ngu-no-photo');return}
   slot.hidden=false;wrap.classList.remove('ngu-no-photo')
   const ctl=action('ngu-next','',()=>{})
   if(next)ctl.dataset.open=[next.d,next.s,next.n].join('|')
   else ctl.dataset.listing=p[0]
   const label=live?'Open now':next?'Next open home':'For sale'
   const mark=node('span','ngu-mark',label);mark.prepend(icon(next?'CalendarDays':'House'))
   const visual=node('span','ngu-cover')
   const img=node('img');img.alt='';img.decoding='async';img.fetchPriority='high'
   img.src=PHOTO_BASE+PHOTOS[p[0]]
   const info=typeof mediaOf==='function'?mediaOf(p[0]):null
   if(info&&String(info.id)==='5346691'&&p[1]==='12 Cushing Street')replacePicture(img,'ngu-ui/5346691-front.jpg',info.id)
   img.addEventListener('error',()=>{if(img.getAttribute('src')===PHOTO_BASE+PHOTOS[p[0]]&&img.complete&&!img.naturalWidth){visual.classList.add('ngu-fallback');img.remove();visual.append(node('span','',p[2]))}})
   visual.append(img,mark)
   const caption=node('span','ngu-caption'),address=node('strong','',p[1]+', '+p[2])
   const when=next?new Intl.DateTimeFormat('en-AU',{weekday:'short',day:'numeric',month:'short',timeZone:'Australia/Brisbane'}).format(new Date(at(next.d,next.s))).replace(',','')+' · '+range(next.s,next.e).replace(/\s*–\s*/,'–'):'View property'
   caption.append(address,node('span','ngu-time',when),icon('ChevronRight'));ctl.append(visual,caption)
   slot.replaceChildren(ctl)
  }
  refresh()
  window.addEventListener('pageshow',refresh)
  document.addEventListener('visibilitychange',()=>{if(!document.hidden)refresh()})
  const tiles=q('#v-home .tiles')
  if(tiles&&mine.length&&typeof listingCard==='function'){
   const section=tiles.closest('section'),row=node('div','ngu-title-row'),grid=node('div','grid3 ngu-featured')
   row.append(node('h2','h2','Leigh’s listings'),link('#for-sale','View all homes'))
   const chosen=[17,55,11].map(id=>mine.find(r=>r[0]===id)).filter(Boolean)
   const display=[...new Set([...chosen,...mine])].slice(0,3)
   grid.innerHTML=display.map(p=>listingCard(p)).join('')
   const seller=q('[data-mine]',tiles)
   const under=node('div','ngu-under')
   if(seller){seller.className='ngu-link';seller.textContent='All of Leigh’s listings';under.append(seller)}
   under.append(link('#buyer-brief','Share your buyer brief','ngu-soft-action'))
   tiles.replaceChildren(row,grid,under);tiles.className='wrap ngu-feature-block'
   section.className='sec ngu-section'
   if(typeof hydrateCardPhotos==='function')hydrateCardPhotos(grid)
   if(typeof revealAll==='function')revealAll(grid)
  }else if(tiles)tiles.closest('section').hidden=true
  const strip=q('#home-sold')
  if(strip){
   const parent=strip.parentElement
   const head=q('h2',parent)
   if(head)head.textContent='Sold by Leigh'
   q(':scope > p.lead',parent)?.remove()
   const row=node('div','ngu-title-row')
   if(head){row.append(head,link('#sold','All sales'));strip.before(row)}
   strip.classList.add('ngu-recent');parent.classList.add('ngu-feature-block')
   q(':scope > .contact',parent)?.remove()
  }
 }
 function improveForms(){
  const pu=q('#pu'),bb=q('#bb')
  if(pu){
   const title=q('#v-price-update .page-head')
   q('h1',title).textContent='What’s your home worth?'
   q('p.lead',title).textContent='I’ll compare your home with recent sales nearby and give you a free price update.'
   const redundant=q(':scope>.note:not([id])',pu);if(redundant)redundant.remove()
   q('#pu-addr').placeholder='Street and suburb'
   formGroup(pu,['label[for="pu-email"]','div.two:has(#pu-type)','label[for="pu-notes"]'],q('.contact',pu))
   const send=q('button[value="email"]',pu)
   if(send)send.textContent='Request my price update'
  }
  if(bb){
   const title=q('#v-buyer-brief .page-head')
   q('h1',title).textContent='What are you looking for?'
   q('p.lead',title).textContent='Tell me what matters most so I can flag homes that fit.'
   const areas=q('label[for="bb-areas"]',bb),budget=q('.two:has(#bb-budget)',bb)
   if(areas&&budget)bb.prepend(areas,budget)
   formGroup(bb,['label[for="bb-email"]','fieldset','label[for="bb-sell"]','label[for="bb-must"]'],q('.contact',bb))
   const send=q('button[value="email"]',bb)
   if(send)send.textContent='Share my buyer brief'
  }
 }
 function browse(){
  const title=(id,label,url,name)=>{
    const head=q('#v-'+id+' .page-head')
    const h=q('h1',head)
    if(!h.id)h.textContent=label
    head.classList.add('ngu-title-row');head.append(link(url,name))
    if(id!=='open-homes')q('p.lead',head)?.remove()
  }
  title('for-sale','Homes for sale','#buyer-brief','Buyer brief')
  title('sold','Recently sold','#price-update','Price update')
  title('open-homes','Open homes','guide/','Daily guide')
  const tools=q('#v-for-sale .tools'),filters=q('#fs-toggle')
  if(tools&&filters){
    q('#fs-q').placeholder='Search street or suburb'
    const search=node('div','ngu-search')
    search.append(icon('Search'),q('#fs-q'))
    const sort=q('#fs-sort'),count=q('#fs-count')
    const meta=node('div','ngu-meta'),label=node('div','ngu-sort')
    label.append(icon('ArrowDownUp'),sort)
    count.replaceWith(meta);meta.append(count,label)
    filters.firstChild.textContent='Filters';filters.prepend(icon('SlidersHorizontal'))
    tools.prepend(search)
  }
  const target=q('#oh-list'),heading=q('#oh-h1')
  const sub=q('#v-open-homes .page-head .lead')
  if(sub){sub.textContent='Times may differ or be removed.';target.after(sub);sub.className='ngu-warning'}
  function sync(){
   const days=many('#v-open-homes .days button')
   if(days.length>1)q('#v-open-homes .oh-tools').hidden=false
   const cards=many('.oc[data-open]',target)
   const date=cards[0]?.dataset.open?.split('|')[0]
   if(date&&/^\d{4}-\d{2}-\d{2}$/.test(date)){
    heading.replaceChildren('Open homes',node('span','ngu-day',new Intl.DateTimeFormat('en-AU',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'Australia/Brisbane'}).format(new Date(date+'T12:00:00+10:00')).replace(',','')))
   }else if(!cards.length&&heading.textContent==='Open homes.')heading.textContent='Open homes'
   if(cards.length===1){
    const card=cards[0],id=card.dataset.open.split('|')[2]
    const p=typeof byNo!=='undefined'&&byNo[id]
    const m=typeof mediaOf==='function'?mediaOf(id):null
    const grid=card.closest('.grid3')
    if(!grid||!p||q('.ngu-visit',grid))return
    grid.classList.add('ngu-single')
    const buttons=node('div','ngu-visit')
    buttons.append(action('ngu-main-action','View property',()=>card.click()))
    if(m?.plan&&typeof openPlan==='function')buttons.append(action('ngu-soft-action','Floor plan',()=>openPlan(p,m.plan)))
    grid.append(buttons)
   }
   for(const el of many('.open-time',target)){
    const n=el.firstChild
    if(n?.nodeType===3&&n.textContent.includes(' · ')){n.textContent=n.textContent.split(' · ').pop().replace(/\s*–\s*/,'–');el.prepend(icon('Clock3'))}
   }
  }
  if(target){sync();new MutationObserver(sync).observe(target,{childList:true})}
 }
 function guide(){
  header()
  const list=q('#openList')
  if(!list)return
  const meta=node('div','ngu-guide-meta')
  const h=q('#pageTitle');if(h)h.textContent='Ipswich open homes'
  for(const el of [q('.notice'),q('#lastUpdated')])if(el)meta.append(el)
  list.after(meta)
  const links=node('div','ngu-footlinks')
  links.append(link('../feedback/','Leave feedback'),link('../#for-sale','All homes for sale'));meta.after(links)
  function sync(){
   const rows=many('.row',list),tabs=many('#dayFilters [data-day]')
   const one=tabs.length===1&&rows.length>0
   document.documentElement.classList.toggle('ngu-one-day',one)
   list.classList.toggle('ngu-one-open',rows.length===1)
   for(const row of rows){
    if(q('.ngu-visit',row))continue
    const btn=q('.row-btn',row),time=q('.time',row)
    if(!btn)continue
    if(time&&time.textContent.includes(' · ')){time.textContent=time.textContent.split(' · ').pop().replace(/\s*–\s*/,'–');time.prepend(icon('Clock3'))}
    const listing=(window.GUIDE?.properties||[]).find(x=>String(x.id)===row.dataset.id)
    if(listing?.streetAddress==='12 Cushing Street')replacePicture(q('img.thumb',row),'../ngu-ui/5346691-front.jpg',listing.id)
    const thumb=q('img.thumb',row)
    if(thumb){
     const recover=()=>{
      if(thumb.complete&&!thumb.naturalWidth&&thumb.isConnected){
       const ph=thumb.parentElement
       ph.classList.add('ngu-no-image')
       const alt=node('span','',listing?.suburb||'Open home')
       alt.setAttribute('aria-hidden','true')
       thumb.replaceWith(alt)
      }
     }
     thumb.addEventListener('error',recover)
     recover()
    }
    const actions=node('div','ngu-visit'),view=action('ngu-main-action','View property',()=>{
      btn.click()
      if(btn.getAttribute('aria-expanded')==='true'){
        const detail=q('#detail');if(detail){detail.tabIndex=-1;detail.focus({preventScroll:true});detail.scrollIntoView({block:'start',behavior:'instant'})}
      }
    })
    view.setAttribute('aria-controls','detail')
    function label(){
       const isOpen=btn.getAttribute('aria-expanded')==='true'
       view.textContent=isOpen?'Hide details':'View property';view.setAttribute('aria-expanded',String(isOpen))
    }
    new MutationObserver(label).observe(btn,{attributes:true,attributeFilter:['aria-expanded']});label()
    actions.append(view)
    if(listing?.media?.plans?.length)actions.append(action('ngu-soft-action','Floor plan',()=>{
      if(btn.getAttribute('aria-expanded')!=='true'){
       const y=window.scrollY
       btn.click()
       window.scrollTo({top:y,behavior:'instant'})
      }
      const ctl=q('#detail .open-plan')
      if(ctl)ctl.click()
      else q('#detail')?.scrollIntoView({block:'start'})
    }))
    row.append(actions)
   }
  }
  sync();new MutationObserver(sync).observe(list,{childList:true})
 }
 function feedback(){
  header()
  const form=q('#feedback'),select=q('#property'),message=q('#status')
  if(form&&select&&message){
   const adjust=()=>{
    if(form.hidden||select.value!=='other'||select.options.length!==2)return
    select.hidden=true
    const label=q('label[for=property]')
    if(label)label.hidden=true
    message.hidden=true
    const text=q('label[for=other]')?.firstChild
    if(text?.nodeType===3)text.textContent='Which home did you visit? '
   }
   new MutationObserver(adjust).observe(form,{attributes:true,attributeFilter:['hidden']})
   adjust()
  }
  const h=q('main h1'),p=q('main .intro')
  if(h)h.textContent='How was the open home?'
  if(p)p.textContent='Your feedback helps the owner understand what buyers think.'
 }
 if(kind==='home'){
  makeNav();feature();browse();improveForms()
 }else if(kind==='guide')guide()
 else if(kind==='feedback')feedback()
})()
