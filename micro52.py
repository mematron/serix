"""SERIX-MORPH-1.6-PARAM-MICRO-52. No policy point/payload cap."""
import argparse,hashlib,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REF=json.loads((ROOT/'references.json').read_text())
PROFILES=REF['glyphs'];P=10**12;U=P//8;AXIS=2**24-1;HEADER=12;BYTES=6;NS='http://www.w3.org/2000/svg'
SUFFIX='"/></svg>';MAGIC=b'M52'
POLY=0x42F0E1EBA9EA3693;MASK=(1<<64)-1
def crc_table():
    out=[]
    for b in range(256):
        c=b<<56
        for _ in range(8):c=((c<<1)&MASK)^(POLY if c>>63 else 0)
        out.append(c)
    return out
TABLE=crc_table()
def crc64(data):
    c=0
    for b in data:c=((c<<8)&MASK)^TABLE[(c>>56)^b]
    return c
def rq(a,b):return (2*a+b)//(2*b) if a>=0 else -((2*(-a)+b)//(2*b))
def fixed(x):
    s=str(abs(x)).zfill(13);return ('-' if x<0 else '')+s[:-12]+'.'+s[-12:]
NUM=re.compile(r'-?(?:0|[1-9][0-9]*)\.[0-9]{12}')
def parse_num(s):
    if not NUM.fullmatch(s):raise ValueError('Noncanonical decimal coordinate')
    a=int(s.replace('.',''))
    if a==0 and s.startswith('-'):raise ValueError('Negative zero')
    return a
def point_offset(v):return 2*v-AXIS
def read_axis(v):
    a=v+AXIS
    if a<0 or a>2*AXIS or a%2:raise ValueError('Carrier offset off grid')
    return a//2
def frame(data):
    if not data:raise ValueError('Empty payload')
    data.decode('utf-8','strict')
    pad=(-len(data)-HEADER)%6
    return MAGIC+bytes([pad])+crc64(data).to_bytes(8,'big')+data+b'\0'*pad
