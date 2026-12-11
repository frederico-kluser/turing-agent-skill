# Dossiê 3 — Controle de Tamanho, Textos Longos e Edição Cirúrgica com Portão Triplo

**Fonte primária:** `C:\Users\kluse\.dsh\attachments\v1\files\28\28c81a057029a8f0914bac1c0e832fb74c8dd734d48af0e30002547915b41462\Skill Multiagente de Escrita Humana.md` (1.087.698 bytes, 758 linhas na numeração do leitor; linhas muito longas, export de documento com notas numeradas).
**Trechos lidos:** §4 (l. 235–285), §5.1 (l. 311–333), §5.3 (l. 334–355), §5.4 (l. 357–387), §5.6 linter (l. 446–467), Fases 1–3 e 5 (l. 490–530, 556–560), lista de referências (l. 585–719).
**Data da compilação:** 2026-12-11.

---

## 0. Convenções de leitura (importante para não confundir fonte com projeto)

| Marca | Significado |
| :-- | :-- |
| `[F]` | Afirmação com lastro explícito no material, com o número `[n]` preservado da lista final de referências. |
| `[D]` | **Derivação de engenharia** deste dossiê: implementável e compatível com o material, mas *não* afirmada por ele. Serve para virar código; não deve ser citada como evidência. |
| `[?]` | Lacuna real do material — decisão precisa ser tomada por quem implementa. |

**Aviso de auditabilidade.** A referência `[14]`, que sustenta boa parte dos números operacionais (faixas de palavras, alvos, tolerância ±10%, coeficiente de 1,55 tok/pal., limiares de CV), está registrada na lista final como `unknown_url` (l. 601). Os números são internamente consistentes (ver §1.2 e §5, onde a aritmética fecha exatamente), mas **não há URL verificável** para `[14]`. Quem for publicar a skill deve reconstruir essa fonte ou reetiquetar as constantes como "calibração própria".

**Regra de contagem.** O material trata contagem de palavras como operação determinística de script (0 tokens de LLM), reexecutada no portão de saída, não como julgamento do modelo `[F]` (l. 297, 327, 332).

---

## 1. Controle de tamanho (short, medium, long)

### 1.1 Por que a meta exata de extensão falha — os dois mecanismos documentados

O material abre a §4 com duas causas distintas, e essa distinção importa porque gera defesas diferentes:

1. **Viés de verbosidade adquirido no pós-treinamento.** Análise da Epoch AI sobre benchmarks de raciocínio e não-raciocínio (GPQA Diamond, MATH Level 5 e OTIS Mock AIME) mostra que o comprimento médio das respostas cresceu **2,2×/ano** em modelos não-raciocínio e **5×/ano** em modelos de raciocínio `[F]` `[21]` (o dado bruto está em `[99]`, epoch.ai/data-insights/output-length).
   - A cadeia causal vem da §1: Singhal et al. (COLM 2024) mostram que parte do ganho aparente de preferência no RLHF decorre de correlação espúria com comprimento; Park et al. (Findings of ACL 2024) indicam que o DPO também explora verbosidade e que **controlar o comprimento elevou taxas de vitória ajustadas em até 20%**; Bharadwaj et al. (2026) mostram que modelos de recompensa supervalorizam cinco pistas superficiais — **extensão, estruturação ostensiva, jargão, bajulação (*sycophancy*) e vaguidão** — levando LLMs a **inflar explicações óbvias e anexar conclusões moralizantes** `[F]` (refs. 20–24 da lista final: "A Long Way to Go", Datology, Elliott-Thornley/DPO, Kili DPO, "Spurious Correlation Learning").
   - **Consequência de projeto:** o problema não é o modelo "não saber contar"; é que ele foi *premiado* por escrever mais e por sinalizar esforço. Instrução genérica ("seja conciso") compete contra o gradiente de preferência e perde. Por isso o material não usa instrução: usa **banda numérica verificada por script**.
2. **Mecânica autoregressiva.** Gerando um token por vez, o LLM **não mantém contagem exata de palavras acumuladas** e falha sobretudo em pedidos extensos — evidência do **LIFEBENCH** (boa aderência no curto prazo, falha em metas longas) e do **LongWeave** (EMNLP 2025 Findings), em que **12,4%** das falhas categorizadas em geração longa (**1K–8K tokens**) deveram-se ao **controle de comprimento** `[F]` `[100]`.
   - **Consequência de projeto:** quanto maior o alvo, menos confiável é a autoavaliação; o controle tem de ser **externo e por trecho** (linter + orçamento por seção), não global e não pelo modelo.

### 1.2 Contrato operacional dos três modos — todos os números

Cada faixa exige defesa estilométrica diferente `[F]` (l. 242–265). A tabela abaixo reproduz o contrato do material (l. 267–274) e acrescenta, em coluna própria, a aritmética de verificação `[D]`.

| Parâmetro | short | medium (padrão) | long |
| :-- | :-- | :-- | :-- |
| Faixa de palavras (PT-BR) | **40–140** | **220–550** | **800–2.200** |
| Alvo padrão | **90** | **380** | **1.400** |
| Tolerância | **±10%** → **81–99** | **±10%** → **342–418** | **±10%** → **1.260–1.540** |
| Equivalente em tokens (~**1,55** tok/pal.) | **~62–217** | **~341–852** | **~1.240–3.410** |
| Estrutura de parágrafos | **1–2** parágrafos assimétricos; **proibida introdução ou conclusão separada**; resposta na 1ª frase (*Answer-First*) | **3–6** parágrafos com variação deliberada (alternar bloco de 1–2 frases com bloco analítico denso) | **8–18+** parágrafos em seções com **sub-orçamentos explícitos**; **proibido resumir cada seção ao final** |
| Estratégia de geração | passada direta, **sem planejador**; zero preâmbulo ("Claro, aqui está…") | planejamento enxuto em **1 bloco** (tese + **3–5** pontos concretos + orçamento) → redação completa | **Plan-then-Write** (AgentWrite / RAL-Writer): esboço hierárquico + alocação por seção + redação em blocos com ***claim ledger*** compartilhado |
| Portão de *burstiness* (CV de frases) | **Desativado** (**<8** frases inviabiliza CV); substituído por contraste mínimo: **≥1 frase ≤8 palavras** + **0 clichês Tier 1** | **Ativado** (mín. **8** frases): alvo inicial **CV ≥ 0,48** (faixa **0,50–0,75**; equivale a *B* de Goh-Barabási **> −0,35**), a calibrar no corpus PT-BR | **Ativado globalmente e em janelas móveis de 8–12 frases**: **CV ≥ 0,48** + repetição de trigramas **< 0,05** (adaptada de brandonwise/humanizer) + checagem de redundância entre seções |
| Rota de orquestração | **Via Rápida**: Redator → Linter Python → **1** Auditor Combinado rápido → Editor condicional | **Fluxo Híbrido Paralelo Completo**: Planejador → Redator → Linter → **3** Subagents paralelos → Editor *in-place* → Portão de Fidelidade | **Fluxo Híbrido Seccionado**: Planejador com orçamento → Redação por seção com *ledger* → Linter global + **3** Subagents paralelos → Editor *in-place* localizado → Portão de Fidelidade |

Fonte: `[F]` `[14]` (short/medium), `[13]` (medium/long), `[12]` (long), `[42]` (trigramas e redundância).

**Verificação aritmética (fecha exatamente)** `[D]`:
`40 × 1,55 = 62` · `140 × 1,55 = 217` · `220 × 1,55 = 341` · `550 × 1,55 = 852,5` · `800 × 1,55 = 1.240` · `2.200 × 1,55 = 3.410` · `90 × 1,55 = 139,5` · `380 × 1,55 = 589` · `1.400 × 1,55 = 2.170`.
O coeficiente **1,55 tok/pal.** é justificado no material como acima do **~1,33** do inglês (equivalente ao **~0,75 palavra/token** reportado pela NVIDIA, ref. `[104]`), por causa da morfologia flexional e dos acentos do português `[F]` `[14]`.

