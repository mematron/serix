const fs=require('fs'),vm=require('vm'),assert=require('assert/strict'),make=require('./micro52.js'),REF=require('./references.json');
const src=fs.readFileSync('SERIX_v1.6_PARAM_MICRO_52_Studio.html','utf8').match(/<script>([\s\S]*?)<\/script>/)[1],els=new Map(),blobs=new Map(),downloads=[];
function el(id){if(!els.has(id))els.set(id,{value:'',textContent:'',hidden:false,disabled:false,files:[],removeAttribute(k){delete this[k]},click(){return this.onclick?.()}});return els.get(id)}
el('carrier').value='A';el('source').value='shape';let idx=0;
const ctx={TextEncoder,TextDecoder,Uint8Array,Uint32Array,DataView,Blob,console,URL:{createObjectURL(b){const u='blob:test/'+(++idx);blobs.set(u,b);return u},revokeObjectURL(u){blobs.delete(u)}},setTimeout(f,n){if(n===20)f()},document:{getElementById:el,createElement(){return {click(){downloads.push({filename:this.download,blob:blobs.get(this.href)})}}}}};
vm.createContext(ctx);vm.runInContext(src,ctx);
(async()=>{await new Promise(r=>setImmediate(r));let count=0;
 for(const k of Object.keys(REF.glyphs)){
  el('carrier').value=k;el('carrier').onchange();el('source').value='The shape of things holds information.';el('source').oninput();await el('fold').onclick();assert.equal(el('save').disabled,false);
  el('save').onclick();const f=downloads.at(-1).blob;assert.equal(await f.text(),make(REF,k).fold(Buffer.from(el('source').value)));
  await el('unfold').onclick();assert.equal(el('output').value,el('source').value);assert.match(el('status').textContent,/Exact recovery/);
  el('carrier').value=k==='A'?'B':'A';el('carrier').onchange();el('svgFile').files=[f];await el('svgFile').onchange();assert.equal(el('carrier').value,k);assert.equal(el('output').value,'The shape of things holds information.');
  el('saveText').onclick();assert.deepEqual(Buffer.from(await downloads.at(-1).blob.arrayBuffer()),Buffer.from('The shape of things holds information.'));count++;
 }
 const b=Buffer.from('日本語 🌊\r\n'.repeat(5000));el('raw').files=[new Blob([b])];await el('raw').onchange();el('save').onclick();const f=downloads.at(-1).blob;
 await el('unfold').onclick();el('saveText').onclick();assert.deepEqual(Buffer.from(await downloads.at(-1).blob.arrayBuffer()),b);
 el('svgFile').files=[new Blob(['<svg><script/></svg>'])];await el('svgFile').onchange();assert.match(el('status').className,/err/);
 console.log(count+' carrier selection/fold/export/unfold/auto-carrier import/recovered bytes cases, UTF-8 file case, malformed import rejection. Exact inline HTML DOM/blob harness; not native browser.');
})().catch(e=>{console.error(e);process.exitCode=1})
