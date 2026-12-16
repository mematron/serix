"""SERIX geometric profile 0.1. Run python serix.py Aa, or python serix.py --test."""
import json,sys,string,hashlib,random
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SHA='acf912f0658b864eb8857197376c7ff1090e86d5364c2e09d72176d070fc032e'
LETTERS=string.ascii_uppercase+string.ascii_lowercase

def derive(file):
    from fontTools.ttLib import TTFont
    from fontTools.pens.basePen import BasePen
    from fontTools.pens.svgPathPen import SVGPathPen
    if hashlib.sha256(Path(file).read_bytes()).hexdigest()!=SHA:
        raise ValueError('Font fingerprint mismatch')
    font=TTFont(file)
    gs=font.getGlyphSet()
    assert font['head'].unitsPerEm==1000
    class Lines(BasePen):
        def __init__(self):
            super().__init__(gs)
            self.edges=[]
        def _moveTo(self,p):
            self.start=self.last=p
        def _lineTo(self,p):
            self.edges.append((self.last,p))
            self.last=p
        def _closePath(self):
            self._lineTo(self.start)
        def _qCurveToOne(self,b,c):
            a=self.last
            for t in range(1,17):
                u=16-t
                self._lineTo(tuple((u*u*x+2*u*t*y+t*t*z)/256 for x,y,z in zip(a,b,c)))
    result={}
    for k in LETTERS:
        name=font.getBestCmap()[ord(k)]
        g=font['glyf'][name]
        pen=Lines()
        gs[name].draw(pen)
        svg=SVGPathPen(gs)
        gs[name].draw(svg)
        pts=[xy for edge in pen.edges for xy in edge]
        xs,ys=zip(*pts)
        cx=(min(xs)+max(xs))/2
        cy=(min(ys)+max(ys))/2
        side=max(max(xs)-min(xs),max(ys)-min(ys))
        mask=0
        for row in range(16):
            y=cy+(15-2*row)*side/32
            for col in range(16):
                x=cx+(2*col-15)*side/32
                winding=0
                for (a,b),(c,d) in pen.edges:
                    if min(b,d)<=y<max(b,d):
                        cross=(c-a)*(y-b)-(x-a)*(d-b)
                        if d>b and cross>0: winding+=1
                        if b>d and cross<0: winding-=1
                mask=mask*2+int(winding!=0)
        result[k]=dict(mask=f'{mask:064x}',contours=g.numberOfContours,
                       cells=mask.bit_count(),role='rotate' if k.isupper() else 'literal',
                       path=svg.getCommands(),square=[cx,cy,side])
    return result

def slots(g):
    return [i for i in range(256) if int(g['mask'],16)>>(255-i)&1]

def apply(k,state,inverse=False):
    if k not in string.ascii_uppercase or not 0<=state<2**256: raise ValueError('Invalid operation or state')
    g=G[k]
    p=slots(g)
    n=g['contours']*(-1 if inverse else 1)
    out=state
    for j,i in enumerate(p):
        dst=255-p[(j+n)%len(p)]
        out=(out&~(1<<dst))|(((state>>(255-i))&1)<<dst)
    return out

def evaluate(expr):
    if not 1<=len(expr)<=65 or expr[-1] not in string.ascii_lowercase or any(c not in string.ascii_uppercase for c in expr[:-1]):
        raise ValueError('Expected 0 to 64 uppercase keys followed by one lowercase key')
    state=int(G[expr[-1]]['mask'],16)
    for k in reversed(expr[:-1]): state=apply(k,state)
    return state

def test():
    if not __debug__: raise RuntimeError("Tests require assertions. Run without -O.")
    assert len(G)==52 and len({v['mask'] for v in G.values()})==52
    rng=random.Random(52)
    for k in string.ascii_uppercase:
        assert 0<G[k]['contours']<G[k]['cells']
        for s in [1<<i for i in range(256)]+[rng.getrandbits(256) for _ in range(128)]:
            y=apply(k,s)
            assert y.bit_count()==s.bit_count() and apply(k,y,True)==s
        for a in string.ascii_lowercase:
            assert apply(k,evaluate(k+a),True)==evaluate(a)
    for bad in ('','A','aa','aB','3',' Aa','A'*65+'a'):
        try: evaluate(bad)
        except ValueError: continue
        raise AssertionError(bad)
    assert evaluate('ABa')!=evaluate('BAa')
    print('52 unique masks. 6,656 basis tests, 3,328 random tests and 676 letter pairs passed.')
if __name__=='__main__' and sys.argv[1:2]==['--derive']:
    G=derive(sys.argv[2])
    (ROOT/'glyphs.json').write_text(json.dumps(dict(sha256=SHA,profile='SERIX-G16-0.1',glyphs=G),indent=2))
else:
    G=json.loads((ROOT/'glyphs.json').read_text())['glyphs']
if __name__=='__main__':
    if sys.argv[1:2] in (['--test'],['--derive']): test()
    else:
        s=evaluate(sys.argv[1] if len(sys.argv)>1 else 'Aa')
        print(f'{s:064x}')