**Três tensões numéricas que o implementador precisa resolver explicitamente** `[?]`:
1. A defesa estilométrica descreve o modo short como **"<150 palavras"** (l. 242), mas a faixa operacional é **40–140**. A janela **141–149** fica sem contrato. **Recomendação `[D]`:** adotar 40–140 como faixa dura e tratar `<150` como justificativa científica, não como banda de aceitação.
2. **1–2 parágrafos** (short) com alvo de **90** palavras implica média de 45–90 palavras/parágrafo; a assimetria exigida é mais fácil de garantir fixando **um** parágrafo curto (≤1 frase) e outro longo.
3. A faixa de CV humano citada é **0,46–0,80** `[42]`, e o alvo do portão é **≥0,48**, dentro da faixa. Mas o texto humano informal de **71 palavras** medido no protótipo marcou **CV 0,241** — igual ao texto de IA `[F]` `[14]` (l. 244, 455). Ou seja: **CV baixo não é prova de IA em texto curto**; o que o distinguiu foi ausência de clichês e de vírgulas em excesso. Isso é exatamente por que o portão de CV é desligado no short.

### 1.3 Como orçar palavras por seção antes de escrever

O contrato do planejador no material `[F]` (l. 325):

- **Entrada:** prompt do usuário + parâmetros `length`, `register`, `voice_sample`.
- **Saída:** plano de tópicos + **lista de fatos/números âncora** + **orçamento de palavras por seção**.
- **Limite:** **máx. 1 turno de planejamento**; se `length=short`, aciona a Via Rápida (sem planejador).
- **Long:** o planejador reparte o orçamento total (**ex.: 1.400 palavras**) em **seções heterogêneas com metas locais**, e **cada seção atualiza o registro de argumentos já usados** para bloquear redundância semântica `[F]` `[12]` (l. 517).
- **Tolerância:** **±10% ao redor do alvo**, "inspirada na faixa de recompensa do LongWriter-Zero" `[F]` `[12]` (l. 260); a mesma banda é reaplicada no portão de saída `[F]` `[14]` (l. 375).

O material **não** especifica como distribuir o total entre seções `[?]`. O algoritmo abaixo é `[D]`, calibrado para reproduzir os exemplos citados:

1. O planejador atribui a cada seção um **peso 1–3** (3 = seção que carrega o argumento central; 2 = contexto/evidência/objeção; 1 = abertura de tese e fecho operacional).
2. Travas: **mínimo 40 palavras/seção** (o piso do modo short) e **máximo 35% do total** por seção — impede a seção-única gigante e o "resto" de 12 palavras.
3. Rateio inteiro por **maiores restos**, garantindo `Σ orçamento = alvo` exato (sem drift de arredondamento).
4. Banda por seção = **±10%** do orçamento local; como `Σ orçamentos = alvo`, o **somatório das bandas locais coincide exatamente com a banda global** (verificado no exemplo: 90+180+270+270+180+180+90 = **1.260**; 110+220+330+330+220+220+110 = **1.540**). Logo, se todas as seções estão na banda, o total está na banda — mas o inverso não vale, e é por isso que a verificação global não substitui a por seção.

Exemplo verificado `[D]` — total **1.400**, pesos `tese 1 · contexto 2 · mecanismo 3 · evidência 3 · objeção 2 · implicação 2 · fecho 1`:

| Seção | Peso | Orçamento | Banda ±10% | Tokens (~1,55) |
| :-- | --: | --: | :-- | --: |
| tese | 1 | 100 | 90–110 | 155 |
| contexto | 2 | 200 | 180–220 | 310 |
| mecanismo | 3 | 300 | 270–330 | 465 |
| evidência | 3 | 300 | 270–330 | 465 |
| objeção | 2 | 200 | 180–220 | 310 |
| implicação | 2 | 200 | 180–220 | 310 |
| fecho | 1 | 100 | 90–110 | 155 |
| **Total** | **14** | **1.400** | **1.260–1.540** | **2.170** |

O modo medium aceita o mesmo rateio com **4 seções** (tese 1 · evidência 2 · evidência 2 · implicação 1 → **63 / 127 / 127 / 63** = 380) `[D]`; o short não tem rateio (uma seção de 90, banda 81–99).

**Anti-simetria é requisito de orçamento, não de estilo.** No medium, sem restrição de variação estrutural, o modelo produz **3 a 5 parágrafos de tamanho quase idêntico (~70 palavras cada)** encadeados por transições padronizadas ("Além disso…", "Por outro lado…", "Em suma…") `[F]` `[39]`. Como 380/5 = 76, o alvo "médio" *produz* a assinatura robótica. Correção `[D]`: orçar **por parágrafo** com razão mínima de **1,8×** entre o maior e o menor parágrafo da mesma peça (ex.: 45 / 120 / 85 / 130), e não por média.

### 1.4 Catálogo de vieses de extensão e o antídoto verificável

| Viés | Mecanismo / evidência | Sintoma mensurável | Antídoto no fluxo |
| :-- | :-- | :-- | :-- |
| **Inflar a explicação do óbvio** | Recompensa supervaloriza extensão e jargão; LLM "infla explicações óbvias" `[F]` (refs. 20–24) | palavras por claim novo; razão palavras/afirmação-distinta | orçamento por seção + *claim ledger* + linter de redundância semântica `[F]` `[42]` |
| **Preâmbulo / *announce-then-answer*** | encenação (*staging*) é o grupo mais forte do catálogo; uma ocorrência clara já justifica edição `[F]` `[45]` | palavras antes da 1ª tese; presença de "Claro, aqui está…", "Vale ressaltar que…" | **zero preâmbulo** no short e **Answer-First** `[F]` `[14]`; o short "desperdiça metade do orçamento em preâmbulos e fechos vazios" se não for travado `[F]` `[48]` |
| **Conclusão moralizante / genérica** | recompensa por sinal de utilidade + conclusões genéricas são a maior brecha quando atalhos superficiais são removidos `[F]` `[42]` | palavras no último parágrafo; frases "o futuro é promissor", "apesar dos desafios", seção "Desafios e perspectivas futuras" `[F]` `[39]`, `[43]` | short: **proibida conclusão separada**; long: **proibido resumir cada seção ao final** `[F]` `[13]`; fecho só com fato/ação concreta |
| ***Padding* para bater meta** | falha de controle de tamanho empurra o modelo a preencher `[F]` `[13]` | crescimento de palavras sem crescimento de claims; queda de CV | se faltar palavra, **adicionar evidência concreta** (número, data, exemplo), nunca adjetivo — nunca "encher" `[D]` |
| **Simetria de parágrafos** | 3–5 parágrafos de ~70 palavras `[F]` `[39]` | CV de comprimento de parágrafo < 0,20 | orçamento por parágrafo com razão ≥1,8× `[D]` |
| **Repetição semântica entre seções** | retomada do mesmo argumento com outra roupa `[F]` `[12]` | trigramas repetidos ≥ 0,05 `[F]` `[42]`; claims duplicados no *ledger* | *ledger* atualizado a cada seção `[F]` `[12]`; linter global |
| **Contagem compulsiva / prosa enumerada** | "Cinco fatores…", "O primeiro… O segundo…" `[F]` `[43]` | densidade de ordinais e de itens anunciados | proibição no catálogo Tier; auditor retórico sinaliza trecho exato `[F]` `[42]` |

### 1.5 Medir e corrigir o desvio de extensão

**Quem mede.** O **Linter Determinístico PT-BR** (`scripts/ptbr_linter.py`) roda em Python puro (+ spaCy `pt_core_news_sm` opcional), consome **0 tokens de LLM**, não tem estado, e devolve **JSON** com: contagem de palavras e **delta vs. meta**, CV, *Burstiness B*, MATTR, pontuação/100 palavras, ocorrências Tiers 1–3, gerúndios em cadeia, travessões, negrito/bullets `[F]` `[5]` (l. 327).

**Onde mede.** Duas vezes no mínimo: (a) depois do rascunho `y0`, para alimentar auditores e editor; (b) no **Portão de Fidelidade e Tamanho**, comparando `y0` com `y1` `[F]` (l. 332). Em runtime, o *hook* de ciclo de vida (`Stop`/`PostToolUse`) fecha o cerco: quando a banda **±10%** é estourada, o script **retorna código de saída 2, bloqueia a finalização e devolve o diagnóstico ao agente** `[F]` `[113]` (l. 299).

**Escada de correção** `[D]` (compatível com o teto de ciclos do material `[F]` `[14]`):

