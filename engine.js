const LIMIT=65536, MAX_SVG=24000000, NS='http://www.w3.org/2000/svg';
const ROOT={viewBox:'-2.1 -2.1 4.2 4.2',width:'1024',height:'1024',fill:'#cb963b','data-serix':'SERIX-MORPH-1.5'};
const FONT=CAT.font,MAP=CAT.bytes,T=CAT.transforms,REVERSE=new Map(MAP.map(([k,a,b],i)=>[k+':'+a+':'+b,i]));
const SHAPES=new Map(Object.entries(FONT).map(([k,v])=>[v.d+'|'+v.norm,k]));
const EDGES=new Map();T.forEach((f,i)=>f.forEach((r,j)=>r.forEach((t,b)=>EDGES.set(t,[i,j,b]))));
const enc=new TextEncoder(),dec=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true});
function family(data,a,z){
 let h=2166136261;for(let i=a;i<z;i++)h=Math.imul(h^data[i],16777619);
 h=Math.imul(h^(h>>>16),0x85ebca6b);h=Math.imul(h^(h>>>13),0xc2b2ae35);return (h^(h>>>16))&63;
}
function crc(bytes){let c=-1;for(const b of bytes){c^=b;for(let i=0;i<8;i++)c=(c>>>1)^((c&1)?0xedb88320:0)}return (~c)>>>0}
function pack(data){
 if(!data.length||data.length>LIMIT)throw Error('Expected 1 to 65,536 UTF-8 bytes.');
 dec.decode(data);const b=new Uint8Array(data.length+4);b.set(data);new DataView(b.buffer).setUint32(data.length,crc(data));return b;
}
function childTransforms(b,a,m,z){
 const f=family(b,a,z);return [T[f][0][m-a===1?MAP[b[a]][2]:0],T[f][1][z-m===1?MAP[b[m]][2]:0]];
}
function nodeSVG(b,a,z,ids,t=null){
 let body;
 if(z-a===1){const [k,angle]=MAP[b[a]];body='<use href="#'+ids[k]+'" transform="rotate('+angle+')"/>'}
 else{const m=Math.ceil((a+z)/2),[l,r]=childTransforms(b,a,m,z);body=nodeSVG(b,a,m,ids,l)+nodeSVG(b,m,z,ids,r)}
 return '<g'+(t===null?'':' transform="'+t+'"')+'>'+body+'</g>';
}
function fold(data){
 const b=pack(data),keys=[...new Set(Array.from(b,v=>MAP[v][0]))].sort(),ids=Object.fromEntries(keys.map((k,i)=>[k,'p'+i]));
 const defs=keys.map(k=>'<path id="'+ids[k]+'" d="'+FONT[k].d+'" transform="'+FONT[k].norm+'"/>').join('');
 return '<svg xmlns="'+NS+'" '+Object.entries(ROOT).map(([k,v])=>k+'="'+v+'"').join(' ')+'><defs>'+defs+'</defs>'+nodeSVG(b,0,b.length,ids)+'</svg>';
}
function unfold(svg){
 const fail=()=>{throw Error('Invalid or damaged SERIX 1.5 glyph.')},req=v=>{if(!v)fail()};
 req(enc.encode(svg).length<=MAX_SVG&&!/<[!?]/.test(svg));
 const doc=new DOMParser().parseFromString(svg,'image/svg+xml'),root=doc.documentElement;
 const is=(e,t)=>e.localName===t&&e.namespaceURI===NS;
 const attrs=(e,expected)=>{
 const entries=Array.from(e.attributes).filter(x=>x.name!=='xmlns'||e!==root);
 return entries.length===Object.keys(expected).length&&entries.every(x=>Object.hasOwn(expected,x.name)&&expected[x.name]===x.value);
 };
 const clean=e=>req(Array.from(e.childNodes).every(x=>x.nodeType===1||(x.nodeType===3&&/^[ \t\r\n]*$/.test(x.textContent))));
 req(is(root,'svg')&&root.getAttribute('xmlns')===NS&&attrs(root,ROOT));clean(root);req(root.children.length===2);
 const defs=Array.from(root.children).find(e=>is(e,'defs')),group=Array.from(root.children).find(e=>is(e,'g'));
 req(defs&&group&&attrs(defs,{}));clean(defs);req(defs.children.length>=1&&defs.children.length<=52);
 const ids=new Map(),seen=new Set();
 for(const p of defs.children){
  clean(p);req(is(p,'path')&&p.children.length===0&&p.attributes.length===3);
  const id=p.getAttribute('id'),key=SHAPES.get(p.getAttribute('d')+'|'+p.getAttribute('transform'));
  req(id&&/^[A-Za-z_][A-Za-z0-9_-]{0,63}$/.test(id)&&key&&!ids.has(id)&&!seen.has(key));ids.set(id,key);seen.add(key);
 }
 let out=[],used=new Set();
 function node(g,d,edge=null){
  req(d<=17&&is(g,'g')&&(edge===null?attrs(g,{}):attrs(g,{transform:T[edge[0]][edge[1]][edge[2]]})));clean(g);
  if(g.children.length===1){
   req(edge!==null);const u=g.children[0];clean(u);req(is(u,'use')&&u.children.length===0&&u.attributes.length===2);
   const ref=u.getAttribute('href'),m=/^rotate\((0|72|144)\)$/.exec(u.getAttribute('transform')||'');
   req(ref&&ref[0]==='#'&&ids.has(ref.slice(1))&&m);
   const b=REVERSE.get(ids.get(ref.slice(1))+':'+m[1]+':'+edge[2]);req(b!==undefined&&out.length<LIMIT+4);
   used.add(ref.slice(1));out.push(b);return 1;
  }
  req(g.children.length===2&&(edge===null||edge[2]===0));
  const ch=Array.from(g.children),edges=ch.map(x=>EDGES.get(x.getAttribute('transform')));
  req(edges[0]&&edges[1]&&edges[0][0]===edges[1][0]&&edges[0][1]!==edges[1][1]);
  if(edges[0][1]===1){ch.reverse();edges.reverse()}
  const a=out.length,n=node(ch[0],d+1,edges[0]),m=node(ch[1],d+1,edges[1]);
  req((n===m||n===m+1)&&family(out,a,out.length)===edges[0][0]);return n+m;
 }
 node(group,0);req(used.size===ids.size&&out.length>=5&&out.length<=LIMIT+4);
 const b=Uint8Array.from(out),data=b.slice(0,-4);if(crc(data)!==new DataView(b.buffer).getUint32(b.length-4))throw Error('Checksum mismatch. The glyph may be damaged.');
 dec.decode(data);return data;
}
