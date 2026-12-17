"""Full deletion/offset mutation/rounding battery on four messages for each glyph."""
import argparse,base64,collections,hashlib,json,random,re,subprocess
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from micro52 import *
ROOT=Path(__file__).resolve().parent
NAMED=[b'shape',b'Jason German',b'The shape of things holds information.',b'cat',b'ice cream',b'\x00',b'\r\n\t ',b'\xef\xbb\xbfBOM','日本語 🌊'.encode(),'Cafe\u0301'.encode(),'👩🏿‍🚀'.encode(),b'a'*64,('😀'*16).encode()]
def messages():
    rng=random.Random(1652);out=NAMED+[bytes([v]) for v in range(128)]+[b'x'*n for n in range(1,65)]
    for _ in range(128):
        n=rng.randrange(1,257);b=bytearray()
        while len(b)<n:
            c=chr(rng.choice([rng.randrange(128),rng.randrange(0x80,0xD800),rng.randrange(0xE000,0x110000)])).encode()
            b.extend(c if len(c)<=n-len(b) else bytes([rng.randrange(128)]))
        out.append(bytes(b))
    return out
def damage(c,s,d):
    n=(len(d)+HEADER+5)//6;ed=[]
    def add(k,a,b,r=''):ed.append({'kind':k,'start':a,'end':b,'replacement':r})
    def replace(k,v):add(k,0,len(s),v)
    for m,(cmd,coords,i) in zip(re.compile(r'[MLQZ](?: -?\d+\.\d{12})*').finditer(s,len(c.prefix),len(s)-len(SUFFIX)),c.plan(n),strict=True):
        a,b=m.span();t=m.group().split();add('command_deleted',a,b)
        for j in range(1,len(t)):
            w=t.copy();del w[j];add('coordinate_deleted',a,b,' '.join(w))
            if i is None or j<=len(coords)-2:
                w=t.copy();w[j]=fixed(parse_num(w[j])+1);add('fixed_coordinate_mutated',a,b,' '.join(w))
        if i is not None:
            add('carrier_endpoint_deleted',a,b)
            for j in (len(coords)-1,len(coords)):
                v=parse_num(t[j]);base=coords[j-1];state=read_axis(v-base)
                for kind,delta in [('carrier_axis_off_grid',1),('carrier_axis_adjacent',2 if state<AXIS else -2),('carrier_axis_extreme',2*((AXIS if state!=AXIS else 0)-state))]:
                    w=t.copy();w[j]=fixed(v+delta);add(kind,a,b,' '.join(w))
            w=t.copy()
            for j in (len(coords)-1,len(coords)):
                v=parse_num(t[j]);base=coords[j-1];w[j]=fixed(base+point_offset(read_axis(v-base)^AXIS))
            add('both_axes_mutated',a,b,' '.join(w))
        if cmd=='M':start=a
        if cmd=='Z':add('contour_deleted',start,b)
    replace('whole_glyph_deleted',c.prefix[:-len('<path d="')]+'</svg>')
    for digits in (3,6):
        scale=10**(12-digits);replace(f'round_to_{digits}_decimals',re.sub(r'-?\d+\.\d{12}',lambda m:fixed(rq(parse_num(m[0]),scale)*scale),s))
    other=next(k for k in PROFILES if k!=c.glyph)
    for k,v in [('wrong_carrier',s.replace(c.profile,PROFILES[other]['profile'])),('old_A_profile',s.replace(c.profile,'SERIX-MORPH-1.6-PARAM-MICRO-A')),('extra_metadata',s.replace('</svg>','<metadata>x</metadata></svg>')),('extra_path',s.replace('</svg>','<path d="M 0 0"/></svg>')),('extra_transform',s.replace('<path ','<path transform="translate(0 0)" ')),('truncated',s[:-12]),('script',s.replace('</svg>','<script/></svg>')),('precision_loss',re.sub(r'(\.\d{6})\d{6}',r'\1',s,count=1)),('source_substitution',c.original().replace('"><path','" data-serix="'+c.profile+'"><path',1)),('fill_changed',s.replace('#cb963b','#ffffff'))]:replace(k,v)
    return ed
def reject(s):
    try:unfold(s)
    except (ValueError,UnicodeError):return
    raise AssertionError('Damaged SVG accepted')
def test(k):
    c=Codec(k);proc=subprocess.Popen(['node',str(ROOT/'test_small.js')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,cwd=ROOT)
    def b64(b):return base64.b64encode(b).decode()
    def send(q):proc.stdin.write(json.dumps({'glyph':k,**q},separators=(',',':'))+'\n')
    msgs=messages();msgs.append((b'UTF8\x00'*16384)[:65536])
    for b in msgs:
        s=c.fold(b);assert unfold(s)==b
        send({'type':'positive','b64':b64(b),'hash':hashlib.sha256(s.encode()).hexdigest()})
    counts=collections.Counter()
    for b in [*NAMED[:3],b'x'*128]:
        s=c.fold(b);ed=damage(c,s,b)
        for q in ed:
            bad=s[:q['start']]+q['replacement']+s[q['end']:];reject(bad);counts[q['kind']]+=1
        send({'type':'negative','base':s,'edits':ed})
    s=c.fold(b'shape');body=s[len(c.prefix):-len(SUFFIX)]
    for sep in ['  ','\t','\n']:
        q=c.prefix+body.replace(' ',sep)+SUFFIX;assert unfold(q)==b'shape';send({'type':'formatting','svg':q,'b64':b64(b'shape')})
    for bad in [b'',b'\xff',b'\xc0\x80',b'\xed\xa0\x80']:
        try:c.fold(bad)
        except ValueError:pass
        else:raise AssertionError('Invalid UTF8 accepted')
        send({'type':'invalid','b64':b64(bad)})
    proc.stdin.close();resp=proc.stdout.read();assert proc.wait()==0
    js=json.loads(resp)[k];assert js=={'roundtrips':len(msgs),'negative':sum(counts.values()),'formatting':3,'invalid':4}
    return {'glyph':k,'roundtrips':len(msgs),'distinct_payloads':len(set(msgs)),'negative_cases':dict(counts),'negative_total':sum(counts.values()),'formatting_cases':3,'invalid_cases':4,'javascript':js}
def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=3);p.add_argument('--glyphs',default=''.join(PROFILES));p.add_argument('--resume',action='store_true');args=p.parse_args()
    assert crc64(b'123456789')==0x6c40df5f0b497347
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        fs={ex.submit(test,k):k for k in args.glyphs if not(args.resume and (ROOT/'results'/f'{ord(k):02x}-small.json').exists())}
        for fut in as_completed(fs):
            k=fs[fut];q=fut.result();(ROOT/'results'/f'{ord(k):02x}-small.json').write_text(json.dumps(q,indent=2)+'\n');print(k,q['roundtrips'],q['negative_total'],flush=True)
if __name__=='__main__':main()
