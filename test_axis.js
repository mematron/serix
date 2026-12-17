const make=require('./micro52.js'),refs=require('./references.json');
const c=make(refs,'A'),n=2**24-1;
for(let v=0;v<=n;v++)if(c.axis(2*v-n)!==v)throw Error(v);
console.log('JavaScript: all 16,777,216 scalar states passed.');
