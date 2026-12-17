from pathlib import Path
import json
R=Path(__file__).resolve().parent
p=json.loads((R/'references.json').read_text())
s=(R/'demo.template.html').read_text().replace('__OPTIONS__',''.join(f'<option value="{k}">{k}</option>' for k in p['glyphs'])).replace('__ENGINE__',(R/'micro52.js').read_text()).replace('__REFERENCE__',(R/'references.json').read_text())
(R/'SERIX_v1.6_PARAM_MICRO_52_Studio.html').write_text(s)
