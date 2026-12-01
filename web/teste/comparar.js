const fs=require('fs'),N=require('../nucleo.js');
const esp=JSON.parse(fs.readFileSync(__dirname+'/esperado.json','utf8'));
const ord=o=>Array.isArray(o)?o.map(ord):(o&&typeof o==='object')?Object.fromEntries(Object.keys(o).sort().map(k=>[k,ord(o[k])])):o;
let falhas=0;
for(const k of Object.keys(esp)){
  const buf=fs.readFileSync(__dirname+'/'+k+'.txt');
  for(const tam of [7,4096,1<<20]){ // pedaços de tamanhos diferentes
    const d=N.criarDetector();
    for(let i=0;i<buf.length;i+=tam) d.adicionar(new Uint8Array(buf.subarray(i,i+tam)));
    const a=JSON.stringify(ord(d.finalizar())), e=JSON.stringify(ord(esp[k]));
    if(a!==e){falhas++;console.log('DIVERGE',k,tam,'\n JS:',a,'\n PY:',e);}
  }
}
// CNPJ
const casos=[['12.ABC.345/01DE-35',true],['11.222.333/0001-81',true],['11.222.333/0001-82',false],['12abc34501de35',true],['12ABC34501DE3A',false],['00000000000000',false],['11222333000#81',false]];
for(const [c,ok] of casos) if(N.cnpjValido(c)!==ok){falhas++;console.log('CNPJ diverge',c);}
console.log(falhas?`${falhas} divergências`:`OK: ${Object.keys(esp).length} casos × 3 tamanhos de pedaço idênticos ao Python; CNPJ OK`);
process.exit(falhas?1:0);
