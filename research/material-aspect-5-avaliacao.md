# Material 5 — Avaliação: plano executável a partir do roadmap (Fases 0–5)

**Fonte primária:** `Skill Multiagente de Escrita Humana.md`, §6 "Roadmap de Implementação, Avaliação e Evolução Contínua (Fases 0 a 5)" (linhas 468–584), tabela de resumo (575–582) e *works cited* (586–746). Números de apoio vêm de §3 (matriz R0–R3), §4 (orçamentos de tamanho) e §5 (protótipo do linter), sempre que a §6 depende deles.
**Natureza deste arquivo:** não é resumo. É a tradução da §6 em plano de avaliação executável: o que medir, com que instrumento, com quantas amostras, com que limiar de decisão e com que artefato de saída.
**Convenções de rotulagem**

| Rótulo | Significado |
| :-- | :-- |
| `[DOC]` | Número, limiar ou exigência **explícitos** na fonte. Nada foi arredondado nem "melhorado". |
| `[DER]` | Decisão ou aritmética **derivada por nós**, com a premissa declarada na mesma linha/nota. |
| `[GAP]` | A fonte **não fixa**. Propomos default executável para destravar a implementação. |

**Regra de integridade numérica:** todo limiar da fonte aparece aqui com o valor original; onde derivamos um número novo, ele é marcado `[DER]` e acompanhado da conta ou da premissa.

---

## 0. Sumário executivo — o que este plano decide

1. A avaliação tem **três camadas independentes** que não se substituem: determinística (linter), pareada cega com juiz LLM *cross-family*, e banca humana cega `[DOC]`.
2. O **gate de qualidade** é a camada humana; o juiz LLM é *proxy* com intervalo de confiança, nunca o decisor final `[DER]` — nas batalhas subjetivas do levantamento da Arena, a concordância entre juiz automático e humano ficou em **56,9% a 60,6%** `[DOC]`.
3. O corpus de referência é **30 a 50 textos humanos PT-BR**, cobrindo **R0–R3 × short/medium/long**, com **≥5 amostras** da voz desejada `[DOC]`; operacionalizamos em **36 células (12 × 3) + 4 de voz = 40** `[DER]`.
4. O baseline é **vanilla, 15 prompts, sem skill** `[DOC]`, medido em palavras, CV, clichês e custo `[DOC]`.
5. A suíte de disparo tem **20 consultas**: **8–10** que devem ativar e **8–10** *near-misses* que não devem `[DOC]`, com precisão **≥90%** `[DOC]` e **100% dos near-misses revisados manualmente** `[DOC]`.
6. A camada determinística roda **≥30 casos × 3–5 rodadas** `[DOC]`, com aprovação **≥90%** e **desvio padrão <5%** `[DOC]`.
7. A camada pareada exige **inversão A/B e B/A** e trata qualquer inversão como empate `[DOC]`, com ***position consistency* ≥85%** `[DOC]`.
8. A camada humana exige **20 a 30 pares cegos**, **2 ou 3 leitores experientes** `[DOC]`, e **vitória ≥65% sobre o baseline** `[DOC]`.
9. **30 casos dão sinal direcional, não prova de ≥90%**: o IC95% de Wilson para 27/30 é 74%–97% `[DER]`; para sustentar o gate com limite inferior ≥85% são necessários ~200 casos `[DER]`.
10. Os **20–30 pares** humanos rendem poder de **~63%–88%** para 65% vs 50% `[DER]`; para ≥90% de poder em qualquer cenário de empate, planejar **~50 pares** `[DER]`.
11. Operação contínua: queda **<10 pp** após troca de modelo, re-benchmark em **até 7 dias** `[DOC]`; redução de custo nunca é aceita sem reexecutar a bateria de *evals* `[DOC]`.
12. Tudo é versionado e hashado: modelo, prompt do juiz, SKILL.md, linter, corpus e splits `[DER]` — sem isso o benchmark não é reproduzível.

---

## 1. As seis fases como pipeline de avaliação

### 1.1 Visão de conjunto

| # | Fase | Janela | Objetivo de avaliação | Entregável de avaliação | Critério de saída (Go) | Métricas obrigatórias |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| 0 | Descoberta & Baseline | Semana 1 `[DOC]` | Fixar a referência empírica antes de escrever o SKILL.md | Corpus PT-BR **30–50** textos R0–R3 × 3 tamanhos; baseline **15 prompts**; **20** *trigger evals* | Régua registrada em palavras, CV, clichês e custo; revisão manual de **100%** dos *near-misses* `[DOC]` | taxa de vícios, conformidade de extensão, consumo de tokens, precisão de disparo |
| 1 | MVP Enxuto | Semanas 2–3 `[DOC]` | Esgotar o ganho de **um** agente bem instruído e instrumentado, sem subagents | SKILL.md **<400 linhas**; **3** guias em `references/`; `scripts/ptbr_linter.py` puro-Python `[DOC]` | **≥90%** precisão de disparo; **≥90%** eliminação de clichês Tier 1; **≥85%** conformidade de tamanho **±10%** `[DOC]` | contagem Tier 1, banda de palavras, disparo, tokens |
| 2 | Multi-Agent Híbrido | Semanas 4–5 `[DOC]` | Provar que a camada extra paga o próprio custo | 3 subagents read-only + fallback linear + Editor *In-Place* + matriz R0–R3 `[DOC]`; ablação Fase 2 × Fase 1 | Ablação contra a Fase 1 precisa mostrar ganho de naturalidade e de *staging* em PT-BR; medium em **≤15 s**; nenhuma perda de **~**, **ç** ou dos **33 pares mínimos** `[DOC]` | humanidade, slop estrutural, tokens, latência |
| 3 | Escala & Blindagem | Semana 6 `[DOC]` | Long e domínios sensíveis sem perda factual nem estouro de escopo | Plan-then-Write + *claim ledger*; Portão NLI/factual com rollback; hooks Stop/PostToolUse `[DOC]` | Nenhum fato ou número inventado/perdido (**0%**), rollback operante e **≥90%** de aderência de extensão no long de **800–2.200** palavras `[DOC]` | preservação de números/datas/R$/links/nomes, taxa de rollback |
| 4 | Validação Rigorosa | Semanas 7–8 `[DOC]` | Medir de forma cega e com juiz independente | `evals.json` com **≥30 casos** repetidos **3–5** vezes; A/B cego entre famílias distintas, com ida e volta **A/B–B/A**; painel humano às cegas `[DOC]` | Aprovação determinística **≥90%** (DP **<5%**); *position consistency* **≥85%**; vitória cega humana **≥65%** sobre o baseline `[DOC]` | aprovação, DP, PC, win rate, κ/α |
| 5 | Operação & Evolução | Contínuo `[DOC]` | Não regredir silenciosamente | Telemetria de custo e de rollback; erros reais destilados em casos; benchmark novo sempre que o LLM for atualizado `[DOC]` | Queda **<10 pp** após troca de modelo; poda periódica de regras obsoletas mantendo preferências duráveis `[DOC]` | custo/tokens, latência por subagent, taxa de rollback, delta pp |

Janela total: **8 semanas** seguidas de operação contínua `[DOC]`.

### 1.2 Ficha da Fase 0 — medir antes de construir

