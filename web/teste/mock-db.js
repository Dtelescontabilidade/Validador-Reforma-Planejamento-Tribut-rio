// Simulação mínima da capacidade db (mesma interface) para testar a página fora do claude.ai.
window.claude={use:async(n)=>{ if(n!=='db')return null; const store=new Map(), subs=[];
 const snap=(id,d)=>({id,exists:d!==undefined,data:()=>d,metadata:{fromCache:false,hasPendingWrites:false}});
 const notify=()=>subs.forEach(f=>f());
 const docRef=(path)=>({id:path.split('/').pop(),path,
   get:async()=>snap(path.split('/').pop(),store.get(path)),
   set:async(d)=>{store.set(path,JSON.parse(JSON.stringify(d)));notify();},
   update:async(d)=>{if(!store.has(path))throw{code:'invalid_argument'};store.set(path,{...store.get(path),...JSON.parse(JSON.stringify(d))});notify();},
   delete:async()=>{store.delete(path);notify();}});
 const coll=(path,ord,lim)=>({path,doc:(id)=>docRef(path+'/'+id),
   orderBy:(f,dir='asc')=>coll(path,[f,dir],lim),limit:(n)=>coll(path,ord,n),
   onSnapshot:(next)=>{const run=()=>{let docs=[...store.entries()].filter(([k])=>k.startsWith(path+'/')&&k.split('/').length===path.split('/').length+1).map(([k,d])=>snap(k.split('/').pop(),d));
     if(ord)docs.sort((a,b)=>(a.data()[ord[0]]>b.data()[ord[0]]?1:-1)*(ord[1]==='desc'?-1:1)); if(lim)docs=docs.slice(0,lim);
     next({docs,size:docs.length,empty:!docs.length,docChanges:()=>[],metadata:{fromCache:false,hasPendingWrites:false}});};
     subs.push(run);setTimeout(run,50);return()=>{};}});
 return {doc:docRef,collection:(p)=>coll(p)}; }};
