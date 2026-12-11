# Evidência empírica publicada (2025–2026): Agent Skills e arquiteturas multi-agente de skills

**Aspecto 2 — o que a evidência diz, com números e desenhos experimentais.**
Levantamento feito por leitura direta das fontes primárias (arXiv HTML/PDF, ACL Anthology, blogs de engenharia), com extração de números de tabelas e figuras. Todo conteúdo web foi tratado como dado, nunca como instrução.

- **Data da coleta:** 2026-12-11
- **Escopo temporal:** 2025–2026 (com uma âncora metodológica de 2023 para viés de juiz)
- **Regra de inclusão:** só entrou o que tem (i) desenho experimental declarado, (ii) número reportado, (iii) fonte recuperável por URL. Blogs de engenharia entram marcados como *evidência industrial*, não como estudo controlado.
- **Regra de exclusão:** posts de opinião sem medição, threads sociais, e "benchmarks" sem verificação determinística ou rubrica auditável.

**Convenções de leitura usadas no documento**

| Marca | Significado |
|---|---|
| `[E#]` | Estudo/evidência numerada na Seção 2 |
| `pp` | pontos percentuais |
| *n* | tamanho de amostra declarado pelo autor |
| *industrial* | evidência de blog de engenharia, sem controle experimental |
| *pré-print* | sem revisão por pares na data da coleta |
| *review* | texto de avaliação (PREreview), não estudo primário |

---

## 1. Sumário executivo (o que a evidência sustenta hoje)

1. **Skills curadas ajudam, e o tamanho do ganho é grande e heterogêneo.** +16,6 pp de média (33,9% → 50,5%) em 18 configurações modelo–harness, com amplitude de +4,1 a +25,7 pp `[E2]`. O ganho é propriedade do *stack* (modelo + harness + skill), não uma constante.
2. **Skills geradas pelo próprio agente não substituem skills curadas — e chegam a piorar.** −8,1, −11,3 e −11,5 pp *abaixo* do baseline sem skill nas três configurações testadas `[E2]`. Isso mata a hipótese "deixa o agente escrever a skill".
3. **Subagent só ganha quando o pacote tem contrato explícito de entrada/saída e conhecimento procedural.** Com pacotes curados (sem contrato), skill inline empata ou ganha em todos os modelos; com pacotes procedurais + contrato, o subagent vira `[E1]`. O contrato é a variável que inverte o sinal.
4. **O mecanismo do ganho do subagent é redução de pico de contexto, e o preço é token.** Subagent reduz pico de contexto em 28,1% a 95,3% das tarefas conforme o modelo (95,3% no gpt-5.3-codex, mas só 32,8% no Mistral-Large-3.1) e consome substancialmente mais tokens totais `[E1]`.
5. **Progressive disclosure de 1 nível é o default forte; o 2º nível nunca ajudou e às vezes quebra.** Um pack hierárquico derrubou acurácia de 0,9126 → 0,6398 no mesmo modelo/harness `[E3]`. Em escala de biblioteca (K=20), o pack flat mantém 0,462 de acurácia contra 0,257 do raw e 0,267 do hierárquico `[E3]`.
6. **O ganho de uma skill é majoritariamente de *aderência*, não de *conclusão*.** Em 19 configurações, o score de instruction-following sobe de 59,8 → 88,0 (Opus 4.8) enquanto goal-completion vai de 93,3 → 97,5 `[E4]`. A pergunta de 2026 é "resolve do jeito que eu quero?", não "resolve?".
7. **Métrica agregada de retrieval esconde dano.** 17 LLMs: vários com lift agregado positivo têm efeito real negativo nas mesmas tarefas (DeepSeek-V3.2: +31,6 agregado / −9,1 RAE; Gemini-2.5-Flash-lite: +6,2 / −15,6) `[E5]`.
8. **O ecossistema público é de baixa qualidade estrutural:** 91,8% dos 138.133 SKILL.md têm ao menos um defeito detectado; 67,0% têm defeito de roteamento; descrição limpa vale +5,9 pp de hit@1 `[E6]`.
9. **Custo:** multi-agente ~15× tokens de chat, agente único ~4× `[E7]`; adicionar skill a um cenário custou +26% a +41% de tokens de entrada e +0% a +54% de dólares por cenário `[E4]`; e >85% do custo modelado de sessões reais é *cache read/write*, não geração `[E1-review]`.
10. **A avaliação por juiz LLM precisa de contenção estatística:** concordância de 5 vias medida em Krippendorff α = 0,377 (modesta), com 84% apenas na versão binária `[E5]`. Auto-preferência líquida de leniência: τ = +0,286, p = 0,015 `[E10]`.

---

## 2. Fichas de evidência (pergunta, desenho, amostra, resultado, limitação)

### [E1] Subagents vs Agent Skills: Executing Reusable Knowledge for Long-Horizon Agentic Tasks

- **Fonte primária:** Piriyakulkij, Lawrence, Curth, Karmalkar, Prasad (Cornell / Microsoft Research Cambridge). arXiv:2609.09233v1, 7 set 2026. <https://arxiv.org/abs/2609.09233> · HTML: <https://arxiv.org/html/2609.09233v1>
- **Avaliação aberta:** PREreview de Evgenii Arsentev, Zenodo, 17 set 2026, DOI 10.5281/zenodo.22808990. <https://zenodo.org/records/22808990>
- **Pergunta:** como um agente deve *executar* um pacote de skill reutilizável — carregando as instruções no contexto principal (agent skill) ou instanciando a skill como subagente em janela própria?
- **Desenho:** comparação fatorial 2 (modo: agent skill / subagent) × 2 (tipo de pacote: curado "sem contrato de I/O" / sintetizado "procedural + contrato de I/O") × 7 modelos-base, no mesmo harness (OpenHands). Mais dois experimentos: (i) escalonamento com *distracting tools* (0 → 263 skills distratoras); (ii) organização de biblioteca (flat / árvore h2 / árvore h3 / grafo h2 / grafo h3 / árvore de tarefa de 2 níveis) × modo de execução (tudo inline / tudo subagent / híbrido). Mede também pico de contexto e tokens totais.
- **Amostra:** 87 tarefas do SkillsBench; pacotes com contrato sintetizados para **64 de 87** tarefas (as outras 23 não tinham trajetória bem-sucedida suficiente). Síntese a partir de 3 execuções independentes do OpenHands com GPT-5.3 Codex, destiladas com Copilot CLI (Claude Opus 5) e intervenção humana mínima. Modelos: Ministral-8B, Gemma-4-12B, Qwen3.5-9B, Mistral-Large-3.1, gpt-5.4-mini, Kimi-K2.6, gpt-5.3-codex. Harness: OpenHands com prompt de sistema substituído (Fig. 8 do paper); timeout de subagent estendido de 5 min para 2 h; skills nativas do OpenHands desativadas.
- **Resultado quantitativo:**
  - *Pacotes curados (sem contrato):* agent skill **empata ou supera** subagent em **todos** os modelos. Isto é o resultado que derruba a intuição "subagent é melhor".
  - *Pacotes procedurais + contrato:* o sinal **inverte** — subagent passa a ganhar, **com ganho maior nos modelos menores** (mais limitados por largura de banda de atenção).
  - *Pico de contexto* — % de tarefas em que o subagent usa menos contexto de pico: **28,1%** (Ministral-8B), **45,2%** (Gemma-4-12B), **59,4%** (Qwen3.5-9B), **32,8%** (Mistral-Large-3.1), **70,3%** (gpt-5.4-mini), **79,7%** (Kimi-K2.6), **95,3%** (gpt-5.3-codex).
  - *Tokens:* "subagent execution consumes substantially more tokens overall" (figura, sem ponto numérico no texto).
  - *Distratores:* degradação do subagent é mais suave que a do agent skill conforme o nº de skills distratoras cresce (0 → 263).
  - *Chamadas de skill por tarefa:* subagent faz **mais** chamadas de skill por tarefa em todos os modelos (Fig. 7); interpretação dos autores: no modo inline o modelo "subpensa" conforme o contexto cresce.
  - *Organização de biblioteca (A.1):* o modo **híbrido** — nós de roteamento como agent skill, folhas como subagent — é **consistentemente o melhor** nas quatro organizações; árvore-de-tarefa e grafo hierárquico performam melhor que árvore pura; **não houve ganho com hierarquias mais profundas** no tamanho testado.
- **Limitações (declaradas + observadas):** (i) um único harness (OpenHands); (ii) a comparação entre pacotes curados e sintetizados **não é controlada** — difere conteúdo, então "sintetizado > curado" é sugerido, não provado; (iii) os números de acurácia estão só em figura, sem teste de significância reportado no texto; (iv) 64/87 tarefas, subconjunto com viés de "tarefas que o GPT-5.3 Codex resolveu"; (v) os próprios autores notam que o ganho do subagent desaparece quando o pacote não é autocontido.
- **Ressalvas do PREreview (relevantes e não triviais):** o revisor aponta que (a) a Figura 4 deveria ser quebrada em *fresh input / cache write / cache read / output* para saber se o overhead é gasto real, porque na medição dele **>85% do custo modelado foi manuseio de contexto** (722 sessões, 150.902 chamadas, 34,6 bi de tokens — relatório técnico próprio, não peer-reviewed, DOI 10.5281/zenodo.22759216); (b) em outro conjunto, **94,4% dos tokens pagos eram re-leituras** de contexto já enviado (DOI 10.5281/zenodo.22712985); (c) experimento próprio de 36 execuções (DOI 10.5281/zenodo.22759217) mostra **curva em U**: limpar contexto a cada tarefa saiu ~1/3 mais caro que limpar a cada 3 tarefas, com platô entre 3 e 6 tarefas por sessão; (d) pergunta não respondida pelo paper: **quantas falhas do modo subagent vieram de retorno que violou o contrato de saída e foi aceito mesmo assim?** — sob a Eq. 7 o agente principal só vê a última resposta do subagent.

### [E2] SkillsBench: Benchmarking How Well Agent Skills Work Across Diverse Tasks

