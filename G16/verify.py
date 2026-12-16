"""Run with Python 3.10+ without -O. Optional --font and --js perform additional checks."""
import sys,json,hashlib,subprocess,math
from pathlib import Path
from collections import Counter
from serix import G,SHA,LETTERS,ROOT,apply,evaluate,test,derive
if not __debug__: raise RuntimeError('Run without -O')
U,L=LETTERS[:26],LETTERS[26:]
font=ROOT/'ASCIISuperuser.ttf'
assert hashlib.sha256(font.read_bytes()).hexdigest()==SHA
assert json.loads((ROOT/'glyphs.json').read_text())['sha256']==SHA
if '--font' in sys.argv:
    assert derive(font)==G
    print('Font derivation matches every record.')
test()
pairs=[k+a for k in U for a in L]
doubles=[k+b+a for k in U for b in U for a in L]
vectors={}
for x in list(L)+pairs+doubles:
    y=evaluate(x)
    vectors[x]=f'{y:064x}'
    for k in x[:-1]: y=apply(k,y,True)
    assert y==evaluate(x[-1])
def changes(x):return (int(vectors[x],16)^int(vectors[x[-1]],16)).bit_count()
stats=dict(unchanged=[x for x in pairs if not changes(x)],distinct_pair_outputs=len({vectors[x] for x in pairs}),distinct_double_outputs=len({vectors[x] for x in doubles}),order_changes=sum(vectors[k+b+a]!=vectors[b+k+a] for k in U for b in U if k<b for a in L),distance=dict(sorted(Counter(map(changes,pairs)).items())),examples={x:vectors[x] for x in ['a','Aa','Ba','ABa','BAa','Dk']})
print(json.dumps(stats,indent=2))
# Independently implement the rule by rotating selected substrings.
def oracle(expr):
    state=list(format(int(G[expr[-1]]['mask'],16),'0256b'))
    for op in expr[-2::-1]:
        mask=format(int(G[op]['mask'],16),'0256b')
        ix=[i for i,v in enumerate(mask) if v=='1']
        old=[state[i] for i in ix]
        shift=G[op]['contours']
        for i,v in zip(ix,old[-shift:]+old[:-shift]): state[i]=v
    return format(int(''.join(state),2),'064x')
for k,g in G.items():
    assert g['cells']==int(g['mask'],16).bit_count()
    assert g['role']==('rotate' if k in U else 'literal')
    if k in U:
        m=g['cells']
        period=m//math.gcd(m,g['contours'])
        start=int(g['mask'],16)&-int(g['mask'],16)
        value=start
        for i in range(1,period+1):
            value=apply(k,value)
            assert (value==start)==(i==period)
for x,y in vectors.items(): assert oracle(x)==y, x
boundary={(U*3)[:64]+k:format(evaluate((U*3)[:64]+k),'064x') for k in L}
for x,y in boundary.items(): assert oracle(x)==y
assert all(vectors[x]==v for x,v in stats['examples'].items())
assert (stats['order_changes'],stats['distinct_pair_outputs'],stats['distinct_double_outputs'],len(stats['unchanged']))==(7021,672,15969,13)
assert {x:changes(x) for x in ('Aa','Ba','ABa','BAa')}=={'Aa':14,'Ba':4,'ABa':16,'BAa':16}
assert (int(vectors['ABa'],16)^int(vectors['BAa'],16)).bit_count()==4
print('Substring rotation confirmed 18,278 short programs and 26 length-limit programs. All 26 periods checked.')
if '--js' in sys.argv:
    js=(ROOT/'SERIX_G16.html').read_text(encoding='utf8').split('<script>')[1].split('</script>')[0]
    assert json.loads(js.split('const G=')[1].split(';')[0])==G
    stub='const els={},document={getElementById(k){return els[k]??={}}};\n'
    checks="""
const results=JSON.parse(require('fs').readFileSync(0,'utf8'));
for (const [x,y] of Object.entries(results)) {
 if(run(x)!==y || run(x,true)!==G[x.slice(-1)].mask)throw Error(x);
}
for(const bad of ['','A','aa','aB','3',' Aa','A'.repeat(65)+'a']){
 if(run(bad)!==undefined||el('hex').textContent!=='')throw Error('invalid input accepted');
}
console.log(Object.keys(results).length+' JavaScript forward and reverse comparisons passed.');
"""
    sys.stdout.flush()
    subprocess.run(['node','-'],input=stub+js+checks.replace("JSON.parse(require('fs').readFileSync(0,'utf8'))",json.dumps(vectors|boundary)),text=True,check=True)
