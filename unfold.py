"""Usage: python unfold.py glyph.svg recovered.txt"""
from morphology import unfold,MAX_SVG
from pathlib import Path
import sys
if __name__=='__main__':
    if len(sys.argv)!=3: sys.exit(__doc__)
    try:
        with open(sys.argv[1],'rb') as f: raw=f.read(MAX_SVG+1)
        Path(sys.argv[2]).write_bytes(unfold(raw))
    except (OSError,ValueError) as e: sys.exit(str(e))