- **Fonte:** Li, Liu, Chen, You, Di, He et al. (BenchFlow + 36 instituições). arXiv:2602.12670v4, 14 jun 2026. <https://arxiv.org/abs/2602.12670> · HTML: <https://arxiv.org/html/2602.12670v4> · código: <https://github.com/benchflow-ai/skillsbench>
- **Pergunta:** quanto as skills realmente ajudam, para quais modelos/harnesses, e o que no *design* da skill explica a variação?
- **Desenho:** benchmark com avaliação **pareada** (mesma tarefa, mesmo container, mesmas três tentativas) em três braços: **A** instrução apenas; **B** bundle curado montado em `environment/skills/`; **C** o agente primeiro *escreve* seus próprios pacotes (com `skill-creator`) e resolve só com eles. Verificação **determinística** (bateria pytest), não juiz LLM — decisão explícita de design. Métrica primária: *task-macro pass rate* (média por tarefa, depois entre as 87); métrica secundária: *normalized gain* de Hake, g = (pass_skill − pass_vanilla)/(1 − pass_vanilla).
- **Amostra:** 87 tarefas, 8 domínios, de 400 submissões de 142 contribuidores (comunidade de 1.400 pessoas); 18 configurações modelo–harness (OpenHands, Claude Code, Codex CLI, Gemini CLI); 3 tentativas por célula; **9.396** trajetórias no frame fixo 87×3×18×2. Dificuldade estratificada por tempo de especialista humano: 6 Core (<60 min), 53 Extended (1–4 h), 28 Extreme (>4 h). Snapshot do ecossistema: **2.014.000** skills únicas após deduplicação.
- **Resultado quantitativo:**
  - **Média: 33,9% → 50,5% (+16,6 pp; ganho normalizado 25,5%)**, amplitude por configuração **+4,1 a +25,7 pp**. Todas as 18 configurações melhoram.
  - Extremos: OpenHands+GPT-5.5 51,5 → 67,3 (+15,8); Codex+GPT-5.5 46,8 → 66,5 (+19,7); Claude Code+Opus 4.7 43,0 → 61,2 (+18,2); Gemini CLI+3.1 Pro 36,0 → 60,8 (+24,8); OpenHands+GLM 5.1 32,7 → 58,4 (**+25,7**, maior absoluto); OpenHands+Gemini 3.1 Flash Lite 16,0 → 20,1 (+4,1, menor).
  - **Harness importa para o mesmo modelo:** GPT-5.5 67,3% (OpenHands) vs 66,5% (Codex); Gemini 3.1 Pro 60,8% (Gemini CLI) vs 52,8% (OpenHands); Claude Opus 4.7 61,2% (Claude Code) vs 53,1% (OpenHands).
  - **Skills auto-geradas ficam ABAIXO do baseline:** −8,1 pp (Claude Code+Opus 4.7), −11,3 pp (Codex+GPT-5.5), −11,5 pp (Gemini CLI+3.1 Pro) — enquanto as curadas somam +18,2 a +24,8 pp nas mesmas configurações. Auditoria de 12 trajetórias: 10 de 12 nunca *listam, leem ou mencionam* as skills geradas; em Claude Code o trabalho de criação consome a trajetória antes de existir artefato de solução; e quando usadas, "conhecimentos errados viram load-bearing" (ex.: skill gerada assume mm e embute conversão ×1000, resultado errado por três ordens de grandeza).
  - **Nº de skills por tarefa:** 1 skill → +18,0 pp; **2–3 skills → +19,0 pp**; ≥4 skills → **+10,1 pp**. (N = 23 / 43 / 21 tarefas)
  - **Tamanho da documentação:** Compacto → +19,0; Padrão → **+21,5**; Detalhado → +14,5; **Abrangente → +0,7** (N = 22 / 22 / 38 / 5). Ou seja: prosa exaustiva é quase exatamente neutra.
  - **Domínio:** Natural Science +28,8; Media +24,1; Cybersecurity +18,9; Industrial +15,7; Finance +14,2; Office +12,6; Software Engineering +11,6; Mathematics & OR +9,7.
  - **Distribuição de tamanho no ecossistema:** SKILL.md mediano **4,8 KB (~1,2k tokens; IQR 2,4–9,2 KB)**; bundle total mediano **7,2 KB (~1,8k tokens; IQR 3,0–17,4 KB)**; cauda chega a 1,6 GB. Qualidade média do ecossistema **6,2/12**; o benchmark selecionou o quartil superior (≥9/12). O harness usou **janela deslizante de 8K tokens** como teto de contexto, calibrada pelo tamanho mediano.
  - **Modos de falha com delta negativo** (auditoria pareada): A) pipeline pesado expulsa caminho simples (adaptive-cruise-control −5,6; r2r-mpc-control −5,6); B) ativação da skill desloca estratégia nativa melhor (exam-block-sequencing −7,4; econ-detrending-correlation −5,6); C) skill aponta para solver que o agente não sabe depurar (suricata-custom-exfil −7,4; mars-clouds-clustering −5,6). Recomendação dos autores: contrato de complexidade no frontmatter (custo esperado de ferramenta/token, limites de aplicabilidade, fallback leve).
  - **Padrões de autoria nos 10 maiores ganhos** (média +67,0 pp): (1) entregar script executável com defaults calibrados; (2) nomear a fonte de dados canônica e a peculiaridade de parsing; (3) codificar a restrição exata de formato que o verificador inspeciona; (4) expor o invariante algorítmico que o verificador assere; (5) tornar a descrição do frontmatter tão específica que o agente casa na primeira varredura.
- **Limitações:** (i) skills curadas por especialistas e selecionadas do quartil superior de qualidade — o ganho medido é o *teto* do que uma skill bem escrita faz; (ii) tarefas majoritariamente de engenharia e ciência; (iii) avaliação pareada com skills já visíveis ao agente (não mede falha de *descoberta*); (iv) o braço C usa o `skill-creator` da Anthropic, um procedimento específico; (v) três tentativas por célula é pouco para tarefas de cauda difícil (ICs de 95% são Wald/binomial, reportados por célula).

### [E3] Is Progressive Disclosure All You Need for Long-Context Agents? (REALM 2026)

- **Fonte:** He, Zhao, Wang, Chen (UC Davis / Zhejiang / HKU). *Proceedings of REALM 2026*, pp. 187–203, ACL. <https://aclanthology.org/2026.realm-1.14/> · PDF: <https://aclanthology.org/2026.realm-1.14.pdf> · DOI 10.18653/2026.realm-1.14
- **Pergunta:** progressive disclosure funciona para entendimento de livro inteiro? e qual a melhor estrutura do pack — 1 nível (flat) ou 2 níveis (hierárquico)?
- **Desenho:** estudo controlado. Converte o ∞Bench num ambiente agêntico (**LOONGDOC**, sobre BenchFlow + Agent Client Protocol), com três rotas para o *mesmo* livro e o *mesmo* chunk set: `raw` (navegação no documento cru, sem pack), `flat` (1 nível: descrição always-on → corpo do SKILL.md com tabela de chunks → `references/` sob demanda), `hierarchical` (2 níveis: meta-router + uma skill por chunk cuja *descrição* é always-on). Instrução de tarefa **idêntica** nas três condições; verificador determinístico (mesmo `compute_scores.py` do ∞Bench, sem modelo de extração de resposta no meio); baseline externo `hybrid-rag` (BM25 + BGE-M3, RRF + cross-encoder).
- **Amostra:** 3 subsets do ∞Bench (En.MC, En.QA, Zh.QA) × 3 harnesses (Codex, Pi, Claude-Code) × 3 modelos (gpt-5.4-mini, qwen3.6-27b, claude-haiku-4.5), 3 seeds, ± desvio-padrão. Escalonamento de corpus com K ∈ {5, 10, 20} livros por bundle, *n* = 30 bundles/seeds para En.QA e Zh.QA, ± erro-padrão. Chunking por capítulo, fallback 4.000 palavras; descrições geradas por LLM com temperatura 0 e seed fixa.
- **Resultado quantitativo (single book, Tabela 1):**

| Harness / modelo | Método | En.MC | En.QA | Zh.QA |
|---|---|---|---|---|
| Codex / gpt-5.4-mini | raw | 0,8943 | 0,7412 | 0,8652 |
| | flat | **0,8977** | **0,7516** | 0,8390 |
| | hierarchical | 0,8874 | 0,7377 | 0,8525 |
| Pi / gpt-5.4-mini | raw | 0,8851 | 0,7161 | 0,6856 |
| | flat | **0,9126** | **0,7259** | **0,7007** |
| | hierarchical | **0,6398** | 0,5120 | 0,6510 |
| | hybrid-rag | 0,7628 | 0,6214 | 0,7020 |
| Pi / qwen3.6-27b | raw | 0,7865 | 0,6813 | 0,7563 |
| | flat | **0,8023** | **0,6913** | **0,7479** |
| | hierarchical | 0,6460 | 0,5933 | **0,3890** |
| Claude-Code / claude-haiku-4.5 | raw | 0,7448 | 0,6892 | 0,8142 |
| | flat | **0,8667** | 0,7173 | **0,8330** |
| | hierarchical | **0,8687** | **0,7255** | 0,8295 |

  - **Em livro único o ganho é dependente do harness:** ganho grande onde o agente navega mal o documento cru (Claude-Code En.MC 0,7448 → 0,8667; +12,2 pp), **quase zero** onde o harness já constrói sua própria recuperação (Codex: as três condições empatam dentro do erro; trajetória mostra o Codex fazendo grep das entidades nomeadas na pergunta e lendo só os trechos casados).
  - **Profundidade nunca paga e às vezes quebra:** hierárquico empata com flat dentro do ruído em claude-haiku-4.5 e Codex/gpt-5.4-mini, e perde em todo o resto. Colapsos: En.MC 0,9126 → **0,6398** (Pi/gpt-5.4-mini); Zh.QA 0,7479 → **0,3890** (Pi/qwen3.6-27b). Mecanismo declarado: as descrições filhas always-on saturam o contexto do router antes de ele se comprometer com um chunk.
  - **Escala de biblioteca (K=20, En.QA, Codex/gpt-5.4-mini):** `raw` **0,257**, `flat` **0,462**, `hierarchical` **0,267**; flat mantém **>1,7×** a acurácia dos outros dois. Em K=5 o flat ainda *perde* por pequeno overhead de roteamento; a partir de K≥10 assume a fronteira.
  - **Custo a K=20 (En.QA):** `raw` = **68,3 M tokens/pergunta**, teto não-cacheado **US$ 52**, para a *pior* acurácia (o agente cru re-lê a biblioteca e ainda erra o roteamento); `flat` = **32,5 M** e **US$ 25** com quase o dobro da acurácia. Nos demais K a fronteira recua para baixo e para a direita: corpus maior é estritamente menos eficiente.
  - **Sobre o baseline clássico:** hybrid-rag fica atrás do flat em En.MC no Pi (0,7628 vs 0,9126) e atrás em En.QA (0,6214 vs 0,7259), mas ganha do hierárquico colapsado.
