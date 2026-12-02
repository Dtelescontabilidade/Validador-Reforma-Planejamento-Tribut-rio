# ROADMAP.md — Controle central do desenvolvimento

Atualizado em 01/12/2026 · Software v0.2.0 · Revisão do documento: r6 · **Fase atual: 1 concluída · 7 e 8 antecipadas em parte (comércio, 2026, só lei firme) → próxima: 2**

> **Este documento é a referência permanente do desenvolvimento.** Ele é a fonte única de verdade sobre o que está feito, o que está em andamento, o que está bloqueado e o que vem a seguir. Em caso de conflito entre o ROADMAP e qualquer outra anotação, conversa ou documento, vale o ROADMAP — e o conflito deve ser corrigido aqui primeiro.

## 0. Regras permanentes de uso

### 0.1. Início de qualquer sessão ou etapa de trabalho
1. Ler este ROADMAP antes de qualquer outra ação (status da fase, §3 funcionalidades, §7 bloqueios, §8 decisões).
2. Ler em seguida apenas os documentos que a tarefa exige: `TAX_RULES.md` (regras e dúvidas D-xx), `ARCHITECTURE.md`, `DATABASE.md`, `INTEGRATIONS.md`, `TESTING.md`.
3. Confirmar que a tarefa pertence à fase atual ou a uma antecipação registrada em §8. Trabalho fora disso exige registro de decisão antes de começar.
4. Confirmar onde está o código-fonte (§10) e partir da versão mais recente.

### 0.2. Durante o desenvolvimento
- Funcionalidade iniciada → estado `Em desenvolvimento` neste documento **no mesmo dia**.
- Dúvida tributária ou técnica que possa alterar resultados → registrar em `TAX_RULES.md` (§5, novo D-xx) e referenciar aqui na funcionalidade e em §7. Não inventar solução.
- Nenhum módulo dependente avança sem que a dependência atinja o critério de aceite de §5 (regra do prompt mestre, item 25).

### 0.3. Ao concluir uma entrega
1. Atualizar o estado da funcionalidade em §3.
2. Atualizar data, versão e revisão no cabeçalho.
3. Registrar a entrega no `CHANGELOG.md` com a mesma versão.
4. Registrar em §9 (histórico de revisões) o que mudou neste documento.
5. Se a fase fechou: marcar critério de aceite de §5 com ✅, mover o cabeçalho para a próxima fase e reescrever §6 (próximos passos).
6. Fazer commit no Git e, quando houver repositório remoto, enviar.

### 0.4. Regras de mudança de estado

| Estado | Quando usar | Exige |
|---|---|---|
| Não iniciado | Nenhum código ou artefato produzido | — |
| Em desenvolvimento | Código em escrita | Funcionalidade com ID F-xxx |
| Em testes | Código completo, testes automatizados escritos | Testes passando |
| Validado | Resultado conferido contra resultado esperado conhecido | Evidência registrada em `TESTING.md` (para cálculos tributários: conferência por profissional) |
| Concluído | Validado + documentado + integrado | Docs atualizados, CHANGELOG |
| Pendente de validação externa | Depende de fonte oficial, norma ou resposta de especialista | Referência a D-xx ou à fonte faltante |

Uma funcionalidade de cálculo tributário **nunca** passa a `Concluído` sem passar por `Validado`.

Toda regra implementada no backend que também exista na versão navegador (`web/`) só é considerada concluída quando as duas versões passam no mesmo teste de comparação.

### 0.5. O que não muda sem registro em §8
Escopo de fase, ordem das fases, caminho crítico, tecnologia principal, fontes de dados oficiais e qualquer premissa tributária.

## 1. Fases

