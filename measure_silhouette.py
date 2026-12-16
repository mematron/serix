"""Reproducible visible-outline experiment (Inkscape SVG renderer, not decoder).
Requires Inkscape CLI, pillow, numpy, scipy. Run python measure_silhouette.py.
Acceptance targets stated before rendering: median edit hull IoU <= .85;
at least 75% of edits hull IoU < .95; unrelated near-identical hulls <= 5%.
These are empirical visual targets, not an injectivity proof.
"""
import itertools,io,json,os,random,statistics,base64,subprocess,tempfile
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.spatial import ConvexHull
from morphology import fold,unfold,pack,family
ROOT=Path(__file__).resolve().parent
GROUPS={
 'short':['cat','dog','ice cream','moon','ocean','music','hello','world','sun','fire','earth','rain','light','shape','memory','glyph'],
 'sentences':['The shape of things.','Information becomes geometry.','A symbol can contain a story.','The ocean reflects the evening light.','Fold a message into a single glyph.','A small change moves the whole form.','I am an artist first.','Every leaf has a position.','The night sky is full of stars.','Coffee before the morning train.','A language made from shapes.','The quiet city wakes up.'],
 'multilingual':['海の色は何色？ 🌊','日本語と English 🐈','مرحبا بالعالم!','שלום עולם 🌙','Café e\u0301','नमस्ते दुनिया','你好，世界！','안녕하세요 세계','👩🏿‍🚀 launch 🚀','Привет, мир!','Ελληνικά και English','¡Hola, mundo!'],
 'whitespace':[' a ','\tcat\n','line one\nline two','ABC\r\nDEF','   spaces   ','A\x00B\tC','\ufeffBOM','\n\n\t\n'],
 'paragraphs':[
 'I am an artist first. SERIX grew from my interest in the relationship between form, information and computational power. I want a symbol to embody the information itself.',
 'A vector glyph preserves its outlines, placements and recursive relationships. Opening an intact file reconstructs the bytes from the specified geometric vocabulary.',
 'In the middle of the city, the lights change with the evening. People pass on their way home and the ocean wind moves across the streets.',
 'A drawing is a way to explore an idea before the words exist. The shape evolves as the artist adds, removes and transforms its parts.',
 'The first experiment connects geometry and computation. The second stores a message in a structured collection of original glyphs.',
 '雨が降っています。The clouds move quickly across the sky. 🌊 The sea is changing color. Café, שלום, مرحبًا.',
 ],
 'long':[
 ('Information is folded and converted into a glyph. ' * 41),
 ('The shape of things. Geometry is information. ' * 83),
 ('A quiet morning. The city moves in the distance. ' * 84),
 ('0123456789 abcdefghijklmnopqrstuvwxyz\n' * 100),
 ('日本語と English 🌊 Café e\u0301\n' * 100),
 ('a'*4096),
 ],
}
def edit(t):
    # Exactly one Unicode scalar substitution. Preserve ASCII byte length when possible.
    i=len(t)//2
    if ord(t[i])<128: c='X' if t[i]!='X' else 'Y'
    else:c='界' if t[i]!='界' else '海'
    return t[:i]+c+t[i+1:]
