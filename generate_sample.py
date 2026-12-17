"""Regenerate the precise demonstrated payload for any glyph; verify archive ledger if load matches."""
import argparse,hashlib,json
from pathlib import Path
from micro52 import *
from test_large import payload, LOAD, A_LOAD
p=argparse.ArgumentParser(description=__doc__);p.add_argument('glyph',choices=PROFILES);p.add_argument('output',type=Path);p.add_argument('--bytes',type=int);a=p.parse_args()
n=a.bytes if a.bytes is not None else A_LOAD if a.glyph=='A' else LOAD
d=payload(n,a.glyph);s=fold(d,a.glyph);assert unfold(s)==d
digest=hashlib.sha256(s.encode()).hexdigest()
f=ROOT/'results'/f'{ord(a.glyph):02x}-large.json'
if f.exists():
 q=json.loads(f.read_text())
 if q['payload_bytes']==n:assert q['svg_sha256']==digest
a.output.write_text(s);a.output.with_suffix('.txt').write_bytes(d)
print(a.glyph,n,len(s),digest)