| Fase | Escopo | Status | Complexidade | Esforço estimado* | Depende de |
|---|---|---|---|---|---|
| 1 | Arquitetura, estrutura, banco, documentação | **Concluído** | M | — | — |
| 2 | Cadastro e consultas (CNPJ, CNAE, Simples, participantes) | Não iniciado | M | 3–4 sem. | 1 |
| 3 | Interpretadores (EFD ICMS/IPI, Contribuições, ECD, ECF, balancetes) | Não iniciado | GG | 8–10 sem. | 1 |
| 4 | Inteligência fiscal (produtos, NCM, CST, CFOP, cruzamentos, benefícios) | Não iniciado | GG | 8–10 sem. | 3, 6 (base mínima) |
| 5 | Estoque e créditos (Bloco H, planilha, elegibilidade, cálculo, parcelas) | Não iniciado | G | 5–6 sem. | 3, 4, D-01…D-09 |
| 6 | Motor legislativo (repositório, versionamento, vigência, monitoramento) | Não iniciado | G | 5–6 sem. | 1 |
| 7 | Reforma Tributária (IBS, CBS, IS, transição 2026–2033, cadeia) | Em desenvolvimento (calendário legal pronto; valores aguardam alíquotas — B-09) | GG | 8–10 sem. | 4, 6 |
| 8 | Planejamento (Simples, Presumido, Real, comparativos) | Em desenvolvimento (comércio, 2026 — DEC-009) | G | 6–8 sem. | 3, 6 |
| 9 | Relatórios, dashboards, PPTX, assistente IA | Não iniciado | G | 6–8 sem. | 5, 7, 8 |
| 10 | Segurança, LGPD, testes de aceitação, produção | Não iniciado | M | 4–5 sem. | todas |

\* Uma equipe de 2–3 desenvolvedores com apoio de especialista tributário. Estimativa de ordem de grandeza, a recalibrar ao fim da Fase 2.

**Antecipação recomendada (proposta, aguardando decisão — ver §8, DEC-002):** a Fase 5 (créditos de estoque) tem prioridade de negócio e prazo legal (apropriação até 30/06/2027). Caminho crítico proposto: **2 → 3 (só Bloco 0, C, H e 0110/M do Contribuições) → base mínima da 6 (art. 381 e normas citadas) → 5**, deixando ECD/ECF completos e o restante da Fase 4 para depois. Isso permite entregar o crédito de estoque por volta do fim do 1º trimestre de 2027, desde que as dúvidas D-01 a D-09 (TAX_RULES.md) sejam respondidas em paralelo.

## 2. Entregas da Fase 1

- [x] Arquitetura em camadas e diagrama de módulos (ARCHITECTURE.md)
- [x] Modelo de dados com 33 tabelas e migração Alembic testada (upgrade/downgrade/check)
- [x] Estrutura de pastas backend + frontend + infraestrutura (docker-compose, Dockerfile, Makefile, .env.example)
- [x] Autenticação JWT + Argon2id, papéis, isolamento por organização, trilha de auditoria
- [x] Cadastro manual de empresas e estabelecimentos com validação de CNPJ numérico e alfanumérico
- [x] Importação de arquivos com SHA-256, controle de duplicidade e armazenamento imutável
- [x] Identificação automática de EFD ICMS/IPI, EFD-Contribuições, ECD e ECF (tipo, CNPJ, período, versão, finalidade) e conferência estrutural do Bloco 9
- [x] Painel com métricas reais (as de fases futuras retornam vazio, nunca zero)
- [x] Worker Celery + Redis operacional (tarefa executada no teste ponta a ponta)
- [x] 47 testes automatizados contra PostgreSQL real
- [x] Documentos de controle: ROADMAP, ARCHITECTURE, DATABASE, INTEGRATIONS, TAX_RULES, TESTING, CHANGELOG, DEPLOYMENT
- [x] Código versionado em Git e publicado no GitHub (v0.1.1)

## 3. Lista de funcionalidades

Estados: Não iniciado · Em desenvolvimento · Em testes · Validado · Concluído · Pendente de validação externa (regras em §0.4)

