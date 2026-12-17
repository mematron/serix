"""Recover exact UTF-8 from any MICRO-52 Library glyph."""
from pathlib import Path
import argparse
from micro52 import unfold
p=argparse.ArgumentParser(description=__doc__);p.add_argument('svg');p.add_argument('output');a=p.parse_args()
try:Path(a.output).write_bytes(unfold(Path(a.svg).read_bytes()))
except (OSError,ValueError) as e:p.exit(1,str(e)+'\n')
