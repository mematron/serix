// Node test shim. The production decoder uses the standard browser DOMParser.
const fs=require('fs'),path=require('path'),crypto=require('crypto');
const xml=require('xml-js'),sax=require('sax');
const input=JSON.parse(fs.readFileSync(0,'utf8'));
function element(n,ns=''){
 const attr=n.attributes||{};ns=attr.xmlns||ns;
 const arr=Object.entries(attr).map(([name,value])=>({name,value}));
 const childNodes=(n.elements||[]).map(x=>x.type==='element'?element(x,ns):({nodeType:x.type==='text'?3:8,textContent:x.text||''}));
 return {localName:n.name,namespaceURI:ns,attributes:arr,childNodes,children:childNodes.filter(x=>x.nodeType===1),nodeType:1,getAttribute(k){return Object.hasOwn(attr,k)?attr[k]:null}};
}
class DOMParser{
 parseFromString(s){try{if(!s.trim().endsWith('</svg>'))throw Error('closure');const parser=sax.parser(true);let depth=0;parser.onopentag=()=>depth++;parser.onclosetag=()=>depth--;parser.write(s).close();if(depth!==0)throw Error('unclosed');const r=xml.xml2js(s,{compact:false,alwaysChildren:true,ignoreComment:false});const e=r.elements.filter(x=>x.type==='element');if(e.length!==1)throw Error('root');return {documentElement:element(e[0])}}catch(e){return {documentElement:element({name:'parsererror'})}}}
}
const CAT=JSON.parse(fs.readFileSync(path.join(__dirname,'catalog.json'),'utf8'));
const code=fs.readFileSync(path.join(__dirname,'engine.js'),'utf8');
eval(code+`
for(const c of input.cases){
 const b=Uint8Array.from(Buffer.from(c.payload_hex,'hex')),s=fold(b);
 if(crypto.createHash('sha256').update(s).digest('hex')!==c.sha256)throw Error('Encoder mismatch '+c.length);
 if(!Buffer.from(unfold(s)).equals(Buffer.from(b)))throw Error('Decoder mismatch '+c.length);
}
if(dec.decode(unfold(input.reordered))!=='cat')throw Error('reordered');
for(const [i,x] of input.bad.entries()){let rejected=false;try{unfold(x)}catch{rejected=true}if(!rejected)throw Error('Malformed accepted '+i)}
console.log(input.cases.length+' cross-engine deterministic SVG and recovery cases passed (Node + xml-js DOM shim); reordered and renamed case passed; '+input.bad.length+' invalid cases rejected.');
`);
