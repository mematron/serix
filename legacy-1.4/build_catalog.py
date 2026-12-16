"""Rebuild the text-folding table from the pinned G16 outline records."""
import json,string,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SHA='acf912f0658b864eb8857197376c7ff1090e86d5364c2e09d72176d070fc032e'
def catalog(g):
    keys=string.ascii_uppercase+string.ascii_lowercase
    non=[n for n in range(256) if chr(n) not in keys]
    table=[]
    for b in range(256):
        k=chr(b)
        if k in keys: key=k;angle=0
        else:
            i=non.index(b);key=keys[i%52];angle=(i//52+1)*72
        table.append([key,angle])
    def f(n):return format(n,'.15g')
    font={k:dict(d=g[k]['path'],norm='scale(0.001 -0.001) translate('+f(-g[k]['square'][0])+' '+f(-g[k]['square'][1])+')') for k in keys}
    return dict(profile='SERIX-FOLD-1.4',font_sha256=SHA,font=font,bytes=table)
if __name__=='__main__':
    assert hashlib.sha256((ROOT/'G16/ASCIISuperuser.ttf').read_bytes()).hexdigest()==SHA
    expected=catalog(json.loads((ROOT/'G16/glyphs.json').read_text())['glyphs'])
    assert expected==json.loads((ROOT/'catalog.json').read_text())
    print('All 52 outline definitions and 256 byte mappings reproduced from the pinned G16 records.')