| ID | Funcionalidade | Fase | Estado |
|---|---|---|---|
| F-000 | Versionamento do código em repositório Git remoto | 1 | Concluído (GitHub, 01/12/2026) |
| F-001 | Autenticação, papéis e isolamento por organização | 1 | Concluído |
| F-002 | Cadastro manual de empresa/estabelecimentos | 1 | Concluído |
| F-003 | Validação de CNPJ alfanumérico | 1 | Pendente de validação externa (conferir especificação RFB) |
| F-004 | Upload, hash, duplicidade, armazenamento imutável | 1 | Concluído |
| F-005 | Identificação de tipo/CNPJ/período/versão (0000) | 1 | Concluído |
| F-006 | Conferência estrutural 9900/9999 | 1 | Concluído |
| F-007 | Trilha de auditoria | 1 | Concluído (base) |
| F-008 | Painel resumo | 1 | Concluído |
| F-009 | Implantação via Docker Compose | 1 | Em testes (falhou na primeira tentativa do usuário em 01/12/2026; erro a diagnosticar — B-07) |
| F-015 | Versão navegador (página no claude.ai): empresas, importação/conferência de SPED, painel | 1 | Concluído (`web/`; detector JS idêntico ao Python em 15 casos) |
| F-016 | Identidade visual Planning no sistema (Nunito, teal #00C896, logo, tabelas no padrão da marca) | 1 | Concluído (v0.2.0) |
| F-010 | Carga dos Dados Abertos do CNPJ | 2 | Não iniciado |
| F-011 | Consulta de CNPJ via provedor contratado (opcional) | 2 | Não iniciado |
| F-012 | Situação no Simples / MEI de participantes | 2 | Não iniciado |
| F-013 | Opção pelo regime regular de IBS/CBS | 2 | Pendente de validação externa (fonte oficial) |
| F-014 | Confronto CNAE × operações (CFOP/produtos) | 2–4 | Não iniciado |
| F-020 | Interpretador EFD ICMS/IPI (0, C, E, H, K) | 3 | Não iniciado |
| F-021 | Interpretador EFD-Contribuições (0, A, C, F, M, 1) | 3 | Não iniciado |
| F-022 | Interpretador ECD | 3 | Não iniciado |
| F-023 | Interpretador ECF | 3 | Não iniciado |
| F-024 | Importação de balancetes e mapeamento de planos de contas | 3 | Não iniciado |
| F-025 | Tabela de versões de leiaute por período | 3 | Não iniciado |
| F-026 | Consolidação original × retificadora | 3 | Não iniciado (regra simples "mais recente vigente" já ativa) |
| F-030 | Cadastro central de produtos e divergências entre SPEDs | 4 | Não iniciado |
| F-031 | Pesquisa e conferência de NCM | 4 | Não iniciado |
| F-032 | Classificação tributária por produto (PIS/COFINS, ICMS, IPI) | 4 | Não iniciado |
| F-033 | Cruzamento EFD ICMS/IPI × Contribuições | 4 | Não iniciado |
| F-034 | Identificação do regime em 31/12/2026 com evidências | 4 | Não iniciado |
| F-040 | Inventário: Bloco H → tabelas de inventário | 5 | Não iniciado |
| F-041 | Modelo XLSX de inventário + assistente de importação | 5 | Não iniciado |
| F-042 | Motor de elegibilidade art. 381 | 5 | Pendente de validação externa (D-01…D-09) |
| F-043 | Cálculo do crédito (nacional 9,25% / importado) | 5 | Pendente de validação externa |
| F-044 | Cronograma de 12 parcelas e controle de utilização | 5 | Não iniciado |
| F-045 | Relatório de crédito de estoque | 5 | Não iniciado |
| F-050 | Repositório de normas versionado | 6 | Não iniciado |
| F-051 | Monitoramento legislativo e alertas | 6 | Não iniciado |
| F-060 | Simulação IBS/CBS/IS 2026–2033 | 7 | Em desenvolvimento (calendário legal e frações de ICMS/PIS/COFINS em R$ prontos; CBS/IBS em R$ aguardam B-09) |
| F-061 | Impacto na cadeia (fornecedores/clientes, Simples) | 7 | Não iniciado |
| F-062 | Simuladores de preço, fornecedor, crédito e cenários | 7–8 | Em desenvolvimento (fornecedor e cenários por edição de dados: em testes; preço: aguarda B-09; crédito de estoque: aguarda B-02) |
| F-070 | Simples Nacional (anexos, faixas, Fator R, sublimites) | 8 | Em testes (Anexo I, teto e sublimite; Anexos II–V e Fator R pendentes; validação profissional — B-10) |
| F-071 | Lucro Presumido | 8 | Em testes (comércio, trimestral, LC 224/2025; validação profissional — B-10) |
| F-072 | Lucro Real | 8 | Em testes (comércio, trimestral, PIS/COFINS não cumulativo; sem e-Lalur detalhado; validação profissional — B-10) |
| F-073 | Comparativo e recomendação com restrições legais | 8 | Em testes (comparativo com elegibilidade e alertas; sem recomendação automática) |
| F-080 | 11 relatórios técnicos (PDF/XLSX/DOCX) | 9 | Não iniciado |
| F-081 | Apresentação executiva PPTX | 9 | Não iniciado |
| F-082 | Plano de implementação personalizado | 9 | Não iniciado |
| F-083 | Assistente IA com ferramentas | 9 | Não iniciado |
| F-090 | RLS, criptografia em repouso, MFA, LGPD | 10 | Não iniciado |

## 4. Riscos

### Técnicos
| Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|
| Perda do código por ausência de repositório remoto (já ocorreu uma vez: Fase 1 remontada em 01/12/2026) | Baixa | Alto | Código no GitHub (§10); toda entrega termina com commit e push (§0.3) |
| Variação de leiaute entre versões e períodos | Alta | Alto | Especificação de registro versionada + teste por versão + tabela oficial de versões |
| Volume de EFD (milhões de linhas) | Alta | Médio | Leitura em fluxo, Polars, `COPY` em lote, particionamento |
| Ausência de fonte oficial automatizável para opção do Simples pelo regime regular IBS/CBS | Alta | Alto | Classe `nao_confirmada` padrão; evidência documental; revisão quando a fonte existir |
| Dependência de provedores pagos de CNPJ | Média | Médio | Dados Abertos como base; interface de provedor substituível |
| Arquivos incompletos/corrompidos | Alta | Médio | Conferência 9900/9999 já implementada; pendências explícitas |
| Arquivos sem documentos de entrada do estoque antigo | Alta | Alto | Confiança `estimado`/`pendente`; relatório de evidências faltantes |
| Uso indevido de IA para cálculo | Média | Alto | Arquitetura de ferramentas; números só de motores; testes de resposta |

### Tributários
| Risco | Prob. | Impacto | Mitigação |
|---|---|---|---|
| Regulamentação ainda em alteração (LC 227/2026, Decreto 13.075/2026, atos CGIBS) | Alta | Alto | Base legislativa com vigência; monitoramento; nenhuma regra sem texto oficial conferido |
| Interpretações divergentes (hipótese III, regime misto, importados) | Alta | Alto | Dúvidas formalizadas (TAX_RULES §5); itens `pendente` fora do "crédito validado" |
| Classificação NCM incorreta na origem | Alta | Médio | Achados de NCM; nunca conceder benefício só pelo NCM |
| Alíquotas de referência IBS/CBS ainda não fixadas para todos os anos | Alta | Médio | Parâmetros `estimado` separados de `legal`; cenários |
| Projeções interpretadas como direito reconhecido | Média | Alto | Regra 10: rótulos, potencial × validado × aprovado; aprovação humana |

## 5. Critérios de validação por fase

| Fase | Critério de aceite |
|---|---|
| 1 | Testes verdes contra PostgreSQL; migração upgrade/downgrade/check; isolamento entre organizações testado; nenhuma credencial no código ✅ (reconferido na v0.1.1) |
| 2 | Para uma amostra de ≥ 50 CNPJs, dados idênticos à fonte oficial na data de referência; toda consulta registrada |
| 3 | Para arquivos reais anonimizados de cada tipo e versão: contagem por registro = 9900; totais de C190/E110/M200/M600/J100/J150 reproduzidos ao centavo |
| 4 | Achados conferidos por especialista em amostra; taxa de falso positivo documentada |
| 5 | Casos-teste com resultado esperado calculado manualmente por especialista (cenários 1, 4, 5, 6, 7, 8, 9, 10 do TESTING.md) reproduzidos ao centavo, incluindo parcelas |
| 6 | Vigência correta em consultas por data; diff de alteração detectado em norma de teste |
| 7–8 | Comparativos conferidos por especialista em ≥ 3 empresas reais de regimes diferentes |
| 9 | Relatórios com memória de cálculo e fundamento em 100% dos valores; assistente sem número fora de ferramenta em bateria de perguntas |
| 10 | Teste de intrusão, revisão LGPD, backup/restauração testados |

## 6. Próximos passos

1. Tornar o repositório do GitHub privado (B-08).
2. Especialista tributário conferir o comparativo de regimes com 3 empresas reais e o texto oficial das normas de TAX_RULES §6 (B-10).
3. Responder às dúvidas D-01 a D-09 (B-02) — libera o crédito de estoque.
4. Decidir sobre DEC-002 (ordem das fases restantes) agora que parte das Fases 7 e 8 foi antecipada.
5. Fase 2: provedor de CNPJ (B-03) e carga dos Dados Abertos.
6. Fase 3: arquivos SPED reais anonimizados (B-05) para levar o comparativo a usar dados da escrituração, em vez de digitados.
7. Ampliar o planejamento: Anexos II a V e Fator R do Simples; serviços e indústria no Presumido e no Real.

## 7. Bloqueios e pendências abertas

| ID | Pendência | Bloqueia | Responsável | Aberta em | Situação |
|---|---|---|---|---|---|
| B-01 | Código sem repositório **remoto** | Continuidade entre sessões e máquinas | Usuário (criar repositório / conectar GitHub) | 01/12/2026 | **Resolvida** em 01/12/2026 — código no GitHub (§10) |
| B-08 | Repositório no GitHub com visibilidade pública | Sigilo do código e futuros arquivos de teste | Usuário (Settings → Change visibility → Private) | 01/12/2026 | Aberta |
| B-02 | Dúvidas tributárias D-01 a D-09 (TAX_RULES §5) | F-042, F-043, Fase 5 | Especialista tributário | 01/12/2026 | Aberta |
| B-03 | Escolha do provedor de dados de CNPJ | F-010, F-011 | Usuário | 01/12/2026 | Aberta |
| B-04 | Fonte oficial para opção pelo regime regular de IBS/CBS no Simples | F-013 | Externa (RFB/CGSN) | 01/12/2026 | Aberta |
| B-05 | Arquivos SPED reais anonimizados para testes | Critério de aceite da Fase 3 | Usuário | 01/12/2026 | Aberta |
| B-06 | Conferência da especificação oficial do CNPJ alfanumérico | F-003 | Desenvolvimento | 01/12/2026 | Aberta |
| B-09 | Alíquotas de referência da CBS e do IBS não fixadas | Valores de CBS/IBS (F-060), simulador de preços | Externa (Senado/TCU) | 01/12/2026 | Aberta |
| B-10 | Validação profissional dos motores de regimes em ≥ 3 empresas reais e conferência do texto oficial das normas usadas (TAX_RULES §6) | Estado `Validado` de F-070 a F-073 | Especialista tributário | 01/12/2026 | Aberta |
| B-07 | Docker não funcionou no computador do usuário | F-009 | Desenvolvimento (precisa da mensagem de erro) | 01/12/2026 | Aberta — contornada pela versão navegador (DEC-006) |

## 8. Registro de decisões

| ID | Data | Decisão | Origem | Situação |
|---|---|---|---|---|
| DEC-001 | 01/12/2026 | ROADMAP.md é a referência permanente do desenvolvimento e fonte única de verdade de status, regido pelas regras de §0 | Usuário | Aprovada |
| DEC-002 | 01/12/2026 | Antecipar a Fase 5 pelo caminho crítico 2 → 3 parcial → 6 mínima → 5 | Proposta técnica (§1) | Aguardando decisão do usuário |
| DEC-003 | 01/12/2026 | Stack: Python/FastAPI, PostgreSQL, Celery/Redis, React/TypeScript/Tailwind (conforme prompt mestre §20) | Fase 1 | Aprovada |
| DEC-004 | 01/12/2026 | Cálculos tributários apenas por motores determinísticos; IA só interpreta e apresenta | Prompt mestre §15 e §22 | Aprovada |
| DEC-005 | 01/12/2026 | Remontar o código da Fase 1 a partir da documentação (código anterior indisponível) e versionar em Git | Usuário ("execute a montagem do programa") | Executada (v0.1.1) |
| DEC-007 | 01/12/2026 | Aplicar a identidade visual Planning ao sistema (skill planning-brand) | Usuário | Executada (v0.2.0) |
| DEC-008 | 01/12/2026 | Simulações com empresa de demonstração (dados fictícios) e somente lei firme: nada estimado para CBS/IBS nem para o crédito de estoque | Usuário | Aprovada |
| DEC-009 | 01/12/2026 | Antecipar parte das Fases 7 e 8 (comércio, 2026) antes das Fases 2–6, a pedido do usuário ("rode todas as fases"); motores entram como `Em testes` e só passam a `Validado` com B-10 | Usuário | Aprovada |
| DEC-006 | 01/12/2026 | Uso diário pelo navegador via página no claude.ai, sem instalação; o backend Python continua sendo o sistema principal e a referência dos motores. Lógica portada para JS deve ficar idêntica ao Python, com teste de comparação | Usuário ("Versão no Claude") | Aprovada |

## 9. Histórico de revisões deste documento

| Revisão | Data | Alteração |
|---|---|---|
| r1 | 01/12/2026 | Criação ao fim da Fase 1 |
| r2 | 01/12/2026 | Formalizado como referência permanente: regras de uso (§0), bloqueios (§7), registro de decisões (§8), histórico (§9), localização dos artefatos (§10); incluída F-000 e risco de perda de código |
| r3 | 01/12/2026 | Montagem do programa (v0.1.1): código remontado e versionado em Git local; 47 testes; F-000 em desenvolvimento; F-009 e B-07 (Docker) incluídos; DEC-005; regra 0.1.4 e 0.3.6 |
| r4 | 01/12/2026 | Código publicado no GitHub: F-000 concluída, B-01 resolvida, B-08 (visibilidade pública) aberta, §10 com o endereço do repositório |
| r5 | 01/12/2026 | Versão navegador publicada (F-015, DEC-006); B-07 atualizada (Docker falhou no computador do usuário) |
| r6 | 01/12/2026 | v0.2.0: identidade Planning (F-016), motores de regimes e fornecedores e calendário da Reforma (F-060, F-062, F-070 a F-073 em testes); DEC-007 a DEC-009; B-09 e B-10 |

## 10. Localização dos artefatos

| Artefato | Local | Situação |
|---|---|---|
| Documentos de controle | `docs/` no repositório **e** Projeto "Validador Planejamento Reforma & Planejamento Tributário", pasta `plataforma/` (espelho) | Ativo — o do repositório prevalece; o do Projeto é atualizado junto |
| Código-fonte (backend, frontend, infraestrutura, testes) | GitHub: https://github.com/Dtelescontabilidade/Validador-Reforma-Planejamento-Tribut-rio — ramo `main` | Ativo; cópia local do usuário em `Documentos\GitHub\Validador-Reforma-Planejamento-Tribut-rio` (GitHub Desktop) |
| Versão navegador (uso diário) | https://claude.ai/artifact/QWtVY21YxJygfYiwwsbGHm — fonte em `web/` | Ativa; privada ao dono |
| Arquivos SPED de teste anonimizados | A definir (nunca no repositório público) | Pendente (B-05) |