| Desvio `|Δ|` | Ação | Teto |
| :-- | :-- | :-- |
| ≤ **10%** | **PASS** — aceita, registra métricas | — |
| **10–15%** | **MICRO_AJUSTE** — cortar preâmbulo/fecho vazio, exposição redundante; **nenhuma** seção nova | 1 passe |
| **15–25%** | **REESCRITA_LOCAL** — reescrever **só a pior seção**, via editor *in-place* | 1 ciclo |
| > **25%**, ou 2º ciclo falhando | **ROLLBACK** — restaurar a última versão aprovada (ou voltar ao planejador com orçamento revisado) | para |

O material fixa **1 ciclo padrão, máximo de 2 em falhas críticas** `[F]` `[14]` (l. 331, 507), e o editor **só executa se houver ≥1 flag de severidade alta/média** `[F]` `[14]`. Meta de qualidade declarada na Fase 3: **≥90% de aderência de extensão em long (800–2.200 palavras)** e **0% de fatos/números inventados ou perdidos** `[F]` `[17]` (l. 580).

**Métricas de cadência — não misturar as duas fórmulas.** O material alerta explicitamente contra confundir *burstiness* com CV `[F]` `[14]` (l. 276–283):

- **CV = σ / μ.** Prosa humana tende a **0,46–0,80**; IA concentra-se em **0,15–0,42** `[F]` `[42]`.
- **Coeficiente de Goh & Barabási (2008)**, mapeado em **[−1, +1]**. A fórmula aparece como imagem no original (não legível em texto); os três pontos-âncora citados permitem reconstruí-la como **B = (CV − 1) / (CV + 1)** `[D]` — conferem exatamente: **CV 0,25 → B = −0,600**; **CV 0,422 (média de IA da EMNLP 2026) → B = −0,406**; **CV 0,65 (prosa humana variada) → B = −0,212** `[F]` `[14]`.
- O script **deve reportar as duas métricas explicitamente** para evitar calibração invertida `[F]` `[14]`.

**Falsos positivos em texto curto.** Abaixo de **200 palavras**, detectores apresentam taxas estimadas de **15% a 40%** de falsos positivos por instabilidade estatística de CV com 2–4 sentenças `[F]` `[73]`. Daí o portão de CV exigir **mínimo de 8 frases** `[F]` `[14]`.

---

## 2. Estratégia para textos longos

### 2.1 Por que a passada única falha no long

Quando gerado em passada única, o long (**800–2.200 palavras**) sofre **três falhas combinadas** `[F]` (l. 254–260):

1. **Perda progressiva de aderência a instruções** (*stepwise deviations*): **14,0%** das falhas categorizadas no LongWeave `[F]` `[100]`.
2. **Queda de atenção no meio do contexto** (*lost in the middle* e decaimento posicional RoPE) `[F]` `[12]`.
3. **Preenchimento redundante** (*padding*) para bater a meta de palavras `[F]` `[13]`.

A literatura de 2024–2026 (AgentWrite/LongWriter, RAL-Writer, LongWriter-Zero na ICLR 2026 e planejadores em árvore) resolve o teto **desacoplando estrutura de geração** via **Plan-then-Write** `[F]` `[12]`.

### 2.2 Seccionamento + orçamento por seção

- **Estrutura:** **8–18+** parágrafos organizados em seções com **sub-orçamentos explícitos** de palavras; **proibido resumir cada seção ao final** `[F]` `[13]`.
- **Fluxo:** **Fluxo Híbrido Seccionado** — planejador com orçamento → redação por seção com *ledger* → linter global + 3 subagents paralelos → editor *in-place* **localizado** → portão de fidelidade `[F]` `[13]` (l. 274).
- **Paralelização por seccionamento (*fan-out/fan-in*)** dentro de um **workflow previsível**, com **loop avaliador-otimizador limitado a 1–2 ciclos** `[F]` `[1]` (l. 306).
- **Janelas enxutas:** os três auditores paralelos operam "sobre janelas enxutas em modelos rápidos" `[F]` `[14]` (l. 351) — é o que mantém `max(T1,T2,T3)` em ~1,5 s.

**Regra de ouro do seccionamento** `[D]`: a seção é a unidade de **orçamento**, de **verificação** e de **rollback**. Um trecho que não cabe em uma seção não é editável pelo editor cirúrgico; volta ao planejador.

### 2.3 Consistência de voz entre seções

O material trata consistência de voz como **propriedade arquitetural** (quem pode escrever), não como instrução de estilo:

- **Separação estrita entre leitura e escrita:** subagents **leem, analisam e sinalizam**; **apenas um único componente central altera o texto** `[F]` `[118]` (l. 313).
- **Por quê:** quando vários subagents editam o mesmo rascunho, em sequência **ou em paralelo**, proliferam **conflitos de voz, perda de coesão e *over-editing*** `[F]` `[119]` (l. 315).
- **Contrato de saída dos auditores:** blocos compactos de **trechos rotulados (*labeled spans*)** em Markdown estruturado leve ou JSON mínimo, contendo apenas **(trecho exato, categoria, severidade, sugestão curta)** `[F]` `[17]` (l. 319). Auditor 1: `maxTurns: 2`, no máximo **12 apontamentos priorizados**, e pode votar "manter" se a remoção achatar a frase `[F]` `[15]`.
- **Âncora de voz:** parâmetro `voice_sample` entra no planejamento `[F]` `[13]`; existe `assets/voice-template.md` (Nível 3, sob demanda) com **2–3 parágrafos** de referência da própria voz do usuário e termos de marca a preservar — evita achatar a escrita numa "prosa limpa genérica" `[F]` `[56]`, `[76]` (l. 411).
- **Verificação global:** linter roda no texto inteiro e há **checagem de redundância entre seções** `[F]` `[42]` (l. 273). Alvo de repetição de trigramas **< 0,05** `[F]` `[42]`.

O que o material **não** dá é um mecanismo numérico de "drift de voz" por seção `[?]`. Tradução implementável `[D]`:

> **Style anchor digest.** Depois da primeira seção aprovada, calcular uma impressão digital mensurável (média de palavras/frase, CV, vírgulas/100 palavras, ocorrências Tier 1/100 palavras, densidade de conectivos, proporção de 1ª pessoa, profundidade média de dependência quando houver spaCy). Para cada seção seguinte, alarmar se **qualquer** métrica sair de **±30%** do digest, ou se o número de ocorrências Tier 1 por 100 palavras subir mais de **0,5** em relação à seção 1. O alarme **não** reescreve: gera um *labeled span* de severidade média para o editor único.

### 2.4 Por que a cadeia sequencial de reescritas degrada

Três corpos de evidência, todos no material:

1. **Poluição de contexto (EMNLP 2026).** O feedback multi-turno convencional tem **três falhas recorrentes**: **corromper conteúdo que já estava correto**, **ignorar o feedback** e **introduzir novos erros adiante** — causadas pelo **acúmulo de contexto errôneo no histórico** `[F]` `[4]` (l. 361).
2. **A correção é aritmética, não incremental.** Substituir o histórico acumulado por **edição *in-place*** elevou a acurácia **em todos os modelos testados**, e o **Turno 5 *in-place* já supera o Turno 9** do refinamento multi-turno `[F]` `[4]` (l. 363). Embora o estudo avalie benchmarks de raciocínio e lógica (MATH-hard, GPQA, ZebraLogic), o mecanismo — **eliminação de poluição contextual** — transfere-se à revisão de prosa e **converge com a edição localizada por trechos validada no MELT (WMT 2026)** `[F]` `[4]`, `[17]` (l. 365).
3. ***Over-editing*.** Modelos modernos tendem a alterar trechos corretos além do ajuste mínimo necessário — documentado em **reparo de código na EMNLP 2026** e em **reescrita textual no RewriteLM** `[F]` `[121]`, `[128]` (l. 369).

Some-se o custo de caminho crítico: em uma **cadeia sequencial de seis agentes reescrevendo o texto inteiro**, o tempo total é **aditivo**: `T1 + … + T6 = 27,0 s` `[F]` `[14]` (l. 349). A cadeia não só degrada qualidade como **multiplica latência por 6** e relê o texto inteiro 6 vezes.

