"""Independent tests. Run python test_morphology.py from any directory."""
import random, string, sys, zlib, json
from pathlib import Path
from morphology import *
from xml.etree import ElementTree as ET
ET.register_namespace('',NS)

def shuffle_geometry(s):
    root=ET.fromstring(s)
    defs=root.find(TAG('defs'))
    ids={p.get('id'):f'renamed_{i}' for i,p in enumerate(defs)}
    for p in defs:p.set('id',ids[p.get('id')])
    for u in root.iter(TAG('use')):u.set('href','#'+ids[u.get('href')[1:]])
    for el in root.iter():
        if len(el)>1:el[:]=reversed(list(el))
    return ET.tostring(root,encoding='unicode')

def reject(s):
    try: unfold(s)
    except (ValueError,UnicodeError): return
    raise AssertionError('Malformed vector accepted')

def main():
    assert len(set(map(tuple,BYTE_MAP)))==256
    assert all(BYTE_MAP[ord(k)]==[k,0] for k in string.ascii_letters)
    # Derive map independently from the mathematical definition.
    n=0;keys=string.ascii_uppercase+string.ascii_lowercase
    for b in range(256):
        if chr(b) in keys: assert BYTE_MAP[b]==[chr(b),0]
        else:
            assert BYTE_MAP[b]==[keys[n%52],72*(1+n//52)]
            n+=1
    raw_cases=[b'cat',b'ice cream',b'  \t\n  ',b'A\r\nB\rC',b'\x00\x01\x7f',bytes(range(128)), 'Café e\u0301\n海 🌊 مرحبًا שלום 👩🏿‍🚀'.encode(),'\ufeffleading BOM'.encode(),('日本語 🐈 English\n'*1000).encode(),b'a'*LIMIT,('\U0001f600'*(LIMIT//4)).encode()]
    r=random.Random(1414)
    for _ in range(1500):
        points=[r.choice([r.randrange(0xD800),r.randrange(0xE000,0x110000),r.randrange(128)]) for _ in range(r.randrange(1,48))]
        raw_cases.append(''.join(map(chr,points)).encode())
    for data in raw_cases:
        svg=fold(data)
        assert len(svg.encode())<=MAX_SVG and unfold(svg)==data
    for data in raw_cases[:9]:assert unfold(shuffle_geometry(fold(data)))==data
    for data in [b'',b'x'*(LIMIT+1),b'\xff',b'\xc0\x80']:
        try: fold(data)
        except ValueError: continue
        raise AssertionError('Invalid payload accepted')
    s=fold(b'cat')
    # Alter one data-bearing rotation, leave CRC leaf shapes unchanged.
    root=ET.fromstring(s);u=next(root.iter(TAG('use')));u.set('transform','rotate(72)');reject(ET.tostring(root,encoding='unicode'))
    for bad in [s.replace('</svg>','<script/></svg>'),s.replace('scale(0.65 0.91)','scale(0.66 0.91)',1),s[:-8],s.replace('href="#','href="https://example.org/#',1),'<!DOCTYPE svg>'+s]:
        reject(bad)
    print(f'Python: {len(raw_cases)} round trips; 9 renamed/reordered geometry tests; 4 invalid inputs; 6 damaged or foreign geometry tests passed.')
if __name__=='__main__':main()
