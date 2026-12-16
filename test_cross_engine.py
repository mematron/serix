"""Compare JS source with Python using Node and an XML DOM shim.
This is separate from actual Chromium UI tests (test_browser.py).
Requires Node 18+ and xml-js (npm install xml-js).
"""
import json,random,hashlib,subprocess,os
from pathlib import Path
from morphology import fold,unfold,LIMIT
from test_morphology import shuffle_geometry,unchecked_packet
ROOT=Path(__file__).resolve().parent
r=random.Random(1515)
data=[b'cat',b'ice cream',b'\r\n\x00',b'\xef\xbb\xbfBOM', '日本語 English 😀 👩🏿‍🚀'.encode(), 'e\u0301'.encode(),b'a'*LIMIT,('😀'*(LIMIT//4)).encode()]
for _ in range(200):
    data.append(''.join(chr(r.choice([r.randrange(128),r.randrange(0xE000,0x110000)])) for _ in range(r.randrange(1,48))).encode())
cases=[{'payload_hex':d.hex(),'sha256':hashlib.sha256(fold(d).encode()).hexdigest(),'length':len(d)} for d in data]
s=fold(b'cat')
payload={'cases':cases,'reordered':shuffle_geometry(s),'bad':[s[:-8],s.replace('href="#','href="https://example.org/#',1),s.replace('</svg>','<script/></svg>'),unchecked_packet(b'cat'+b'\0'*4),(ROOT/'legacy-1.4/examples/cat.svg').read_text()]}
p=subprocess.run(['node',str(ROOT/'test_cross_engine.js')],input=json.dumps(payload),text=True,check=True)