**Teto de qualidade do long, para calibrar expectativa.** No LongWeave (EMNLP 2025 Findings, **23 LLMs**, geração longa de **1K a 8K tokens**), mesmo os modelos mais fortes atingiram teto de **54,56%** `[F]` `[100]`. A taxonomia de **1.400** saídas do Qwen3-32B em modo *think*: **30,4%** execução seletiva de instruções, **17,0%** raciocínio interno que não encerra, **14,0%** desvio progressivo por etapa, **12,7%** cobertura factual incompleta, **12,4%** falha no controle de tamanho `[F]` `[100]`. Ou seja: **~12% dos erros são exatamente o que o orçamento de palavras ataca** — e ele não resolve os outros 88%.

---

## 3. Edição cirúrgica *in-place*: protocolo, portão triplo e rollback

### 3.1 O protocolo exato

**Papéis** `[F]` (l. 313–332, 505–507):

| Quem | Pode escrever? | Entrada | Saída | Limite |
| :-- | :-- | :-- | :-- | :-- |
| Orquestrador + Planejador | não escreve prosa | prompt + `length`/`register`/`voice_sample` | tópicos, fatos âncora, orçamento por seção | **1** turno de planejamento |
| Redator Base | gera `y0` (não edita) | plano + fatos + `references/ptbr-tells.md` + amostra de voz | rascunho `y0` | 1 passada (ou seção/seção no long) |
| Linter Python | não escreve | `y0` + modo + registro | JSON de métricas (0 tokens) | determinístico, sem estado |
| 3 Subagents auditores | **somente leitura** (`disallowedTools: Edit, Write`) | `y0` + resumo do linter | *labeled spans* (trecho, categoria, severidade, sugestão) | `maxTurns: 2`; ≤12 apontamentos |
| **Editor Cirúrgico *In-Place*** | **único** que escreve `y1` | `y0` + fatos âncora + lista consolidada **sem conflito** | `y1` | ≥1 flag alta/média; **1–2 ciclos** |
| Portão de Fidelidade | não escreve; decide | `y0`, fatos âncora, `y1` | aceite ou **rollback** | hook `Stop` |

**O que o editor PODE tocar** `[F]`:
- Apenas os **trechos rotulados** na lista consolidada, e no **mínimo necessário** para sanar o defeito apontado (a lista chega deduplicada, com sobreposições descartadas por **IoU ≥ 0,5**, seguindo o MELT) `[F]` `[4]` (l. 331).
- Pode reordenar/reescrever dentro do *span*; pode remover o *span*.
- Pode manter o *span* ("votar manter") quando a edição achataria a frase — comportamento explicitamente previsto para o auditor e, por simetria, aceitável no editor `[F]` `[15]`.

**O que o editor NÃO PODE tocar** `[F]`:
- **Trechos limpos** — "preservando integralmente trechos limpos" `[F]` `[4]` (l. 331). Reescrever texto correto é *over-editing*, o defeito documentado `[F]` `[121]`.
- **Trechos sobrepostos** com IoU **≥ 0,5** (fora da lista consolidada) `[F]` `[4]`.
- **Fatos âncora**: números, valores em R$, datas, nomes próprios, URLs fornecidos pelo usuário **não podem** ser criados nem removidos — é o critério do `G_nli` `[F]` `[17]`, `[41]`.
- **A contagem de palavras** para fora da banda **±10%** `[F]` `[14]`.
- **A voz global** (não é o editor que reescreve o estilo do texto inteiro; seções não aprovadas ficam como estão).
- **Resumo de seção** — proibido no long `[F]` `[13]`.

**Gatilho e orçamento de ciclos** `[F]`: o editor **só executa se houver ≥1 flag de severidade alta/média** `[F]` `[14]`; teto **1 ciclo padrão, máximo 2 em falhas críticas** `[F]` `[14]`, `[4]` (l. 331, 507). Depois disso, **rollback** ou retorno ao planejador — nunca "mais uma passadinha".

### 3.2 O portão triplo de fidelidade

O material nomeia o dispositivo de duas formas que se complementam: **"portão triplo de fidelidade semântica e extensão com rollback automático"** (sumário executivo, l. 18) e **"portão triplo com rollback do MELT (WMT 2026)"** `[F]` `[17]` (l. 371).

A tabela de contrato (l. 332) enumera os **três critérios**; a §5.4 (l. 375–387) detalha os dois primeiros e nomeia o terceiro como **ação** (rollback). Consolidando:

| # | Portão | O que verifica | Implementação | Critério de reprovação |
| :-: | :-- | :-- | :-- | :-- |
| 1 | **G_surf** (determinístico) | **não-degradação métrica + extensão** | `scripts/ptbr_linter.py` reavaliando `y1` (0 tokens) | contagem **fora de ±10%** do alvo **ou** qualquer métrica estilométrica degradar além de **τ_deg = 0,5** (ex.: reintroduzir clichês Tier 1, colapsar o CV de frases) `[F]` `[14]` |
| 2 | **G_nli** (preservação semântica) | **preservação factual / implicação bidirecional** | `MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7` local (empregado em implicação em PT no **STIL 2026**) `[F]` `[129]`; servidor MCP como alternativa | `y0 → y1` detecta **omissões** de fatos originais; `y1 → y0` detecta **alucinações** inseridas `[F]` `[17]`. **Fallback leve** (sem PyTorch): conferência determinística de **entidades** — números, valores em R$, datas, nomes próprios e URLs — somada a revisão semântica rápida `[F]` `[41]` |
| 3 | **G_residual** (o terceiro critério) | **"o que ainda parece IA?"** — checagem final qualitativa | auditor rápido *cross-family* (modelo de família diferente do redator) | resíduo de assinatura de IA que sobreviveu à limpeza; reprova o trecho → rollback `[F]` `[17]` |

**Resposta direta à ambiguidade:** o **terceiro critério** é a **checagem final "o que ainda parece IA?"** `[F]` `[17]` (l. 332). O **rollback** não é um quarto critério — é o **mecanismo de execução** que dispara quando **qualquer** dos três reprova (l. 385: "se qualquer portão reprovar o trecho editado").

Nota de desenho `[D]`: o `G_residual` precisa ser **cross-family** por causa do viés de autopreferência — juízes da mesma família do redator produzem leituras distorcidas e um guia de avaliação Arena de 2026 reporta três juízes OpenAI pontuando modelos da própria família **37 pontos acima** de humanos `[F]` (l. 534). Além disso, o juiz LLM carrega **viés de verbosidade**, o que o torna um péssimo verificador de extensão: por isso a extensão fica no `G_surf`, determinístico, e nunca no juiz.

### 3.3 Condições de rollback automático

- **Regra geral:** "se qualquer portão reprovar o trecho editado, a skill **descarta a modificação naquele trecho** e preserva a **versão íntegra anterior**, evitando **degradação em cascata**" `[F]` `[17]` (l. 385).
- **Granularidade:** **por trecho** (*span*), não por documento — "rollback automático por trecho" `[F]` `[17]` (l. 522). Um trecho reprovado não contamina os aprovados.
- **Gatilho no contrato:** "se falhar fidelidade factual → **rollback automático** para o trecho íntegro de `y0`" `[F]` `[17]` (l. 332).
- **Rollback total** (documento inteiro) fica reservado para: estouro de banda global após o 2º ciclo `[D]`; falha do próprio portão (erro de execução do NLI ou do linter) — nesse caso vale o princípio conservador: **sem verificação, sem edição** `[D]`.
- **Anti-loop:** o hook inclui a trava `stop_hook_active` para **impedir loops infinitos** caso uma restrição seja inviável `[F]` `[115]` (l. 525).
- **Telemetria obrigatória:** registrar por execução o modo escolhido, a **taxa de disparo do Editor *In-Place***, a **taxa de rollback do Portão de Fidelidade**, a latência por subagent e o gasto de tokens; e **jamais aceitar redução de custo sem reexecutar a bateria de *evals***, registrando os dois deltas juntos `[F]` `[112]` (l. 558).

### 3.4 Pseudocódigo do portão (orquestração, não contagem)