- **Objetivo:** estabelecer a referência empírica que orienta todas as decisões seguintes, antes de redigir o SKILL.md `[DOC]`.
- **Entregáveis:** corpus inicial de **30 a 50** textos humanos reais em PT-BR nos **4 registros** (R0–R3) e **3 tamanhos**, com **ao menos 5 amostras** representativas da voz desejada `[DOC]`; lote baseline de **15 prompts** no LLM padrão **sem nenhuma skill** `[DOC]`; **20 consultas** de teste de disparo `[DOC]`.
- **Instrumentos:** linter determinístico (CV, *Burstiness B*, MATTR, pontuação/100p, Tiers 1–3) `[DOC]`; planilha de custo/tokens; leitura manual dos *near-misses*.
- **Saída:** baseline medido em **palavras, CV, clichês e custo** `[DOC]`; **100%** dos *near-misses* revisados manualmente `[DOC]`.
- **No-Go:** corpus com menos de **30** textos ou sem cobertura de algum registro/tamanho; baseline sem custo registrado; *near-miss* não revisado `[DOC]`/`[DER]`.

### 1.3 Ficha da Fase 1 — o piso que toda camada seguinte precisa superar

- **Objetivo:** exaurir o ganho do agente único (recomendação Anthropic/OpenAI de começar pela arquitetura mais simples que entrega valor) `[DOC]`.
- **Entregáveis:** SKILL.md **abaixo de 400 linhas** com parser short/medium/long + R0–R3 e ciclo geração → `ptbr_linter.py` → revisão localizada `[DOC]`; **3** guias modulares (`ptbr-tells.md`, `register-matrix.md`, `length-budgets.md`), carregados sob demanda `[DOC]`; núcleo puro-Python que conta palavras com banda **±10%** e calcula CV/`B`, MATTR e pontuação/100p, mais regex Tiers 1–3, gerúndios em cadeia, travessões, negrito decorativo e checagem dos **33 pares mínimos** `[DOC]`.
- **Saída (Go/No-Go):** **≥90%** dos clichês Tier 1 e artefatos de chatbot eliminados; extensão conforme em **≥85%** dos casos; **≥90%** de acerto de disparo sobre as **20** *trigger evals* `[DOC]`.
- **No-Go:** qualquer um dos três limiares abaixo; ou seja, **90/90/85** é conjunto, não menu `[DER]`.
- **Nota de método:** nesta fase o baseline da Fase 0 é a régua única; não se compara com subagents porque eles ainda não existem `[DER]`.

### 1.4 Ficha da Fase 2 — ablação obrigatória

- **Objetivo:** introduzir multi-agent onde o agente único costuma travar: os vícios estruturais mais profundos (*staging*, fechos genéricos), os decalques finos do inglês e o ajuste pragmático de pontuação e ortografia `[DOC]`.
- **Entregáveis:** 3 subagents somente leitura (`slop-auditor`, `ptbr-naturalness`, `register-calibrator`) em `.claude/agents/`, com modelos rápidos e `disallowedTools: Edit, Write`, preservando o fallback linear no SKILL.md `[DOC]`; deduplicação de trechos sobrepostos com **IoU = 0,5** `[DOC]`; Editor *In-Place* com teto rígido de **1 ciclo** padrão (**máximo 2** em falhas críticas) `[DOC]`.
- **Instrumento decisivo:** ablação **Fase 2 (híbrida paralela) × Fase 1 (MVP único)** `[DOC]`. Um subagent só entra em produção se demonstrar ganho de naturalidade e de remoção de *slop* que justifique os tokens extras `[DOC]`.
- **Operacionalização da ablação `[DER]` (ratificar antes de rodar):** desenho *leave-one-out* por subagent (4 braços: full, −R1, −R2, −R3); métrica primária = índice de humanidade (§3.5) e contagem de *slop* estrutural; regra provisória de permanência = Δ humanidade **≥ +0,25** em escala 1–5 **e/ou** queda **≥20%** no slop estrutural, com custo **≤ +25%** de tokens e latência **≤ +40%**.
- **Saída:** ganho comprovado, medium resolvido em **≤15 s** e nenhuma perda de **~**, **ç** ou dos **33 pares mínimos** `[DOC]`.
- **No-Go:** subagent sem ganho → é removido, não "ajustado por mais uma rodada" `[DOC]` (o custo tem de se pagar).

### 1.5 Ficha da Fase 3 — fidelidade factual como teste binário

- **Objetivo:** deixar a skill apta a textos longos e a domínios sensíveis, sem perder fato nem estourar escopo `[DOC]`.
- **Entregáveis:** **Plan-then-Write** com *claim ledger* no modo long, com orçamento total (exemplo da fonte: **1.400 palavras**) repartido em seções heterogêneas com metas locais `[DOC]`; **Portão de Fidelidade Semântica** em `ptbr_linter.py --verify` conferindo **100%** dos números, datas, valores em **R$**, links e nomes próprios fornecidos `[DOC]`; opcionalmente o **mDeBERTa-v3-base-xnli-multilingual-nli-2mil7** rodando local para *entailment* nos dois sentidos, com **rollback automático do trecho** `[DOC]`; hooks Stop/PostToolUse em `.claude/settings.json` (ou `hooks/hooks.json`) com a trava `stop_hook_active` `[DOC]`; opcional `--deep` com spaCy `pt_core_news_sm` (profundidade sintática, densidade de nominalizações) `[DOC]`.
- **Métrica primária:** nenhum fato ou número inventado **ou perdido** (**0%**) nos testes; rollback operante; **≥90%** de aderência de extensão no long de **800–2.200 palavras** `[DOC]`.
- **Como medir o 0% `[DER]`:** cada cenário carrega uma lista de fatos-âncora (números, datas, R$, links, nomes próprios); a verificação é por *matching* determinístico (todos os âncoras presentes, nenhum número novo ausente da lista) + *spot-check* humano de 100% das saídas com âncoras; cenário sem âncoras é inválido para este gate.
- **No-Go:** um único fato inventado em qualquer rodada reprova a fase (o limiar é **0%**, não "quase zero") `[DOC]`.

### 1.6 Ficha da Fase 4 — as três camadas

Ver §3 para o desenho completo. Resumo executável:

1. **Determinística** — `evals/evals.json`, **≥30 casos** estratificados (3 tamanhos × 4 registros) + casos de borda (saúde/jurídico, em que avisos e ressalvas obrigatórias não podem ser apagados), repetidos em **3 a 5 rodadas**, medindo **média e desvio padrão** da taxa de aprovação `[DOC]`.
2. **Pareada cega *cross-family*** — skill × baseline sem skill, juiz de família distinta do redator (ou ensemble de **dois** juízes) `[DOC]`; cada par julgado **duas vezes** com reversão **A/B** e **B/A**, com inversão de preferência tratada como empate `[DOC]`; controle de comprimento no espírito do Length-Controlled AlpacaEval `[DOC]`.
3. **Humana cega** — **20 a 30 pares** avaliados por **2 ou 3 leitores** de PT-BR com experiência editorial ou uso intenso de LLMs, misturados a textos humanos reais do corpus da Fase 0 `[DOC]`.

### 1.7 Ficha da Fase 5 — avaliação como processo, não como evento

