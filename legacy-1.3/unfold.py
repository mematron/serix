"""Recover UTF-8 bytes from SERIX 1.3 radial strokes. Standard library only."""
import math, re, sys, zlib
from pathlib import Path

def unfold(svg):
    if len(svg)>8_000_000:
        raise ValueError("File too large")
    strokes=svg.split(b'<g transform="scale(.01)"',1)[-1].split(b'</g>',1)[0]
    data=bytearray()
    high=None
    for match in re.finditer(rb'M(-?\d{1,7}) (-?\d{1,7})L(-?\d{1,7}) (-?\d{1,7})', strokes):
        x,y,u,v=map(int,match.groups())
        d=round(math.hypot(u-x,v-y)/100)-5
        if not 0<=d<=15:
            raise ValueError("Invalid stroke")
        if high is None:
            high=d
        else:
            data.append(high*16+d)
            high=None
    raw=bytes(data[:-4])
    if high is not None or not 1<=len(raw)<=65536 or zlib.crc32(raw)!=int.from_bytes(data[-4:],'big'):
        raise ValueError("Missing or damaged data")
    raw.decode('utf-8')
    return raw

if __name__=='__main__':
    if len(sys.argv)!=2:
        sys.exit('Usage: python unfold.py glyph.svg > recovered.txt')
    with Path(sys.argv[1]).open('rb') as f:
        sys.stdout.buffer.write(unfold(f.read(8_000_001)))