```
EDITAR_E_VERIFICAR(y0, spans, fatos_ancora, modo, alvo):
    y1 = y0                                    # estado aceito
    aceitos, rejeitados = [], []
    para span em dedup_por_iou(spans, limiar=0.5):     # MELT
        se severidade(span) < ALTA_MEDIA: continue      # editor não roda
        cand = editor_in_place(y1, span, fatos_ancora)  # único escritor
        se contagem(cand) fora de banda(alvo, 0.10):    # G_surf
            rejeitados.append(span); continue
        se degradou_metrica(y1, cand, tau=0.5):         # G_surf (clichês Tier 1, CV)
            rejeitados.append(span); continue
        se perdeu_entidade(y1, cand, fatos_ancora):     # G_nli fallback (determinístico)
            rejeitados.append(span); continue
        se nli(y0, cand) < limiar_entailment:           # G_nli (y0->y1 omissão; y1->y0 invenção)
            rejeitados.append(span); continue
        se residual_ia(cand, juiz_cross_family) == True: # G_residual
            rejeitados.append(span); continue
        y1 = cand; aceitos.append(span)
    retorna y1, aceitos, rejeitados     # rollback = spans rejeitados permanecem y0
```

---

## 4. Economia computacional

### 4.1 Todos os números de custo citados

