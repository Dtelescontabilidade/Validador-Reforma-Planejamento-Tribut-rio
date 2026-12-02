# TAX_RULES.md — Registro de regras tributárias

Atualizado em 01/12/2026 (v0.2.0). As regras de planejamento da §6 estão implementadas em motor, em estado **Em testes**; nenhuma está `validado_profissional`.
Este registro define o que será implementado, com fonte, status de validação e dúvidas abertas.

## Status possíveis
`rascunho` → `fonte_secundaria` (descrita por fonte não oficial) → `texto_oficial_conferido` → `validado_profissional` → `implementado` → `testado`

Uma regra só pode ser implementada a partir de `texto_oficial_conferido` e só pode ir para produção em `validado_profissional`.

---

## 1. Base normativa identificada

| Norma | Situação verificada em 01/12/2026 | Uso |
|---|---|---|
| EC 132/2023 | Vigente | Fundamento constitucional da Reforma |
| LC 214/2025 (16/01/2025) | Vigente; alterada pela LC 227/2026 em diversos dispositivos | IBS, CBS, IS, transição |
| **Decreto 12.955, de 29/04/2026** | Regulamento da CBS, publicado no DOU de 30/04/2026 | Regulamentação da CBS (inclui crédito sobre estoque) |
| Decreto 13.075, de 21/07/2026 | Altera o Decreto 12.955/2026 | Verificar dispositivos alterados |
| Resolução CGIBS nº 6/2026 | Regulamento do IBS | Fase 7 |
| LC 123/2006 + Resoluções CGSN | Vigentes | Simples Nacional |
| IN RFB nº 2.229/2024 | CNPJ alfanumérico a partir de jul/2026 | Validação cadastral |

Fontes desta verificação: registros da Câmara dos Deputados e do Senado para o Decreto 12.955/2026, página do Planalto do Decreto 13.075/2026, e notícias da Agência Gov e do CRC-SP. Os textos integrais ainda precisam ser carregados na base legislativa (Fase 6) a partir da fonte oficial.

---

## 2. REGRA EST-01 — Crédito presumido de CBS sobre estoque (art. 381 da LC 214/2025)

**Status:** `fonte_secundaria` — descrição abaixo compilada de publicações técnicas (Econet, Taxup, Simtax) e **pendente de conferência literal** contra o texto oficial no Planalto e contra os arts. 605–611 do Regulamento da CBS (Decreto 12.955/2026, numeração citada por fonte secundária).

### 2.1 Quem pode apropriar
Contribuinte **sujeito ao regime regular da CBS** em 2027, sobre o estoque de bens materiais existente em **01/01/2027**.

### 2.2 Hipóteses (incisos do caput — alternativas, basta uma)
| Código | Hipótese (paráfrase) | Teste no sistema |
|---|---|---|
| EST-01-I | Contribuinte que, em 31/12/2026, estava no **regime cumulativo** de PIS/COFINS, quanto a bens que não geraram crédito | `enquadramentos_tributarios(2026).regime_pis_cofins = cumulativo` (com evidências de 0110, ECF 0010 e apurações) |
| EST-01-II | Bens sujeitos, **na aquisição**, à **substituição tributária ou incidência monofásica** de PIS/COFINS | Tratamento na entrada (CST/natureza do crédito no documento de aquisição + base legal por NCM) |
| EST-01-III | **Parcela** de bem sujeita a **vedação parcial** de crédito | Proporção vedada — ver dúvida D-03 |

### 2.3 Exclusões (§ 1º e regulamento)
- Aquisição com **alíquota zero, isenção, suspensão ou não incidência** de PIS/COFINS (teste pela carga **na entrada**, não pela natureza do produto).
- Bens de **uso e consumo pessoal** (art. 57 da LC 214/2025).
- **Ativo imobilizado** e imóveis.
- Bens **usados** (exige-se bem novo).
- Também exigido: bem adquirido de PJ domiciliada no País ou importado, destinado a revenda, produção ou prestação de serviço a terceiros.

### 2.4 Cálculo (§ 3º)
| Origem | Fórmula | Parâmetro |
|---|---|---|
| Adquirido no País | valor do estoque elegível × **9,25%** | `CBS_ESTOQUE_PERC_NACIONAL = 0,0925` — natureza `parametro_legal` |
| Importado | **PIS/Pasep-Importação + Cofins-Importação efetivamente pagos** | Sem percentual; exige comprovação documental. Fonte secundária indica exclusão do adicional de Cofins-Importação — D-05 |