- **Telemetria por execução (obrigatória):** modo escolhido, taxa de disparo do Editor *In-Place*, taxa de rollback do Portão de Fidelidade, latência por subagent, gasto de tokens `[DOC]`.
- **Disciplina de custo:** jamais aceitar redução de custo sem reexecutar a bateria de *evals*; registrar **ambos** os deltas juntos `[DOC]`.
- **Segurança:** revisão manual de qualquer script ou referência externa antes de importar (risco de *prompt injection* e exfiltração) `[DOC]`.
- **Evolução por trajetórias:** cada tique novo corrigido por humanos em produção vira **caso de regressão** no `evals.json` **antes** de atualizar `references/ptbr-tells.md` `[DOC]`.
- **Re-benchmark:** reavaliar em **até sete dias** após qualquer nova versão de LLM e investigar quedas **superiores a 10 pontos percentuais** `[DOC]`.
- **Poda ("Nível 6"):** distinguir **Capability Uplift** (compensa fraqueza temporária do modelo) de **Encoded Preference** (matriz R0–R3, voz editorial, critérios de marca); descartar muletas obsoletas sem tocar no núcleo de preferências e nos portões determinísticos de tamanho e fidelidade `[DOC]`.

---

## 2. Corpus de referência e baseline

### 2.1 Dimensionamento

| Parâmetro | Exigência da fonte | Operacionalização |
| :-- | :-- | :-- |
| Total de textos humanos | **30 a 50** `[DOC]` | **40**: 36 balanceados + 4 de voz `[DER]` |
| Registros | **R0–R3** (4) `[DOC]` | 10 textos por registro `[DER]` |
| Tamanhos | **short, medium, long** (3) `[DOC]` | 12 células × **3** textos = 36 `[DER]` |
| Voz desejada | **≥5 amostras** representativas `[DOC]` | 4 adicionais + as 5 melhores do conjunto = ≥5 `[DER]` |
| Split | não fixado `[GAP]` | 70% desenvolvimento / **30% holdout selado** (≥12 textos) `[DER]` |

Cálculo: 4 registros × 3 tamanhos = 12 células; 12 × 3 = **36**; 36 + 4 = **40**, dentro da faixa **30–50** `[DER]` a partir de `[DOC]`.

### 2.2 Gêneros por registro (da matriz R0–R3 da fonte)

| Registro | Gêneros/canais típicos `[DOC]` | Textos | short | medium | long |
| :-- | :-- | :-- | :-- | :-- | :-- |
| **R0** Formal/Institucional | relatório executivo, documentação técnica, jurídico, acadêmico, proposta formal | 10 | 2 | 5 | 3 |
| **R1** Profissional/Editorial | artigo de blog, newsletter, LinkedIn, e-mail de trabalho, roteiro explicativo | 10 | 2 | 5 | 3 |
| **R2** Digital Fluido | post opinativo (X/Threads/Reddit), Slack de equipe, resposta de comunidade, e-mail próximo | 10 | 3 | 4 | 3 |
| **R3** Chat Rápido | WhatsApp, Telegram, Discord, DM, comentário rápido | 10 | 4 | 4 | 2 |

Regra de honestidade amostral: o *long* de R3 existe (thread longa, DM extensa), mas é o estrato mais escasso na vida real — registrar essa limitação no relatório `[DER]`.

### 2.3 Faixas de tamanho e vocabulário de medição

| Modo | Faixa `[DOC]` | Alvo `[DOC]` | Banda ±10% `[DOC]` | Tokens estimados a ~1,55 tok/pal `[DOC]` |
| :-- | :-- | :-- | :-- | :-- |
| short | 40–140 palavras | 90 | 81–99 | ~62–217 |
| medium | 220–550 palavras | 380 | 342–418 | ~341–852 |
| long | 800–2.200 palavras | 1.400 | 1.260–1.540 | ~1.240–3.410 |

Consequência para o benchmark: `max_tokens` e custo por cenário derivam dessa tabela, não de estimativa livre `[DER]`.

### 2.4 Ficha de metadados por texto (JSONL)

Campos mínimos `[DER]`, com os valores determinísticos vindos do linter `[DOC]`:

```
id (hash salgado) | registro (R0-R3) | genero | canal | banda (short|medium|long)
palavras | tokens_est | media_frase | cv_frases | b_goh_barabasi | mattr
virgulas_100p | pontuacao_100p | tier1_hits | tier2_hits | transicoes_100p
travessoes | gerundios_cadeia | pares_minimos_violados
fonte (url|arquivo) | autor_perfil | data_publicacao | licenca_ou_consentimento
declaracao_edicao_ia (sim|nao|parcial) | score_detector_consenso
status (aceito|quarentena) | motivo_quarentena | split (dev|holdout)
```

Sem esses campos não há como reproduzir nem auditar a seleção `[DER]`.

### 2.5 Contaminação: ameaças e controles

| # | Ameaça | Por que importa | Controle |
| :-- | :-- | :-- | :-- |
| 1 | Texto humano **editado por IA** | A fonte registra que um texto humano que passou por edição de IA mantém rastros estatísticos e ganha uma **segunda assinatura estilométrica**, marcada por queda de entropia e elevação da densidade lexical `[DOC]` | Exigir declaração de edição; triagem pelo linter (CV, MATTR, densidade, travessões, Tier 1); quarentena se assinatura ambígua |
| 2 | Detector como árbitro | Detectores têm taxa estimada de **15% a 40%** de falsos positivos em textos **abaixo de 200 palavras** `[DOC]` | Nunca usar detector isolado; em short, usar tells + leitura manual, não classificador `[DOC]` |
| 3 | Tradução automática / *translationese* | Decalque sintático do inglês contamina o alvo de "humanidade PT-BR" `[DOC]` | Excluir texto traduzido por máquina sem pós-edição declarada |
| 4 | Vazamento corpus → prompts | Se um texto do corpus virar prompt de avaliação, a skill é medida no próprio material de referência | Proibir sobreposição; checar *n*-gramas (bloquear overlap de 8-gramas) `[DER]` |
| 5 | Vazamento corpus → juiz | Exemplos do corpus no prompt do juiz ensinam o gabarito | Juiz recebe rubrica e âncoras sintéticas, nunca o corpus `[DER]` |
| 6 | Deriva temporal | Estilo de IA e de humano mudam por época; a fonte documenta *temporal flattening* e deriva de prosa `[DOC]` | Datas espalhadas por **≥24 meses**, registradas por item; nunca misturar sem registrar `[DER]` |
| 7 | Duplicatas/quase-duplicatas | Inflam n e estreitam artificialmente o IC | Dedup por Jaccard de trigramas **≥0,80** `[DER]` |
| 8 | Holdout tocado pela equipe | Destrói a validade do gate final | Manifesto com hash; holdout aberto só no fechamento da Fase 4 `[DER]` |
| 9 | Conteúdo de fazenda/SEO | Distribuição lexical anômala, não representativa de "humano real" | Limitar a **20%** por gênero e excluir conteúdo gerado em massa `[DER]` |
| 10 | Licença/consentimento | Texto de terceiro não pode ir para repositório público | Registrar licença ou consentimento; se ausente, usar só hash + métricas `[DER]` |

### 2.6 Baseline vanilla

| Item | Especificação |
| :-- | :-- |
| Volume | **15 prompts** `[DOC]`; recomendamos **3 rodadas** por prompt (45 gerações) para estimar variância `[DER]` |
| Condição | LLM padrão, **sem nenhuma skill** `[DOC]` |
| Métricas | taxa inicial de vícios, conformidade de extensão, consumo de tokens `[DOC]`; mais CV, `B`, MATTR, vírgulas/100p, Tier 1, transições/100p, latência `[DER]` |
| Registro | palavras, CV, clichês e custo `[DOC]` por geração + agregados (média, DP) |
| Reexecução | Sempre que a versão do modelo mudar (Fase 5, ≤7 dias) `[DOC]` |