| Número | O que mede | Condição | Ref. |
| :-- | :-- | :-- | :-- |
| **4×** | tokens de um agente individual vs. um chat simples | relato de engenharia da Anthropic | `[F]` `[7]` |
| **~15×** | tokens de arquiteturas **multi-agent** vs. chat simples | teto de arquiteturas irrestritas | `[F]` `[7]` |
| **39%–70%** | **degradação de desempenho** por sobrecarga de coordenação multi-agent | tarefas que fragmentam raciocínio com **<10–15 ferramentas** em um único domínio (pesquisa Google citada por guia de nov/2026) | `[F]` `[9]` |
| **>111 mil tokens** | custo oculto de inicialização de um subagent genérico no Claude Code (jul–nov/2026), carregando toda a hierarquia de `CLAUDE.md` | repositórios inchados; **antes da 1ª chamada de ferramenta** | `[F]` `[126]` |
| **profundidade 3** | aninhamento permitido a partir do Claude Code v2.1.219; recomendação prática para escrita: **orquestração plana de 1 nível** (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`) | — | `[F]` `[119]` |
| **27,0 s** | caminho crítico de **6 agentes em cadeia sequencial** reescrevendo o texto inteiro (**aditivo**: `T1+…+T6`) | projeção modelada, requisição medium de 400 palavras | `[F]` `[14]` |
| **12,98 s** | caminho crítico da topologia **híbrida** (3 auditores em paralelo, `max(T1,T2,T3) ≈ 1,5 s`) | mesma requisição | `[F]` `[14]` |
| **−51,9%** | redução de latência da híbrida vs. cadeia | mesma requisição | `[F]` `[7]` |
| **13.750 vs. 19.500** | tokens da híbrida vs. cadeia | **−29,5%** | `[F]` `[7]` |
| **~4,4×** | custo da híbrida sobre o baseline de prompt único | "muito distante do teto de **15×**" | `[F]` `[7]` |
| **4,55 s** | latência da **Via Rápida** (short): elimina o planejador e consolida a auditoria leve | "próxima à do prompt único" | `[F]` `[14]` |
| **1,5×** | custo da Via Rápida sobre o prompt único | short | `[F]` `[14]` |
| **4,5 s** | premissa: geração de **650 tokens** em modelo frontier | base da projeção | `[F]` `[14]` |
| **1,5 s** | premissa: auditor em modelo rápido | base da projeção | `[F]` `[14]` |
| **0,08 s** | premissa: linter Python puro | base da projeção | `[F]` `[14]` |
| **+4,2%** e **7,4× menos tokens** | auto-refinamento em **duas chamadas** supera pipeline de **cinco papéis** em matemática | Qwen2.5-7B-Instruct local; exigência de JSON rígido entre papéis foi o principal fator de falha | `[F]` `[3]` |
| **+37 p.p.** | recuperação ao migrar de JSON rígido para **texto estruturado simples** | mesmo experimento ("Two Calls Beat Five Agents", jul/2026) | `[F]` `[3]` |
| **1–2 ciclos** | teto do loop avaliador-otimizador | workflow previsível | `[F]` `[1]` |

**Aviso de honestidade intelectual.** A projeção de latência/tokens é **"estimativa de engenharia, não um benchmark de laboratório"** — o próprio material diz isso `[F]` `[14]` (l. 345). Os números de 27,0 s / 12,98 s / 51,9% / 29,5% devem ser tratados como **modelo aritmético sob premissas declaradas**, não como medição. Já **4×** e **~15×** vêm de relato de engenharia da Anthropic `[F]` `[7]`, e **39–70%** de pesquisa Google citada secundariamente `[F]` `[9]`.

### 4.2 A arquitetura recomendada de fan-out/fan-in

```
                       ┌──────────────────────────────┐
   prompt + params ───▶│ Orquestrador + Planejador    │  1 turno; frontier
   (length, register,  │ tópicos + fatos âncora +     │
    voice_sample)      │ orçamento por seção          │
                       └──────────────┬───────────────┘
                                      │
                    ┌─────────────────┴─────────────────┐
                    │  Redator Base (y0)                │  1 passada
                    │  seção por seção no long + ledger │
                    └─────────────────┬─────────────────┘
                                      │
                    ┌─────────────────┴─────────────────┐
                    │  Linter Python (0 tokens)          │  contagem, CV, B,
                    └─────────────────┬─────────────────┘  Tier 1-3…
                                      │ JSON
        ┌─────────────────────────────┼─────────────────────────────┐
        ▼                             ▼                             ▼
 ┌─────────────┐              ┌─────────────┐               ┌─────────────┐
 │ Auditor 1   │              │ Auditor 2   │               │ Auditor 3   │  read-only
 │ retórica/   │              │ naturalidade│               │ registro/   │  rápido
 │ slop        │              │ PT-BR       │               │ ortografia  │  paralelo
 └──────┬──────┘              └──────┬──────┘               └──────┬──────┘
        └─────────────────────────────┼─────────────────────────────┘
                                      │ fan-in: dedup IoU ≥ 0,5
                                      ▼
                       ┌──────────────────────────────┐
                       │ Editor Cirúrgico In-Place     │  ÚNICO escritor
                       │ ≥1 flag alta/média; 1-2 ciclos│  frontier
                       └──────────────┬───────────────┘
                                      ▼
                       ┌──────────────────────────────┐
                       │ Portão de Fidelidade (3)      │  G_surf + G_nli +
                       │ + rollback por trecho         │  G_residual
                       └──────────────┬───────────────┘
                                      ▼
                             y1 aceito  /  y0 restaurado
```

Regras estruturais que o material fixa `[F]`:
- **Um escritor.** Subagents leem, sinalizam; só o componente central altera o texto `[118]`.
- **Leitura barata, escrita caríssima.** Auditores em modelo rápido, somente leitura, `maxTurns: 2`, ≤12 apontamentos `[15]`.
- **Determinístico no meio.** Tudo que não admite variação probabilística (contagem, CV, 33 pares ortográficos, regex de clichês) roda em script, injetando só a saída estruturada no contexto `[5]`.
- **Profundidade 1.** Apesar de o Claude Code permitir aninhamento até 3, a recomendação para escrita é **orquestração plana** `[119]`.
- **Instruções isoladas.** Subagents customizados devem isolar instruções e omitir carregamentos desnecessários, dado o custo de >111 mil tokens de hierarquia `[126]`.
- **Saída enxuta.** Nada de JSON rígido entre papéis (foi o principal fator de falha, +37 p.p. ao migrar) `[3]`.

**Quando NÃO fazer fan-out** `[F]`/`[D]`:
- `length=short` → Via Rápida, **sem planejador** e com auditoria consolidada `[F]` `[14]`.
- Tarefa de domínio único com **<10–15 ferramentas** → sobrecarga de coordenação degrada 39–70% `[F]` `[9]`.
- Quando duas chamadas resolvem: 2 chamadas superam 5 papéis com **7,4× menos tokens** `[F]` `[3]`.
- Texto < ~300 palavras: o custo fixo de 3 subagents (mesmo rápidos) não se paga; a Via Rápida existe para isso `[D]`.

### 4.3 Aritmética do caminho crítico (reprodução `[D]`)

Premissas `[F]` `[14]`: redator/editor frontier **4,5 s** por geração de 650 tokens; auditor rápido **1,5 s**; linter **0,08 s**.

| Topologia | Fórmula | Tempo | Tokens |
| :-- | :-- | --: | --: |
| Cadeia sequencial de 6 agentes | `6 × 4,5` | **27,0 s** | **19.500** |
| Híbrida paralela (3 auditores) | `4,5 (redator) + 0,08 (linter) + max(1,5) + 4,5 (editor) + 0,08 + ~1,5 (portão)` ≈ **12,98 s** | **12,98 s** | **13.750** |
| Via Rápida (short) | `4,5 + 0,08 + 1,5` ≈ **4,55 s** (sem planejador) | **4,55 s** | custo **1,5×** |

Reduções: latência **−51,9%**; tokens **−29,5%** (`13.750 / 19.500 = 0,705`); custo sobre baseline **≈4,4×** contra teto de **15×** `[F]` `[7]`.

---

## 5. Script implementável — orçamento de palavras + verificação de desvio

Testado neste dossiê (Python 3, sem dependências). Gera o plano, verifica o rascunho, devolve **exit 0** aprovado e **exit 2** em violação — o mesmo contrato do hook `Stop` descrito no material `[F]` `[113]`.

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""word_budget.py — orçamento de palavras por seção + verificação de desvio (PT-BR).

Contratos:
  plan  : do alvo total -> orçamento por seção, banda ±10%, estimativa de tokens.
  check : do rascunho + plano -> desvio global e por seção, CV, burstiness B,
          decisão (PASS / MICRO_AJUSTE / REESCRITA_LOCAL / ROLLBACK).

Saída: 0 = aprovado; 2 = violação de banda (contrato de hook Stop); 1 = erro.
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from dataclasses import dataclass

TOKENS_PER_WORD = 1.55          # PT-BR ~1,55 tok/pal. (vs ~1,33 no inglês)
TOL = 0.10                      # banda ±10% (faixa de recompensa do LongWriter-Zero)
MIN_SENTENCES_CV = 8            # <8 frases => portão de CV inviabilizado
CV_TARGET = 0.48                # alvo inicial mínimo
B_MAX = -0.35                   # equivalente a CV ~0,48

MODES = {
    "short":  dict(word_min=40,  word_max=140,  target=90,   cv_gate=False),
    "medium": dict(word_min=220, word_max=550,  target=380,  cv_gate=True),
    "long":   dict(word_min=800, word_max=2200, target=1400, cv_gate=True),
}

_MD_NOISE = re.compile(r"^\s{0,3}(#{1,6}\s|[-*+]\s|\d+[.)]\s|>\s?)")
_FENCE = chr(96) * 3            # três crases, sem literal (não fecha o bloco Markdown)
# Mesma regex de ptbr_linter.py (fonte única de verdade da contagem):
# "R$ 1.200,50" -> ['R', '1.200,50'] = 2 palavras; "e-mail" = 1.
_WORD_RE = re.compile(r"[0-9]+(?:[.,][0-9]+)*|[^\W\d_]+(?:[-'][^\W\d_]+)*", re.UNICODE)


def count_words(text: str) -> int:
    """Contagem determinística idêntica à do linter do repositório
    (research/ptbr_linter.py): markdown é removido para não inflar a meta."""
    if not text:
        return 0
    text = re.sub(_FENCE + r".*?" + _FENCE, " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    words = 0
    for line in text.splitlines():
        if not line.strip() or set(line.strip()) <= set("-:| "):
            continue
        line = _MD_NOISE.sub(" ", line)
        words += len(_WORD_RE.findall(line))
    return words


def split_sentences(text: str) -> list[str]:
    clean = re.sub(_FENCE + r".*?" + _FENCE, " ", text, flags=re.S)
    parts = re.split(r"(?<=[.!?…])\s+", clean.strip())
    return [p.strip() for p in parts if count_words(p) > 0]


def cv_and_b(lengths: list[float]) -> tuple[float, float]:
    """CV = s/mu (desvio AMOSTRAL, igual ao ptbr_linter.py) e
    B de Goh-Barabasi = (s-mu)/(s+mu) = (CV-1)/(CV+1)."""
    if len(lengths) < 2:
        return 0.0, 0.0
    mu = statistics.fmean(lengths)
    if mu == 0:
        return 0.0, 0.0
    sd = statistics.stdev(lengths)
    cv = sd / mu
    return cv, (cv - 1.0) / (cv + 1.0)


def band(target: int, tol: float = TOL) -> tuple[int, int]:
    return int(round(target * (1 - tol))), int(round(target * (1 + tol)))


def tokens_of(words: int) -> int:
    return int(round(words * TOKENS_PER_WORD))


@dataclass
class Section:
    name: str
    weight: float = 1.0
    budget: int = 0
    min_words: int = 40
    max_share: float = 0.35


def allocate(total: int, sections: list[Section]) -> list[Section]:
    """Rateio inteiro por maiores restos + travas (min_words, max_share).
    Garante soma exata == total."""
    if not sections:
        raise ValueError("plano sem seções")
    if total < len(sections) * 40:
        raise ValueError("alvo pequeno demais para o número de seções")
    caps = [max(s.min_words, int(round(s.max_share * total))) for s in sections]
    floors = [s.min_words for s in sections]
    if sum(floors) > total:
        raise ValueError(f"soma dos mínimos ({sum(floors)}) excede o alvo ({total})")
    if sum(caps) < total:
        scale = total / sum(caps)
        caps = [max(f, int(round(c * scale))) for c, f in zip(caps, floors)]
    weights = [max(s.weight, 0.01) for s in sections]
    wsum = sum(weights)
    raw = [total * w / wsum for w in weights]
    alloc = [int(r) for r in raw]
    rem = total - sum(alloc)
    order = sorted(range(len(raw)), key=lambda i: (raw[i] - alloc[i]), reverse=True)
    i = 0
    while rem > 0:
        j = order[i % len(order)]
        if alloc[j] < caps[j]:
            alloc[j] += 1
            rem -= 1
        i += 1
        if i > 10000:
            raise RuntimeError("alocação não convergiu")
    for k in range(len(alloc)):
        if alloc[k] < floors[k]:
            need = floors[k] - alloc[k]
            for d in sorted(range(len(alloc)), key=lambda t: alloc[t], reverse=True):
                if need == 0:
                    break
                if d != k and alloc[d] - need >= floors[d]:
                    alloc[d] -= need
                    alloc[k] += need
                    need = 0
    for s, a in zip(sections, alloc):
        s.budget = a
    return sections


def build_plan(mode: str, total: int | None, sections: list[Section]) -> dict:
    cfg = MODES[mode]
    total = total or cfg["target"]
    if not (cfg["word_min"] <= total <= cfg["word_max"]):
        print(f"[warn] alvo {total} fora da faixa do modo {mode} "
              f"({cfg['word_min']}-{cfg['word_max']})", file=sys.stderr)
    specs = sections or [Section("corpo", 1.0)]
    allocate(total, specs)
    lo, hi = band(total)
    out = {"mode": mode, "target": total, "band": [lo, hi],
           "tolerance_pct": int(TOL * 100),
           "tokens_target": tokens_of(total),
           "tokens_band": [tokens_of(lo), tokens_of(hi)],
           "cv_gate": cfg["cv_gate"], "sections": []}
    for s in specs:
        slo, shi = band(s.budget)
        out["sections"].append({"name": s.name, "weight": s.weight,
                                "budget": s.budget, "band": [slo, shi],
                                "tokens": tokens_of(s.budget)})
    return out


def decide(delta_pct: float, cycles_done: int, max_cycles: int = 2) -> str:
    """Escada de correção (§1.5)."""
    if abs(delta_pct) <= 10:
        return "PASS"
    if cycles_done >= max_cycles:
        return "ROLLBACK"
    if abs(delta_pct) <= 15:
        return "MICRO_AJUSTE"
    if abs(delta_pct) <= 25:
        return "REESCRITA_LOCAL"
    return "ROLLBACK"


def check(text: str, plan: dict, actual: dict[str, int] | None,
          cycles_done: int = 0) -> dict:
    words = count_words(text)
    target = plan["target"]
    delta = (words - target) / target * 100.0
    sents = split_sentences(text)
    lengths = [count_words(s) for s in sents]
    cv, b = cv_and_b(lengths)
    cv_gate = plan.get("cv_gate", True) and len(sents) >= MIN_SENTENCES_CV
    rep = {"words": words, "target": target, "delta_pct": round(delta, 2),
           "band": plan["band"], "tokens_est": tokens_of(words),
           "sentences": len(sents), "cv": round(cv, 3),
           "burstiness_b": round(b, 3), "cv_gate_active": cv_gate,
           "cv_ok": None, "decision": decide(delta, cycles_done),
           "sections": [], "violations": []}
    if cv_gate:
        rep["cv_ok"] = cv >= CV_TARGET and b > B_MAX
        if not rep["cv_ok"]:
            rep["violations"].append(
                f"CV {cv:.3f}/B {b:.3f} abaixo do alvo (CV>={CV_TARGET}, B>{B_MAX})")
    if not (plan["band"][0] <= words <= plan["band"][1]):
        rep["violations"].append(
            f"contagem {words} fora da banda {plan['band'][0]}-{plan['band'][1]}")
    if actual:
        for sec in plan["sections"]:
            got = actual.get(sec["name"])
            if got is None:
                continue
            d = (got - sec["budget"]) / sec["budget"] * 100.0
            item = {"name": sec["name"], "words": got, "budget": sec["budget"],
                    "delta_pct": round(d, 2), "band": sec["band"],
                    "decision": decide(d, cycles_done)}
            if not (sec["band"][0] <= got <= sec["band"][1]):
                item["in_band"] = False
                rep["violations"].append(
                    f"seção '{sec['name']}' com {got} pal. "
                    f"(faixa {sec['band'][0]}-{sec['band'][1]})")
                if rep["decision"] == "PASS":
                    rep["decision"] = "ROLLBACK"
            else:
                item["in_band"] = True
            rep["sections"].append(item)
    rep["ok"] = not rep["violations"]
    return rep


def parse_sections(spec: str) -> list[Section]:
    """'tese:1,ev1:2,ev2:2,fecho:1' ou 'tese,ev1,ev2' (peso 1.0)."""
    out = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if ":" in chunk:
            name, w = chunk.rsplit(":", 1)
            out.append(Section(name.strip(), float(w)))
        else:
            out.append(Section(chunk))
    return out


def parse_actual(spec: str) -> dict[str, int]:
    return {k.strip(): int(v) for k, v in
            (c.split("=", 1) for c in spec.split(",") if "=" in c)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Orçamento de palavras e desvio (PT-BR)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("plan", help="gera orçamento por seção")
    p1.add_argument("--mode", choices=list(MODES), default="medium")
    p1.add_argument("--target", type=int, default=None)
    p1.add_argument("--sections", default="", help="nome:peso,nome:peso,...")
    p1.add_argument("--out", default="", help="grava o plano JSON neste caminho")

    p2 = sub.add_parser("check", help="verifica desvio de um rascunho")
    p2.add_argument("--plan", required=True)
    p2.add_argument("--text", default="", help="arquivo do rascunho (- = stdin)")
    p2.add_argument("--actual", default="", help="contagens medidas: nome=123,...")
    p2.add_argument("--cycles", type=int, default=0)

    a = ap.parse_args(argv)
    if a.cmd == "plan":
        plan = build_plan(a.mode, a.target, parse_sections(a.sections))
        blob = json.dumps(plan, ensure_ascii=False, indent=2)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as fh:
                fh.write(blob + "\n")
            print(f"plano gravado em {a.out}")
        else:
            print(blob)
        return 0

    with open(a.plan, encoding="utf-8") as fh:
        plan = json.load(fh)
    if a.text in ("", "-"):
        text = sys.stdin.read()
    else:
        with open(a.text, encoding="utf-8") as fh:
            text = fh.read()
    rep = check(text, plan, parse_actual(a.actual) or None, a.cycles)
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    return 0 if rep["ok"] else 2


if __name__ == "__main__":
    sys.exit(main())
```

### 5.1 Uso

```bash
# 1) planejar o orçamento de um texto long de 1.400 palavras
python word_budget.py plan --mode long --target 1400 \
  --sections "tese:1,contexto:2,mecanismo:3,evidencia:3,objecao:2,implicacao:2,fecho:1" \
  --out plan_long.json

# 2) verificar o rascunho contra o plano (exit 0 = aprovado, 2 = violação)
python word_budget.py check --plan plan_long.json --text rascunho.md

# 3) verificar também as seções (contagens medidas por seção)
python word_budget.py check --plan plan_long.json --text rascunho.md \
  --actual "tese=102,contexto=190,mecanismo=312,evidencia=288,objecao=210,implicacao=195,fecho=105"

# 4) rodar na 2ª iteração: se ainda falhar, a decisão vira ROLLBACK
python word_budget.py check --plan plan_long.json --text rascunho.md --cycles 2
```

### 5.2 Resultados reais obtidos nos testes deste dossiê

- `plan --mode short` → `band [81, 99]`, `tokens_target 140`, `cv_gate false` — **idêntico** à tabela do material `[F]` `[14]`.
- `plan --mode medium --sections "tese:1,ev1:2,ev2:2,implicacao:1"` → **63 / 127 / 127 / 63** = **380**, bandas **57–69 / 114–140 / 114–140 / 57–69**.
- `plan --mode long --target 1400` (7 seções, pesos 1-2-3-3-2-2-1) → **100 / 200 / 300 / 300 / 200 / 200 / 100** = **1.400**; `band [1260, 1540]`; `tokens_target 2170`; soma das seções confere exatamente.
- `check` em texto de 98 palavras contra plano short 90 → `delta_pct 8.89`, `cv 0.501`, `burstiness_b −0.333`, `cv_gate_active false`, `decision PASS`, **exit 0**.
- `check` em texto de 166 palavras contra plano long 1.400 → `delta_pct −88.14`, `cv 0.557`, `burstiness_b −0.284`, 7 violações de seção, `decision ROLLBACK`, **exit 2**.
- **Paridade de contagem com o linter do repositório:** no texto-probe `O piloto custou R$ 1.200,50 e durou 3 meses...`, este script e `research/ptbr_linter.py` devolvem **26 palavras**; para o vetor de comprimentos `[5,7,8,6]`, ambos devolvem `CV 0.199` e `B −0.669`.
- Escada de decisão: `−8 → PASS`, `−12 → MICRO_AJUSTE`, `−20 → REESCRITA_LOCAL`; com `cycles=2`, `−12 → ROLLBACK`.

### 5.3 O que o script deliberadamente **não** faz `[D]`

- Não avalia fidelidade semântica: `G_nli` é chamada externa (mDeBERTa ou *fallback* de entidades). O script só orquestra o `G_surf`.
- Não conta sílabas, não mede MATTR, não detecta clichês Tier 1–3, não calcula trigramas nem simetria de parágrafos — essas funções já existem em `research/ptbr_linter.py` e no linter descrito pelo material `[F]` `[5]`.
- Não decide desvio amostral vs. populacional: **herda a escolha do linter do repositório** (`statistics.stdev`, amostral; `B = (s−μ)/(s+μ)`). Isso fecha a ambiguidade que o material deixa em aberto `[?]`: existe **uma** definição de contagem e **uma** de CV no projeto, e o orçamento não pode divergir delas.

### 5.4 Integração com o linter existente (evitar duas verdades)

O repositório já contém `research/ptbr_linter.py` (~840 linhas), que cobre: contagem e `delta_pct` com banda **±10%**, CV e **B** de Goh-Barabási, `MATTR`/`root_ttr` (`--deep`), pontuação por 100 palavras, trigramas, simetria de parágrafos, censo dos 33 pares ortográficos, `findings` com severidade, `--verify` de entidades e `--gate` contra `y0`. O script deste dossiê **não substitui** esse linter: cobre a lacuna *anterior ao rascunho* (**rateio do orçamento**) e a política de decisão de desvio (`PASS`/`MICRO_AJUSTE`/`REESCRITA_LOCAL`/`ROLLBACK`) com contrato de **exit code 2**.

Integração recomendada `[D]`:

```python
from ptbr_linter import words, sentences, cv_and_burstiness   # fonte única
# count_words(text) -> len(words(text)); cv_and_b(lengths) -> cv_and_burstiness(lengths)[2:]
```

Assim o `G_surf` do portão triplo não recalcula métrica com fórmula própria — o que produziria exatamente a "calibração invertida" que o material manda evitar ao exigir **CV e B explícitos** `[F]` `[14]`.

---

## 6. Checklist de aceitação (transformar números em testes)

| # | Asserção | Origem |
| :-: | :-- | :-- |
| 1 | `plan short` produz banda **81–99** e `cv_gate=false` | `[F]` `[14]` |
| 2 | `plan medium` produz banda **342–418**; `long`, **1.260–1.540** | `[F]` `[14]` |
| 3 | Estimativa de tokens = arredondar(`palavras × 1,55`) | `[F]` `[14]` |
| 4 | `check` retorna **exit 2** quando a contagem sai da banda | `[F]` `[113]` |
| 5 | Portão de CV **não ativa** com **<8** frases ou no modo short | `[F]` `[14]` |
| 6 | Alvo de CV **≥0,48** e **B > −0,35**; o relatório imprime **as duas** métricas | `[F]` `[14]` |
| 7 | Editor **não roda** sem flag de severidade alta/média | `[F]` `[14]` |
| 8 | Ciclos do editor ≤ **2** (padrão **1**) | `[F]` `[14]`, `[4]` |
| 9 | Dedup de spans com **IoU ≥ 0,5** antes do editor | `[F]` `[4]` |
| 10 | `G_surf` reprova com degradação de métrica > **τ_deg = 0,5** | `[F]` `[14]` |
| 11 | `G_nli` roda **nas duas direções** (`y0→y1` omissão; `y1→y0` invenção) | `[F]` `[17]` |
| 12 | *Fallback* sem PyTorch preserva **100%** de números, R$, datas, nomes, URLs | `[F]` `[41]` |
| 13 | Rollback é **por trecho** e preserva `y0` intacto | `[F]` `[17]` |
| 14 | Long: **≥90%** de aderência de extensão; **0%** de fato/número inventado ou perdido | `[F]` `[17]` |
| 15 | Long: repetição de trigramas **<0,05**; janelas móveis de **8–12** frases | `[F]` `[42]` |
| 16 | Telemetria registra modo, taxa do editor, taxa de rollback, latência e tokens | `[F]` `[112]` |
| 17 | Orquestração em profundidade **1**; subagents **somente leitura** | `[F]` `[119]`, `[15]` |

---

## 7. Lacunas e riscos (o que o material **não** resolve)

1. **Fonte `[14]` sem URL** (`unknown_url`, l. 601): sustenta faixas, alvos, ±10%, 1,55 tok/pal., CV ≥0,48, τ_deg. Reconstruir ou reetiquetar como calibração própria.
2. **Tolerância por seção não é dada.** O material só fixa **±10%** global e diz "metas locais". Reaplicar ±10% ao orçamento local é `[D]`, não `[F]`.
3. **Pesos de alocação não existem na fonte.** O rateio 1–2–3 é `[D]`; a fonte só diz "seções heterogêneas" `[F]` `[12]`.
4. **Janela 141–149** do modo short fica fora do contrato (a defesa fala `<150`, a faixa diz `40–140`).
5. **CV populacional vs. amostral** não é especificado pelo material; **resolvido no repositório** por `research/ptbr_linter.py` (`statistics.stdev`, amostral). Se essa escolha mudar, recalibre **todos** os limiares juntos.
6. **Fórmula de Goh-Barabási** está em imagem; `B = (CV−1)/(CV+1)` é reconstrução `[D]` que confere nos três pontos-âncora, mas precisa validação contra a fonte original.
7. **`G_residual` não tem limiar.** "O que ainda parece IA?" é qualitativo; operacionalizar exige rubrica com contagem de sinais (ex.: ≥2 sinais Tier 1 ⇒ reprova) — decisão `[?]`.
8. **`τ_deg = 0,5` está em escala indefinida** (0,5 de quê? variação relativa? z-score?). Sem essa definição, o `G_surf` não é implementável como está — **é a lacuna mais crítica** para virar código.
9. **Números de latência/tokens são projeção**, não medição `[F]` `[14]`.
10. **LongWeave/LIFEBENCH medem geração longa em inglês**, não PT-BR; a transferência é plausível, não medida.

---

## 8. Mapa de evidências (afirmação → número → citação → linha)

| Afirmação | Número | Citação | Linha |
| :-- | :-- | :-- | --: |
| Crescimento do comprimento de respostas | 2,2×/ano; 5×/ano | `[21]` (`[99]`) | 237 |
| Falha de controle de comprimento em geração longa | 12,4% (1K–8K tokens) | `[100]` | 239, 359 |
| Falsos positivos de detector em texto curto | 15%–40% (<200 palavras) | `[73]` | 242 |
| Texto humano informal de 71 palavras | CV 0,241 | `[14]` | 244, 455 |
| Preâmbulos consomem o short | metade do orçamento | `[48]` | 246 |
| Simetria robótica no medium | 3–5 parágrafos de ~70 palavras | `[39]` | 249 |
| Faixas/alvos/bandas | 40–140 (90); 220–550 (380); 800–2.200 (1.400) | `[14]`, `[13]` | 269 |
| Tokens | ~62–217; ~341–852; ~1.240–3.410 | `[14]`, `[104]` | 270 |
| Coeficiente | ~1,55 tok/pal. (EN ~1,33) | `[14]` | 263 |
| Goh-Barabási | CV 0,25→−0,600; 0,422→−0,406; 0,65→−0,212 | `[14]` | 280 |
| CV humano vs. IA | 0,46–0,80 vs. 0,15–0,42 | `[42]` | 276 |
| Custo multi-agent | 4×; ~15× | `[7]` | 336 |
| Sobrecarga de coordenação | 39%–70% (<10–15 ferramentas) | `[9]` | 338 |
| Inicialização de subagent | >111 mil tokens | `[126]` | 340 |
| Profundidade de aninhamento | 3 permitido; recomenda 1 | `[119]` | 342 |
| Cadeia sequencial de 6 agentes | 27,0 s | `[14]` | 349 |
| Híbrida paralela | 12,98 s; −51,9% | `[7]`, `[14]` | 351 |
| Tokens híbrida vs. cadeia | 13.750 vs. 19.500; −29,5% | `[7]` | 351 |
| Custo vs. baseline | ~4,4× (teto 15×) | `[7]` | 351 |
| Via Rápida no short | 4,55 s; 1,5× | `[14]` | 353 |
| Teto de qualidade no long | 54,56% | `[100]` | 359 |
| Taxonomia de falhas (Qwen3-32B) | 30,4 / 17,0 / 14,0 / 12,7 / 12,4 (%) | `[100]` | 359 |
| Falhas do feedback multi-turno | corromper / ignorar / introduzir | `[4]` | 361 |
| In-place Turno 5 vs. multi-turno Turno 9 | supera | `[4]` | 363 |
| *Over-editing* | código (EMNLP 2026) e RewriteLM | `[121]`, `[128]` | 369 |
| Portão triplo (3 critérios) | ±10%; NLI bidirecional; "ainda parece IA?" | `[17]` | 332 |
| τ_deg | 0,5 | `[14]` | 375 |
| NLI | mDeBERTa-v3-base-xnli-multilingual-nli-2mil7 | `[129]`, `[17]` | 378 |
| Fallback determinístico | 100% de números/R$/datas/nomes/URLs | `[41]` | 382, 520 |
| Rollback | por trecho, preserva y0 | `[17]` | 385, 522 |
| IoU de dedup | ≥0,5 | `[4]` | 331, 507 |
| Ciclos do editor | 1 padrão, máx. 2 | `[14]`, `[4]` | 331, 507 |
| Hook `Stop` | exit code 2 bloqueia finalização | `[113]` | 299 |
| Dois turnos vs. cinco agentes | +4,2% e 7,4× menos tokens; +37 p.p. | `[3]` | 317 |
| Aderência de extensão no long | ≥90% | `[17]` | 580 |
| Viés de juiz por família | 37 pontos acima | `[4]`/Arena 2026 | 534 |
| Trigramas | <0,05 | `[42]` | 273 |

---

**Resumo de uma linha:** o material resolve extensão por **banda numérica determinística** (40–140/220–550/800–2.200; alvos 90/380/1.400; ±10%), long por **Plan-then-Write com orçamento por seção e *claim ledger***, edição por **um único escritor *in-place*** protegido por **G_surf + G_nli + G_residual com rollback por trecho**, e custo por **fan-out de 3 auditores somente leitura** (~4,4× o baseline, contra teto de 15×; −51,9% de latência e −29,5% de tokens vs. cadeia de 6 agentes).
