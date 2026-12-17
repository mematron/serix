"""Deterministic geometry, byte, and strict decoder tests."""
import random,string,sys,zlib,json,re,math
from pathlib import Path
from morphology import *
from xml.etree import ElementTree as ET
ET.register_namespace('',NS)
def shuffle_geometry(s):
    root=ET.fromstring(s);defs=root.find(TAG('defs'))
    ids={p.get('id'):f'renamed_{i}' for i,p in enumerate(defs)}
    for p in defs:p.set('id',ids[p.get('id')])
    for u in root.iter(TAG('use')):u.set('href','#'+ids[u.get('href')[1:]])
    for el in root.iter():
        if len(el)>1:el[:]=reversed(list(el))
    return ET.tostring(root,encoding='unicode')
def reject(s):
    try:unfold(s)
    except (ValueError,UnicodeError):return
    raise AssertionError('Malformed vector accepted')
def unchecked_packet(b):
    """Produce an otherwise canonical tree with arbitrary trailing check bytes."""
    import morphology
    old=morphology.pack
    try:
        morphology.pack=lambda _:b
        return morphology.fold(b'placeholder')
    finally:morphology.pack=old
def main():
    # Independent derivation of byte mapping, complete inverse, paired states.
    keys=string.ascii_uppercase+string.ascii_lowercase
    non=[n for n in range(256) if chr(n) not in keys]
    states={}
    for b,(k,a,bit) in enumerate(BYTE_MAP):
        if chr(b) in keys:assert (k,a,bit)==(chr(b),0,keys.index(chr(b))%2)
        elif b in non[:52]:
            i=non.index(b);assert (k,a,bit)==(keys[i],0,1-i%2)
        else:
            j=non.index(b)-52;i=j//2;assert (k,a,bit)==(keys[i%52],72*(1+i//52),j%2)
        states.setdefault((k,a),set()).add(bit)
        assert REVERSE[(k,a,bit)]==b
    assert len(states)==128 and all(v=={0,1} for v in states.values())
    # Numeric transforms, not just distinct text spellings. Radius invariant.
    numeric=set()
    for t,edge in EDGES.items():
        x,y,a,s=map(float,re.findall(r'-?\d+(?:\.\d+)?',t))
        assert math.hypot(x,y)+s*2.1<=2.1 and 0<s<1 and 0<=a<360
        numeric.add((x,y,a%360,s));assert T[edge[0]][edge[1]][edge[2]]==t
    assert len(numeric)==256
    raw_font=json.loads((Path(__file__).parent/"G16/glyphs.json").read_text())["glyphs"]
    assert all(g["square"][2]*.001/math.sqrt(2)<.72 for g in raw_font.values())
    raw_cases=[b'cat',b'ice cream',b'  \t\n  ',b'A\r\nB\rC',b'\x00\x01\x7f',bytes(range(128)), 'Café e\u0301\n海 🌊 مرحبًا שלום 👩🏿‍🚀'.encode(),'\ufeffleading BOM'.encode(),('日本語 🐈 English\n'*1000).encode(),b'a'*LIMIT,('😀'*(LIMIT//4)).encode()]
    r=random.Random(1515)
    for _ in range(1500):
        points=[r.choice([r.randrange(0xD800),r.randrange(0xE000,0x110000),r.randrange(128)]) for _ in range(r.randrange(1,48))]
        raw_cases.append(''.join(map(chr,points)).encode())
    # Exercise every byte state as a leaf, including invalid-UTF8 bytes,
    # in a synthetic packet. For valid text and checksums exercise all 256
    # through CRC bytes by accumulating seeded valid inputs.
    observed=set()
    for data in raw_cases:
        observed.update(pack(data))
        svg=fold(data);assert len(svg.encode())<=MAX_SVG and unfold(svg)==data
    assert observed==set(range(256)),set(range(256))-observed
    for data in raw_cases[:9]:assert unfold(shuffle_geometry(fold(data)))==data
    for data in [b'',b'x'*(LIMIT+1),b'\xff',b'\xc0\x80']:
        try:fold(data)
        except ValueError:continue
        raise AssertionError('Invalid payload accepted')
    s=fold(b'cat');root=ET.fromstring(s)
    leaf=next(g for g in root.iter(TAG('g')) if len(g)==1)
    f,r,b=EDGES[leaf.get('transform')];leaf.set('transform',T[f][r][1-b])
    reject(ET.tostring(root,encoding='unicode'))
    # Compose fully consistent layout around an incorrect checksum; must
    # reach and reject at CRC, not merely at arrangement validation.
    broken=unchecked_packet(b'cat'+b'\x00\x00\x00\x00')
    try:unfold(broken)
    except ValueError as e:assert str(e)=='Checksum mismatch'
    else:raise AssertionError('Bad checksum accepted')
    root=ET.fromstring(s);branch=root.find(TAG('g'))[0]
    f,r,b=EDGES[branch.get('transform')];branch.set('transform',T[f][r][1])
    reject(ET.tostring(root,encoding='unicode'))
    for bad in [s.replace('</svg>','<script/></svg>'),s.replace('data-serix="SERIX-MORPH-1.5"','data-serix="SERIX-MORPH-1.4"'),s[:-8],s.replace('href="#','href="https://example.org/#',1),'<!DOCTYPE svg>'+s,s.replace('translate(','translate(9',1),s.replace('</svg>','<metadata>cat</metadata></svg>'),s.replace('<defs>','<defs>\u00a0'),(Path(__file__).parent/'legacy-1.4/examples/cat.svg').read_text()]:
        reject(bad)
    print('256 byte mappings, 128 paired leaf states, 256 distinct numeric transforms, safe radius bound verified.')
    print(f'Python: {len(raw_cases)} valid UTF-8 round trips; all 256 byte values exercised including checksum bytes; 9 renamed/reordered cases; 4 invalid payload cases; 12 damaged or foreign SVG cases rejected.')
if __name__=='__main__':main()
