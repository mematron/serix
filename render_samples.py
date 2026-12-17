"""Render actual source/encoded outlines; no payload substitution."""
import subprocess,tempfile,json,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from micro52 import *
R=Path(__file__).resolve().parent;E=R/'examples';CAT=json.loads((R/'catalog.json').read_text())['font']
def render(src,dest,size=512):
 subprocess.run(['inkscape',str(src),'--export-filename='+str(dest),'--export-area-page','--export-width='+str(size)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=180)
def compare(a,b):
 a=np.array(Image.open(a).convert('RGBA'));b=np.array(Image.open(b).convert('RGBA'))
 m=a[:,:,3]>=128;n=b[:,:,3]>=128;return {'iou':round(float((m&n).sum()/(m|n).sum()),9),'changed_binary_pixels':int((m!=n).sum()),'changed_rgba_pixels':int(np.any(a!=b,axis=2).sum())}
def one(k):
 stem=f'{ord(k):02x}-{k}';p=PROFILES[k]
 with tempfile.TemporaryDirectory() as d:
  d=Path(d);raw=d/'raw.svg';raw.write_text(f'<svg xmlns="{NS}" viewBox="{p["viewBox"]}" width="1024" height="1024" fill="#cb963b"><path d="{CAT[k]["d"]}" transform="scale(1 -1)"/></svg>')
  a=d/'raw.png';render(raw,a);b=d/'norm.png';render(E/f'{stem}-original.svg',b)
  out=E/f'{stem}-sentence.png';render(E/f'{stem}-sentence.svg',out)
  orig=E/f'{stem}-original.png';orig.write_bytes(a.read_bytes())
  return {'glyph':k,'reference_parity':compare(a,b),'sentence_vs_library':compare(out,a)}
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def place(im,f,x,y,w,h):
 a=Image.open(f).convert('RGBA');a.thumbnail((w,h),Image.Resampling.LANCZOS);im.paste(a,(x+(w-a.width)//2,y+(h-a.height)//2),a)
def gallery():
 out=Image.new('RGB',(1820,1630),'#121318');d=ImageDraw.Draw(out)
 d.text((24,18),'SERIX PARAM-MICRO / 52 LIBRARY GLYPHS',font=font(34,True),fill='#edc473')
 d.text((24,64),'Actual encoded sentence samples. Original Library remains unchanged.',font=font(20),fill='#bbb9bd')
 for j,k in enumerate(PROFILES):
  x=(j%8)*225;y=110+(j//8)*214;stem=f'{ord(k):02x}-{k}';place(out,E/f'{stem}-sentence.png',x+18,y,190,168)
  d.text((x+113,y+181),f'{k}  ·  38 bytes',font=font(18,True),fill='#edc473',anchor='mm')
 out.save(R/'SERIX_v1.6_PARAM_MICRO_52_Gallery.png')
def main():
 with ThreadPoolExecutor(max_workers=4) as ex:rows=list(ex.map(one,PROFILES))
 (R/'validation-visual.json').write_text(json.dumps(rows,indent=2)+'\n');print('Rendered',len(rows),'Library glyphs. Source masked raster exact:',sum(x['reference_parity']['changed_binary_pixels']==0 for x in rows),flush=True)
 gallery()
if __name__=='__main__':main()
