"""Collect Nikon global mirrorless product-page metrics. Python 3.10+.
Install: python -m pip install playwright
         python -m playwright install chromium
Run:     python nikon_page_metrics.py
Outputs: nikon_metrics/pages.csv, sections.csv, raw HTML and full-page screenshots.
"""
import csv
import re
import time
from pathlib import Path
from datetime import datetime, timezone
from playwright.sync_api import sync_playwright

ROOT = 'https://imaging.nikon.com/imaging/lineup/mirrorless/'
MODELS = {'Z9':'z_9','Z8':'z_8','Z7II':'z_7_2','Z7':'z_7', 'Z6III':'z6_3','Z6II':'z_6_2','Z6':'z_6','Z5IIC':'z5_2c','Z5II':'z5_2','Z5':'z_5','Zf':'z_f','Z70':'z_70','Z50II':'z50_2','Z50':'z_50','Z30':'z_30','Zfc':'z_fc'}
OUT = Path('nikon_metrics')
# Ranges use the same semantic boundaries in each page; fail rather than silently
# include navigation if Nikon changes its template. Heights use document coordinates.
MEASURE = r'''() => {
 const headings = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')];
 const norm = s => s.replace(/\s+/g,' ').trim();
 const after = (a,b) => !!(a.compareDocumentPosition(b)&Node.DOCUMENT_POSITION_FOLLOWING);
 const overview = headings.find(e=>norm(e.textContent).toLowerCase()==='overview');
 const title = headings.filter(e=>e.tagName==='H1' && overview && after(e,overview)).at(-1);
 const specs = headings.find(e=>norm(e.textContent).toLowerCase()==='specifications' && overview && after(overview,e));
 const end = headings.find(e=>norm(e.textContent).toLowerCase()==='mirrorless cameras' && specs && after(specs,e));
 if(!title || !overview || !specs || !end) throw Error('Product section boundaries not found');
 const y = e=>e.getBoundingClientRect().top+window.scrollY;
 const stats = (a,b)=>{
  const range = document.createRange();range.setStartBefore(a);range.setEndBefore(b);
  const div=document.createElement('div');div.append(range.cloneContents());
  div.querySelectorAll('script,style,noscript,template').forEach(e=>e.remove());
  const els=[...document.querySelectorAll('body *')].filter(e=>range.intersectsNode(e) && (e===a || after(a,e)) && after(e,b));
  div.querySelectorAll('h1,h2,h3,h4,h5,h6,p,li,td,th,br,dt,dd,div').forEach(e=>e.append(document.createTextNode(' ')));
  const txt=norm(div.textContent); // DOM text, includes any hidden text; excludes alt attributes
  const words=txt.match(/[A-Za-z]+(?:['’\u2010-][A-Za-z]+)*/g)||[];
  const nums=txt.match(/\d+(?:[.,]\d+)*/g)||[];
  const imgs=els.filter(e=>e.tagName==='IMG');
  const imgArea=imgs.reduce((sum,e)=>{const r=e.getBoundingClientRect();return sum+r.width*r.height},0);
  const count=s=>div.querySelectorAll(s).length;
  return {characters:txt.length,english_word_tokens:words.length,numeric_tokens:nums.length,headings:count('h1,h2,h3,h4,h5,h6'),list_items:count('li'),tables:count('table'),table_rows:count('tr'),table_cells:count('td,th'),images:imgs.length,unique_image_urls:new Set(imgs.map(e=>e.currentSrc||e.src).filter(Boolean)).size,image_box_area_px2:Math.round(imgArea),links:count('a[href]'),height_px:Math.round(y(b)-y(a))};
 };
 const sub=headings.filter(e=>e.tagName==='H3'&&after(specs,e)&&after(e,end));
 return {document_height_px:document.documentElement.scrollHeight, viewport_width:innerWidth, viewport_height:innerHeight, product:stats(title,end), intro:stats(title,specs), overview:stats(overview,specs), specs:stats(specs,end), sections:sub.map((e,i)=>({section:norm(e.textContent),...stats(e,sub[i+1]||end)}))};
}'''

def save_csv(path, rows):
    if not rows: return
    keys=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)

def main():
    OUT.mkdir(exist_ok=True)
    (OUT/'html').mkdir(exist_ok=True)
    (OUT/'screenshots').mkdir(exist_ok=True)
    pages, sections=[],[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        context=browser.new_context(viewport={'width':1440,'height':900},device_scale_factor=1,locale='en-US',reduced_motion='reduce')
        for model,slug in MODELS.items():
            url=f'{ROOT}{slug}/'; page=context.new_page()
            base={'model':model,'url':url,'retrieved_utc':datetime.now(timezone.utc).isoformat()}
            row=dict(base)
            try:
                resp=page.goto(url,wait_until='domcontentloaded',timeout=45000)
                if not resp or not resp.ok: raise RuntimeError(f'HTTP {resp.status if resp else "unknown"}')
                raw=resp.body(); (OUT/'html'/f'{model}.html').write_bytes(raw)
                row.update(html_body_bytes=len(raw),final_url=page.url)
                # Cookie banners may overlay content: DOM heights remain measurable.
                # Scroll gradually so lazily loaded images can acquire their sizes.
                page.evaluate('''async () => {for(let y=0;y<document.documentElement.scrollHeight;y+=800){window.scrollTo(0,y);await new Promise(r=>setTimeout(r,80))}window.scrollTo(0,0);await document.fonts.ready}''')
                page.wait_for_timeout(500)
                data=page.evaluate(MEASURE)
                for k in ('document_height_px','viewport_width','viewport_height'): row[k]=data[k]
                for prefix in ('product','intro','overview','specs'):
                    row.update({f'{prefix}_{k}':v for k,v in data[prefix].items()})
                sections.extend({**base,**s} for s in data['sections'])
                row['spec_category_count']=len(data['sections'])
                row['status']='ok'
                try: page.screenshot(path=str(OUT/'screenshots'/f'{model}.png'),full_page=True,timeout=15000)
                except Exception as ex: row['screenshot_error']=str(ex)
            except Exception as ex:
                row.update(status='error',error=str(ex))
            finally:
                pages.append(row);print(model,row['status'],flush=True);page.close()
                save_csv(OUT/'pages.csv',pages);save_csv(OUT/'sections.csv',sections)
                time.sleep(1)
        browser.close()
    print('Results:',OUT.resolve())

if __name__=='__main__': main()
