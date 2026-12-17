from pathlib import Path
import json
from PIL import Image,ImageDraw
from render_samples import render,compare,place,font
from micro52 import PROFILES
R=Path(__file__).resolve().parent;E=R/'examples'
def main():
 out={};p=Image.new('RGB',(1500,560),'#121318');d=ImageDraw.Draw(p)
 d.text((20,20),'SERIX PARAM-MICRO / RETAINED HIGH-LOAD SAMPLES',font=font(30,True),fill='#edc473')
 d.text((20,62),'Actual rendered SVG files, one Library glyph per payload.',font=font(19),fill='#bbb9bd')
 for j,k in enumerate(['A','R','l']):
  stem=f'{ord(k):02x}-{k}';f=E/f'{stem}-max.svg';r=json.loads((R/'results'/f'{ord(k):02x}-large.json').read_text());o=E/f'{stem}-max.png'
  render(f,o,1024);orig=E/f'{stem}-original-1024.png';render(E/f'{stem}-original.svg',orig,1024)
  out[k]=compare(o,orig);print(k,out[k],flush=True)
  x=j*500;place(p,orig,x+5,130,235,345);place(p,o,x+252,130,235,345)
  d.text((x+250,110),f"{k} | {r['payload_bytes']:,} bytes",font=font(21,True),fill='#edc473',anchor='mm')
  d.text((x+125,495),'Library',font=font(18),fill='#bbb9bd',anchor='mm');d.text((x+375,495),'Encoded',font=font(18),fill='#bbb9bd',anchor='mm')
 p.save(R/'SERIX_v1.6_PARAM_MICRO_52_Max_Samples.png');(R/'validation-max-visual.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
