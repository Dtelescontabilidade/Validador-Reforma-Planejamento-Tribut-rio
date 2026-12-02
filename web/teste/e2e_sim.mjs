import { chromium } from '/home/claude/.npm-global/lib/node_modules/playwright/index.mjs';
const dir = new URL('..', import.meta.url).pathname;
const b = await chromium.launch(); const erros = [];
for (const [w, h, tema] of [[1280, 900, 'light'], [390, 844, 'dark']]) {
  const p = await b.newPage({ viewport: { width: w, height: h }, colorScheme: tema });
  p.on('pageerror', e => erros.push(String(e))); p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.addInitScript({ path: dir + 'teste/mock-db.js' });
  await p.goto('file://' + dir + 'index.html#simulacoes');
  await p.waitForFunction(() => document.querySelector('#estado').hidden);
  await p.waitForTimeout(300);
  console.log(w, 'título:', await p.textContent('#sim-titulo'));
  console.log(w, 'lede:', await p.textContent('#sim-lede'));
  const tab = await p.$$eval('#sim-tabela tr', rs => rs.map(r => [...r.cells].map(c => c.textContent.trim()).join(' | ')));
  if (w === 1280) console.log(tab.join('\n'));
  if (w === 1280) console.log((await p.$$eval('#forn-tabela tbody tr', rs => rs.map(r => r.textContent.replace(/\s+/g, ' ').trim()))).join('\n'));
  await p.screenshot({ path: `${dir}teste/sim-topo-${w}.png` });
  await p.screenshot({ path: `${dir}teste/sim-${w}.png`, fullPage: true });
  // cenários prontos
  await p.click('[data-preset=sublimite]'); await p.waitForTimeout(150);
  console.log(w, 'sublimite →', await p.textContent('#sim-titulo'), '|', (await p.textContent('#sim-alerta-geral')).slice(0, 80));
  await p.click('[data-preset=lc224]'); await p.waitForTimeout(150);
  console.log(w, 'LC 224 →', await p.textContent('#sim-titulo'), '| Simples:', await p.textContent('.reg.inel .v'));
  // edição manual com valor inválido e depois válido
  await p.fill('#s-receita_bruta', 'abc'); await p.waitForTimeout(100);
  console.log(w, 'inválido →', await p.textContent('#sim-msg'));
  await p.fill('#s-receita_bruta', '2.000.000,00'); await p.waitForTimeout(100);
  console.log(w, 'R$ 2 mi →', await p.textContent('#sim-titulo'));
  await p.selectOption('#ref-reg', 'lucro_real'); await p.waitForTimeout(100);
  console.log(w, 'reforma 2029:', await p.$eval('#ref-tabela tbody tr:nth-child(4)', r => r.textContent.replace(/\s+/g, ' ').slice(0, 90)));
  await p.goto('file://' + dir + 'index.html#painel'); await p.waitForTimeout(200);
  await p.screenshot({ path: `${dir}teste/painel-${w}.png` });
  console.log(w, 'largura', await p.evaluate(() => document.documentElement.scrollWidth));
}
console.log('Erros JS:', erros.length ? erros : 'nenhum'); await b.close();