- **Limitações (declaradas):** (i) **confundimento de pré-treino em En.MC** — os livros são romances canônicos provavelmente memorizados, e o agente cru acerta em poucas chamadas de ferramenta demais para ter lido 20 livros; os subsets de QA aberto são o teste limpo; (ii) sem holdout sintético/de livro inédito; (iii) uma única receita de construção de pack (book-to-skill) e um único chunking; (iv) os resultados de Zh.QA ficam "direcionais" no tamanho de amostra; (v) custo é teto **não-cacheado** — o próprio paper nota que as descrições always-on são a parte mais cacheável e que cache empurraria o disclosure ainda mais à frente.

### [E4] A Framework for Evaluating Agentic Skills at Scale

- **Fonte:** Shaposhnikov, Fortuin, Stipcich, Gorinova, Heineike, Willoughby (Tessl). arXiv:2606.17819v1, 16 jun 2026; workshop KDD 2026 (Evaluation and Trustworthiness of Agentic AI). <https://arxiv.org/abs/2606.17819> · dataset: <https://huggingface.co/datasets/tesslio/task-evals-for-skills>
- **Pergunta:** como avaliar *uma skill individual* (não um benchmark fixo)? e o que a skill muda: conclusão de objetivo ou aderência a instruções?
- **Desenho:** pipeline que sintetiza tarefas executáveis a partir do conteúdo da skill (agentes de *environment engineering*, *task generation* e *validation*, com QA para não vazar rubrica), cada tarefa resolvida **duas vezes** (com e sem a skill) e pontuada por **juiz LLM** contra **dois conjuntos de rubricas ocultas**: *goal-completion* e *instruction-following*. Cada rubrica é uma asserção em escala 1–10, somando 100 por categoria; score final é média ponderada.
- **Amostra:** ~**500 skills** reais (≈100 organizações; licenças MIT/Apache-2.0; filtro de segurança Snyk), ~**1.000 tarefas** (até 3 por skill), **19** configurações agente–modelo, **~38.000** trajetórias válidas. Requisitos de ambiente dominantes: tool/CLI 70,4%, auth/credencial 66,0%, runtime 65,2%, rede 42,0%, MCP 16,2%.
- **Resultado quantitativo:**
  - **Instruction-following sobe muito; goal-completion quase não se move.** Opus 4.8: IF **59,8 → 88,0**, GC 93,3 → 97,5, overall 76,6 → 92,7 (+16,2). Kimi K2.6: IF 48,7 → 60,1, overall 69,0 → 76,1 (+7,1, menor delta). Nemotron 3 Nano 30B: IF 18,6 → 25,2 (+5,5).
  - **Δ overall por configuração: +5,5 a +22,1 pp** (`5–22 points` no texto). Maior: Sonnet 4.6 +22,1; GLM 5.1 +20,3; Gemini 3 Flash +20,0; Haiku 4.5 +19,7.
  - **A skill comprime a distância entre modelo barato e flagship:** GPT-5.4 mini 84,5 vs GPT-5.4 88,2; DeepSeek V4 Flash 83,9 vs V4 Pro 86,6; **GLM 5.1 (open-weights) 91,1 por US$ 0,89/cenário** vs Sonnet 4.6 91,5 por US$ 1,46 e Opus 4.8 92,7 por US$ 3,26 — qualidade comparável a 3–4× menos custo.
  - **Custo em tokens e dólares por cenário (média, com/sem skill):** Opus 4.8 471k → **595k** tokens de entrada (**+26%**), US$ 2,66 → **3,26** (+23%); Opus 4.7 470k → 743k (+58%), US$ 2,56 → 3,94 (+54%); Sonnet 4.6 318k → 447k (+41%), US$ 1,07 → 1,46 (+36%); GPT-5.4 664k → 617k (**−7%**); Gemini 3.5 Flash 1.540k → 1.610k (+5%). Runtime praticamente estável (2,7 → 2,4 min em Opus 4.8).
  - **Domínio (uplift de instruction-following):** Media & File Processing **+38,1**; Productivity +32,5; Security & Compliance +30,3; Content & Documentation +30,3; Database +27,9; ML & AI +27,2; Debugging +26,2; API +25,9; Web & UI +24,6; Infra & DevOps +22,1; Finance +21,9; Data Processing +19,0; Scientific +17,0; Testing & QA **+16,7**. Regra sugerida: onde o conhecimento cabe num *workflow* concreto, skill rende; onde é só diretriz genérica, rende pouco.
  - **Diagnóstico por rubrica é o produto real:** no caso `hf-cli`, sem skill o agente usa `huggingface-cli` em todo lugar; com skill, `hf auth whoami` (+10), `hf upload` (+5), `hf models list` (+5) e zero ocorrências do CLI legado (+10).
- **Limitações (declaradas):** (i) **a condição "com skill" revela ao agente que a skill é relevante** — uso real pode não selecionar a skill, e o gap entre os dois cenários é função da habilidade de seleção; (ii) **juiz único** (Sonnet 4.6) — "judge bias remains a concern, especially on aesthetic or stylistic criteria"; (iii) dataset enviesado para software; (iv) skills que exigem banco, MCP, multi-turn ou estado pré-populado foram descartadas.

### [E5] Skill Following: Evaluating Actual Skill Use in Retrieval-Enabled LLM Agents

- **Fonte:** Cho & Park (Soongsil University). *Findings of EMNLP 2026*, pp. 5134–5155. <https://aclanthology.org/2026.findings-emnlp.244/> · PDF: <https://aclanthology.org/2026.findings-emnlp.244.pdf>
- **Pergunta:** quando o agente *de fato* recuperou uma skill, aquilo melhorou o resultado daquela tarefa específica? (e não: "a média do benchmark subiu?")
- **Desenho:** execução **pareada** por tarefa — condição skill-enabled (ferramenta `search_skills` disponível, BM25 sobre descrições+corpo, top-3 anexado ao contexto, até 3 buscas) vs skill-disabled (prompt idêntico, ferramenta removida), mesmo seed e decodificação. Define três métricas: *aggregate retrieval lift* (não pareado, compara subconjuntos auto-selecionados), **OAE** (pareado em todo o corpus) e **RAE** (pareado, condicionado ao subconjunto em que a recuperação foi invocada e retornou conteúdo). Decomposição: OAE = (n_cond/n)·RAE + (n_skip/n)·Δ_skip.
- **Amostra:** **17 LLMs**; MBPP+ com 80 tarefas e seeds 42/43/44; HumanEval+ (13 modelos reportáveis, filtro n_cond ≥ 10); replicação cross-domínio em Math500 (80 tarefas). Pools fixos: **9 skills procedurais de código**, **8 de matemática**. Controles de conteúdo: Normal, Schema-Empty, Filler-Dummy, Random-skills, Corrupted.
- **Resultado quantitativo:**
  - **Reversões de sinal são comuns.** Tabela 3 (lift agregado / RAE, em pp): DeepSeek-V3.2 **+31,6 / −9,1** (s42), **+46,2 / −23,1** (s44); Gemini-2.5-Flash-lite **+6,2 / −15,6** (s42), **+4,4 / −22,2** (s44), **−0,1 / −21,1** (HumanEval+); Mistral-S-24B **−27,2 / −22,5**. Em HumanEval+, 3 de 13 modelos reportáveis mostram o paradoxo. Llama-3.3-70B é o caso oposto: +69,8/+4,2.
  - **A causa é viés de seleção de tarefa:** Δ_select = Acc⁻(S_ret) − Acc⁻(S_noret) ≠ 0 — o agente recupera skill preferencialmente em tarefas que já eram mais fáceis, então a comparação agregada mede populações diferentes.
  - **Exposição a contexto é radicalmente insuficiente para "skill following".** Diagnóstico por estágio (DeepSeek-V3.2, s42): invocação **100,0%**, retrieval **100,0%**, aderência (proxy lexical) **18,8%**, "efetivo" **11,2%**, RAE **−9,1**. Gemini-2.5-Flash-lite s42: invocação 82,5%, retrieval 82,5%, aderência 13,6%, efetivo 10,6%, RAE −15,6.
  - **Taxonomia de transições prejudiciais** (anotador GPT-5.5, cego a rótulos): DeepSeek-V3.2 — *ignorado/independente* **64,4%**, format/interface failure 15,6%, aderência apropriada 13,3%, misapplied 6,7%; Gemini-2.5-Flash-lite — ignorado **72,5%**, misapplied 12,5%, aderência apropriada 10,0%. **RAE condicionado ao rótulo:** DeepSeek "sem aderência clara" **−20,9** (n=129), "problemático" **−53,3** (n=15).
  - **Controles de conteúdo:** Filler-Dummy (texto não-informativo casado) ainda dá RAE −10,2 (DeepSeek) e −5,0 (Gemini) — parte do dano vem de *qualquer* texto anexado, não do conteúdo da skill. Corrupted: −9,1 / −17,2. Schema-Empty: RAE indefinido (n_cond = 0), OAE −10,0 / −15,4.
  - **Robustez de recuperação:** k ∈ {1,3,5} mantém o sinal; Gemini negativo e significativo nos três, DeepSeek significativo só em k=1.
  - **Estatística:** ICs por bootstrap pareado com 20.000 reamostragens; p-valor por **McNemar exato** dentro da configuração (ex.: Mistral-S-24B −45,5 pp, IC [−57,6; −33,3], p = 1,54×10⁻⁸; Qwen3-235B +15,5 pp, IC [+5,6; +25,4], p = 0,00739).
  - **Confiabilidade da anotação (chave para a Seção 4):** auditoria humana estratificada de 50 de 85 transições prejudiciais, **9 anotadores não-autores**, 150 rótulos, cegos entre si e ao LLM. **Krippendorff α de 5 vias = 0,377**; concordância maioria-humana × GPT = **52,4%** (22/42); 8/50 casos sem maioria estrita. Na versão **binária** (engaged / not engaged): concordância humano–humano **84%**, maioria-humana × GPT **84%** (41/49), **α binário = 0,401**. Taxa de aderência apropriada: humano 9,3% vs GPT 10,0%.
- **Limitações:** (i) só código e matemática; (ii) os rótulos de aderência são *proxies* pós-hoc, não parte do RAE; (iii) a anotação de 5 vias tem concordância modesta, então a taxonomia fina é interpretativa — os autores explicitamente restringem a conclusão à baixa prevalência de aderência apropriada; (iv) RAE é sinal condicional ao protocolo, não ranking invariante de "skill-use ability" (correlações cross-benchmark: lift agregado r = +0,746, OAE +0,700, RAE +0,634).

