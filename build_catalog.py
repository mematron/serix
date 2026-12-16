"""Rebuild the normative glyph and placement tables from the pinned G16 records."""
import json,string,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SHA='acf912f0658b864eb8857197376c7ff1090e86d5364c2e09d72176d070fc032e'
# Each template is (left x,y,scale,twist; right x,y,scale,twist).
# Lengths in hundredths of one local coordinate unit; angles in degrees.
TEMPLATES=[
    ((-40,-3,76,-18),(40,3,76,18)),
    ((-27,-19,82,22),(24,15,75,-24)),
    ((-37,14,84,-33),(30,-10,65,27)),
    ((-30,-10,65,30),(36,17,84,-29)),
    ((-16,-29,77,-42),(31,22,78,39)),
    ((-32,24,74,53),(21,-28,82,-48)),
    ((-42,-9,68,-8),(25,7,85,11)),
    ((-23,12,85,10),(41,-19,68,-13)),
]
# 8 directions with integer unit vectors near the unit circle, in tenths.
DIRS=[(10,0),(7,7),(0,10),(-7,7),(-10,0),(-7,-7),(0,-10),(7,-7)]
def decimal(n,places):
    sign='-' if n<0 else ''
    n=abs(n);base=10**places
    return sign+str(n//base)+(('.'+str(n%base).zfill(places).rstrip('0')) if n%base else '')
def catalog(g):
    keys=string.ascii_letters[26:]+string.ascii_letters[:26]
    non=[n for n in range(256) if chr(n) not in keys]
    table=[None]*256
    for i,k in enumerate(keys):
        table[ord(k)]=[k,0,i%2]
        table[non[i]]=[k,0,1-i%2]
    for j,b in enumerate(non[52:]):
        i=j//2
        table[b]=[keys[i%52],72*(1+i//52),j%2]
    def f(n):return format(n,'.15g')
    font={k:dict(d=g[k]['path'],norm='scale(0.001 -0.001) translate('+f(-g[k]['square'][0])+' '+f(-g[k]['square'][1])+')') for k in keys}
    # Finite transform vocabulary. Each incoming edge records family, role,
    # and bit. Internal edges canonically use bit 0.
    families=[]
    for family in range(64):
        template,di=divmod(family,8);u,v=DIRS[di]
        children=[]
        for role,(x,y,s,twist) in enumerate(TEMPLATES[template]):
            states=[]
            for bit in (0,1):
                # A physical outward displacement and a perpendicular offset.
                xx=x+(-1 if role==0 else 1)*9*bit;yy=y+7*bit
                tx=xx*u-yy*v;ty=xx*v+yy*u
                angle=(di*45+twist)%360
                t=f'translate({decimal(tx*65,5)} {decimal(ty*65,5)}) rotate({angle}) scale({decimal(s,2)})'
                states.append(t)
            children.append(states)
        families.append(children)
    assert len({t for f in families for r in f for t in r})==256
    return dict(profile='SERIX-MORPH-1.5',font_sha256=SHA,font=font,bytes=table,transforms=families)
if __name__=='__main__':
    assert hashlib.sha256((ROOT/'G16/ASCIISuperuser.ttf').read_bytes()).hexdigest()==SHA
    expected=catalog(json.loads((ROOT/'G16/glyphs.json').read_text())['glyphs'])
    p=ROOT/'catalog.json'
    if '--write' in sys.argv:p.write_text(json.dumps(expected,separators=(',',':'),ensure_ascii=False))
    else:assert expected==json.loads(p.read_text())
    print('52 outlines, 256 byte states and 256 edge transforms reproduced from the pinned G16 records.')
