import sys, time, json, random, os, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from morphology import fold,unfold,LIMIT,NS,TAG
from test_morphology import shuffle_geometry
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'])
 errors=[]
 page=b.new_page(viewport={'width':1280,'height':900})
 page.on('pageerror',lambda e:errors.append(str(e)))
 url=(ROOT/'index.html').resolve().as_uri()
 page.goto(url)
 cases=['cat','ice cream',' \t\n ','日本語と English 🌊\nCafé e\u0301 👩🏿‍🚀 العربية שלום','\ufeffBOM\n<script>&','A sentence with punctuation.\n'*100,'x'*LIMIT,'😀'*(LIMIT//4)]
 for i,t in enumerate(cases):
  page.fill('#src',t)
  page.wait_for_function("!document.querySelector('#save').disabled",timeout=90000)
  page.click('#unfold',timeout=90000)
  assert page.input_value('#out')==t,(i,page.inner_text('#status'))
  with page.expect_download(timeout=90000) as d: page.click('#save',timeout=90000)
  path=Path(tmp)/('morph-'+str(i)+'.svg');d.value.save_as(path)
  assert unfold(path.read_bytes())==t.encode()
  assert path.read_text()==fold(t.encode()),i
  q=b.new_page(viewport={'width':390,'height':844});q.on('pageerror',lambda e:errors.append(str(e)));q.goto(url)
  q.set_input_files('#file',path,timeout=90000)
  q.wait_for_function("document.querySelector('#status').textContent.includes('Glyph decoded')",timeout=90000)
  assert q.input_value('#out')==t
  assert q.evaluate("document.documentElement.scrollWidth<=innerWidth")
  q.close()
  print(f'Browser UI export/import {i+1}: {len(t.encode())} bytes, exact Python match',flush=True)
 psvg=shuffle_geometry(fold(b'cat'))
 assert page.evaluate('(s)=>dec.decode(unfold(s))',psvg)=='cat'
 print('Browser decodes renamed IDs and reversed child order.',flush=True)
 assert page.evaluate("()=>{const x=fold(enc.encode('cat')).replace('</svg>','<script/></svg>');try{unfold(x);return false}catch{return true}}")
 # Check UTF-8 and output preservation in browser from Python-authored imported SVG (CR/LF and NUL).
 q=b.new_page();q.goto(url);raw=b'A\r\nB\rC\x00'
 q.set_input_files('#file',{'name':'line-endings.svg','mimeType':'image/svg+xml','buffer':fold(raw).encode()})
 q.wait_for_function("document.querySelector('#status').textContent.includes('Glyph decoded')")
 with q.expect_download() as dl:q.click('#saveText')
 assert Path(dl.value.path()).read_bytes()==raw
 q.close()
 page.fill('#src','x'*(LIMIT+1));page.wait_for_timeout(300);assert page.is_disabled('#save')
 page.fill('#src','cat');page.wait_for_function("!document.querySelector('#save').disabled")
 page.click('#left');page.click('#left');page.click('#left');assert '0x63' in page.inner_text('#position')
 page.click('#root');assert 'Bytes 1–7' in page.inner_text('#position')
 # Compare deterministic generated files across engines on seeded strings.
 r=random.Random(1515);cases=[''.join(chr(r.choice([r.randrange(128),r.randrange(0xE000,0x110000)])) for _ in range(r.randrange(1,25))) for _ in range(200)]
 for s in cases:
  f=page.evaluate('(t)=>fold(enc.encode(t))',s)
  assert f==fold(s.encode()) and page.evaluate('(s)=>dec.decode(unfold(s))',f)==s
 print('200 cross-engine seeded cases passed; branch navigation, over-limit and altered SVG rejection passed; recovered byte download (CR/LF/NUL) passed.',flush=True)
 assert not errors,errors
 b.close()