Os **15 prompts** precisam cobrir as 12 células (R0–R3 × 3 tamanhos) e sobrar 3 para casos de borda `[DER]` — caso contrário o baseline não é comparável com `evals.json` da Fase 4.

### 2.7 *Trigger evals* (20 consultas)

| Componente | Quantidade | Regra |
| :-- | :-- | :-- |
| Devem ativar | **8 a 10** `[DOC]` | Incluir pedidos casuais, com abreviações, ou **sem** a palavra "humanizar" `[DOC]` |
| Não devem ativar (*near-misses*) | **8 a 10** `[DOC]` | Exemplos da fonte: "revise a sintaxe desse JSON", "faça uma tradução técnica literal da documentação da API" `[DOC]` |
| Total | **20** `[DOC]` | Precisão de disparo **≥90%** `[DOC]` |
| Revisão | **100%** dos *near-misses* revisados manualmente `[DOC]` | Um *near-miss* que dispara conta como falso positivo `[DER]` |

Métrica: precisão = TP / (TP + FP) sobre as 20; reportar também recall nos 8–10 positivos e a lista item a item (o "porquê" do disparo) `[DER]`.

---

## 3. Suíte de avaliação cega

### 3.1 As três camadas e o que cada uma pode e não pode provar

| Camada | Custo | O que prova | O que não prova |
| :-- | :-- | :-- | :-- |
| Determinística (linter) | baixo, sem juiz | ausência de tiques mensuráveis, tamanho, fidelidade factual `[DOC]` | naturalidade percebida, coerência global |
| Pareada cega *cross-family* | médio | preferência relativa com controle de posição/comprimento `[DOC]` | valor absoluto de "humanidade"; sofre 56,9%–60,6% de concordância com humano `[DOC]` |
| Humana cega | alto | percepção real do leitor-alvo `[DOC]` | escala (n pequeno); por isso os limites de confiança são obrigatórios `[DER]` |

### 3.2 Desenho experimental

- **Fatores:** 3 tamanhos × 4 registros = **12 células** `[DOC]`.
- **Casos:** mínimo **30** `[DOC]`; recomendado **36** (12 células × 3) para balanceamento exato + **4 casos de borda** (saúde, jurídico, texto com muitos números, texto com disclaimer obrigatório) `[DER]`.
- **Caso de borda é gate, não enfeite:** em saúde/jurídico, avisos e ressalvas obrigatórias **não podem ser apagados** `[DOC]`.
- **Réplicas:** **3 a 5 rodadas** por caso `[DOC]`; reportar **média e desvio padrão** `[DOC]`.
- **Holdout:** 30% do corpus e ~20% dos cenários não usados em tuning `[DER]`; o holdout só é aberto no fechamento da Fase 4.
- **Unidade de análise:** o **cenário** (prompt), não a geração — réplicas do mesmo cenário são correlacionadas; IC por *bootstrap* agrupado por cenário `[DER]`.
- **Ordem:** randomização de braço e de posição por item, com *seed* registrada `[DER]`.

### 3.3 Tamanho de amostra e poder estatístico

**(a) Camada determinística — proporção com IC de Wilson `[DER]`**

| Casos | Aprovação observada | IC95% (Wilson) | Leitura |
| :-- | :-- | :-- | :-- |
| 30 | 27/30 = 90% | **74%–97%** | sinal direcional; não prova ≥90% |
| 36 | 33/36 = 92% | **78%–97%** | idem |
| 100 | 90/100 = 90% | **83%–94%** | ainda não garante limite inferior ≥85% |
| 200 | 180/200 = 90% | **85%–93%** | primeiro n cujo limite inferior passa de 85% (85,1%) — passa por 1 décimo |

A fonte já qualifica: conjuntos de **~30 casos** fornecem sinal direcional sólido para iterar; para decisões corporativas de grande escala ou escolha de provedores, expandir progressivamente (**500+** prompts como padrão de produção) `[DOC]`. Nossa regra de decisão `[DER]`: **Go** exige ponto **≥90%** **e** limite inferior do IC95% **≥85%**; com 30 casos, isso é impossível — logo a Fase 4 fecha com **n≈200** ou declara Go provisório explicitamente rotulado.

**(b) Camada pareada — teste de sinais/McNemar `[DER]`**

Premissas: α = 0,05 unilateral, poder 80%, vitória esperada **65%** vs 50% `[DOC]`; pares discordantes = vitórias + derrotas.

n_discordantes ≈ [(z_α + z_β)² · p(1−p)] / (p − 0,5)², com p = vitórias / discordantes.

- Se 65% vitórias, 20% derrotas, 15% empates → p = 0,65/0,85 = **0,765** → **~21 pares discordantes** → **~25 pares totais**.
- Se 65% vitórias, 25% derrotas, 10% empates → p = 0,65/0,90 = **0,722** → **~32 pares discordantes** → **~35 pares totais**.
- Leitura: os **20 a 30 pares** da fonte `[DOC]` rendem **~63% a ~88%** de poder (63% com 20 pares, 78% com 25 e 88% com 30, assumindo 85% de discordância); **40 pares** chegam a **~83%–92%** conforme a taxa de empate; para **≥90%** em qualquer cenário, planejar **~50 pares** `[DER]`.

**(c) Camada de disparo:** 20 casos dão IC largo; o limiar **≥90%** com 20 casos significa tolerar no máximo **2** erros `[DER]`. Isso é aceitável como *smoke test* de release, não como prova estatística.

### 3.4 Como medir "percentual percebido como escrito por IA" sem juiz viciado

Quatro medidas distintas — reportar todas, nunca só a primeira `[DER]`:

1. **Taxa bruta de detecção:** proporção de rodadas em que o juiz classifica o texto como IA. Simples, mas inflada por juiz pessimista.
2. **TPR a FPR fixo:** calibrar o limiar do juiz no **corpus humano** para **10% de falsos positivos** e então medir a taxa de verdadeiros positivos em cada braço (skill × baseline). É o estimador robusto a "juiz que chama tudo de IA" `[DER]`.
3. **AUC-ROC** sobre a confiança declarada (1–5) — mede separabilidade, não limiar `[DER]`.
4. **Acurácia balanceada** = (TPR + TNR)/2, com TNR medido nos textos humanos reais do corpus `[DOC]`.

Regras anti-vício:

- **Nunca** o redator avalia a si mesmo: a fonte documenta **autopreferência de família** (em três juízes da OpenAI, a própria família recebeu **37 pontos** a mais do que humanos) `[DOC]` e a limitação de autoidentificação de *slop* (precisão média **0,16**, *recall* **0,03**) `[DOC]`.
- **Golden set de sanidade antes de qualquer medição:** o juiz precisa acertar **≥90%** `[DER]` em um conjunto fixo e óbvio — usar como âncoras os três textos do protótipo da fonte: IA padrão de **111 palavras** (Tier 1 = **9**, vírgulas/100p = **9,01**, CV = **0,241**) contra humano R1/R2 de **131 palavras** (Tier 1 = **0**, vírgulas/100p = **3,05**, CV = **0,637**) e humano R3 de **71 palavras** (CV = **0,241**) `[DOC]`.
- **Distrator de qualidade:** incluir pelo menos um texto humano **ruim** (mal escrito, porém humano). Se o juiz o classifica como IA, ele está confundindo qualidade com humanidade — e a métrica é inválida `[DER]`.
- **Cegueira do juiz:** o prompt não revela a hipótese, o braço, o autor, a versão da skill nem a existência de duas condições `[DER]`.
- **Sanitização:** remover markdown, negrito decorativo, listas, emojis e metadados antes de enviar ao juiz — a fonte trata formatação como tell `[DOC]`; deixá-la no texto faz o juiz pontuar "boniteza" `[DER]`.
- **Nada de juiz único:** juiz de família distinta do redator **ou** ensemble de **dois** juízes `[DOC]`; divergência entre juízes → empate `[DER]`.

### 3.5 Como medir "humanidade"

**Escala 1–5 ancorada** (na prática do ecossistema, a fonte registra avaliações em escala 5: **3,0/5** para a skill mais estrelada e **4,5/5** para a melhor reescritora `[DOC]`):

| Nota | Âncora |
| :-- | :-- |
| 5 | indistinguível de humano do mesmo registro; zero tells Tier 1; cadência variada |
| 4 | passa como humano em leitura rápida; 1–2 tiques menores |
| 3 | "bem escrito, mas genérico"; tells evidentes, não caricatos |
| 2 | claramente gerado por IA; estrutura simétrica, transições formulaicas |
| 1 | caricatura de chatbot; clichês Tier 1, fecho de assistente, formatação decorativa |

**Seis dimensões da rubrica** (derivadas da taxonomia de seis dimensões da fonte `[DOC]`) com pesos `[DER]`:

| Dimensão | O que mede | Peso |
| :-- | :-- | :-- |
| D1 Léxico e clichês | Tiers 1–3, transições formulaicas, adjetivação vazia | 0,25 |
| D2 Estrutura e *staging* | simetria de parágrafos, introdução/conclusão genéricas, redundância | 0,25 |
| D3 Cadência | variação de comprimento de frase (CV; gate **≥0,48**, faixa **0,50–0,75**) `[DOC]` | 0,15 |
| D4 PT-BR e gramática | decalque do inglês, regência, acentuação, **33 pares mínimos** | 0,15 |
| D5 Formatação e pontuação | travessões, negrito decorativo, listas, pontuação/100p | 0,10 |
| D6 Artefatos de chat | "Espero que isso ajude", avisos de corte, aberturas bajuladoras | 0,10 |

Justificativa dos pesos `[DER]`: D1 e D2 são onde o juiz LLM é mais confiável e onde o dano percebido é maior; D3 tem peso menor porque já é medido deterministicamente pelo linter — peso alto duplicaria a mesma informação.

Índice: `Humanidade(t) = Σ w_i · s_i(t)`, escala 1–5.

### 3.6 Vieses a mitigar e como

| Viés | Evidência na fonte | Mitigação operacional |
| :-- | :-- | :-- |
| **Posição** | documentado entre os quatro vieses sistemáticos de *LLM-as-a-Judge* 2024–2026 `[DOC]` | Cada par julgado **A/B e B/A**; qualquer inversão vira **empate** `[DOC]`; gate ***position consistency* ≥85%** `[DOC]`; posição randomizada por item e por rodada `[DER]` |
| **Verbosidade / comprimento** | viés de verbosidade reforçado no pós-treinamento `[DOC]`; controle de comprimento no espírito do Length-Controlled AlpacaEval, que elevou a correlação de Spearman com a Arena de **0,94** para **0,98** `[DOC]` | Normalizar comprimento antes do pareamento (mesma banda **±10%**) `[DOC]`; regredir preferência sobre Δpalavras e reportar coeficiente `[DER]`; descartar/estratificar pares com Δ fora de **±25%** da banda `[DER]` |
| **Autopreferência de família** | com três juízes da OpenAI, a própria família ficou **37 pontos** acima de humanos `[DOC]`; literatura específica de autopreferência `[DOC]` | Juiz **sempre** de família ≠ redator, ou ensemble de **dois** `[DOC]`; auditoria "baseline vs baseline" para medir ruído e "skill vs skill" para medir viés de posição residual `[DER]` |
| **Variância entre execuções** | quarto viés documentado `[DOC]` | **3 a 5 rodadas** `[DOC]`; temperatura 0 (ou registrada) `[DER]`; reportar média **e** DP — o gate exige **DP <5%** `[DOC]` |
| Ordem dos critérios da rubrica | não citado na fonte `[GAP]` | Randomizar a ordem das 6 dimensões por rodada `[DER]` |
| Ancoragem por exemplos | não citado `[GAP]` | Âncoras fixas e versionadas; trocar âncoras exige nova linha de base `[DER]` |
| *Sycophancy* / pista de autor | não citado `[GAP]` | Sem metadados, sem "texto A foi feito pela skill"; IDs opacos `[DER]` |
| Viés de estilo/formatação | formatação é tell explícito na fonte `[DOC]` | Sanitizar markdown antes do julgamento `[DER]` |
| Contaminação do juiz | não citado `[GAP]` | Zero few-shot do corpus no prompt do juiz; prompt versionado e hashado `[DER]` |

### 3.7 Concordância, calibração e o painel humano

- **Teto realista:** no levantamento da Arena, a concordância entre juiz automático e humano nas batalhas subjetivas ficou em **56,9% a 60,6%** `[DOC]` — por isso o juiz LLM não pode ser o gate.
- **Painel:** **20 a 30 pares cegos**, julgados por **2 ou 3 leitores** de PT-BR com perfil editorial ou de uso intenso de LLMs, junto com textos humanos reais do corpus da Fase 0 `[DOC]`.
- **Perfil importa:** Russell, Karpinska e Iyyer (ACL 2025) mostraram que esse perfil é substancialmente mais rigoroso na detecção humana de escrita de IA `[DOC]` (ver nota de citação em §6).
- **Métricas de concordância `[DER]`:** κ de Cohen para escolha binária (alvo **≥0,60**), α de Krippendorff para notas ordinais (alvo **≥0,67**), % de concordância exata, e **concordância juiz × humano** (se <70% ou κ <0,40, o juiz LLM é rebaixado a "sinal fraco" e a decisão usa só o humano).
- **Instruções idênticas, hipótese oculta, ordem randomizada, sessões de 20–30 min** para evitar fadiga `[DER]`.
- **Itens-âncora:** ~20%–30% dos pares são humano × humano (controle de especificidade); esses itens **não** entram no cálculo da vitória de **65%** `[DER]`.

---

## 4. Critérios de aprovação e de parada

### 4.1 Tabela mestra de limiares (Go/No-Go)

