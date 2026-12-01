# INTEGRATIONS.md — Integrações externas

Atualizado em 01/12/2026 · Nenhuma integração externa está ativa na Fase 1.

**Regras gerais**
1. Nenhuma consulta é simulada. Toda chamada real gera uma linha em `consultas_externas` (provedor, recurso, chave, resposta bruta, status). Dado sem consulta = `confianca = nao_confirmado`.
2. Credenciais apenas em variáveis de ambiente (`.env`) ou cofre de segredos.
3. Captchas não são contornados. Fonte com captcha = consulta manual assistida ou provedor autorizado.
4. Cada provedor fica atrás de uma interface (`integrations/<recurso>/base.py`) para troca sem impacto nos motores.
5. Os itens marcados **"a validar"** dependem de confirmação técnica (URL, formato, termos de uso) antes da implementação — não foram presumidos.

## 1. Dados cadastrais de CNPJ (Fase 2)

| Opção | Oficial? | Custo | Autenticação | Uso previsto |
|---|---|---|---|---|
| **Dados Abertos do CNPJ** (Receita Federal) — arquivos em lote com empresas, estabelecimentos, CNAEs e indicadores do Simples/MEI | Sim | Gratuito | Não | **Base principal**: carga periódica em tabela local; consulta instantânea e sem limite. Defasagem de até ~1 mês — data de referência gravada em cada consulta |
| **API Consulta CNPJ do SERPRO** | Sim (prestador oficial) | Pago por consulta | Contrato + token | Consulta em tempo real quando a defasagem não for aceitável |
| Provedores privados agregadores (ex.: BrasilAPI e serviços comerciais) | Não | Variável | Variável | Apenas complementar, marcado como `nao_confirmado` até conferência com base oficial |

Pendências: confirmar layout vigente dos arquivos de dados abertos e o tratamento do **CNPJ alfanumérico** (a partir de jul/2026) nesses arquivos. *A validar.*

## 2. Simples Nacional e opção pelo regime regular de IBS/CBS (Fase 2)

- **Optante pelo Simples / MEI e datas:** disponível nos Dados Abertos do CNPJ (arquivo do Simples). Consulta individual no Portal do Simples Nacional possui captcha — não automatizável.
- **Opção do optante pelo regime regular de IBS/CBS:** a consulta de CNPJ **não** prova essa opção (Seção 5.1). Não foi identificada, até esta data, fonte oficial pública automatizável para essa informação. Alternativas tecnicamente viáveis, em ordem de força probatória:
  1. fonte oficial do CGSN/Receita, quando disponibilizada (*a identificar e validar*);
  2. declaração formal do fornecedor anexada como evidência (upload);
  3. indício documental: destaque de IBS/CBS nas NF-e emitidas pelo fornecedor → `confianca = estimado`, nunca `confirmado`.
- Enquanto não houver fonte oficial, a classificação padrão é `nao_confirmada`.

## 3. NCM, TEC, TIPI e CEST (Fase 4)

| Fonte | Conteúdo | Forma | Status |
|---|---|---|---|
| Portal Único Siscomex — classificação fiscal | Nomenclatura NCM vigente, com vigências | Download público | *A validar formato e URL* |
| Receita Federal — TIPI | Alíquotas de IPI por NCM e Ex-tarifários | Publicação oficial (arquivos) | *A validar* |
| CONFAZ — convênios de ST/CEST | Segmentos e CEST | Publicação oficial | *A validar* |
| Tabelas de produtos monofásicos e alíquota zero de PIS/COFINS | Leis e decretos por NCM | Base legislativa própria (Fase 6), curada | Curadoria manual com validação profissional |

O NCM nunca concede benefício sozinho (Seção 6.1): a regra exige NCM **e** condições (destinação, operação, vigência).

## 4. Portal SPED — leiautes e tabelas (Fase 3)

Manuais de leiaute (EFD ICMS/IPI, EFD-Contribuições, ECD, ECF) e tabelas auxiliares (CST, CFOP, natureza de base de crédito, versões de leiaute por período). Uso: tabela local `versoes_leiaute` (tipo, versão, vigência) e especificações de registro versionadas no código, com teste por versão. Obtenção automatizada das tabelas: *a validar* (o PVA distribui as tabelas por servidor próprio; avaliar se há uso permitido). Alternativa garantida: carga manual versionada no repositório.

## 5. Legislação (Fase 6)

| Fonte | Uso | Forma |
|---|---|---|
| Planalto | Texto compilado de leis, LC e decretos federais | HTML público — coleta com controle de versão (hash) e data de captura |
| Câmara (Legislação Informatizada) / Senado (dados abertos) | Metadados, publicação original, alterações | Páginas e APIs de dados abertos — *a validar* |
| LexML | Identificação padronizada de normas | Interface de busca — *a validar* |
| Comitê Gestor do IBS | Regulamento do IBS (ex.: Resolução CGIBS nº 6/2026) e atos | Publicação oficial |
| CGSN | Resoluções do Simples Nacional | Publicação oficial |
| CONFAZ, SEFAZ estaduais, municípios | ICMS, ISS | Curadoria por UF/município conforme carteira |

Monitoramento (Seção 19): coleta agendada → comparação por hash → diff por dispositivo → alerta e lista de análises afetadas. **Nunca** reprocessa cálculos históricos automaticamente.

## 6. Documentos fiscais eletrônicos (avaliação futura)

NF-e/NFC-e (XML), NFS-e Nacional e CT-e: importação de XML pelo usuário é viável sem integração. Consulta direta às APIs das administrações tributárias exige certificado digital do contribuinte e autorização — fora do escopo inicial.

## 7. Calculadora oficial do IBS/CBS (Fase 7)

A Receita Federal disponibilizou ferramentas públicas de cálculo para a Reforma. Avaliar uso como **conferência independente** do motor próprio (não como motor principal). *A validar: disponibilidade de API, termos de uso e cobertura.*

## 8. Inteligência artificial — API Claude (Fase 9)

- SDK oficial `anthropic`; chave em `ANTHROPIC_API_KEY`; desligado por padrão (`AI_ENABLED=false`).
- Uso exclusivo por *tool use* sobre os motores internos (ARCHITECTURE.md §7).
- Minimização: só agregados e dados necessários; sem CPF de pessoas físicas; registro de cada chamada.
- Consentimento por organização antes de habilitar (LGPD).

## 9. Matriz-resumo

| Integração | Gratuita | Exige autenticação | Exige contratação | Fase |
|---|---|---|---|---|
| Dados Abertos CNPJ | ✔ | — | — | 2 |
| SERPRO Consulta CNPJ | — | ✔ | ✔ | 2 (opcional) |
| Opção regime regular IBS/CBS (Simples) | ? | ? | ? | 2 — fonte a identificar |
| NCM / TIPI / CEST | ✔ | — | — | 4 |
| Portal SPED (leiautes/tabelas) | ✔ | — | — | 3 |
| Legislação (Planalto, Câmara, Senado, CGIBS, CGSN) | ✔ | — | — | 6 |
| Calculadora IBS/CBS (RFB) | ✔ | *a validar* | — | 7 |
| API Claude | — | ✔ | ✔ | 9 |
