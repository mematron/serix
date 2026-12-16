"""SERIX 1.5 canonical morphological vector codec. Python 3.10+, stdlib only."""
import argparse,io,json,re,sys,zlib
from pathlib import Path
from xml.etree import ElementTree as ET
LIMIT=65536
MAX_SVG=24_000_000
NS='http://www.w3.org/2000/svg'
TAG=lambda name:'{'+NS+'}'+name
ROOT={'viewBox':'-2.1 -2.1 4.2 4.2','width':'1024','height':'1024','fill':'#cb963b','data-serix':'SERIX-MORPH-1.5'}
CAT=json.loads(Path(__file__).with_name('catalog.json').read_text(encoding='utf-8'))
FONT=CAT['font']
BYTE_MAP=CAT['bytes']
T=CAT['transforms']
REVERSE={(k,a,b):i for i,(k,a,b) in enumerate(BYTE_MAP)}
EDGES={t:(f,r,b) for f,fam in enumerate(T) for r,role in enumerate(fam) for b,t in enumerate(role)}
SHAPES={(g['d'],g['norm']):k for k,g in FONT.items()}
assert len(REVERSE)==len(EDGES)==256 and len(SHAPES)==52

def family(data,a,z):
    """FNV-1a then a fixed 32-bit avalanche, with unsigned overflow."""
    h=2166136261
    for i in range(a,z):h=((h^data[i])*16777619)&0xffffffff
    h=((h^(h>>16))*0x85ebca6b)&0xffffffff
    h=((h^(h>>13))*0xc2b2ae35)&0xffffffff
    return (h^(h>>16))&63

def pack(data):
    if not 1<=len(data)<=LIMIT:raise ValueError('Expected 1 to 65,536 UTF-8 bytes')
    data.decode('utf-8',errors='strict')
    return data+zlib.crc32(data).to_bytes(4,'big')

def fold(data):
    b=pack(data)
    keys=sorted(set(BYTE_MAP[v][0] for v in b));ids={k:f'p{i}' for i,k in enumerate(keys)}
    defs=''.join(f'<path id="{ids[k]}" d="{FONT[k]["d"]}" transform="{FONT[k]["norm"]}"/>' for k in keys)
    def node(a,z,t=None):
        head='<g'+(f' transform="{t}"' if t is not None else '')+'>'
        if z-a==1:
            k,angle,bit=BYTE_MAP[b[a]]
            body=f'<use href="#{ids[k]}" transform="rotate({angle})"/>'
        else:
            m=(a+z+1)//2; f=family(b,a,z)
            l=T[f][0][BYTE_MAP[b[a]][2] if m-a==1 else 0]
            r=T[f][1][BYTE_MAP[b[m]][2] if z-m==1 else 0]
            body=node(a,m,l)+node(m,z,r)
        return head+body+'</g>'
    attrs=' '.join(f'{k}="{v}"' for k,v in ROOT.items())
    return f'<svg xmlns="{NS}" {attrs}><defs>{defs}</defs>{node(0,len(b))}</svg>'

def unfold(svg):
    if isinstance(svg,str):svg=svg.encode('utf-8')
    if len(svg)>MAX_SVG or b'<!' in svg or b'<?' in svg:raise ValueError('Unsupported or oversized SVG')
    try:
        xml=svg.decode('utf-8',errors='strict')
        p=ET.iterparse(io.StringIO(xml),events=('start-ns','end'))
        namespaces=[v for event,v in p if event=='start-ns']
        if namespaces!=[('',NS)]:raise ValueError('Expected a single default SVG namespace')
        root=p.root
    except (UnicodeError,ET.ParseError) as e:raise ValueError('Invalid SVG') from e
    def require(ok):
        if not ok:raise ValueError('Geometry does not match SERIX-MORPH-1.5')
    def clean(el):
        require(not (el.text or '').strip(' \t\r\n') and not (el.tail or '').strip(' \t\r\n'))
    clean(root)
    require(root.tag==TAG('svg') and root.attrib==ROOT and len(root)==2)
    defs=[x for x in root if x.tag==TAG('defs')]
    groups=[x for x in root if x.tag==TAG('g')]
    require(len(defs)==len(groups)==1 and defs[0].attrib=={})
    clean(defs[0]);ids={}
    require(1<=len(defs[0])<=52)
    for p in defs[0]:
        clean(p)
        require(p.tag==TAG('path') and len(p)==0 and set(p.attrib)=={'id','d','transform'})
        id=p.attrib['id'];k=SHAPES.get((p.attrib['d'],p.attrib['transform']))
        require(k is not None and re.fullmatch(r'[A-Za-z_][A-Za-z0-9_-]{0,63}',id) is not None and id not in ids and k not in ids.values())
        ids[id]=k
    out=bytearray();used=set()
    def node(g,d,edge=None):
        clean(g)
        require(d<=17 and g.tag==TAG('g') and (g.attrib=={} if edge is None else set(g.attrib)=={'transform'}))
        ch=list(g)
        if len(ch)==1:
            require(edge is not None)
            u=ch[0];clean(u)
            require(u.tag==TAG('use') and len(u)==0 and set(u.attrib)=={'href','transform'})
            ref=u.attrib['href'];match=re.fullmatch(r'rotate\((0|72|144)\)',u.attrib['transform'])
            require(ref.startswith('#') and ref[1:] in ids and match is not None)
            b=REVERSE.get((ids[ref[1:]],int(match.group(1)),edge[2]))
            require(b is not None and len(out)<LIMIT+4)
            used.add(ref[1:]);out.append(b);return 1
        require(len(ch)==2 and (edge is None or edge[2]==0))
        edges=[EDGES.get(x.attrib.get('transform')) for x in ch]
        require(all(x is not None for x in edges) and edges[0][0]==edges[1][0] and edges[0][1]!=edges[1][1])
        if edges[0][1]==1:ch.reverse();edges.reverse()
        a=len(out);n=node(ch[0],d+1,edges[0]);m=node(ch[1],d+1,edges[1])
        require(n==m or n==m+1)
        require(family(out,a,len(out))==edges[0][0])
        return n+m
    node(groups[0],0)
    require(used==set(ids) and 5<=len(out)<=LIMIT+4)
    data=bytes(out[:-4])
    if zlib.crc32(data)!=int.from_bytes(out[-4:],'big'):raise ValueError('Checksum mismatch')
    data.decode('utf-8',errors='strict')
    return data

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',choices=['fold','unfold']);p.add_argument('input');p.add_argument('output');a=p.parse_args()
    try:
        with open(a.input,'rb') as f:source=f.read((LIMIT if a.mode=='fold' else MAX_SVG)+1)
        out=fold(source).encode('utf-8') if a.mode=='fold' else unfold(source)
        Path(a.output).write_bytes(out)
    except (ValueError,OSError) as e:p.exit(1,str(e)+'\n')
