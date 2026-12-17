"""Measure every glyph at one 6-MiB-class load, A additionally beyond the former cap.
Run workers concurrently; retain only specified max specimens.
"""
import argparse,hashlib,json,re,math,time,subprocess,tempfile,os,gc
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
from micro52 import *
ROOT=Path(__file__).resolve().parent
LOAD=6291444;A_LOAD=12582900;RETAIN={'A','R','l'}
def payload(n,k):
    phrase=('SERIX '+k+' | The shape of things holds information. 日本語 🌊 مرحبا\n').encode()
    return phrase*(n//len(phrase))+b'x'*(n%len(phrase))
def spacing(c,n):
    acc=last=0;lowest=math.inf;biggest=0;endpoint=0;qcontrols=0
    for cmd,q,w in c.rows:
        if cmd=='M':endpoint+=1;continue
        if cmd=='Z':continue
        acc+=w;cur=n*acc//c.weight;p=cur-last+1;last=cur;biggest=max(biggest,p);endpoint+=p
        if cmd=='L':speed=math.dist(*q)/8
        else:
            qcontrols+=p;a,b,d=q
            dx,dy=[2*(b[i]-a[i])/8 for i in (0,1)];ux,uy=[2*(d[i]-2*b[i]+a[i])/8 for i in (0,1)]
            t=min(1,max(0,-(dx*ux+dy*uy)/(ux*ux+uy*uy or 1)));speed=math.hypot(dx+t*ux,dy+t*uy)
        lowest=min(lowest,speed/p)
    return {'min_chord_bound_font_units':lowest,'max_pieces_one_segment':biggest,'coordinate_pairs':endpoint+qcontrols}
def large_edits(c,s,n):
    # Mutate actual serialized coordinates. At full load: targeted deletion, off-grid mutation
    # and legal on-grid payload mutation (CRC check). No exhaustive million-point sweep.
    out=[];seen=set();targets={0,2,n//2}
    for match,(cmd,coords,i) in zip(re.compile(r'[MLQZ](?: -?\d+\.\d{12})*').finditer(s,len(c.prefix),len(s)-len(SUFFIX)),c.plan(n),strict=True):
        if i not in targets:continue
        a,b=match.span();t=match.group().split();v=parse_num(t[-1]);base=coords[-1]
        if i==0:out.append(dict(kind='carrier_deleted',start=a,end=b,replacement=''))
        elif i==2:
            t[-1]=fixed(v+1);out.append(dict(kind='off_grid',start=a,end=b,replacement=' '.join(t)))
        else:
            state=read_axis(v-base);t[-1]=fixed(v+(2 if state<AXIS else -2));out.append(dict(kind='legal_axis_mutation_crc',start=a,end=b,replacement=' '.join(t)))
        seen.add(i)
        if seen==targets:break
    assert seen==targets
    return out
def test(k,requested=None):
    nbytes=requested or (A_LOAD if k=='A' else LOAD);c=Codec(k);d=payload(nbytes,k);n=(len(d)+HEADER+5)//6
    q={'glyph':k,'profile':c.profile,'payload_bytes':len(d),'carrier_points':n,'payload_sha256':hashlib.sha256(d).hexdigest(),**spacing(c,n)}
    t=time.perf_counter();s=c.fold(d);q['python_fold_seconds']=round(time.perf_counter()-t,4)
    q.update(svg_bytes=len(s),svg_sha256=hashlib.sha256(s.encode()).hexdigest(),path_count=s.count('<path '),contours=s.count('M '))
    assert q['path_count']==1 and q['contours']==c.p['contours']
    t=time.perf_counter();assert unfold(s)==d;q['python_unfold_seconds']=round(time.perf_counter()-t,4)
    cases=large_edits(c,s,n)
    for item in cases:
        bad=s[:item['start']]+item['replacement']+s[item['end']:]
        try:unfold(bad)
        except (ValueError,UnicodeError):pass
        else:raise AssertionError((k,item['kind']))
    del bad
    q['python_damage_rejections']=len(cases)
    with tempfile.TemporaryDirectory() as td:
        td=Path(td);pf=td/'payload';pf.write_bytes(d);hf=td/'hash.json';hf.write_text(json.dumps(q));df=td/'damages.json';df.write_text(json.dumps(cases))
        if k in RETAIN and requested is None:
            name=f'{ord(k):02x}-{k}-max';(ROOT/'examples'/f'{name}.svg').write_text(s);(ROOT/'examples'/f'{name}.txt').write_bytes(d)
        del s;gc.collect()
        js=json.loads(subprocess.check_output(['node','--max-old-space-size=4096',str(ROOT/'test_large.js'),k,str(pf),str(hf),str(df)],cwd=ROOT,text=True))
    assert js['svg_sha256']==q['svg_sha256'] and js['damage_cases']==len(cases)
    q['javascript']=js
    return q
def main():
    a=argparse.ArgumentParser();a.add_argument('--workers',type=int,default=5);a.add_argument('--glyphs',default=''.join(PROFILES));a.add_argument('--bytes',type=int);a.add_argument('--resume',action='store_true');args=a.parse_args()
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        refs={}
        for k in args.glyphs:
            f=ROOT/'results'/f'{ord(k):02x}-large.json'
            if args.resume and f.exists() and args.bytes is None:continue
            refs[ex.submit(test,k,args.bytes)]=k
        for future in as_completed(refs):
            k=refs[future]
            try:
                q=future.result();(ROOT/'results'/f'{ord(k):02x}-large.json').write_text(json.dumps(q,indent=2)+'\n');print(k,q['payload_bytes'],q['svg_bytes'],q['svg_sha256'],flush=True)
            except Exception as e:print('FAILED',k,repr(e),flush=True);raise
if __name__=='__main__':main()
