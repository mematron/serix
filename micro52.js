/* Exact fixed-point SERIX Micro 52. Never decode using SVG floating geometry. */
'use strict';
function makeMicro52(REF,glyph="A"){
 const R=REF.glyphs[glyph];if(!R)throw Error("Unknown Library glyph");
 const P=10**REF.precision_digits,U=P/REF.source_scale,UB=BigInt(U),AXIS=2**REF.axis_bits-1,
 HEADER=REF.frame_header_bytes,
 NS='http://www.w3.org/2000/svg',PREFIX='<svg xmlns="'+NS+'" viewBox="'+R.viewBox+'" width="1024" height="1024" fill="#cb963b" data-serix="'+R.profile+'"><path d="',SUFFIX='"/></svg>';
 const enc=new TextEncoder(),dec=new TextDecoder('utf-8',{fatal:true,ignoreBOM:true});
 function req(ok,msg){if(!ok)throw Error(msg)}
 const MASK=(1n<<64n)-1n,POLY=0x42f0e1eba9ea3693n,TH=new Uint32Array(256),TL=new Uint32Array(256);
 for(let i=0;i<256;i++){let c=BigInt(i)<<56n;for(let j=0;j<8;j++)c=((c<<1n)&MASK)^((c>>63n)?POLY:0n);TH[i]=Number(c>>32n);TL[i]=Number(c&0xffffffffn)}
 function crc64(data){let hi=0,lo=0;for(const b of data){const i=(hi>>>24)^b;hi=((hi<<8)|(lo>>>24))^TH[i];lo=(lo<<8)^TL[i]}return (BigInt(hi>>>0)<<32n)|BigInt(lo>>>0)}
 function rq(v,d){const a=BigInt(v)*UB,b=BigInt(d),r=(2n*(a<0n?-a:a)+b)/(2n*b);return Number(a<0n?-r:r)}
 function fixed(v){req(Number.isSafeInteger(v),'Coordinate overflow');const s=String(Math.abs(v)).padStart(13,'0');return (v<0?'-':'')+s.slice(0,-12)+'.'+s.slice(-12)}
 function parseNum(s){req(typeof s==='string'&&/^-?(?:0|[1-9][0-9]{0,3})\.[0-9]{12}$/.test(s),'Noncanonical decimal coordinate');const a=Number(s.replace('.',''));req(Number.isSafeInteger(a)&&!Object.is(a,-0),'Noncanonical coordinate');return a}
 const rows=[];let prev=null,W=0;
 for(const [cmd,...vals] of R.commands){const ps=[];for(let i=0;i<vals.length;i+=2)ps.push(vals.slice(i,i+2));
  if(cmd==='M'||cmd==='Z'){rows.push([cmd,ps,0]);if(cmd==='M')prev=ps[0];continue}
  const q=[prev,...ps];let w=0;for(let i=1;i<q.length;i++)w+=Math.abs(q[i][0]-q[i-1][0])+Math.abs(q[i][1]-q[i-1][1]);req(w>0,'Degenerate source segment');rows.push([cmd,q,w]);W+=w;prev=ps.at(-1)
 }
 function* plan(n){let acc=0,last=0,ordinal=0;
  for(const [cmd,q,w] of rows){if(cmd==='M'){yield ['M',q[0].map(x=>x*U),null];continue}if(cmd==='Z'){yield ['Z',[],null];continue}
   acc+=w;const cur=Number(BigInt(n)*BigInt(acc)/BigInt(W)),p=cur-last+1;last=cur;
   const exact=BigInt(p)*BigInt(p)*BigInt(32768)>BigInt(Number.MAX_SAFE_INTEGER),T=exact?BigInt:Number,np=T(p),two=T(2);
   if(cmd==='L'){const [a,b]=q.map(v=>v.map(T));let x=a[0]*np,y=a[1]*np,dx=b[0]-a[0],dy=b[1]-a[1];
    for(let j=1;j<=p;j++){x+=dx;y+=dy;yield ['L',[rq(x,np),rq(y,np)],j<p?ordinal++:null]}}
   else{const [a,b,c]=q.map(v=>v.map(T)),d=np*np;let x=a[0]*d,y=a[1]*d,ux=a[0]-two*b[0]+c[0],uy=a[1]-two*b[1]+c[1];
    let hx=np*(b[0]-a[0]),hy=np*(b[1]-a[1]),dx=two*hx+ux,dy=two*hy+uy;
    for(let j=1;j<=p;j++){const cx=x+hx,cy=y+hy;x+=dx;y+=dy;yield ['Q',[rq(cx,d),rq(cy,d),rq(x,d),rq(y,d)],j<p?ordinal++:null];hx+=ux;hy+=uy;dx+=two*ux;dy+=two*uy}}
  }req(ordinal===n,'Carrier count mismatch')
 }
 function frame(data){req(data.length>=1,'Empty payload');dec.decode(data);
  const raw=new Uint8Array(Math.ceil((data.length+HEADER)/6)*6),d=new DataView(raw.buffer);raw.set([77,53,50,raw.length-data.length-HEADER]);d.setBigUint64(4,crc64(data));raw.set(data,HEADER);return raw}
 function axis(v){const x=v+AXIS;req(Number.isSafeInteger(x)&&x>=0&&x<=2*AXIS&&x%2===0,'Carrier offset off grid');return x/2}
 function read24(a,i){return a[i]*65536+a[i+1]*256+a[i+2]}
 function put24(a,i,v){a[i]=v>>>16;a[i+1]=v>>>8;a[i+2]=v}
 function fold(data){const raw=frame(data),out=[];
  for(const [cmd,coords,i] of plan(raw.length/6)){if(i!==null){const k=6*i;coords[coords.length-2]+=2*read24(raw,k)-AXIS;coords[coords.length-1]+=2*read24(raw,k+3)-AXIS}out.push([cmd,...coords.map(fixed)].join(' '))}
  const svg=PREFIX+out.join(' ')+SUFFIX;return svg
 }
 // Sequential scanner avoids a second large array of string tokens.
 function unfold(svg){req(typeof svg==='string','Expected SVG string');req(!/[^\x00-\x7f]/.test(svg),'Non-ASCII SVG syntax');svg=svg.replace(/^[ \t\r\n]+|[ \t\r\n]+$/g,'');req(svg.startsWith(PREFIX)&&svg.endsWith(SUFFIX),'Noncanonical SVG wrapper or wrong profile');
  const body=svg.slice(PREFIX.length,-SUFFIX.length);let count=0;req(!/[^MLQZ0-9 .\t\r\n-]/.test(body),'Invalid SVG path syntax');
  for(let i=0;i<body.length;i++){const c=body.charCodeAt(i);if(c===77||c===76||c===81||c===90)count++}
  const n=count-rows.length;req(n>=3,'Carrier point count out of bounds');
  let pos=0;function next(){while(pos<body.length&&/\s/.test(body[pos]))pos++;if(pos===body.length)return null;const a=pos;while(pos<body.length&&!/\s/.test(body[pos]))pos++;return body.slice(a,pos)}
  const raw=new Uint8Array(n*6);
  for(const [cmd,expected,i] of plan(n)){req(next()===cmd,'Unexpected path command/contour structure');const vals=expected.map(()=>parseNum(next()));
   if(i===null)req(vals.every((v,j)=>v===expected[j]),'Original geometry or fixed control changed');
   else{req(vals.slice(0,-2).every((v,j)=>v===expected[j]),'Derived quadratic control changed');const z=vals.length;put24(raw,i*6,axis(vals[z-2]-expected[z-2]));put24(raw,i*6+3,axis(vals[z-1]-expected[z-1]))}
  }
  req(next()===null,'Extra path tokens');const d=new DataView(raw.buffer),pad=raw[3],l=raw.length-HEADER-pad,crc=d.getBigUint64(4);
  req(raw[0]===77&&raw[1]===53&&raw[2]===50&&pad<=5&&l>=1&&raw.subarray(HEADER+l).every(x=>x===0),'Invalid frame or padding');
  const data=raw.slice(HEADER,HEADER+l);req(crc64(data)===crc,'CRC-64 mismatch');dec.decode(data);return data
 }
 function original(){return PREFIX.replace(' data-serix="'+R.profile+'"','')+R.commands.map(([cmd,...coords])=>[cmd,...coords.map(v=>fixed(v*U))].join(' ')).join(' ')+SUFFIX}
 return {fold,unfold,original,crc64,enc,dec,plan,axis,PREFIX,SUFFIX,glyph}
}
function unfoldMicro52(REF,svg){const m=/data-serix="SERIX-MORPH-1\.6-PARAM-MICRO-52-([A-Za-z])"/.exec(svg.slice(0,1024));if(!m)throw Error('Unknown profile');return makeMicro52(REF,m[1]).unfold(svg)}
if(typeof module!=='undefined'){module.exports=makeMicro52;module.exports.unfold=unfoldMicro52}