O percentual de 9,25% é específico deste crédito e **não** é alíquota da CBS.
A forma de apuração/valoração do estoque em 01/01/2027 depende de **ato do Poder Executivo** (§ 2º) — D-02.

### 2.5 Apropriação, parcelas e uso
| Item | Regra | Parâmetro |
|---|---|---|
| Prazo para apurar e apropriar | Até o último dia de **junho de 2027** | `CBS_ESTOQUE_PRAZO_APROPRIACAO = 2027-06-30` |
| Utilização | **12 parcelas mensais, iguais e sucessivas**, a partir do período de apuração **seguinte** ao da apropriação | `CBS_ESTOQUE_NUM_PARCELAS = 12` |
| Forma de uso | **Somente compensação com débitos da CBS**; vedados ressarcimento e compensação com IBS ou outros tributos (§ 4º) | — |
| Preferência | Créditos do capítulo de transição têm preferência na compensação sobre créditos de CBS do art. 53 (art. 382) | — |
| Extinção | **5 anos** contados do último dia do período de apuração da apropriação (art. 383) | `CBS_ESTOQUE_PRAZO_EXTINCAO_ANOS = 5` |
| Alteração pela LC 227/2026 | Fonte secundária afirma que o art. 381 **não** foi alterado | Conferir no texto compilado |

### 2.6 Separação obrigatória no motor (Seção 9.5)
1. Crédito presumido de CBS sobre estoque (esta regra).
2. Créditos ordinários remanescentes de PIS/COFINS (arts. 378–380 — regra futura EST-02).
3. Créditos ordinários de IBS/CBS.
4. Crédito de ICMS-ST em 31/12/2032 (LC 227/2026, arts. 142–145, segundo fonte secundária) — fora do escopo de 2027; registrar.

---

## 3. Regras cadastrais

| Código | Regra | Status |
|---|---|---|
| CAD-01 | Validação de CNPJ numérico e alfanumérico: posições 1–12 em [0-9A-Z], DV numérico por módulo 11 com valor do caractere = código ASCII − 48 | **Implementado e testado** (`app/domain/cnpj.py`); confere com o exemplo público 12.ABC.345/01DE-35. Conferir contra especificação técnica oficial da RFB |
| CAD-02 | Classificação do fornecedor perante IBS/CBS (4 classes da Seção 5.1), com vigência da opção | `rascunho` — fonte oficial da opção a identificar (INTEGRATIONS.md §2) |
| CAD-03 | Regime em 31/12/2026: cruzar 0110 (EFD-Contribuições), 0010 (ECF), apurações M200/M600 e ECD; divergência gera pendência | `rascunho` |

## 4. Regras estruturais SPED (Fase 1)

| Código | Regra | Status |
|---|---|---|
| SPED-01 | Identificação do tipo pelo leiaute do 0000 | Implementado e testado |
| SPED-02 | Conferência de QTD_LIN (9999) e de QTD_REG_BLC (9900) com o conteúdo lido | Implementado e testado |
| SPED-03 | Versão do leiaute compatível com o período (tabela oficial) | Fase 3 |

---

## 5. Dúvidas abertas que podem alterar resultados (exigem validação antes da Fase 5)

| ID | Dúvida | Impacto | Responsável sugerido |
|---|---|---|---|
| D-01 | Texto literal do art. 381 (caput, incisos, §§ 1º a 4º) e dos arts. 605–611 do Decreto 12.955/2026 com a redação do Decreto 13.075/2026 | Toda a regra EST-01 | Equipe tributária |
| D-02 | Método de valoração do estoque em 01/01/2027 definido pelo ato do Poder Executivo: custo de aquisição? com ou sem ICMS recuperável, IPI, frete? Exige novo inventário? Aceita o Bloco H de 31/12/2026? | Base de cálculo | Equipe tributária |
| D-03 | Hipótese III: como medir a "parcela sujeita a vedação parcial" (critério de rateio) | Base de cálculo | Equipe tributária |
| D-04 | Empresas com receitas nos dois regimes de PIS/COFINS em 2026 (regime misto): como segregar o estoque | Elegibilidade | Equipe tributária |
| D-05 | Importados: incluir ou não o adicional de Cofins-Importação; tratamento de importação por conta e ordem/encomenda | Valor do crédito | Equipe tributária |
| D-06 | Bens adquiridos de optantes do Simples Nacional (sem destaque de PIS/COFINS) nas hipóteses I e II | Elegibilidade | Equipe tributária |
| D-07 | Prova da tributação na aquisição quando o documento de entrada não está no período importado (estoque antigo) — aceitar NCM + legislação como `estimado`? | Confiança/pendências | Equipe tributária + produto |
| D-08 | Regra de arredondamento (por item ou no total; meio-par ou truncamento) e das parcelas (diferença de centavos na última parcela?) | Valor das parcelas | Equipe tributária |
| D-09 | Monofásico na aquisição para Lucro Real (não cumulativo) — confirmar enquadramento na hipótese II | Elegibilidade | Equipe tributária |