| Fase | Critério numérico | Instrumento de medição | Tipo |
| :-- | :-- | :-- | :-- |
| 0 | corpus **30–50** textos, R0–R3 × 3 tamanhos, **≥5** da voz | manifesto do corpus | mínimo `[DOC]` |
| 0 | baseline **15 prompts**; **100%** dos *near-misses* revisados | planilha + revisão manual | mínimo `[DOC]` |
| 1 | **≥90%** precisão de disparo | 20 *trigger evals* | mínimo `[DOC]` |
| 1 | **≥90%** eliminação de clichês Tier 1 + artefatos de chatbot | linter (Tiers 1–3) | mínimo `[DOC]` |
| 1 | **≥85%** conformidade de tamanho **±10%** | contagem de palavras por banda | mínimo `[DOC]` |
| 1 | SKILL.md **<400 linhas**; **3** guias em `references/` | contagem de linhas/arquivos | estrutural `[DOC]` |
| 2 | ablação comprova ganho sobre a Fase 1 | ablação *leave-one-out* | qualitativo + métrica `[DOC]` |
| 2 | latência medium **≤15 s** | telemetria | máximo `[DOC]` |
| 2 | **zero** perda de **~**, **ç** e dos **33 pares mínimos** | linter | zero-tolerance `[DOC]` |
| 2 | IoU de deduplicação **= 0,5**; Editor **1 ciclo** (máx. **2**) | log do editor | parâmetro `[DOC]` |
| 3 | **0%** de fatos/números inventados ou perdidos | `ptbr_linter.py --verify` + âncoras | zero-tolerance `[DOC]` |
| 3 | **100%** dos números, datas, R$, links e nomes preservados | `--verify` | zero-tolerance `[DOC]` |
| 3 | **≥90%** aderência de extensão em long (**800–2.200 pal.**) | contagem de palavras | mínimo `[DOC]` |
| 3 | rollback funcional por trecho | teste de injeção de erro | binário `[DOC]` |
| 4 | aprovação determinística **≥90%** com **DP <5%** | `evals.json` × **3–5 rodadas** | mínimo + dispersão `[DOC]` |
| 4 | ***position consistency* ≥85%** | A/B e B/A | mínimo `[DOC]` |
| 4 | vitória cega humana **≥65%** sobre o baseline | banca de **20–30 pares**, **2–3 leitores** | mínimo `[DOC]` |
| 5 | queda **<10 pp** após troca de modelo | re-benchmark em **≤7 dias** | máximo `[DOC]` |
| 5 | custo e qualidade registrados juntos; nunca só o custo | telemetria + evals | regra `[DOC]` |

### 4.2 Regras de parada (No-Go)

| Situação | Ação | Base |
| :-- | :-- | :-- |
| Um dos três limiares da Fase 1 abaixo de 90/90/85 | não avança; corrige e repete a fase | `[DOC]` |
| Subagent sem ganho claro em naturalidade/slop frente ao custo | remove o subagent; não segue para produção | `[DOC]` |
| Qualquer fato inventado ou perdido na Fase 3 | reprova a fase (limiar **0%**) | `[DOC]` |
| Queda **>10 pp** após upgrade de modelo | investiga antes de publicar nova versão | `[DOC]` |
| Redução de custo sem reexecutar evals | execução inválida; refazer | `[DOC]` |
| *Position consistency* <85% | juiz reprovado; refazer coleta ou trocar juiz | `[DOC]` |
| Após 30 pares, IC95% da vitória humana inteiramente abaixo de 65% | parada por futilidade; No-Go registrado | `[DER]` |
| Juiz LLM com concordância <70% ou κ <0,40 contra o painel | juiz rebaixado a sinal fraco; decisão só pelo humano | `[DER]` |
| Corpus com célula vazia (registro × tamanho) | pausa a Fase 4 até completar a matriz | `[DER]` |

### 4.3 Regra de decisão estatística (explícita, para não haver discussão depois)

1. **Go** na camada determinística: ponto **≥90%** **e** limite inferior do IC95% **≥85%** **e** **DP <5%** entre rodadas `[DOC]`+`[DER]`.
2. **Go** na camada pareada: *position consistency* **≥85%** `[DOC]` e win rate com empate = 0,5 **>50%** com IC95% excluindo 0 `[DER]`.
3. **Go** na camada humana: win rate **≥65%** `[DOC]`, com IC95% reportado; se o limite inferior ficar <50%, o resultado é "não demonstrado" mesmo com ponto ≥65% `[DER]`.
4. **Agregação dos três:** o gate é o **pior** dos três, não a média `[DER]` — uma skill que remove clichês e perde humanidade não passa.

---

## 5. Protocolo de benchmark reproduzível em 10 passos

> Executável com juiz LLM + banca humana. Cada passo produz artefato versionado; sem artefato, o passo não conta.

### Passo 1 — Pré-registrar hipóteses e limiares antes de ver resultado

Artefato: `evals/PROTOCOLO.md` + `evals/hipoteses.json`. Congelar: ID exato e data do modelo redator, ID dos juízes, hashes de `SKILL.md` e `ptbr_linter.py`, semente de randomização, thresholds copiados de §4.1. Regra: nenhum limiar muda depois de ver dados; mudança = nova rodada, registrada com motivo `[DER]`.

### Passo 2 — Congelar corpus e baseline (Fase 0)

40 textos (36 balanceados + 4 de voz), split 70/30, baseline **15 prompts × 3 rodadas** `[DOC]`+`[DER]`. Artefatos: `corpus/manifest.jsonl`, `corpus/holdout.sha256`, `baseline/run.jsonl`.

### Passo 3 — Montar o banco de cenários

`evals/evals.json` com **≥30 casos** `[DOC]` (recomendado 36 + 4 borda `[DER]`), cada um com: prompt, registro, tamanho-alvo, fatos-âncora (números, datas, R$, links, nomes), restrições (ex.: manter disclaimer), e o critério determinístico esperado. Casos de borda obrigatórios: saúde e jurídico com avisos que não podem ser apagados `[DOC]`.

### Passo 4 — Gerar os dois braços

Braço A = skill; braço B = baseline sem skill `[DOC]`. Fixar: `temperature` (0 ou registrada), `top_p`, `max_tokens` por banda (short ~217, medium ~852, long ~3.410 tokens a **~1,55 tok/pal** `[DOC]`), semente. Ordem de geração randomizada para não confundir braço com hora do dia. Artefato: `runs/<data>/<braço>/<caso>_<réplica>.json`.

### Passo 5 — Sanitizar, parear e igualar comprimento

Remover metadados, markdown decorativo, assinaturas e artefatos de ferramenta. Filtrar pela banda **±10%** `[DOC]`; fora da banda → estrato separado, nunca comparado direto. Aplicar o controle de comprimento no espírito do Length-Controlled AlpacaEval `[DOC]`. Atribuir IDs opacos (hash salgado) e gerar as duas apresentações (A/B e B/A) `[DOC]`.

### Passo 6 — Rodar os juízes

Juiz de família distinta do redator, ou ensemble de **dois** `[DOC]`; temperatura 0; **3 a 5 rodadas** `[DOC]`; prompt versionado; rationale limitado a ≤40 palavras `[DER]`. Antes: golden set de sanidade (111-palavra IA × 131-palavra humana × 71-palavra R3 `[DOC]`) com exigência de **≥90%** de acerto `[DER]`.

Formato de rubrica (JSON por item e por apresentação):

```json
{
  "item_id": "sha256:…",
  "apresentacao": "AB",
  "escolha": "A",
  "confianca": 4,
  "notas": {
    "A": {"D1_lexico": 2, "D2_estrutura": 2, "D3_cadencia": 3, "D4_ptbr": 4, "D5_formatacao": 3, "D6_artefatos": 4},
    "B": {"D1_lexico": 4, "D2_estrutura": 3, "D3_cadencia": 4, "D4_ptbr": 4, "D5_formatacao": 4, "D6_artefatos": 5}
  },
  "flags": ["possivel_ia", "perda_factual"],
  "justificativa": "≤40 palavras"
}
```

