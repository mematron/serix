"""Browser-native DOMParser codec test isolated from the Canvas UI.
This test is supplemental, not a substitute for test_browser.py.
"""
import base64,hashlib,json,os,random
from pathlib import Path
from playwright.sync_api import sync_playwright
from morphology import fold,LIMIT
from test_morphology import shuffle_geometry,unchecked_packet
R=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH'),args=['--no-sandbox','--disable-dev-shm-usage'])
 q=b.new_page();q.goto('data:text/html,<html><body>Codec test</body></html>')
 code='const CAT='+ (R/'catalog.json').read_text()+';\n'+(R/'engine.js').read_text()
 # Add production codec code to a non-rendering document, then test the native XML parser.
 q.add_script_tag(content=code)
 cases=[b'cat',b'ice cream',b'\r\n\0',b'\xef\xbb\xbfBOM','日本語 English 😀'.encode(),b'a'*LIMIT,('😀'*(LIMIT//4)).encode()]
 r=random.Random(1515)
 for _ in range(200):
    cases.append(''.join(chr(r.choice([r.randrange(128),r.randrange(0xE000,0x110000)])) for _ in range(r.randrange(1,25))).encode())
 for i,data in enumerate(cases):
    result=q.evaluate("""(hex)=>{const a=Uint8Array.from(hex.match(/../g),v=>parseInt(v,16));const s=fold(a),r=unfold(s);return [s,Array.from(r)]}""",data.hex())
    assert result[0]==fold(data) and bytes(result[1])==data,i
    if i<7:print(f'Native DOM case {i+1}: {len(data)} bytes exact',flush=True)
 assert q.evaluate("(s)=>dec.decode(unfold(s))",shuffle_geometry(fold(b'cat')))=='cat'
 s=fold(b'cat')
 for invalid in [s[:-8],s.replace('href="#','href="https://example.org/#',1),s.replace('</svg>','<script/></svg>'),unchecked_packet(b'cat'+b'\0'*4),(R/'legacy-1.4/examples/cat.svg').read_text()]:
    assert q.evaluate("(s)=>{try{unfold(s);return false}catch{return true}}",invalid)
 print(f'{len(cases)} native DOMParser cross-engine cases, renamed/reordered and five invalid inputs passed.',flush=True);b.close()