Até a resposta, o motor marcará os itens afetados como `pendente` e não somará seu crédito ao "crédito validado".

---

## 6. Regras de planejamento implementadas (v0.2.0 — comércio, ano-calendário 2026)

Implementadas por decisão do usuário (DEC-008/DEC-009) a partir de legislação consolidada, conferida nesta data por fontes secundárias e publicações da Receita Federal. **Status de todas: `implementado` e `testado` quanto ao cálculo; conferência literal do texto oficial e `validado_profissional` pendentes (B-10).** Código: `backend/app/domain/planejamento/` (referência) e `web/simulacao.js`.

| Código | Regra | Fundamento |
|---|---|---|
| PLA-01 | Simples, Anexo I: alíquota efetiva = (RBT12 × nominal − parcela a deduzir) ÷ RBT12, por faixa (4% a 19%); tabelas inalteradas desde a LC 155/2016 | LC 123/2006, art. 18 e Anexo I |
| PLA-02 | Simples: teto R$ 4,8 mi; acima do sublimite de R$ 3,6 mi o ICMS sai do DAS | LC 123/2006, arts. 3º, II, 13-A e 19 |
| PLA-03 | Simples, Anexo I: CPP no DAS; sem contribuições a terceiros | LC 123/2006, art. 13, VI e § 3º |
| PLA-04 | Presumido (revenda): presunção 8% (IRPJ) e 12% (CSLL); IRPJ 15% + adicional 10% acima de R$ 60 mil/trimestre; CSLL 9%; limite R$ 78 mi | Lei 9.249/1995, arts. 3º, 15 e 20; Lei 9.430/1996, arts. 1º, 4º, 25 e 29; Lei 9.718/1998, art. 13; Lei 7.689/1988 |
| PLA-05 | Presumido: +10% nos percentuais de presunção sobre a receita acima de R$ 5 mi/ano (R$ 1,25 mi/trimestre); IRPJ desde jan/2026, CSLL desde abr/2026. Há liminares (TRF-3) suspendendo para contribuintes específicos | LC 224/2025, art. 4º, § 4º, VII e § 5º; Decreto 12.808/2025 |
| PLA-06 | PIS/COFINS cumulativo 0,65% e 3%; não cumulativo 1,65% e 7,6% com créditos sobre compras e despesas permitidas; ICMS destacado fora da base do débito e do crédito | Leis 9.718/1998, 10.637/2002, 10.833/2003 e 14.592/2023; STF RE 574.706 (Tema 69) |
| PLA-07 | INSS patronal: 20% + RAT sobre a folha, terceiros (padrão 5,8% para comércio, editável), 20% sobre pró-labore | Lei 8.212/1991, art. 22 |
| PLA-08 | Crédito do comprador: Real — ICMS + PIS/COFINS (inclusive de fornecedor do Simples); Presumido — só ICMS; Simples — nenhum; fornecedor do Simples — ICMS pelo percentual da nota | Leis 10.637/2002 e 10.833/2003, art. 3º; LC 123/2006, art. 23 |
| PLA-09 | Calendário da Reforma: 2026 teste (CBS 0,9%, IBS 0,1%, dispensa de recolhimento); 2027–28 CBS plena, PIS/COFINS extintos, IBS 0,1%; 2029–32 ICMS/ISS a 90/80/70/60% e IBS a 10/20/30/40%; 2033 ICMS/ISS extintos | EC 132/2023; LC 214/2025, arts. 343, 344, 346–348, 361–364, 501 e 508 |

Premissas do motor (exibidas na tela): receita e custos uniformes no ano (RBT12 = receita anual); CMV = compras; só mercadorias tributadas normalmente (sem monofásico, ST ou alíquota zero); arredondamento meio-para-cima por tributo; saldos credores não aproveitados; sem compensação de prejuízos; ICMS por alíquota e crédito médios informados.
