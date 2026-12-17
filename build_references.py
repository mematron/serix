"""Generate immutable reference profiles for all 52 Original Library slots."""
import hashlib,json,re,math
from pathlib import Path
from fractions import Fraction
R=Path(__file__).resolve().parent
CAT='0a91f4e0c9074198440dbaa81741620c74f1b1373cacfabf3d1751076b228ab0'
FONT='acf912f0658b864eb8857197376c7ff1090e86d5364c2e09d72176d070fc032e'
PREFIX='SERIX-MORPH-1.6-PARAM-MICRO-52-'
def parse(d):
    ts=re.findall(r'[MLQZHV]|-?(?:\d+\.\d+|\d+)',d)
    assert re.sub(r'[\s,]+','',d)==''.join(ts)
    rows=[];i=0;cmd=None;prev=start=None
    def num():
        nonlocal i
        v=Fraction(ts[i])*8;i+=1;assert v.denominator==1;return int(v)
    while i<len(ts):
        if ts[i].isalpha():cmd=ts[i];i+=1
        if cmd=='Z':
            if prev!=start:rows.append(['L',*start])
            rows.append(['Z']);prev=start;cmd=None;continue
        if cmd=='H':prev=(num(),prev[1]);rows.append(['L',*prev])
        elif cmd=='V':prev=(prev[0],-num());rows.append(['L',*prev])
        elif cmd in ('M','L'):
            prev=(num(),-num());rows.append([cmd,*prev])
            if cmd=='M':start=prev;cmd='L'
        elif cmd=='Q':
            c=(num(),-num());prev=(num(),-num());rows.append(['Q',*c,*prev])
        else:raise ValueError('Unsupported original path')
    return rows
def build():
    src=(R/'catalog.json').read_bytes()
    assert hashlib.sha256(src).hexdigest()==CAT
    assert hashlib.sha256((R/'ASCIISuperuser.ttf').read_bytes()).hexdigest()==FONT
    glyphs={}
    for k,v in json.loads(src)['font'].items():
        rows=parse(v['d']);x=[];y=[];W=0;zero=0;prev=None
        for cmd,*ps in rows:
            x.extend(ps[::2]);y.extend(ps[1::2])
            if cmd=='M':prev=tuple(ps)
            elif cmd!='Z':
                q=[prev]+[tuple(ps[j:j+2]) for j in range(0,len(ps),2)]
                w=sum(abs(a-c)+abs(b-d) for (a,b),(c,d) in zip(q,q[1:]))
                W+=w;zero+=w==0;prev=q[-1]
        assert W>0
        loX=math.floor(min(x)/8)-50;loY=math.floor(min(y)/8)-50
        hiX=math.ceil(max(x)/8)+50;hiY=math.ceil(max(y)/8)+50
        glyphs[k]={'glyph':k,'profile':PREFIX+k,'viewBox':f'{loX} {loY} {hiX-loX} {hiY-loY}','commands':rows,'weight':W,'contours':sum(q[0]=='M' for q in rows),'source_segments':sum(q[0] in ('L','Q') for q in rows),'zero_weight_segments':zero}
    assert len(glyphs)==52
    return {'profile_prefix':PREFIX,'catalog_sha256':CAT,'font_sha256':FONT,'source_scale':8,'precision_digits':12,'axis_bits':24,'frame_header_bytes':12,'glyphs':glyphs}
if __name__=='__main__':
    p=build();(R/'references.json').write_text(json.dumps(p,separators=(',',':'))+'\n')
    for k,v in p['glyphs'].items():print(k,v['source_segments'],v['weight'],v['zero_weight_segments'])