class Codec:
    def __init__(self,glyph):
        if glyph not in PROFILES:raise ValueError('Unknown Library glyph')
        self.glyph=glyph;self.p=PROFILES[glyph];self.profile=self.p['profile'];self.base=self.p['commands']
        self.prefix=f'<svg xmlns="{NS}" viewBox="{self.p["viewBox"]}" width="1024" height="1024" fill="#cb963b" data-serix="{self.profile}"><path d="'
        prev=None;out=[]
        for cmd,*vals in self.base:
            pts=[tuple(vals[i:i+2]) for i in range(0,len(vals),2)]
            if cmd in ('M','Z'):
                out.append((cmd,pts,0))
                if cmd=='M':prev=pts[0]
            else:
                q=[prev]+pts;w=sum(abs(x-u)+abs(y-v) for (x,y),(u,v) in zip(q,q[1:]));out.append((cmd,q,w));prev=q[-1]
        self.rows=out;self.weight=sum(r[2] for r in out);assert self.weight==self.p['weight']
    def plan(self,n):
        acc=last=ord=0;roundq=rq
        for cmd,q,w in self.rows:
            if cmd=='M':yield 'M',tuple(x*U for x in q[0]),None;continue
            if cmd=='Z':yield 'Z',(),None;continue
            acc+=w;cur=n*acc//self.weight;p=cur-last+1;last=cur
            if cmd=='L':
                (ax,ay),(bx,by)=q;vx=ax*p;vy=ay*p;dx=bx-ax;dy=by-ay
                for j in range(1,p+1):
                    vx+=dx;vy+=dy;on=j<p
                    yield 'L',(roundq(vx*U,p),roundq(vy*U,p)),ord if on else None;ord+=on
            else:
                (ax,ay),(bx,by),(cx,cy)=q;d=p*p
                x=ax*d;y=ay*d;ux=ax-2*bx+cx;uy=ay-2*by+cy
                hx=p*(bx-ax);hy=p*(by-ay);dx=2*hx+ux;dy=2*hy+uy
                for j in range(1,p+1):
                    ctlx=x+hx;ctly=y+hy;x+=dx;y+=dy
                    on=j<p
                    yield 'Q',(roundq(ctlx*U,d),roundq(ctly*U,d),roundq(x*U,d),roundq(y*U,d)),ord if on else None
                    ord+=on;hx+=ux;hy+=uy;dx+=2*ux;dy+=2*uy
        assert ord==n
    def fold(self,data):
        raw=frame(data);out=[];f=fixed
        for cmd,coords,i in self.plan(len(raw)//6):
            if i is not None:
                a=6*i;x=int.from_bytes(raw[a:a+3],'big');y=int.from_bytes(raw[a+3:a+6],'big')
                coords=coords[:-2]+(coords[-2]+point_offset(x),coords[-1]+point_offset(y))
            out.append(' '.join((cmd,*(f(x) for x in coords))))
        return self.prefix+' '.join(out)+SUFFIX
    def unfold(self,svg):
        if isinstance(svg,bytes):svg=svg.decode('ascii','strict')
        if not svg.isascii():raise ValueError('Non-ASCII SVG')
        svg=svg.strip(' \t\r\n')
        if not svg.startswith(self.prefix) or not svg.endswith(SUFFIX):raise ValueError('Wrong profile or noncanonical SVG wrapper')
        body=svg[len(self.prefix):-len(SUFFIX)]
        if re.search(r'[^MLQZ0-9 .\t\r\n-]',body):raise ValueError('Invalid path syntax')
        n=sum(body.count(c) for c in 'MLQZ')-len(self.rows)
        if n<3:raise ValueError('Invalid carrier point count')
        tok=iter(body.split());raw=bytearray(n*6);parse=parse_num
        for cmd,expected,i in self.plan(n):
            if next(tok,None)!=cmd:raise ValueError('Unexpected contour/command')
            vals=[]
            for _ in expected:
                a=next(tok,None)
                if a is None:raise ValueError('Missing coordinate')
                vals.append(parse(a))
            if i is None:
                if tuple(vals)!=expected:raise ValueError('Fixed geometry changed')
            else:
                if tuple(vals[:-2])!=expected[:-2]:raise ValueError('Curve control changed')
                x=read_axis(vals[-2]-expected[-2]);y=read_axis(vals[-1]-expected[-1]);k=i*6
                raw[k:k+3]=x.to_bytes(3,'big');raw[k+3:k+6]=y.to_bytes(3,'big')
        if next(tok,None) is not None:raise ValueError('Extra path tokens')
        pad=raw[3]
        if raw[:3]!=MAGIC or pad>5 or len(raw)-HEADER-pad<1 or (pad and any(raw[-pad:])):raise ValueError('Invalid frame or padding')
        data=bytes(raw[HEADER:len(raw)-pad]);crc=int.from_bytes(raw[4:12],'big')
        if crc64(data)!=crc:raise ValueError('CRC-64 mismatch')
        data.decode('utf-8','strict');return data
    def original(self):
        return self.prefix.replace(' data-serix="'+self.profile+'"','')+' '.join(' '.join((cmd,*(fixed(v*U) for v in coords))) for cmd,*coords in self.base)+SUFFIX
def carrier(svg):
    if isinstance(svg,bytes):head=svg[:1024].decode('ascii','strict')
    else:head=svg[:1024]
    m=re.search(r'data-serix="'+re.escape(REF['profile_prefix'])+r'([A-Za-z])"',head)
    if not m or m[1] not in PROFILES:raise ValueError('Unknown profile')
    return m[1]
def fold(data,glyph='A'):return Codec(glyph).fold(data)
def unfold(svg):return Codec(carrier(svg)).unfold(svg)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('mode',choices=['fold','unfold']);a.add_argument('input');a.add_argument('output');a.add_argument('--glyph',choices=PROFILES,default='A');args=a.parse_args()
    try:
        src=Path(args.input).read_bytes();Path(args.output).write_bytes(fold(src,args.glyph).encode('ascii') if args.mode=='fold' else unfold(src))
    except (OSError,ValueError) as e:a.exit(1,str(e)+'\n')