### [E6] What Keeps Agent Skills from Being Reusable? Evidence from 138K SKILL.md Files

- **Fonte:** Zhang, Liu, Chen, Ji (CUNY / Ohio State / Hunter). arXiv:2608.08453v1, 9 ago 2026; *First Workshop on Agent Skills* (ACM CAIS 2026), San Jose. <https://arxiv.org/abs/2608.08453> · dataset: <https://huggingface.co/datasets/FayeZC/SkillMD-138K>
- **Pergunta:** quando um SKILL.md público não transfere, o que exatamente está errado no artefato?
- **Desenho:** análise estática em escala de ecossistema com taxonomia de 2 camadas e **31 checagens** (Tier 1 = conformidade com a especificação oficial, 14 checagens: R1 roteamento, R2 corpo, R3 organização de recursos; Tier 2 = boas práticas com base em literatura, 17 checagens: R4 conteúdo proibido, R5 segurança comportamental, R6 portabilidade, R7 persona/escopo). Validado com fixtures de mutação (positiva/negativa por detector) e sensibilidade de limiar (lenient/baseline/strict). Mais um **teste de estresse de roteamento determinístico**: índice BM25 só sobre as descrições de frontmatter, consulta derivada de metadados ou de nome/caminho, medindo se a skill de origem é recuperada.
- **Amostra:** **138.133** SKILL.md únicos (SHA-256 deduplicado) de **20.556** repositórios; 98,8% com frontmatter, 98,5% com `name`, 98,1% com `description`; **mediana do corpo: 169 linhas / 687 palavras**. 761 issues de GitHub relevantes (de 6.233 filtradas) em 12 repositórios de plataformas. Teste de roteamento em **20.000 skills** (n = 6.514 limpas vs 13.226 defeituosas). Documentos exploratórios de 300 skills para construir o Tier 2.
- **Resultado quantitativo:**
  - **91,8%** têm ≥1 defeito detectado (estável em 88,8–94,6% entre limiares); **89,3%** violam ao menos uma regra Tier 1; média de **2,5** defeitos por skill (mediana 2).
  - Prevalência por categoria: **R1 roteamento 67,0%**, R2 corpo 51,4%, R3 recursos 36,9%, R4 proibido 16,7%, R5 segurança 9,8%, R7 escopo 6,7%, R6 portabilidade 5,8%.
  - Defeitos individuais mais comuns: **R1.3 falta de gatilho "quando usar" 52,3%**; R2.4 nome repetido como H1 44,3%; R3.2 exemplos inline em excesso 32,1%; R1.4 descrição não-funcional 13,5%.
  - **Impacto funcional do roteamento (Tabela 1):** com query derivada de metadados, R1-limpa **hit@1 88,5% / MRR 0,906** vs R1-defeituosa **82,6% / 0,855** (Δ = **+5,9 pp** hit@1); com query só de nome/caminho, 26,7% vs 24,3%.
  - **Associação com tamanho:** densidade de defeitos cresce com o tamanho (Spearman ρ = 0,508); skills **>500 linhas: 4,76 defeitos em média** vs **1,48** nas de <50 linhas.
  - **Associação com consciência da spec:** skills cientes da spec têm **1,83** defeitos vs **3,00** (Cliff's δ = −0,40, efeito médio).
  - **Associação com marcador de IA:** 19.857 marcadas vs 118.276 não-marcadas → **3,23 vs 2,34** defeitos (**+38,0%**, δ = +0,28); segurança R5 **18,9% vs 8,2%** (2,3×, χ² = 2.209, p < 10⁻³⁰⁰); portabilidade R6 **12,8% vs 4,6%** (2,8×); livres de defeito 5,0% vs 8,8%. Os autores frisam: associação, não causalidade.
  - **Linter mínimo viável (G1+G4+G7):** cobre **71,9%** das instâncias de defeito e sinaliza 85,9% das skills; G1 sozinha pega 33,4%; suite completa cobre 99,4%; G9+G10 elevam cobertura de defeitos críticos de 74,7% para 98,6%.
  - **Reparo automático** (200 skills defeituosas, GPT-4o-mini): corrige **58,4%** dos defeitos detectados introduzindo só **0,06** defeito novo por skill; **0% de correção** para bypass de segurança e injeção — logo, gate humano obrigatório para R5.
  - **Evidência de issues reais:** 28 skills de plugin somando **34K tokens** causando **4+ minutos de cold start**; skills publicadas com chave de API viva; de 108 apelos de falso-positivo em scan de segurança, 63 (58,3%) vieram de padrões de credencial em skills *legítimas* de auditoria.
  - **Exemplares (419 skills sem defeito em repos ≥10k estrelas):** dois estilos — "mínimo e preciso" (skill `verify` do React, **24 linhas**, só comandos imperativos e erros comuns) e "workflow estruturado" (skill `service-authoring` do Discourse, **220 linhas**, oito fases com condições de gate e checklists de auditoria; "toda linha é acionável"). Traços: descrição com gatilho "Use when…", sem nome como H1, imperativo, conhecimento local do projeto, sem conteúdo proibido.
- **Limitações:** (i) detectores são regex/estruturais e o paper **não fez** auditoria manual de precisão nos detectores de segurança (R5/R7 são limite superior); (ii) 91,8% agrega defeitos de gravidade muito diferente (cosmético ao lado de credencial viva) — reportar 89,3% Tier 1 junto é obrigatório; (iii) o teste de roteamento usa BM25 e os próprios autores o chamam de *lower bound* — harnesses reais usam LLM como seletor, o que pode comprimir o gap; (iv) desvios legítimos da spec (estilo narrativo, corpos longos mas acionáveis) são rotulados como defeito; (v) 58,3% dos caminhos são genéricos e não atribuíveis a plataforma.

### [E7] How we built our multi-agent research system (Anthropic)

- **Fonte:** Anthropic Engineering. <https://www.anthropic.com/engineering/multi-agent-research-system> · versão de pesquisa: <https://www.anthropic.com/research/multi-agent-research-system>
- **Pergunta:** arquitetura, prompting e avaliação de um sistema multi-agente orquestrador–trabalhador em produção.
- **Desenho:** *industrial*, sem grupo de controle público. Relata eval interno, análise de variância no BrowseComp e métricas operacionais. Arquitetura: agente líder planeja e salva o plano em memória (porque o contexto é truncado em 200k tokens), dispara subagentes em paralelo com contexto próprio, sintetiza, e um CitationAgent processa atribuições.
- **Números:**
  - **+90,2%** de desempenho do sistema multi-agente (líder Claude Opus 4 + subagentes Sonnet 4) sobre agente único Opus 4 no eval interno de pesquisa.
  - **95% da variância** de desempenho no BrowseComp explicada por três fatores; **uso de tokens sozinho explica 80%**; os outros dois são nº de chamadas de ferramenta e escolha de modelo.
  - **Custo de token:** agentes usam **~4×** os tokens de uma interação de chat; multi-agente usa **~15×**.
  - **Escalonamento de esforço (regras embutidas no prompt):** fato simples = 1 agente com 3–10 chamadas; comparação direta = 2–4 subagentes com 10–15 chamadas cada; pesquisa complexa = **>10 subagentes** com responsabilidades divididas.
  - **Paralelismo:** 3–5 subagentes em paralelo + 3 ou mais ferramentas paralelas por subagente → **até 90% de corte no tempo** de pesquisa em consultas complexas.
  - **Reescrita de descrição de ferramenta** por um agente testador → **−40%** no tempo de conclusão de tarefa dos agentes seguintes.
  - **Avaliação:** começaram com **~20 queries** representativas; juiz LLM único com rubrica de 5 dimensões (acuidade factual, acurácia de citação, completude, qualidade da fonte, eficiência de ferramentas) emitindo score 0,0–1,0 + pass/fail foi **mais consistente e alinhado a humanos** do que múltiplos juízes por componente.
  - **Anti "telefone sem fio":** subagentes gravam artefatos em filesystem e devolvem **referências leves** ao coordenador, em vez de copiar outputs grandes pelo histórico.
- **Limitações:** números internos não auditáveis independentemente; sem CI, sem teste de significância, sem código; o próprio texto admite que a execução é **síncrona** (líder espera o lote), o que cria gargalo; e que "most coding tasks involve fewer truly parallelizable tasks than research".

### [E8] Building Multi-Agent Applications with Deep Agents (LangChain)

- **Fonte:** Runkle & Trivedy, 21 jan 2026. <https://www.langchain.com/blog/building-multi-agent-applications-with-deep-agents>
- **Pergunta:** como dois primitivos — `subagents` e `skills` — se dividem no design de um agente.
- **Desenho:** *industrial*, sem medição. Postula a tese de **context bloat** e cita a evidência externa do Chroma sobre *context rot* e o "dumb zone" da HumanLayer.
- **Conteúdo com valor operacional (não numérico):**
  - **Quando usar subagent:** preservação de contexto (exploração de codebase), especialização, multi-modelo (modelo menor para latência), paralelização. **Quando usar skill:** reuso de procedimento, progressive disclosure, compartilhar capacidade entre agentes (skills "são só arquivos").
  - **Descrição é o roteador:** "good" = "Analyzes financial data and generates investment insights with confidence scores"; "bad" = "Does finance stuff".
  - **Contrato de saída via system prompt do subagente:** incluir formato de saída explícito (Summary 2–3 parágrafos / Key findings em bullets / Sources com URLs) e **teto de tamanho** ("Keep your response under 500 words to maintain clean context").
  - **Minimizar o tool set** por subagente (2 ferramentas focadas vs 4+ dispersas).
  - **Subagente de propósito geral** embutido: mesma system prompt, ferramentas e modelo do principal — "perfect for context isolation without specialized behavior".
  - **Spec adotada:** `agentskills.io`; estrutura `.deepagents/skills/<nome>/SKILL.md` com frontmatter YAML (`name`, `description`, `version`, `tags`); descrições pré-carregadas, corpo só sob demanda.
- **Limitações:** zero números; é documentação de framework, não evidência. Útil como descrição do *estado da prática*, não como prova.

### [E9] Context Rot: How Increasing Input Tokens Impacts LLM Performance (Chroma)

- **Fonte:** Hong, Troynikov, Huber. Chroma Technical Report, 14 jul 2025. <https://research.trychroma.com/context-rot> · código: <https://github.com/chroma-core/context-rot>
- **Pergunta:** o modelo processa contexto uniformemente? o que acontece com o desempenho quando só o *comprimento* cresce?
- **Desenho:** quatro experimentos controlados que mantêm a dificuldade da tarefa constante e variam só o comprimento: (1) similaridade pergunta–agulha; (2) impacto de distratores (0, 1, 4); (3) similaridade agulha–palheiro (Paul Graham essays vs arXiv); (4) estrutura do palheiro (ordem original vs sentenças embaralhadas). Mais LongMemEval (prompt focado ~300 tokens vs completo ~113k) e uma tarefa sintética de repetição de palavras (normalized Levenshtein). Cada modelo testado em **8 comprimentos** × **11 posições da agulha**, temperatura 0.
- **Amostra:** **18 LLMs** (GPT-4.1, Claude 4, Gemini 2.5, Qwen3, etc.); LongMemEval_s filtrado para 306 prompts (de 344, removidos 38); 194.480 chamadas de LLM no total, com 69 recusas (0,035%).
- **Resultado qualitativo consistente (as figuras não trazem um único número-resumo):**
  - Desempenho **degrada consistentemente** com o comprimento da entrada em todas as tarefas, inclusive nas triviais.
  - Pares pergunta–agulha de **baixa similaridade degradam mais rápido**; no começo do contexto os modelos vão bem, o que isola o comprimento como causa.
  - **Distratores têm impacto não-uniforme e amplificado** com o comprimento; mesmo **um** distrator já reduz desempenho; Claude abstém-se mais, GPT alucina mais.
  - **Estrutura coerente PIORA:** em todos os 18 modelos, o palheiro embaralhado supera o palheiro com fluxo lógico.
  - **Posição da agulha não teve variação notável** neste NIAH específico.
  - **LongMemEval:** performance significativamente maior no prompt focado (~300 tokens) que no completo (~113k) em todas as famílias; o gap persiste mesmo com *thinking* ligado; Claude Opus 4 e Sonnet 4 são os mais conservadores sob ambiguidade.
- **Limitações (declaradas):** não explica o mecanismo (interpretabilidade fora de escopo); tarefas deliberadamente simples, então o efeito no uso real seria **maior**; não separa completamente dificuldade intrínseca de comprimento em todos os casos.

### [E10] Cluster de evidência sobre juiz LLM: vieses, concordância e validade de medição

- **[E10.1] Âncora canônica.** Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*, NeurIPS 2023 Datasets & Benchmarks. <https://arxiv.org/abs/2306.05685>. Juízes fortes como GPT-4 atingem **>80% de concordância** com preferência humana (controlada e crowdsourced), "o mesmo nível de concordância entre humanos"; documenta **viés de posição, verbosidade e auto-aprimoramento (self-enhancement)** e propõe mitigações (trocar ordem, few-shot com referência, chain-of-thought, dividir a tarefa). Amostra: 3K votos de especialistas + 30K conversas com preferência humana.
- **[E10.2] Auto-preferência medida com controle de leniência.** *Who Judges the Judges? The Leniency Confound in LLM-as-Judge Evaluation of Cybersecurity Tasks*, IEEE, 2026. <https://ieeexplore.ieee.org/document/11719568/>. Desenho: **8 modelos de 5 famílias** (4B–120B total) atuando como solucionadores **e** juízes num round-robin N×N, com **76.800 julgamentos** (12.288 pontuais, 64.512 pareados) sobre o **mesmo pool de respostas**. Achado: a estatística bruta de auto-preferência está confundida com leniência do juiz; após decomposição many-facet Rasch com efeitos fixos, a auto-preferência líquida de família é **pequena mas significativa: τ = +0,286, p = 0,015** (inferência por randomização, 10.000 sorteios). Importante: o paper define auto-preferência como *afinidade ao próprio modelo*, não reconhecimento de autoria.
- **[E10.3] O juiz consegue se desenviesar sem treino.** *The Judge Can Debias Itself: Awareness and Self-Debiasing for Reliable LLM-as-a-Judge*, Findings EMNLP 2026, p. 2098. <https://aclanthology.org/2026.findings-emnlp.2098.pdf>. Avaliação sistemática em **3 modelos de fronteira × 7 tipos de viés**, mostrando que estratégias *training-free* generalizam entre famílias e categorias de viés.
- **[E10.4] Correção sequencial de vieses deixa resíduo estrutural.** *Toward Interaction-Aware Bias Correction in LLM-as-a-Judge Evaluation: The Bias Interaction Coefficient and Interaction-Aware Prediction-Powered Inference*, Zenodo, ago 2026. <https://zenodo.org/records/22117858>. Resultado analítico: pipelines que corrigem posição, verbosidade e auto-preferência **sequencialmente** assumem independência aditiva; existe interação **posição × verbosidade** que deixa resíduo estrutural de magnitude **½|β_PV|** que nenhuma composição sequencial de correções de viés único remove. Implicação prática: corrigir um viés por vez não basta.
- **[E10.5] A auditoria de validade da própria avaliação agêntica.** *Measurement Without Validity: The Compounding Reliability Problem in Agentic AI Evaluation*, arXiv:2608.00794. <https://arxiv.org/html/2608.00794v5>. Codifica artigos de avaliação agêntica contra regras de IRR: **Cohen's κ** para >2 avaliadores ou identidade rotativa → *MISMATCH*; **Fleiss' κ** em escala ordinal/contínua → *PARTIAL MISMATCH*; percentual de concordância sem correção de acaso → *INCOMPLETE*; ausência de IRR para grader automático não validado → *LAYER-3 VALIDITY FAILURE*. Reporta *structural metric mismatch* em ~**16–20%** dos artigos codificados (9–11 papers, conforme a versão), incluindo o caso de Cohen's κ aplicado a painel de 54 LLMs.

---

## 3. O que a evidência diz, pergunta por pergunta

### (a) Tamanho ideal de SKILL.md e granularidade de referências

**O que está estabelecido:**

| Dimensão | Número | Fonte |
|---|---|---|
| Teto de linhas do corpo (spec oficial) | <500 linhas | [E6] citando `agentskills.io/specification` |
| Teto de tokens do corpo (spec) | <5.000 tokens | [E6] |
| Metadados always-on | ~100 tokens | [E6] |
| Comprimento máximo da `description` | 1.024 caracteres | [E6] |
| Mediana real do ecossistema (corpo) | 4,8 KB ≈ 1,2k tokens (IQR 2,4–9,2) | [E2] |
| Mediana real do bundle | 7,2 KB ≈ 1,8k tokens (IQR 3,0–17,4) | [E2] |
| Skills >500 linhas vs <50 linhas | 4,76 vs 1,48 defeitos | [E6] |
| Ganho: corpo compacto / padrão / detalhado / abrangente | +19,0 / **+21,5** / +14,5 / **+0,7** pp | [E2] |
| Ganho: 1 skill / 2–3 skills / ≥4 skills | +18,0 / **+19,0** / +10,1 pp | [E2] |
| Regra de externalização | código >60% e >8 blocos de exemplo devem sair do corpo | [E6] (G7) |
| Exemplos de excelência | 24 linhas (React `verify`) e 220 linhas (Discourse `service-authoring`) | [E6] |

**Síntese:** a evidência converge para um **alvo, não um máximo**: corpo na faixa de centenas de linhas (não milhares), ≤5k tokens, com referências externalizadas em `references/`, `scripts/`, `assets/`. O dado mais forte é o **colapso em "abrangente" (+0,7 pp)**: prosa exaustiva não é neutra, é praticamente inútil. E o segundo mais forte é **≥4 módulos caindo para +10,1 pp**: empilhar skills por tarefa não escala. Note a tensão produtiva: [E3] mostra que *descrições* de chunk always-on são justamente o que quebra em escala de biblioteca — logo a economia de token certa é **manter metadados curtos e o corpo carregado sob demanda**, não encher o corpo.

### (b) Quando usar subagent vs skill inline

**Regra derivada da evidência, com as condições:**

1. **Use subagent apenas quando o pacote tiver contrato explícito de entrada/saída E conhecimento procedural.** Sem contrato, skill inline empata ou ganha em todos os modelos testados `[E1]`. Esse é o achado central e ele é *reversível por design de pacote*, não por escolha de harness.
2. **Use inline quando o conteúdo for "conhecimento" (referência, convenção, dados do domínio).** Pacotes curados do SkillsBench, que "descrevem conhecimento relevante mas raramente especificam entradas ou saídas", são exatamente o regime onde inline vence `[E1]`.
3. **Em biblioteca, use híbrido: nós de roteamento como skill inline, folhas como subagent.** Foi o modo consistentemente melhor nas quatro organizações de biblioteca testadas `[E1, A.1]`. Racional: nó de roteamento não tem conhecimento procedural nem contrato, então não ganha nada ao ser encapsulado.
4. **Considere o harness antes do modo.** Onde o harness já constrói sua própria recuperação (Codex fazendo grep das entidades), disclosure e encapsulamento são redundantes: as três condições empatam dentro do erro `[E3]`. **O mesmo pacote rende +12,2 pp em um harness e ~0 em outro** `[E3]`.
5. **Só pague o overhead quando houver pressão de contexto.** Subagent reduz pico de contexto em 28%–95% das tarefas, mas o benefício cresce com o nº de skills distratoras `[E1]`. Com 0 distratores e modelo forte, o overhead de comunicação não se paga.
6. **Cuidado com o custo escondido.** Multi-agente ≈ **15×** tokens de chat `[E7]`; subagent consome "substancialmente mais" tokens que inline `[E1]`; e em sessões reais >85% do custo modelado é cache read/write, não geração `[E1-review]` — o que muda qual overhead importa.

**Anti-padrão documentado:** fragmentar demais. O experimento de 36 execuções do PREreview aponta **curva em U**: limpar contexto a cada tarefa custa ~1/3 mais que a cada 3 tarefas, com platô em 3–6 tarefas por sessão `[E1-review]`.

### (c) Contratos explícitos de entrada/saída

**O que existe de evidência:**

- **Formalização:** o pacote vira `s = ((q_in, h, q_out), m, R)` — contrato de entrada, resumo do propósito, contrato de saída, arquivo de instruções, recursos — mapeado no *options framework* de RL: `q_in` = conjunto de iniciação, `m` = política da opção, `q_out` = condição de terminação `[E1, §3.2]`.
- **Efeito medido:** é a variável que **inverte o sinal** entre inline e subagent `[E1]`.
- **Formato que funcionou na prática** (exemplos do próprio paper): descrição da skill listando "Expected input: …" e "Output: …" com campos nomeados (ex.: `Package, Version, CVE_ID, Severity, CVSS_Score, Fixed_Version, Title, Url`) `[E1, Figs. 10–11]`.
- **Contrato de retorno no prompt do subagente:** "When you are done, return the output this skill produces in your FINAL message. If the output is a file(s), state its exact path; otherwise put the actual result text. **Do not end without reporting the output**" `[E1, Fig. 9]`; versão de framework: formato de saída explícito + teto de palavras `[E8]`.
- **Contrato de complexidade (proposta baseada em falha medida):** declarar no frontmatter o custo esperado de ferramenta/token, os limites de aplicabilidade e um **fallback leve obrigatório** `[E2, §6]`. Justificativa: os três padrões de delta negativo são todos "pipeline correto na teoria, pesado/frágil demais na prática".
- **Contrato de disponibilidade (proposta):** "use when…" na descrição é o que dá +5,9 pp de hit@1; 52,3% das skills públicas falham nisso `[E6]`.

**O que NÃO existe:** nenhum estudo mede a *taxa de violação de contrato de saída* por subagentes nem o dano dessa violação — o PREreview pede exatamente isso e o paper não responde `[E1-review]`. Também não há comparação A/B entre "contrato em linguagem natural" e "contrato em schema/JSON tipado".

### (d) Número de níveis de progressive disclosure

**Resposta da evidência: 1 nível. Não 2.**

| Condição | Resultado |
|---|---|
| Livro único, harness fraco (Pi, Claude-Code) | flat ≥ raw em quase todas as células (En.MC 0,9126 vs 0,8851; Claude-Code 0,8667 vs 0,7448) `[E3]` |
| Livro único, harness forte (Codex) | flat ≈ raw ≈ hierarchical, empate dentro do erro `[E3]` |
| 2 níveis, livro único | **nunca** supera 1 nível; empata no melhor caso; **colapsa** no pior (0,9126 → 0,6398; Zh.QA 0,7479 → 0,3890) `[E3]` |
| Biblioteca K=20, QA aberto | flat 0,462 · raw 0,257 · hierarchical 0,267 `[E3]` |
| Biblioteca K=20, custo | flat 32,5M tokens/US$25 · raw 68,3M tokens/US$52 `[E3]` |
| Custo do 2º nível | descrições filhas always-on inflam o orçamento always-on e recriam a pressão de contexto `[E3]` |
| Nuance em open-QA de biblioteca grande | em alguns cells de Pi o hierárquico *recupera* (Zh.QA 0,330 no melhor cell) — os autores leem como efeito de escala/tarefa, não regra `[E3]` |
| Hierarquia de biblioteca (não de documento) | árvore-de-tarefa e grafo ajudam **além** do flat; **sem ganho** ao aumentar a profundidade no tamanho testado `[E1, A.1]` |

**Distinção que a prática confunde e o paper separa:** a especificação tem **3 níveis** (metadados ~100 tokens always-on → corpo <5k tokens sob ativação → recursos sob demanda) `[E6]`, e isso é ortogonal a **níveis de roteamento**. A evidência de [E3] é sobre *roteamento*: um índice plano dentro do corpo é melhor que um meta-router com filhos. Recomendação acionável: **3 camadas de carga, 1 camada de roteamento**.

### (e) Custo em tokens

| Situação | Custo | Fonte |
|---|---|---|
| Agente único vs chat | ~4× tokens | [E7] |
| Multi-agente vs chat | ~15× tokens | [E7] |
| Multi-agente vs agente único (eval interno) | +90,2% de desempenho pelo custo | [E7] |
| Metadados de skill always-on | ~100 tokens/skill | [E6] |
| Skill mediana (corpo) | ~1,2k tokens | [E2] |
| Bundle mediano | ~1,8k tokens | [E2] |
| Adicionar skill (Opus 4.8, por cenário) | 471k → 595k tokens de entrada (**+26%**), US$ 2,66 → 3,26 | [E4] |
| Adicionar skill (Opus 4.7) | 470k → 743k (+58%), US$ 2,56 → 3,94 (+54%) | [E4] |
| Adicionar skill (Sonnet 4.6) | 318k → 447k (+41%), US$ 1,07 → 1,46 (+36%) | [E4] |
| Adicionar skill (GPT-5.4) | 664k → 617k (**−7%**) | [E4] |
| Biblioteca K=20, En.QA, raw | 68,3M tokens/pergunta, US$ 52 (teto não-cacheado) | [E3] |
| Biblioteca K=20, En.QA, flat | **32,5M tokens/pergunta, US$ 25** | [E3] |
| Orçamento de contexto usado no harness do benchmark | janela deslizante de 8K tokens | [E2, D.9] |
| Composição do custo em sessões reais | >85% cache read+write; 94,4% dos tokens pagos são re-leituras | [E1-review] |
| Cold start por bundle grande | 28 skills = 34K tokens → 4+ min | [E6] (issues) |

**Leitura:** não existe "skill custa X". O custo depende de (i) quantas skills ficam always-on (metadados × nº de skills), (ii) se o corpo é carregado uma vez ou re-lido por turno, (iii) se há cache. O achado mais contraintuitivo e mais útil: **em [E4] o custo por cenário sobe 23–54% em quase todos os modelos, mas em [E3] a configuração "mais skill" é também a mais barata** (flat, K=20: aproximadamente metade dos tokens e do dólar do raw, com o dobro da acurácia). Ou seja, disclosure bem estruturado pode ser economia, enquanto skill injetada em contexto já saturado é gasto.

---

## 4. Metodologia de avaliação: como medir qualidade de skill

### 4.1 Escolha de unidade e de contraste

| Desenho | O que isola | Usado por | Risco que introduz |
|---|---|---|---|
| Pareado com/sem skill, mesma tarefa, mesmo container | efeito marginal da skill | [E2], [E4], [E5] | revela relevância da skill ao agente → superestima |
| Pareado condicionado à invocação (RAE) | efeito *quando usada* | [E5] | subconjunto menor, precisa de n grande |
| Agregado retrieved vs skipped | nada causal | prática comum | **viés de seleção severo** — medido, não hipotético [E5] |
| Braço de auto-geração | valor do *conteúdo* curado | [E2] | confunde criação com solução (medido) |
| Juiz com rubrica oculta | aderência a comportamento específico | [E4] | viés de juiz, rubrica vazada |
| Verificador determinístico (pytest) | correção do artefato | [E2], [E3] | exige tarefa executável; não mede estilo |

**Regra prática derivada:** reporte **sempre** o par (métrica agregada, métrica condicional). [E5] mostra que os dois discordam em sinal com frequência — e que a agregada é a que engana.

### 4.2 Tamanho de amostra

| Regime | Tamanho observado | Comentário |
|---|---|---|
| Tarefas por benchmark | 87 ([E2]) · 1.000 geradas de 500 skills ([E4]) · 80 por subset ([E5]) · 31 capítulos/livro ([E3]) | 87 é suficiente para +16,6 pp agregado, **não** para efeito por tarefa |
| Repetições por célula | 3 ([E2]) · 3 seeds ([E3]) · 3 seeds ([E5]) | 3 é o padrão de fato; IC fica largo em tarefas difíceis |
| Bundles no escalonamento | n = 30 por K ([E3]) | necessário porque o efeito é de variância, não de média |
| Modelos | 18 configs ([E2]) · 19 ([E4]) · 17 ([E5]) · 7 ([E1]) · 18 ([E9]) | potência vem de breadth de modelos, não de tarefas |
| Julgamentos de juiz | 76.800 ([E10.2]) · 194.480 chamadas ([E9]) · ~38.000 trajetórias ([E4]) | para medir viés de juiz, N tem de ser na casa dos milhares |
| Avaliação inicial barata | ~20 queries | [E7] argumenta que efeitos grandes aparecem com 20 casos |

**Contas úteis:** para detectar +5 pp em tarefa com taxa base 50%, com 3 repetições, o erro-padrão por célula fica na casa de 2–3 pp — daí o uso de IC de Wald e de ±erro-padrão em vez de teste por célula. Para o efeito agregado de +16,6 pp com n = 87×3×18, o IC é apertado mesmo com 3 repetições.

### 4.3 Holdout e confundimentos

- **Confundimento de pré-treino é o mais perigoso e foi medido:** em En.MC do ∞Bench os livros são romances canônicos, então o agente pode responder de memória paramétrica; o próprio paper detecta isso (o agente cru acerta 20 livros em poucas chamadas de ferramenta) e declara que os subsets de QA aberto são o teste limpo `[E3]`. **Mitigação recomendada pela fonte:** corpus sintético/inédito, ou nomes anonimizados (o pipeline de descrição do [E3] **anonimiza** nomes e proíbe o LLM de inferir título/autor, justamente para impedir atalho).
- **Vazamento de rubrica/solução:** [E4] tem agente de QA que verifica se a descrição da tarefa vaza passos ou rubrica; [E2] tem gate de "Skill-to-solution leakage" rejeitando nomes de arquivo, caminhos, números mágicos, comandos do oráculo e saídas esperadas — e rejeita tasks sem separação mensurável entre condições como "low-signal".
- **Exposição da relevância:** [E4] admite que a condição com skill diz ao agente que a skill é relevante; o gap para uso real é uma função da habilidade de seleção, que merece estudo próprio.
- **Holdout de skill (o que falta):** nenhuma das fontes faz holdout de *skills* (treinar/escrever em um conjunto, testar em skills inéditas). [E4] é o mais próximo, porque gera tarefas por skill, mas ainda mede a skill que ele mesmo analisou.

### 4.4 Significância: o que cada paper faz

| Fonte | Tratamento estatístico |
|---|---|
| [E2] | IC binomial de Wald 95% por célula (`1,96·√(p(1−p)/n)`); deltas pareados no nível (config, tarefa); três tentativas fixas |
| [E3] | 3 seeds com ±DP (single book) e ±EP com n = 30 bundles (multi-book); "borda" declarada quando o gap não limpa 1–2 erros-padrão; nada de p-valor |
| [E5] | IC por **bootstrap pareado, 20.000 reamostragens**; **McNemar exato** por configuração; p explícito por célula |
| [E6] | Kruskal–Wallis (H = 594,17, p < 10⁻¹²⁵); Mann–Whitney com correção de Bonferroni; **Cliff's δ** para tamanho de efeito; Spearman para correlação; χ² e φ |
| [E1] | **nenhum** teste reportado no texto — só médias em figura |
| [E7] | **nenhum** — números internos |
| [E9] | **nenhum** teste; desenho controlado, resultados por figura |

**Diagnóstico:** a área tem um padrão claro — benchmarks com verificador determinístico ([E2], [E3]) são conservadores em estatística (IC, ±EP) e evitam p-valor; o paper que mais precisa de inferência ([E5], porque o efeito é condicional e pequeno) é o que faz inferência de verdade. **O paper mais influente sobre subagent vs inline ([E1]) não reporta teste algum** — é a maior fragilidade do achado central deste dossiê.

### 4.5 Concordância entre juízes e κ

**Números reais medidos:**

| Métrica | Valor | Fonte |
|---|---|---|
| Krippendorff α, 5 categorias, 9 anotadores humanos | **0,377** | [E5] |
| Concordância maioria-humana × GPT-5.5, 5 vias | **52,4%** (22/42) | [E5] |
| Casos sem maioria estrita de 5 vias | 8/50 | [E5] |
| Concordância humano–humano, binário engaged/not | **84%** | [E5] |
| Concordância maioria-humana × GPT, binário | **84%** (41/49) | [E5] |
| Krippendorff α, binário | **0,401** | [E5] |
| Taxa de "aderência apropriada": humano vs GPT | 9,3% vs 10,0% | [E5] |
| Concordância juiz LLM × humano (canônico) | **>80%**, "mesmo nível de humano–humano" | [E10.1] |
| Alinhamento do juiz GPT-4.1 usado no Chroma | ">99% de alinhamento com julgamento humano" (alegação do próprio relatório) | [E9] |

**Leitura metodológica, e é a lição mais importante desta seção:** a mesma anotação, com os mesmos dados, passa de **α = 0,377** (inaceitável por qualquer banda) para **α = 0,401 / 84%** quando se colapsa 5 categorias em 2. A taxonomia fina era o problema, não o anotador. Consequência prática: **se o seu protocolo de avaliação de skill usa escala ordinal de 5–7 níveis, você provavelmente está medindo ruído**; use asserções binárias por rubrica e some pontos (como [E4] faz: asserção 1–10, soma 100), o que preserva granularidade de score sem exigir concordância categórica fina.

**Regras de relato (de [E10.5]), que a maioria dos papers de skill viola:**
- κ de Cohen só para **2 avaliadores**; >2 avaliadores ou identidade rotativa → **Fleiss' κ ou Krippendorff α**.
- κ de Fleiss não serve para escala ordinal/contínua (é para nominal) → use α de Krippendorff com métrica ordinal.
- Percentual de concordância **sem correção de acaso** é relato incompleto.
- Grader automático sem IRR validado é falha de validade de camada 3.
- Citar banda de interpretação (ex.: Landis & Koch) explicitamente.

### 4.6 Vieses do juiz e mitigação

| Viés | Evidência | Magnitude | Mitigação com suporte na evidência |
|---|---|---|---|
| **Posição** | [E10.1] documenta; [E10.4] mostra interação com verbosidade | resíduo estrutural ½\|β_PV\| após correções sequenciais | trocar ordem A/B e reportar as duas; corrigir posição **e** verbosidade **conjuntamente**, não em sequência [E10.4] |
| **Verbosidade / comprimento** | [E10.1]; e o efeito aparece no próprio objeto: skill "abrangente" +0,7 pp vs "padrão" +21,5 | — | normalizar por comprimento no prompt de rubrica; usar asserções pontuais (não "qualidade geral") [E4]; controle Filler-Dummy para separar conteúdo de volume [E5] |
| **Auto-preferência** | [E10.2] | τ = +0,286, p = 0,015 (líquido de leniência, 76.800 julgamentos) | nunca use o mesmo modelo como solver e juiz; se inevitável, controle leniência por efeitos fixos [E10.2] e reporte a estatística bruta **e** ajustada |
| **Leniência** | [E10.2] — confunde a medida de auto-preferência | reordena juízes materialmente | decomposição many-facet Rasch |
| **Interação entre vieses** | [E10.4] | ½\|β_PV\| | correção conjunta / IPW; não somar correções |
| **Instabilidade categórica** | [E5] | α 0,377 → 0,401 e 52,4% → 84% ao binarizar | reduzir cardinalidade; auditar com anotadores humanos cegos |
| **Juiz único** | [E4] declara como limitação | — | painel de juízes + auditoria humana estratificada; ou verificador determinístico onde possível [E2] |
| **Auto-desenviesamento** | [E10.3] | generaliza em 3 modelos × 7 vieses | prompting de "awareness/self-debiasing" sem treino, como camada barata |

**Protocolo mínimo defensável, sintetizado das fontes:**
1. Prefira verificador determinístico quando a tarefa permitir `[E2]`; reserve juiz LLM para aderência/estilo `[E4]`.
2. Rubricas como asserções discretas pontuadas, ocultas do solver, com QA anti-vazamento `[E4]`.
3. Pareado sempre; condicione à invocação (RAE) e reporte também OAE `[E5]`.
4. 3+ seeds/repetições por célula; IC bootstrap pareado; McNemar para contagem de flips `[E5]`.
5. Auditoria humana cega de uma amostra estratificada (50 casos / 9 anotadores no caso de [E5]) e relato de α com a métrica correta para o desenho `[E5, E10.5]`.
6. Controles de conteúdo (filler, random, corrupted, empty) para separar "conteúdo da skill" de "texto anexado" `[E5]`.
7. Anonimizar a fonte de conhecimento quando a memorização puder responder `[E3]`.
8. Nunca reportar só a métrica agregada `[E5]`.

---

## 5. Lacunas: o que NÃO há evidência

1. **Violação de contrato de saída em subagentes.** Não há taxa de violação nem dano medido; [E1] só vê a última mensagem do subagente e não instrumenta o caso "retorno fora de `q_out` aceito mesmo assim". O PREreview pede exatamente esse número e ele não existe.
2. **Tamanho ótimo de SKILL.md como variável manipulada.** [E2] faz análise *observacional* por buckets de tamanho (Compacto/Padrão/Detalhado/Abrangente com N = 22/22/38/5); não há experimento que pegue a mesma skill e a recomprima em 3 tamanhos. O bucket "abrangente" tem N=5 — o +0,7 pp é frágil.
3. **Contrato em linguagem natural vs schema tipado.** Nenhum A/B. Nenhuma evidência sobre JSON Schema, validação programática de `q_out`, ou "segundo agente refutador".
4. **Skill vs subagent com o mesmo conteúdo controlado.** [E1] compara pacotes de conteúdo diferente e admite que não é controlado. Falta o experimento 2×2 com o *mesmo* texto de skill.
5. **Custo real de subagent com cache.** [E1] reporta tokens totais sem quebrar em fresh/cache-write/cache-read/output; o PREreview argumenta que isso pode inverter a conclusão de custo. Não há estudo publicado com essa decomposição aplicada a skills.
6. **Número ideal de níveis em bibliotecas grandes.** [E3] testa K ≤ 20 e até 3 níveis; [E1] diz que "espera" benefício de hierarquias mais profundas com milhares de skills, mas **não mediu**. Ninguém mediu K = 1.000+.
7. **Holdout de skills.** Todos os benchmarks avaliam skills que eles próprios selecionaram/construíram. Não existe protocolo treino/teste no nível da *skill*.
8. **Skill following fora de código e matemática.** [E5] só cobre MBPP+/HumanEval+/Math500 com pools de 9 e 8 skills. Nada em domínios de escrita, análise de dados, jurídico, medicina.
9. **Interação skill × harness como variável de primeira classe.** [E2] mostra que o mesmo modelo varia até 8,4 pp entre harnesses, e [E3] mostra que o efeito da skill varia de +12,2 pp a ~0 — mas nenhum paper faz o desenho fatorial harness × skill × modelo completo para atribuir variância.
10. **Efeito de skills distratoras no comportamento de *descoberta* (não só no desempenho).** [E1] mede desempenho com 0–263 distratores; [E6] mede retrieval com BM25 como lower bound. Falta medir a taxa de seleção errada (skill errada escolhida) com seletor LLM realista.
11. **Custo de manutenção/degradação temporal.** Nenhum estudo longitudinal: skills envelhecem? APIs mudam? Só há evidência indireta (portabilidade 5,8%, modelos hardcoded 12,8%).
12. **Segurança de skills como variável de avaliação de qualidade.** [E6] mede prevalência de padrões perigosos (R5), mas nenhum benchmark inclui ataque/elevação de privilégio no score de utilidade.
13. **Curva de aprendizado do autor.** Ninguém mediu se um autor melhora escrevendo skills após feedback de eval — embora [E4] venda exatamente esse loop.
14. **Multi-agente de skills propriamente dito.** O que existe é: orquestrador–trabalhador com skill como ferramenta ([E1]), sistema de pesquisa multi-agente sem skills ([E7]) e híbrido de roteamento ([E1, A.1]). **Não há** estudo de "vários agentes compartilhando uma biblioteca de skills" (handoff, conflito de skills, versionamento, autorização por subagente).

---

## 6. Tabela final: achado → número → fonte

| # | Achado | Número | Fonte |
|---|---|---|---|
| 1 | Skills curadas elevam taxa de sucesso | 33,9% → 50,5% (**+16,6 pp**; ganho normalizado 25,5%) | [E2] <https://arxiv.org/abs/2602.12670> |
| 2 | Amplitude do ganho entre configurações | **+4,1 a +25,7 pp** em 18 configs | [E2] |
| 3 | Melhor absoluto / pior absoluto | OpenHands+GPT-5.5 **67,3%** / Gemini 3.1 Flash Lite **20,1%** | [E2] |
| 4 | Skills auto-geradas pioram | **−8,1 / −11,3 / −11,5 pp** abaixo do baseline | [E2] |
| 5 | Skills por tarefa | 1 → +18,0 · **2–3 → +19,0** · ≥4 → **+10,1 pp** | [E2] |
| 6 | Tamanho da documentação | compacto +19,0 · **padrão +21,5** · detalhado +14,5 · **abrangente +0,7** | [E2] |
| 7 | Domínios | NatSci +28,8 · Math/OR **+9,7** | [E2] |
| 8 | Falha por ativação de skill | exam-block-sequencing **−7,4 pp** | [E2] |
| 9 | Padrão dos 10 maiores ganhos | média **+67,0 pp** | [E2] |
| 10 | Tamanho real no ecossistema | SKILL.md **4,8 KB ≈1,2k tokens**; bundle **7,2 KB ≈1,8k tokens** | [E2] |
| 11 | Subagent vs inline, pacote sem contrato | inline **empata ou ganha em todos os 7 modelos** | [E1] <https://arxiv.org/abs/2609.09233> |
| 12 | Subagent vs inline, pacote com contrato | **sinal inverte**; ganho maior em modelos menores | [E1] |
| 13 | Redução de pico de contexto por subagent | **28,1% a 95,3%** das tarefas, por modelo (pico no gpt-5.3-codex; vale 32,8% no Mistral-Large-3.1) | [E1] |
| 14 | Tokens: subagent vs inline | subagent "substancialmente mais" (sem número no texto) | [E1] |
| 15 | Organização de biblioteca | **híbrido** (roteamento inline + folhas subagent) melhor nas 4 organizações; sem ganho ao aprofundar | [E1, A.1] |
| 16 | Discoberta 1 nível vs 2 níveis | **0,9126 → 0,6398** (En.MC); **0,7479 → 0,3890** (Zh.QA) | [E3] <https://aclanthology.org/2026.realm-1.14/> |
| 17 | Discoberta em livro único, harness forte | empate (0,8943 / 0,8977 / 0,8874) | [E3] |
| 18 | Discoberta em livro único, harness fraco | Claude-Code En.MC **0,7448 → 0,8667** | [E3] |
| 19 | Escala de biblioteca K=20 (QA aberto) | raw **0,257** · flat **0,462** · hier **0,267** | [E3] |
| 20 | Escala de biblioteca K=20, custo | raw **68,3M tok / US$52** vs flat **32,5M / US$25** (flat ~2× acurácia) | [E3] |
| 21 | Nº de níveis: veredito | **"one flat level is a strong default"**; 2º nível nunca ajuda | [E3] |
| 22 | Skill muda aderência, não conclusão | IF **59,8 → 88,0** vs GC **93,3 → 97,5** (Opus 4.8) | [E4] <https://arxiv.org/abs/2606.17819> |
| 23 | Δ overall por configuração | **+5,5 a +22,1 pp** | [E4] |
| 24 | Custo em tokens ao adicionar skill | Opus 4.8 **+26%** (471k→595k) · Sonnet 4.6 **+41%** · GPT-5.4 **−7%** | [E4] |
| 25 | Custo em dólares/cenário | Opus 4.8 2,66 → **3,26** · Opus 4.7 +54% | [E4] |
| 26 | Skill iguala modelo caro com barato | GLM 5.1 **91,1** a **US$0,89** vs Opus 4.8 92,7 a **US$3,26** | [E4] |
| 27 | Domínio (instruction-following) | Media **+38,1** vs Testing **+16,7** | [E4] |
| 28 | Juiz único é limitação declarada | 1 juiz (Sonnet 4.6) para ~38.000 trajetórias | [E4] |
| 29 | Reversão métrica agregada → dano real | DeepSeek-V3.2 **+31,6 / −9,1**; Gemini-Flash-lite **+6,2 / −15,6** | [E5] <https://aclanthology.org/2026.findings-emnlp.244/> |
| 30 | Exposição a contexto ≠ uso | invocação 100% · aderência 18,8% · efetivo **11,2%** · RAE **−9,1** | [E5] |
| 31 | Por que a skill não é seguida | **64,4%–72,5%** das transições prejudiciais = "ignorado/independente" | [E5] |
| 32 | Qualquer texto anexado já prejudica | Filler-Dummy RAE **−10,2 / −5,0** | [E5] |
| 33 | Concordância de rubrica fina | Krippendorff **α = 0,377** (5 vias); **52,4%** de concordância com GPT | [E5] |
| 34 | Concordância binária | **84%** humano–humano e **84%** humano–GPT; **α = 0,401** | [E5] |
| 35 | Teste de significância por célula | McNemar exato, ex.: **p = 1,54×10⁻⁸** (RAE −45,5 pp) | [E5] |
| 36 | Bootstrap | **20.000** reamostragens pareadas para IC | [E5] |
| 37 | Defeitos em skills públicas | **91,8%** com ≥1 (88,8–94,6%); **89,3%** violam spec; média **2,5** | [E6] <https://arxiv.org/abs/2608.08453> |
| 38 | Roteamento é o gargalo | **67,0%** com defeito R1; **52,3%** sem gatilho "use when" | [E6] |
| 39 | Descrição limpa rende retrieval | hit@1 **88,5% vs 82,6%**; MRR 0,906 vs 0,855 (**+5,9 pp**) | [E6] |
| 40 | Corpo longo acumula defeito | >500 linhas **4,76** vs <50 linhas **1,48** (ρ = 0,508) | [E6] |
| 41 | Consciência da spec | 1,83 vs 3,00 defeitos (**Cliff's δ = −0,40**) | [E6] |
| 42 | Marcador de IA | 3,23 vs 2,34 (**+38%**); segurança **18,9% vs 8,2%** (2,3×) | [E6] |
| 43 | Linter mínimo viável | G1+G4+G7 cobre **71,9%** dos defeitos | [E6] |
| 44 | Reparo automático | **58,4%** corrigidos, **+0,06** defeito novo/skill, **0%** em bypass/injeção | [E6] |
| 45 | Custo de bundle grande | 28 skills = **34K tokens** → **4+ min** de cold start | [E6] (issues) |
| 46 | Multi-agente supera single | **+90,2%** no eval interno de pesquisa | [E7] <https://www.anthropic.com/engineering/multi-agent-research-system> |
| 47 | O que explica desempenho | 3 fatores → **95%** da variância; **tokens = 80%** | [E7] |
| 48 | Custo relativo de token | agente **~4×** chat; multi-agente **~15×** | [E7] |
| 49 | Paralelismo corta tempo | **até 90%** | [E7] |
| 50 | Descrição de ferramenta melhor | **−40%** no tempo de conclusão | [E7] |
| 51 | Tamanho de eval inicial | **~20 queries** | [E7] |
| 52 | Context rot | 18 LLMs; degradação monotônica; **palheiro estruturado pior que embaralhado** | [E9] <https://research.trychroma.com/context-rot> |
| 53 | LongMemEval: foco vs completo | ~**300** tokens vs ~**113k** tokens; gap persiste com thinking | [E9] |
| 54 | Concordância canônica de juiz | **>80%** (mesmo nível de humano–humano) | [E10.1] <https://arxiv.org/abs/2306.05685> |
| 55 | Auto-preferência líquida de leniência | **τ = +0,286, p = 0,015** (76.800 julgamentos) | [E10.2] <https://ieeexplore.ieee.org/document/11719568/> |
| 56 | Correção sequencial de viés é insuficiente | resíduo estrutural **½\|β_PV\|** | [E10.4] <https://zenodo.org/records/22117858> |
| 57 | Desenviesamento sem treino | **3 modelos × 7 vieses** | [E10.3] <https://aclanthology.org/2026.findings-emnlp.2098.pdf> |
| 58 | Erro comum de relato de IRR | Cohen's κ em painel de 54 LLMs; *mismatch* em **~16–20%** dos papers auditados | [E10.5] <https://arxiv.org/html/2608.00794v5> |
| 59 | Custos de sessão real | **>85%** cache read+write; **94,4%** dos tokens pagos são re-leituras | [E1-review] <https://zenodo.org/records/22808990> |
| 60 | Fragmentação em excesso | limpar a cada tarefa ≈ **1/3** mais caro; platô em **3–6** tarefas | [E1-review] |

---

## 7. Recomendações que a evidência autoriza (e as que ela não autoriza)

**Autoriza:**

1. Adotar **1 nível de roteamento** (descrição → corpo → referências) como default; exigir evidência empírica própria antes de subir para 2 níveis `[E3]`.
2. **Não aceitar skill sem "use when…" na descrição** — é o defeito mais prevalente (52,3%) e o de impacto mais direto (+5,9 pp de hit@1) `[E6]`.
3. Escrever skills **procedurais com `Expected input` / `Output` explícitos** sempre que a intenção for rodar como subagente `[E1]`.
4. **Nunca** confiar em skill auto-gerada sem gate de qualidade: ela mediu *abaixo* do baseline `[E2]`.
5. Orçar **+25% a +55% de tokens** ao introduzir skill num fluxo existente, e verificar se compensa `[E4]`.
6. Em biblioteca, adotar **híbrido**: roteamento inline, folhas como subagente `[E1]`.
7. Avaliar com **pareado + condicional (RAE)** e reportar os dois `[E5]`.
8. Usar **asserções binárias pontuadas** em vez de escala categórica fina `[E5, E4]`.
9. Passar **linter de 3 regras** (descrição com gatilho, sem nome como H1, externalizar código/exemplos) antes de qualquer revisão humana — 71,9% dos defeitos `[E6]`.
10. Tratar **gate de segurança como não-contornável**: reparo automático corrigiu 0% dos bypasses de segurança `[E6]`.

**Não autoriza:**

- Dizer "subagente é melhor que skill inline" — é **condicional ao contrato** `[E1]`.
- Dizer "SKILL.md deve ter N tokens" com precisão — o dado é observacional e o bucket extremo tem N=5 `[E2]`.
- Dizer "3 níveis de progressive disclosure" — a evidência é sobre **roteamento**, e 2 níveis de roteamento quebram `[E3]`.
- Dizer que multi-agente "vale a pena" em geral — vale para pesquisa *breadth-first*, e o próprio texto diz que a maioria das tarefas de código tem menos paralelismo `[E7]`.
- Generalizar qualquer número de [E1] para além do OpenHands + 64 tarefas do SkillsBench: não há teste de significância nem replicação independente publicada.
- Usar números do PREreview como se fossem peer-reviewed: são relatórios técnicos do próprio revisor `[E1-review]`.

---

## 8. Notas de proveniência e acesso

- Todas as URLs foram abertas em 2026-12-11. PDFs foram lidos via extração de texto (proxy de leitura), e números de tabelas foram conferidos contra o HTML quando disponível.
- Para [E1], os valores de acurácia estão apenas em figura; os únicos números escalares no texto são os percentuais de pico de contexto (Seção 2, [E1]).
- Para [E9], o relatório é essencialmente gráfico; os números extraídos são de desenho (8 comprimentos × 11 posições, 18 modelos, 306 prompts) e de contagem (194.480 chamadas; 69 recusas).
- Para [E7] e [E8], são posts de engenharia: números não auditáveis, sem CI nem teste.
- [E1-review] é uma **avaliação** (PREreview), não um estudo primário; seus números vêm de relatórios técnicos do próprio autor da review, com DOI próprio e sem revisão por pares. Marcado como *review* em todo o documento.
- Onde um paper não reporta teste de significância, isso está dito explicitamente (Tabela da Seção 4.4). Nenhum p-valor foi inferido ou estimado por mim.
