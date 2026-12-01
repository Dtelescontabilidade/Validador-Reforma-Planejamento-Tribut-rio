import { chromium } from '/home/claude/.npm-global/lib/node_modules/playwright/index.mjs';
import fs from 'fs';
const dir='/home/claude/web-artifact';
const b=await chromium.launch(); const erros=[];
for (const [w,h,tema] of [[1280,860,'light'],[390,844,'dark']]) {
  const p=await b.newPage({viewport:{width:w,height:h},colorScheme:tema});
  p.on('pageerror',e=>erros.push(String(e))); p.on('console',m=>{if(m.type()==='error')erros.push(m.text())});
  await p.addInitScript({path:dir+'/teste/mock-db.js'});
  await p.goto('file://'+dir+'/index.html#empresas');
  await p.waitForFunction(()=>document.querySelector('#estado').hidden);
  await p.fill('#e-razao','Comercial Fictícia Ltda'); await p.fill('#e-cnpj','11.222.333/0001-81'); await p.fill('#e-uf','sp');
  await p.click('#b-empresa'); await p.waitForSelector('text=Empresa cadastrada.');
  await p.fill('#e-razao','Teste'); await p.fill('#e-cnpj','11.222.333/0001-82'); await p.click('#b-empresa');
  console.log('CNPJ inválido →', await p.textContent('#msg-empresa'));
  await p.goto('file://'+dir+'/index.html#arquivos'); await p.waitForFunction(()=>document.querySelector('#estado').hidden);
  // a recarga zera o mock: recadastra para o restante do teste
  await p.evaluate(async()=>{const db=await claude.use('db');});
  await p.setInputFiles('#i-arq',['EFD_ICMS_IPI_dez2026.txt','EFD_CONTRIB_dez2026.txt','EFD_ICMS_IPI_corrompido.txt','EFD_outra_empresa.txt','desconhecido.txt','EFD_ICMS_IPI_dez2026_retificadora.txt'].map(f=>dir+'/teste/'+f));
  await p.waitForFunction(()=>document.querySelectorAll('#imp .tag').length===6,null,{timeout:20000});
  await p.setInputFiles('#i-arq',[dir+'/teste/EFD_ICMS_IPI_dez2026.txt']);
  await p.waitForFunction(()=>document.querySelectorAll('#imp .tag').length===7);
  console.log('Importações:', (await p.$$eval('#imp .tag',e=>e.map(x=>x.textContent))).join(' | '));
  const btn=await p.$('.b-cad-arq'); if(btn){await btn.click(); await p.waitForTimeout(300);}
  await p.click('details summary >> nth=0').catch(()=>{});
  await p.screenshot({path:`${dir}/shots/arquivos-${w}.png`,fullPage:true});
  await p.goto('file://'+dir+'/index.html#painel'); await p.waitForTimeout(300);
  await p.screenshot({path:`${dir}/shots/painel-${w}.png`,fullPage:true});
  console.log('Largura do documento',w,'→',await p.evaluate(()=>document.documentElement.scrollWidth));
}
console.log('Erros JS:', erros.length? erros : 'nenhum'); await b.close();