def hull_mask(im):
    # Actual renderer alpha, then normalize by isotropic scale and center
    # the ink bounding box on a 128x128 grid. No rotation or reflection matching.
    alpha=np.array(im.getchannel('A'));ys,xs=np.where(alpha>=32)
    assert len(xs)>2
    x0,x1,y0,y1=int(xs.min()),int(xs.max()),int(ys.min()),int(ys.max())
    w,h=x1-x0+1,y1-y0+1
    crop=im.crop((x0,y0,x1+1,y1+1)).getchannel('A')
    size=(max(1,round(w*112/max(w,h))),max(1,round(h*112/max(w,h))))
    im2=Image.new('L',(128,128));im2.paste(crop.resize(size,Image.Resampling.LANCZOS),((128-size[0])//2,(128-size[1])//2))
    xy=np.argwhere(np.array(im2)>=32)[:,::-1]
    hull=ConvexHull(xy)
    mask=Image.new('1',(128,128));ImageDraw.Draw(mask).polygon([tuple(p) for p in xy[hull.vertices]],fill=1)
    return np.array(mask,dtype=bool),np.array(im2)>=32,float(w/h)
def iou(a,b):
    return float((a&b).sum()/(a|b).sum())
def summary(values):
    return {'n':len(values),'median':round(statistics.median(values),4),'p95':round(float(np.percentile(values,95)),4),'min':round(min(values),4),'max':round(max(values),4),'near_identical_ge_0_95':sum(v>=.95 for v in values)}
def main():
    rows=[];all_masks={};examples={'cat':'cat','bat':'bat','ice-cream':'ice cream','multilingual':'日本語と English 🌊','shape':'The shape of things.','memory':'Information becomes geometry.'}
    with tempfile.TemporaryDirectory() as tmp:
        src=Path(tmp)/'glyph.svg';png=Path(tmp)/'glyph.png'
        def render(t):
            s=fold(t.encode());assert unfold(s)==t.encode()
            src.write_text(s,encoding='utf-8')
            subprocess.run(['inkscape',str(src),'--export-filename='+str(png),'--export-area-drawing','--export-width=512'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            with Image.open(png) as im:return im.convert('RGBA')
        for group,items in GROUPS.items():
            for t in items:
                u=edit(t);im=render(t);im2=render(u);a,ink,ratio=hull_mask(im);a2,ink2,ratio2=hull_mask(im2)
                all_masks[t]=a
                rows.append({'group':group,'base':t,'edit':u,'bytes':len(t.encode()),'edited_bytes':len(u.encode()),'hull_iou':iou(a,a2),'ink_iou':iou(ink,ink2),'aspect_ratio':ratio,'edited_aspect_ratio':ratio2,'same_root_family':family(pack(t.encode()),0,len(pack(t.encode())))==family(pack(u.encode()),0,len(pack(u.encode())))})
            print('Rendered',group,len(items),'pairs',flush=True)
        for name,t in examples.items():
            s=fold(t.encode());(ROOT/'examples'/f'{name}.svg').write_text(s,encoding='utf-8');(ROOT/'examples'/f'{name}.txt').write_bytes(t.encode())
            im=render(t);(ROOT/'examples'/f'{name}.png').write_bytes(b'') if False else im.save(ROOT/'examples'/f'{name}.png')
        renderer_version=subprocess.check_output(['inkscape','--version'],text=True,stderr=subprocess.DEVNULL).strip()
    unrelated=[]
    # All distinct original pairs, within each group and pooled. Fixed before testing.
    textgroup={t:g for g,items in GROUPS.items() for t in items}
    for a,b in itertools.combinations(all_masks,2):
        unrelated.append({'a':a,'b':b,'same_group':textgroup[a]==textgroup[b],'hull_iou':iou(all_masks[a],all_masks[b])})
    edits=summary([v['hull_iou'] for v in rows]);unrel=summary([v['hull_iou'] for v in unrelated]);within=summary([v['hull_iou'] for v in unrelated if v['same_group']])
    groups={g:summary([v['hull_iou'] for v in rows if v['group']==g]) for g in GROUPS}
    result={'renderer':renderer_version,'metric':'Convex hull IoU from actual SVG drawing-fit raster at 512px width, alpha, threshold 32, isotropic fit into 112px on 128px grid, no rotation alignment','targets':{'edit_median_max':.85,'edit_fraction_below_0_95_min':.75,'unrelated_fraction_near_max':.05},'edits':edits,'unrelated':unrel,'within_group':within,'groups':groups,'edit_ink':summary([v['ink_iou'] for v in rows]),'root_family_unchanged':sum(v['same_root_family'] for v in rows),'pass':edits['median']<=.85 and 1-edits['near_identical_ge_0_95']/edits['n']>=.75 and unrel['near_identical_ge_0_95']/unrel['n']<=.05}
    (ROOT/'silhouette-summary.json').write_text(json.dumps(result,indent=2))
    (ROOT/'silhouette-edits.json').write_text(json.dumps(rows,ensure_ascii=True,indent=2))
    # Use indexes rather than duplicating long texts across every pair.
    idx={t:i for i,t in enumerate(all_masks)}
    (ROOT/'silhouette-unrelated.json').write_text(json.dumps([{'a':idx[v['a']],'b':idx[v['b']],'same_group':v['same_group'],'hull_iou':v['hull_iou']} for v in unrelated],indent=2))
    print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':main()
