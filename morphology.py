"""SERIX 1.4 canonical vector folding. Python 3.10+, standard library only."""
import argparse, json, re, sys, zlib
from pathlib import Path
from xml.etree import ElementTree as ET

LIMIT=65536
MAX_SVG=24_000_000
NS='http://www.w3.org/2000/svg'
TAG=lambda name: '{'+NS+'}'+name
ROOT={'viewBox':'-0.72 -0.72 1.44 1.44','width':'1024','height':'1024','fill':'#cb963b'}
CAT=json.loads(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8'))
FONT=CAT['font']
BYTE_MAP=CAT['bytes']
REVERSE={(k,a):i for i,(k,a) in enumerate(BYTE_MAP)}
SHAPES={(g['d'],g['norm']):k for k,g in FONT.items()}
assert len(REVERSE)==256 and len(SHAPES)==52

def transforms(depth):
    # Alternate the folding axis. The children overlap in the center.
    if depth%2==0:
        return ('translate(-0.19 -0.06) scale(0.65 0.91)', 'translate(0.19 0.06) scale(0.65 0.91)')
    return ('translate(0.06 -0.19) scale(0.91 0.65)', 'translate(-0.06 0.19) scale(0.91 0.65)')

def pack(data):
    if not 1<=len(data)<=LIMIT: raise ValueError('Expected 1 to 65,536 UTF-8 bytes')
    data.decode('utf-8',errors='strict')
    return data+zlib.crc32(data).to_bytes(4,'big')

def fold(data):
    b=pack(data)
    keys=sorted(set(BYTE_MAP[v][0] for v in b))
    ids={k:f'p{i}' for i,k in enumerate(keys)}
    defs=''.join(f'<path id="{ids[k]}" d="{FONT[k]["d"]}" transform="{FONT[k]["norm"]}"/>' for k in keys)
    def node(a,z,d,t=None):
        head='<g'+(f' transform="{t}"' if t is not None else '')+'>'
        if z-a==1:
            k,angle=BYTE_MAP[b[a]]
            body=f'<use href="#{ids[k]}" transform="rotate({angle})"/>'
        else:
            m=(a+z+1)//2
            l,r=transforms(d)
            body=node(a,m,d+1,l)+node(m,z,d+1,r)
        return head+body+'</g>'
    attrs=' '.join(f'{k}="{v}"' for k,v in ROOT.items())
    return f'<svg xmlns="{NS}" {attrs}><defs>{defs}</defs>{node(0,len(b),0)}</svg>'

def unfold(svg):
    if isinstance(svg,str): svg=svg.encode('utf-8')
    if len(svg)>MAX_SVG or b'<!' in svg or b'<?' in svg: raise ValueError('Unsupported or oversized SVG')
    # UTF-8 only, including for untrusted XML. No DTDs, entities, or processing instructions.
    try: root=ET.fromstring(svg.decode('utf-8',errors='strict'))
    except (UnicodeError,ET.ParseError) as e: raise ValueError('Invalid SVG') from e
    def require(ok):
        if not ok: raise ValueError('Geometry does not match the SERIX 1.4 profile')
    def clean(el):
        require(not (el.text or '').strip() and not (el.tail or '').strip())
    clean(root)
    require(root.tag==TAG('svg') and root.attrib==ROOT and len(root)==2)
    defs=[x for x in root if x.tag==TAG('defs')]
    groups=[x for x in root if x.tag==TAG('g')]
    require(len(defs)==len(groups)==1 and defs[0].attrib=={})
    clean(defs[0])
    ids={}
    require(1<=len(defs[0])<=52)
    for p in defs[0]:
        clean(p)
        require(p.tag==TAG('path') and len(p)==0 and set(p.attrib)=={'id','d','transform'})
        id=p.attrib['id']
        k=SHAPES.get((p.attrib['d'],p.attrib['transform']))
        require(k is not None and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_-]{0,63}',id)!=None and id not in ids and k not in ids.values())
        ids[id]=k
    out=bytearray()
    used=set()
    def node(g,d,t=None):
        clean(g)
        require(d<=17 and g.tag==TAG('g') and g.attrib==({} if t is None else {'transform':t}))
        ch=list(g)
        if len(ch)==1:
            u=ch[0]; clean(u)
            require(u.tag==TAG('use') and len(u)==0 and set(u.attrib)=={'href','transform'})
            ref=u.attrib['href']; match=re.fullmatch(r'rotate\((0|72|144|216|288)\)',u.attrib['transform'])
            require(ref.startswith('#') and ref[1:] in ids and match is not None)
            key=ids[ref[1:]]
            b=REVERSE.get((key,int(match.group(1))))
            require(b is not None and len(out)<LIMIT+4)
            used.add(ref[1:]); out.append(b)
            return 1
        require(len(ch)==2)
        l,r=transforms(d)
        ordered={x.attrib.get('transform'):x for x in ch}
        require(set(ordered)=={l,r})
        n=node(ordered[l],d+1,l); m=node(ordered[r],d+1,r)
        require(n==m or n==m+1)
        return n+m
    node(groups[0],0)
    require(used==set(ids))
    require(5<=len(out)<=LIMIT+4)
    data=bytes(out[:-4])
    if zlib.crc32(data)!=int.from_bytes(out[-4:],'big'): raise ValueError('Checksum mismatch')
    data.decode('utf-8',errors='strict')
    return data

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['fold','unfold']);p.add_argument('input');p.add_argument('output')
    a=p.parse_args()
    try:
        with open(a.input,'rb') as f: source=f.read((LIMIT if a.mode=='fold' else MAX_SVG)+1)
        out=fold(source).encode('utf-8') if a.mode=='fold' else unfold(source)
        Path(a.output).write_bytes(out)
    except (ValueError, OSError) as e: p.exit(1,str(e)+'\n')