Dominio dos campos: `apresentacao ∈ {AB, BA}`; `escolha ∈ {A, B, empate}`; `confianca ∈ {1…5}`; `notas.* ∈ {1…5}`. Escala: 1 = caricatura de IA; 5 = indistinguível de humano do mesmo registro. Cada dimensão recebe nota própria; a escolha forçada é separada das notas (evita que a nota sirva de justificativa da escolha) `[DER]`.

### Passo 7 — Agregar com as fórmulas explícitas

```
Humanidade(t)  = Σ w_i · s_i(t)                    w = [0,25 0,25 0,15 0,15 0,10 0,10]
Δ_cenário      = Humanidade(skill) − Humanidade(baseline)
WinRate        = (W + 0,5·T) / N                   após regra de inversão
PC             = pares com A/B e B/A concordando / pares totais     (gate ≥0,85)
TPR@FPR=10%    = fração classificada como IA com limiar calibrado no corpus humano
Acurácia bal.  = (TPR + TNR) / 2
κ              = Cohen (escolha binária)          α = Krippendorff (notas ordinais)
IC95%          = Wilson (proporções) e bootstrap 10.000 reamostragens agrupadas por cenário
```

Referência mínima de implementação (stdlib):

```python
import math
def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z*z/n
    c = (p + z*z/(2*n)) / d
    h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return c - h, c + h          # wilson(27, 30) -> (0.744, 0.965)
```

### Passo 8 — Rodar a banca humana cega

**20 a 30 pares** `[DOC]` — ou **~50** se a meta for poder ≥90% em qualquer cenário de empate `[DER]`; **2 ou 3 leitores** `[DOC]`; misturar textos humanos reais do corpus `[DOC]` como itens-âncora (não contam para o 65% `[DER]`); ordem randomizada; hipótese oculta; sessão de 20–30 min; mesma interface e mesmas instruções para todos. Artefato: `humano/<leitor>/respostas.csv` com timestamp e duração.

### Passo 9 — Calcular concordância e decidir

Comparar juiz × humano (κ e % de concordância) `[DER]`; aplicar §4.3; registrar a decisão com **os três números** (determinística, pareada, humana) e os respectivos ICs. Se o juiz falhar no critério de concordância, a decisão usa o humano e o juiz é marcado como não confiável nesta rodada `[DER]`.

### Passo 10 — Publicar o run e realimentar a regressão

Relatório em `runs/<data>-<hash>/RELATORIO.md` com: versões e hashes, n por célula, ICs, κ/α, PC, custo total, latência p50/p95, limitações e decisão Go/No-Go. Toda falha nova entra em `evals.json` como caso de regressão **antes** de editar `references/ptbr-tells.md` `[DOC]`.

### Checklist de reprodutibilidade

| Item | Registro |
| :-- | :-- |
| Modelo redator (ID + data) | obrigatório `[DER]` |
| Juízes (ID + data + família) | obrigatório `[DER]` |
| Hash de SKILL.md e linter | obrigatório `[DER]` |
| Hash do prompt do juiz | obrigatório `[DER]` |
| Sementes (geração, ordem, pareamento) | obrigatório `[DER]` |
| Manifesto do corpus + split | obrigatório `[DER]` |
| Custos e latências por execução | obrigatório `[DOC]` |
| Outputs brutos retidos | ≥90 dias `[DER]` |
| Temperatura e `max_tokens` | obrigatório `[DER]` |

---

## 6. Referências [n] mais importantes para a avaliação

Força da evidência: **PR** = revisado por pares; **OF** = documentação oficial; **GU** = guia/blog comercial; **ND** = não determinada.

| [n] | Obra | Força | O que sustenta no plano | Âncora numérica |
| :-- | :-- | :-- | :-- | :-- |
| 1 | Anthropic — *Building effective AI agents* | OF | começar pela arquitetura mais simples; medir contra baseline sem skill; só adicionar subagent com ganho líquido | base das Fases 1–2 |
| 3 | *Evaluating Multi-Agent Pipelines Against Self-Refinement* (arXiv 2607.26922) | PR | desenho de ablação pipeline multi-agent × refinamento simples | Fase 2 |
| 4 | ACL Anthology 2026.emnlp-main.1338 (sem título na lista) | PR | edição cirúrgica *in-place* e limite de ciclos | **1** ciclo (máx. **2**) |
| 12 | *Long-Text Generation Framework Based on an Iterative Tree* (OpenReview) | PR | Plan-then-Write com orçamento por seção | alvo **1.400** palavras |
| 13 | *Synthetic Dataset, Evaluation Framework, and Mitigation Paradigm* (arXiv 2503.06868) | PR | *framework* de avaliação + *guardrails*/hooks | Fase 3 |
| 14 | `unknown_url` (sem URL recuperável) | ND | valores do protótipo do linter; **33 pares mínimos**; banda **±10%** | IA 111 pal./CV **0,241**; humano 131 pal./CV **0,637** |
| 17 | *Verified Training-Free Post-Editing for LLM Translationese* (WMT26) | PR | *entailment* bidirecional + rollback; detecção de translationese | portão `--verify` |
| 18 | Anand et al., EMNLP 2026 — estilo de escrita "AI-like" | PR | controle de extensão em **±20%**; consenso de **seis** detectores; assinatura de alinhamento | ±20% |
| 19 | PNAS — *Do LLMs write like humans?* | PR | variação gramatical por registro justifica estratificar R0–R3 | R0–R3 |
| 24 | *Measuring AI "Slop" in Text* (arXiv 2509.19163) | PR | métrica de *slop*; limite da autoidentificação | precisão **0,16**, *recall* **0,03** |
| 35 / 146 | NILC-Metrix | PR | métricas de complexidade PT-BR para `--deep` | pronomes 1ª pessoa, conectivos |
| 41 | Skill *humanizer* (vverner) | GU | casos de borda em saúde/jurídico (disclaimers obrigatórios) | Fase 4 |
| 100 | LongWeave (EMNLP 2025 Findings) | PR | falhas de controle de comprimento em geração longa | **12,4%**; *stepwise* **14,0%**; 1K–8K tokens |
| 101 | LIFEBENCH (OpenReview) | PR | *length instruction following* como construto | banda **±10%** |
| 112 | "Don't build AI agents, build skills" (nota, 2026) | GU | Capability Uplift × Encoded Preference; segurança de importação | Fase 5 |
| 137 | Skill Creator (Anthropic) | OF | formato de *trigger evals* e volume | **20** consultas |
| 138 | `skill-evals.md` (ConductionNL) | GU | padrão de baseline e arquivo de evals | **15** prompts |
| 139 | *How to Eval and Benchmark SKILL.md Skills* (Agensi, 2026) | GU | **30 casos × 3–5 rodadas**; **500+** prompts em produção; PC **≥85%**; vitória humana **≥65%**; queda **<10 pp** | vários gates da Fase 4–5 |
| 147 | MLflow — *LLM Provider Benchmarking* (2026) | GU | escala de produção do benchmark | **500+** prompts |
| 149 | *LLM-as-a-Judge: Who Judges the Judge?* | GU | os quatro vieses; autopreferência de família | **37 pontos** |
| 150 | *LLM-as-a-Judge 2026* (auditar avaliadores) | GU | reversão A/B–B/A e regra de inversão | PC **≥85%** |
| 151 | *LLM Arena as a Judge* (2026) | GU | teto de concordância juiz × humano | **56,9%–60,6%** |
| 152 / 154 | Dubois et al., *Length-Controlled AlpacaEval*, COLM 2024 | PR | controle de comprimento como *debiasing* | Spearman **0,94 → 0,98** |
| 153 | *Do LLM evaluators prefer themselves for a reason?* (OpenReview) | PR | autopreferência como viés mensurável | juiz *cross-family* |
| 157 | arXiv 2501.15654 — Russell, Karpinska & Iyyer | PR | usuários frequentes de LLM como detectores acurados e robustos | perfil da banca (2–3 leitores) |

