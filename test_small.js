const readline=require('readline'),assert=require('assert/strict'),crypto=require('crypto'),make=require('./micro52.js'),refs=require('./references.json');
const hash=s=>crypto.createHash('sha256').update(s).digest('hex'),cache=new Map();let counts={};
const get=k=>{if(!cache.has(k))cache.set(k,make(refs,k));return cache.get(k)};
(async()=>{for await(const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})){
 const q=JSON.parse(line),c=get(q.glyph);counts[q.glyph]??={roundtrips:0,negative:0,formatting:0,invalid:0};
 const n=counts[q.glyph];
 if(q.type==='positive'){const b=Buffer.from(q.b64,'base64'),s=c.fold(b);assert.equal(hash(s),q.hash);assert.deepEqual(Buffer.from(make.unfold(refs,s)),b);n.roundtrips++}
 else if(q.type==='negative'){for(const x of q.edits){const s=q.base.slice(0,x.start)+x.replacement+q.base.slice(x.end);assert.throws(()=>make.unfold(refs,s),q.glyph+' '+x.kind);n.negative++}}
 else if(q.type==='formatting'){assert.deepEqual(Buffer.from(make.unfold(refs,q.svg)),Buffer.from(q.b64,'base64'));n.formatting++}
 else if(q.type==='invalid'){assert.throws(()=>c.fold(Buffer.from(q.b64,'base64')));n.invalid++}
 else throw Error('Unknown test')
 }console.log(JSON.stringify(counts))})().catch(e=>{console.error(e);process.exitCode=1})
