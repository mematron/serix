"""Rebuild or verify the self-contained browser application."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parent
html=(root/'studio.template.html').read_text().replace('__CAT__',(root/'catalog.json').read_text()).replace('__ENGINE__',(root/'engine.js').read_text())
if '--check' in sys.argv:
    assert html==(root/'index.html').read_text()
    print('Embedded catalog and engine match the standalone sources.')
else:(root/'index.html').write_text(html)
