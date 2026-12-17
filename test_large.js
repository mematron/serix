const fs=require('fs'),assert=require('assert/strict'),crypto=require('crypto'),make=require('./micro52.js'),refs=require('./references.json');
const [k,payloadFile,hashFile,damageFile]=process.argv.slice(2),c=make(refs,k),b=fs.readFileSync(payloadFile),expected=JSON.parse(fs.readFileSync(hashFile));
const hash=s=>crypto.createHash('sha256').update(s).digest('hex');const t=performance.now(),s=c.fold(b),fold=(performance.now()-t)/1000;
assert.equal(hash(s),expected.svg_sha256);assert.equal(s.length,expected.svg_bytes);
const t2=performance.now();assert.deepEqual(Buffer.from(make.unfold(refs,s)),b);const unfold=(performance.now()-t2)/1000;
const cases=JSON.parse(fs.readFileSync(damageFile));
for(const q of cases){const bad=s.slice(0,q.start)+q.replacement+s.slice(q.end);assert.throws(()=>make.unfold(refs,bad),q.kind)}
console.log(JSON.stringify({glyph:k,payload_bytes:b.length,svg_sha256:hash(s),svg_bytes:s.length,fold_seconds:fold,unfold_seconds:unfold,damage_cases:cases.length}));