### Nota de auditoria de citações

- O marcador **[155]** no texto sustenta a afirmação sobre Russell, Karpinska e Iyyer (ACL 2025), mas a entrada **155** da lista aponta para outro material; a referência compatível é **[157]** (arXiv 2501.15654). Corrigir ao publicar.
- **[14]** está registrada como `unknown_url` e ancora os números do protótipo do linter (111/131/71 palavras; CV 0,241/0,637/0,241; `B` −0,611/−0,222/−0,612; vírgulas 9,01/3,05/2,82; Tier 1 9/0/0; transições 4,50/0,00/0,00). Sem fonte recuperável, tratar como **dado interno reproduzível**, não como literatura.
- **[76]** ancora o dimensionamento do corpus (**30–50**), mas a entrada é um *release* de skill; **[149]–[151]** são guias/blogs comerciais. Consequência: os limiares da Fase 4 têm força de "guia de mercado". Recomendação `[DER]`: ao publicar, citar também as primárias — Zheng et al. (2023) para *LLM-as-a-judge*, Dubois et al. (2024) para comprimento, Panickssery et al. (2024) para autopreferência, Singhal et al. (2024, já em [20]) para verbosidade em RLHF.
- Referências de **avaliação de pipeline** ([3], [17]) sustentam desenho experimental; as de **taxonomia** ([18], [19], [24]) sustentam métricas; nenhuma delas fixa tamanho de amostra — daí a necessidade de §3.3.

---

## 7. Lacunas da fonte e defaults propostos

| Lacuna `[GAP]` | Default executável | Onde fica |
| :-- | :-- | :-- |
| Cotas de gênero por registro | 12 células × 3 + 4 de voz | `corpus/manifest.jsonl` |
| Concordância entre juízes (além de PC ≥85%) | κ **≥0,60**; α **≥0,67**; senão juiz reprovado | `analise.py` |
| Poder estatístico / n amostral | Wilson: gate no limite inferior ≥85% exige n≈**200** | `PROTOCOLO.md` |
| Teste estatístico | sinais/McNemar para pares; *bootstrap* para médias | `analise.py` |
| Definição de "vitória ≥65%" com empates | empate = 0,5 no primário; vitória estrita como secundária | `PROTOCOLO.md` |
| Rubrica | 6 dimensões, pesos 0,25/0,25/0,15/0,15/0,10/0,10; âncoras 1–5 | `rubrica.md` |
| Calibração do juiz | golden set com **≥90%** de acerto (111 vs 131 vs 71 palavras) | `juiz/sanity.jsonl` |
| Controle de comprimento operacional | normalizar para a mesma banda ±10%; Δ>25% da banda → quarentena | passo 5 |
| Holdout do corpus | **30%** selado, aberto só no fechamento da Fase 4 | `corpus/holdout.sha256` |
| "0% de fatos inventados" sem amostra definida | verificação em **100%** das saídas com fatos-âncora; caso sem âncora é inválido | `verify.py` |
| Telemetria mínima | 5 campos da fonte + modelo, hash e semente | `runs/` |
| Parada por futilidade | parar se IC95% da vitória humana excluir 65% após 30 pares | `PROTOCOLO.md` |

---

## Anexo A — Constantes determinísticas para o baseline e o linter

| Constante | Valor |
| :-- | :-- |
| Faixas de palavras | short **40–140** (alvo **90**; **81–99**); medium **220–550** (alvo **380**; **342–418**); long **800–2.200** (alvo **1.400**; **1.260–1.540**) `[DOC]` |
| Tokens por palavra (PT-BR) | **~1,55** `[DOC]` |
| CV de frases humano / IA | humano **~0,46–0,80**; IA **0,15–0,42** `[DOC]` |
| Gate de CV (medium) | **≥0,48**; faixa **0,50–0,75**; `B` **> −0,35** `[DOC]` |
| Gate de CV (short) | **desativado** abaixo de **8** frases; contraste mínimo: **≥1** frase **≤8** palavras + **0** clichês Tier 1 `[DOC]` |
| `B` de Goh-Barabási | CV 0,25 → **−0,600**; CV 0,422 → **−0,406**; CV 0,65 → **−0,212** `[DOC]` |
| Repetição de trigramas (long) | **<0,05** `[DOC]` |
| Pares mínimos protegidos | **33** `[DOC]` |
| Falsos positivos de detector em short | **15%–40%** abaixo de **200** palavras `[DOC]` |
| Protótipo: IA 111 pal. | média de frase **22,20**; CV **0,241**; `B` **−0,611**; vírgulas/100p **9,01**; Tier 1 **9**; transições/100p **4,50** `[DOC]` |
| Protótipo: humano R1/R2 131 pal. | média **16,38**; CV **0,637**; `B` **−0,222**; vírgulas **3,05**; Tier 1 **0**; transições **0,00** `[DOC]` |
| Protótipo: humano R3 71 pal. | média **17,75**; CV **0,241**; `B` **−0,612**; vírgulas **2,82**; Tier 1 **0** `[DOC]` |
| Densidade lexical / Zipf / pontuação (PT-BR) | **0,540** vs **0,485**; Zipf **3,51** vs **3,70**; **108,2** vs **86,7** pontos finais/1k tokens `[DOC]` |
| Limiares de pipeline | **≥90%** disparo; **≥90%** Tier 1; **≥85%** tamanho; **≥90%** aprovação (DP **<5%**); PC **≥85%**; humano **≥65%**; queda **<10 pp** `[DOC]` |

---

## Anexo B — Definição de pronto (uma página)

Uma rodada de avaliação está **pronta** quando: (1) o corpus e o holdout têm manifesto e hash `[DER]`; (2) o baseline vanilla de **15 prompts** foi reexecutado na mesma versão de modelo da skill `[DOC]`; (3) `evals.json` cobre **12 células** com **≥30 casos** e os 4 casos de borda `[DOC]`+`[DER]`; (4) há **3 a 5 rodadas** por caso com média e DP `[DOC]`; (5) o juiz passou no golden set com **≥90%** e é de família distinta do redator `[DOC]`+`[DER]`; (6) os pares foram julgados em **A/B e B/A** e a *position consistency* é **≥85%** `[DOC]`; (7) a banca de **2–3 leitores** julgou **20–30 pares** cegos com âncoras humanas `[DOC]`; (8) os ICs (Wilson/*bootstrap*) estão no relatório `[DER]`; (9) a decisão Go/No-Go usa o **pior** dos três agregados `[DER]`; (10) toda falha nova virou caso de regressão antes de qualquer edição de referência `[DOC]`.
