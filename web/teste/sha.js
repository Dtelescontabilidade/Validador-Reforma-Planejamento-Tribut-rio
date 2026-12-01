const fs=require('fs'),crypto=require('crypto'),S=require('../sha256.js');
let f=0;
const amostras=[Buffer.alloc(0),Buffer.from('abc'),Buffer.alloc(55,1),Buffer.alloc(56,2),Buffer.alloc(64,3),Buffer.alloc(119,4),crypto.randomBytes(1000003)];
for(const f2 of fs.readdirSync(__dirname).filter(x=>x.endsWith('.txt'))) amostras.push(fs.readFileSync(__dirname+'/'+f2));
for(const b of amostras) for(const t of [1,13,64,65536]){
  const h=S.criar(); for(let i=0;i<b.length;i+=t) h.atualizar(new Uint8Array(b.subarray(i,i+t)));
  if(h.hex()!==crypto.createHash('sha256').update(b).digest('hex')){f++;console.log('diverge',b.length,t);}
}
const big=crypto.randomBytes(64*1024*1024),t0=Date.now(),h=S.criar();for(let i=0;i<big.length;i+=1<<20)h.atualizar(new Uint8Array(big.subarray(i,i+(1<<20))));
const ok=h.hex()===crypto.createHash('sha256').update(big).digest('hex');
console.log(f?`${f} divergências`:`SHA-256 OK em ${amostras.length} amostras × 4 tamanhos`, `| 64 MB em ${Date.now()-t0} ms, confere: ${ok}`);
