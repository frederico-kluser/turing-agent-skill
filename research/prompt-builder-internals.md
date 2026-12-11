# prompt-builder — internals: `train`, JEV, avaliação fixa, persistência e limites

**Objeto:** `C:\Users\kluse\Projects\prompt-builder` (pacote **prompt-builder 0.1.1**, ESM compilado em `dist/`).
**Binário:** `node dist/cli/index.js …` (o CLI instalado é o mesmo `dist`).
**Data da inspeção:** 2026-12-11. **Custo gasto nesta investigação:** US$ 0,00 (só `config`, `docs`, `estimate`, `techniques`, `jev validate`, `jev run --dry-run`, `--dry-run` de `vary`/`train` e leitura de arquivos).
**Regra deste documento:** tudo abaixo foi lido no código compilado (`dist/**`) ou observado em comando/saída real; o que é comentário de projeto (intenção) está rotulado como tal. Nada de "provavelmente".

Tabela de referência rápida: [§0](#0-mapa-mínimo), [§1 config](#1-schema-exato-do-config-de-train), [§2 evolução](#2-como-o-train-evolui-o-prompt), [§3 JEV](#3-protocolo-jev), [§4 avaliar-sem-evoluir](#4-avaliar-sem-evoluir-prompt), [§5 persistência](#5-onde-os-resultados-ficam-gravados), [§6 limites](#6-limites-orçamento-key-juiz-e-gateway), [§7 armadilhas](#7-armadilhas-verificadas).

---

## 0. Mapa mínimo

| Peça | Onde está | Para que serve |
|---|---|---|
| CLI (raiz) | `dist/cli/index.js` | `compare`, `vary`, `train`, `jev`, `runs`, `sessions`, `config`, `estimate`, `docs`… |
| Config declarativo | `dist/configFile.js` (`arena-config@1`) | valida o arquivo que o usuário escreve (zod, `.strict` na prática via `assertNoUnknownConfigKeys`) |
| Tradução arquivo→motor | `dist/arenaConfig.js` (`arenaConfigToRunConfig`) | `arena-config@1` → `RunConfig` (o contrato do motor) |
| Schema do motor | `dist/runConfigSchema.js` (`parseRunConfig`) | limites reais de cada campo, XOR do compare, juiz≠competidor, referência obrigatória |
| Laço de treino | `dist/trainer.js` (`trainToCompletion`, `trainingLoop`, `finalizeHoldout`) | itera, faz o gate, holdout, declara campeão |
| Variantes / reescritor | `dist/variator.js` (`generateContestants`, `REWRITER_SYSTEM_PROMPT`) | gera 1 variante por técnica, aplica lições e contrato |
| Catálogo de técnicas | `dist/techniques.js` (`TECHNIQUE_LIBRARY`) | 19 técnicas (`prompt-builder techniques --json`) |
| Gate estatístico | `dist/rank.js` (`pickWinner`) + `dist/engine/bestOfK.js` + `dist/stats.js` | Δ pareado, `minGain`, max-T, winner's curse, re-avaliação |
| Política do laço | `dist/engine/trainingPolicy.js` | paciência, minibatch, poder do gate, âncora humana, K por iteração |
| Holdout | `dist/holdout.js` | split, piso de 10, `holdoutSkipped` |
| JEV (fio) | `dist/engine/jev/wire.js`, `config.js`, `dist.js`, `scoring.js`, `runner.js` | corpo `{model,state,questions}`, validação das `answers`, métricas |
| JEV (juiz do arena) | `dist/jevJudge.js` | `choice` de veredito + `noul` por critério, cascata para o painel LLM |
| Gateway HTTP | `dist/openrouter.js` + `dist/gatewayEnv.js` | `/chat/completions`, `/models`, `/key`, `/generation`, `/alpha/decisions` |
| Persistência | `dist/storage.js`, `dist/jev/store.js`, `dist/cli/context.js` | `~/.prompt-builder/**` |
| Relatório de sessão | `dist/engine/sessionReport.js` | `prompt-builder-session-report@1` |

Diretório de dados (precedência, `dist/cli/context.js:331-345`):
`--data-dir` → `$PROMPT_BUILDER_HOME` → `$XDG_STATE_HOME/prompt-builder` → `~/.prompt-builder`.
Nesta máquina: `C:\Users\kluse\.prompt-builder` (tem `runs/`, `sessions/`, `jev-runs/`, `jev-sessions/`, `library/`…, `cache/`, `ledger/`, `locks/`, `idempotency/`, `reports/`, `key`, `limits.json`, `cost-samples.jsonl`, `handoffs.jsonl`).

---

## 1. Schema exato do config de `train`

### 1.1 O JSON, como o CLI gera

Comando (rodado; exit 0):

```powershell
node dist/cli/index.js config example --mode train -o C:\Users\kluse\Agent-Skills\turing-agent-skill\research\train-example.json
```

Conteúdo (no disco é **uma linha só**, JSON compacto — `dist/cli/commands/misc.js:1356`; abaixo formatado para leitura):

```json
{
  "format": "arena-config@1",
  "mode": "training",
  "theme": "Assistente de suporte técnico de um SaaS de faturamento",
  "scenarioBrief": "Cubra dúvidas de cobrança, recusa de pedidos fora da política e extração de dados de faturas.",
  "stages": 8,
  "prompt": { "text": "Você é um assistente de suporte. Responda com base na política do produto." },
  "effort": { "judge": "high", "datagen": "low" },
  "finalists": 3,
  "limits": { "maxOutputTokens": 600 },
  "models": {
    "datagen": "xiaomi/mimo-v2.6-pro",
    "judges": ["google/gemini-3.8-flash", "meta/muse-spark-1.3"],
    "reference": "z-ai/glm-5.3-flash",
    "contestant": "xiaomi/mimo-v2.6-pro"
  },
  "variation": { "optimize": true, "techniques": ["persona", "constraints", "format"] },
  "training": { "iterations": 3, "holdoutRatio": 0.3 }
}
```

O gerador é literalmente este objeto (`dist/cli/commands/misc.js:1311-1353`): `stages: 8`, `finalists: 3`, `limits.maxOutputTokens: 600`, `effort: {judge:"high", datagen:"low"}` e, no modo training, `training: {iterations: 3, holdoutRatio: 0.3}`. `--mode` aceita `train`/`vary` como **alias** (`ALIAS_DE_MODO`, `misc.js:1291-1305`).

### 1.2 Campo por campo (schema real: `configFile.js:108-388`, tradução `arenaConfig.js:51-213`)

| Campo | Obrigatório | Tipo/limites no arquivo | Vira no `RunConfig` | Observações verificadas |
|---|---|---|---|---|
| `format` | sim | literal `"arena-config@1"` | discriminador | qualquer outro valor = `Arquivo não é uma configuração do prompt-builder (formato X)`, exit 3 |
| `mode` | sim | `compare` \| `variation` \| `training` | `mode` | `train` no verbo do CLI ≠ `mode`; o arquivo usa `training`. `train` por flags monta o mesmo `training` |
| `theme` | sim | string ≥ 1 | `theme` | entra no payload do reescritor e no datagen |
| `scenarioBrief` | não | string ≤ 4000 | `scenarioBrief` | guia o datagen; não muda contagem nem gate |
| `stages` | não | int 1–50 | `stages` (clamp `max(stages, nº de cenários pinados)`) | **no `train` por flags o default é 10** (`TRAINING_DEFAULT_STAGES`), no example é 8; `stages` é o teto de cenários que o datagen completa |
| `prompt` | não (mas `vary`/`train` sem `prompt.text` ficam sem controle) | `{text ≥1, contracts?, group?, promptId?, generateFrom?}` | `basePrompt`, `contracts`, `promptGroup`+`promptId` | `prompt.text` é o **prompt de partida** e entra como contestant `original` (controle). `contracts` = never-break em 3 camadas |
| `models.datagen` | sim | string | `datagenModelId` | gera cenários que faltam; **não pode competir** (só no compare há essa regra explícita) |
| `models.judges` | sim | array ≥ 1 | `judgeModelIds` | rodam em paralelo; painel de escalada do juiz JEV |
| `models.reference` | **sim em `vary`/`train`** | string | `referenceModelId` | quem escreve o gabarito. Erro de config (exit 3) se = juiz ou = contestant (`engine/roleSeparation.js`) |
| `models.contestant` | **sim em `vary`/`train`** | string | `contestantModelId` | modelo sob teste (todas as variantes rodam nele); não pode ser juiz |
| `models.rewriter` | não | string | `optimizerModelId` | default: `datagenModelId` — `trainer.js:560` e `prepareRun.js:22` fazem `cfg.optimizerModelId ?? cfg.datagenModelId` |
| `variation.optimize` | não (default `true`) | boolean | `promptOptimization` | `false` ⇒ `manualVariants` (≥2) verbatim, **sem** chamada de reescritor |
| `variation.techniques` | condicional | ids válidos (19) | `techniqueIds` | id desconhecido = exit 3 citando o id; com `optimize:true` exige `técnicas + (1 se basePrompt) ≥ 2` |
| `variation.manualVariants` | condicional | `[{label, systemPrompt}]` ≥ 2 com optimize off | `manualVariants` | viram contestants `m0`, `m1`… sem LLM |
| `training.iterations` | não | int 2–10 (default 3) | `iterations` (clamp 2–10) | teto do laço; o laço para antes por paciência/platão/orçamento |
| `training.minGain` | não | 0–100 | `minGain` | ausente ⇒ default `max(1; 50/n)` resolvido **no gate** (`engine/bestOfK.js:74-84`) |
| `training.holdoutRatio` | não | 0–0.5 (default 0.3) | `holdoutRatio` (clamp 0–0.5) | 0 desliga; piso absoluto de 10 cenários (ver §2.6) |
| `training.feedbackDriven` | não | boolean (default `true`) | `feedbackDriven` | `false` **ou** `reflection:"off"` desligam as lições GEPA |
| `training.reflection` | não | `off`\|`deterministic`\|`llm` | `reflection` | `llm` = meta-modelo reescreve as lições (papel `rewriter`), degrada se falhar |
| `training.paretoPool` | não | int 0–8 | `paretoPool` | >1 + fatias múltiplas = população Pareto (senão elitismo) |
| `training.paretoCoverageSampling`, `maxLessonTokens`, `lessonsIncludeReference`, `minCuratedItems` | não | ver schema | idem | só valem com o laço (lições/âncora) |
| `finalists` | não (default 3) | int 0–12 | `finalists` (clamp) | finalistas que disputam as finais **de cada run** por taxa de vitória |
| `duels` | não (default `true`) | boolean | `duels` | `false` ou `finalists:0` ⇒ `duels:false` |
| `judging` | não | `{reference?:bool, passes?:1\|2, auditable?:bool, engine?:"jev"\|"llm", jev?:{model?,autoBand?,hitlBand?,rubricQuestions?}}` | `referenceJudging`, `judgePasses`, `auditable`, `judgeEngine`, `jevJudge` | `engine` ausente = **`jev`**; `reference` ausente = `true` fora do compare |
| `limits` | não | `{maxOutputTokens?, timeoutMs?, concurrency?}` | idem | defaults: `maxOutputTokens` 500 (arquivo) / 1000 (flags), `timeoutMs` 60000, `concurrency` 8; `RunConfig` aceita `maxOutputTokens` 50–1.000.000 e clampa `timeoutMs` 1 s–300 s, `concurrency` 1–32 |
| `effort` | não | 7 degraus (`off,minimal,low,medium,high,xhigh,max`) | `reasoning.{judge,datagen,competitor,rewriter}` | o juiz cai no esforço do `reference` quando não tem o próprio (comentário em `arenaConfig.js:82-84`) |
| `languages`, `scenarioDedup`, `judgeCascade`, `compliance`, `piiMode`, `allowPii`, `scenarios` | não | ver §1.4 | idem | `scenarios` (lista) → `scenarioSeed`; `scenarios.from:"library"` é resolvido pelo CLI |

**Não existe no `arena-config@1`** (chave desconhecida ⇒ exit 3, fail-closed): `training.patience`, `temperature`, `budgetUsd`, `maxPricePerMTok`, `verbosityProbes`, `validateReferences`, `secondReferenceModelId` e o bloco `agent` (dialeto próprio `arena-agent-config@1|@2`). Esses campos só entram por **RunConfig cru** (`--config` de um JSON sem `format`) — `dist/runConfigSchema.js:420-450` e `docs train` linha 38.

Exceções que **não** são erro: `training.halving` é descontinuado mas está em `CHAVES_LEGADO_ACEITAS` (`configKeys.js:66`) — sai aviso no stderr e o resto roda; `repeats` existe na raiz e dentro de `training` (compat), mas só é honrado no `compare` (`arenaConfig.js:120-122`); `judgeModelId` (singular, legado) também é aceito e convertido em `judgeModelIds`.

### 1.3 O que o arquivo realmente vira (tradução, com os defaults aplicados)

Para o JSON acima, o `RunConfig` resultante é (payload real do `--dry-run`, recortado):

```json
{"mode":"training",
 "contestantModelId":"xiaomi/mimo-v2.6-pro",
 "basePrompt":"Você é um assistente de suporte. Responda com base na política do produto.",
 "techniqueIds":["persona","constraints","format"],
 "iterations":3,"holdoutRatio":0.3,"feedbackDriven":true,
 "theme":"Assistente de suporte técnico de um SaaS de faturamento",
 "stages":8,
 "datagenModelId":"xiaomi/mimo-v2.6-pro",
 "judgeModelIds":["google/gemini-3.8-flash","meta/muse-spark-1.3"],
 "concurrency":8,"timeoutMs":60000,"maxOutputTokens":600,
 "promptOptimization":true,"judgePasses":1,
 "reasoning":{"judge":"high","datagen":"low"},
 "referenceModelId":"z-ai/glm-5.3-flash",
 "referenceJudging":true,
 "scenarioBrief":"Cubra dúvidas de cobrança, recusa de pedidos fora da política e extração de dados de faturas.",
 "judgeEngine":"jev","finalists":3,"budgetUsd":10}
```

(`budgetUsd` veio da flag `--budget 10`, não do arquivo.) Note `judgeEngine:"jev"` **mesmo sem** `judging.engine` no arquivo: o default do produto é o juiz JEV.

### 1.4 Regras cruzadas que recusam o arquivo (exit 3)

De `configFile.js:293-388` + `runConfigSchema.js:483-657` + `engine/roleSeparation.js`:

- `models.contestant` obrigatório em `variation`/`training`.
- `variation.optimize:false` exige ≥ 2 `manualVariants`.
- Técnica desconhecida em `variation.techniques` = erro nomeando o id.
- `judge` **≠** `contestant` (viés de auto-preferência).
- `reference` **obrigatório** em `vary`/`train` e **≠** juiz **≠** contestant (papéis separados, IMPL-048). Mesmo vendor/família = aviso não bloqueante (`fairnessWarnings`).
- Compare: `competitors` XOR `competitorConfigs`; ≥ 2; datagen não compete; juiz não compete.
- Cenário com `expected` curto (≤ 5 palavras) **exige `labelSet`** com todos os rótulos válidos (`engine/groundTruth.js`).
- Rótulo/dado pessoal: `checkImportPii` recusa (exit 3) dado de aparência real até `--allow-pii` ou `piiMode:"synthetic"`.
- Chave desconhecida no JSON é **erro** (fail-closed, `assertNoUnknownConfigKeys`, IMPL-093) — não é descartada em silêncio.
- `training.halving` (descontinuado) gera aviso no stderr, não erro.

### 1.5 Cenários fixos no arquivo

```json
"scenarios": [
  {"question":"…","productContext":"…","rubric":"…","reference":"…",
   "expected":"pagamentos","labelSet":["pagamentos","frontend","conta","outro"],
   "maxTokens":200}
]
```

Tradução (`arenaConfig.js:66-81`): cada item vira `scenarioSeed` com `origin:"import"` (perde `id`; o motor re-rotula), herda `maxTokens` do `limits.maxOutputTokens` quando ausente, e `stages` nunca fica menor que a lista (`clamp(max(stages, seed.length),1,50)`). O datagen **só completa** o que falta. `"scenarios": {"from":"library","profile":"X","ids":[…]}` é resolvido pelo CLI em `<data-dir>/library/<profile>/` e itens sem gabarito são recusados (`cli/commands/run.js:235-305`).

---

## 2. Como o `train` evolui o prompt

### 2.1 Visão de 1 parágrafo

`train` roda `iterations` **runs completas** (`runToCompletion`) encadeadas. Em cada iteração o reescritor (`optimizerModelId`, papel `rewriter`) gera **uma variante por técnica** a partir do prompt base (iteração 0) ou do campeão/pai (iterações > 0), com as **lições** das falhas da iteração anterior; essas variantes + o controle (`original` na iteração 0, `carry` = campeão re-testado verbatim depois) rodam no modelo sob teste, são julgadas contra o gabarito e a melhor só é promovida se passar em **Δ pareado ≥ minGain** *e* **p ajustado ≤ 0,05** (max-T sobre as K variantes) *e* na **re-avaliação limpa** num minibatch. O laço para por paciência (2 iterações seguidas sem promoção) ou platão; no fim, o campeão é comparado com a base numa fatia de **holdout** (se ela existir) e a sessão declara (ou recusa declarar) o campeão.

### 2.2 Técnicas: 19, uma variante por técnica (K por iteração)

`prompt-builder techniques --json` (rodado) devolve **19**:

```
persona, cot, fewshot, format, constraints, decompose, selfcritique, specificity,
concise, emphasis, positive, delimiters, stepback, xml-tags, rubric, uncertainty,
length-control, contrastive, prefill
```

Cada uma tem `id`, `name`, `good`, `bad`, `metaInstruction` e uma confiança de evidência (`alta|media|baixa`) — `dist/techniques.js:257-428`. A `metaInstruction` é o texto que o reescritor recebe; ele **não inventa exemplo**: `fewshot` sem demo real "decai" para instrução de formato (`FEWSHOT_NO_DEMOS_INSTRUCTION`).

Quantas por iteração (`engine/trainingPolicy.js:75-84`):

```js
export const TECHNIQUES_PER_ITERATION = { min: 4, max: 6 };
export function techniquesForIteration(techniqueIds, iteration, seed, max = 6) {
  if (!techniqueIds) return undefined;
  const cap = Math.max(1, Math.floor(max));
  if (techniqueIds.length <= cap) return techniqueIds;      // lista inteira
  const order = seededShuffle(techniqueIds, seed);          // embaralha 1x por sessão
  const start = (Math.max(0, iteration) * cap) % order.length;
  return Array.from({ length: cap }, (_, k) => order[(start + k) % order.length]);
}
```

Ou seja: com ≤ 6 técnicas **todas rodam em toda iteração** (é o caso do default: 3). Com > 6, uma janela de 6 desliza por iteração até cobrir todas.

As 4 técnicas classe-dependentes (`MODEL_CLASS_DEPENDENT_TECHNIQUE_IDS = ['cot','fewshot','selfcritique','stepback']`) são **filtradas antes da reescrita** quando o modelo sob teste já raciocina — `reasoning.mandatory` do catálogo ou think level de produção ≠ `off` (`filterTechniquesForTarget`, `techniques.js:455-503`), com o motivo de cada descarte no stderr. Zero chamada paga para variante redundante.

### 2.3 Geração das variações (o payload do reescritor)

`variator.js:282-410` (`generateContestants`) monta, nesta ordem:

1. **controle**: `original` — só se `basePrompt` não vazio (`includeOriginal`); em `train` a partir da iteração 1 também exige `promovidas > 0`; label `Original (controle)`.
2. **carry**: `carry` — o campeão anterior **verbatim** (`carryPrompt`, label `Melhor it.N`), só em `i>0`.
3. **variantes**: `v0, v1, …` — uma por técnica, `label = t.name`, `techniqueId = t.id`, `parentContestantId = carryParentId` (linhagem).

Cada variante é **uma** chamada de chat ao reescritor (`temperature 0.4`, `maxTokens = MAX_TOKENS_REWRITER`, papel `rewriter`), com este system prompt (trecho real, `variator.js:26-35`):

```
Voce e um reescritor cirurgico de system prompts. Recebe um system prompt base (ou apenas um tema, quando nao houver base) e UMA tecnica de engenharia de prompt a aplicar.
...
- Responda APENAS com o prompt reescrito. Sem preambulo, sem explicacao, sem comentarios, sem code fences.
- O texto e um drop-in replacement do prompt base, no mesmo papel.
- Seja CIRURGICO: mude APENAS o que a tecnica pede e o que as licoes expoem ...
- Mantenha o idioma do prompt base.
```

e o user prompt é um payload **versionado** (`REWRITER_PAYLOAD_VERSION = 2`):

```xml
<payload_reescritor versao="2">
<modelo_alvo>… modelId, familia, think level de producao, capacidades do catalogo …</modelo_alvo>
<contexto_da_tarefa>{theme}</contexto_da_tarefa>
[<fragmentos_congelados>…</fragmentos_congelados>]          <!-- multi-prompt -->
<tecnica id="…" nome="…"><quando_ajuda>…</quando_ajuda><cuidado>…</cuidado><instrucao>…</instrucao></tecnica>
[<licoes_da_iteracao_anterior>…</licoes_da_iteracao_anterior>]
[<contrato_never_break>…</contrato_never_break>]
<prompt_base>{baseText}</prompt_base>
</payload_reescritor>
```

**Lições (GEPA)** — `trainer.js:277-347` (`buildLessonDossier`): dossiê determinístico, zero custo LLM, montado da run do **pai** (ou do campeão) com, por etapa: `pergunta`, `resposta`, `veredito`, `explicacao` do juiz; até 3 "acertos" (`resolve`) como "preserve"; falhas = todo veredito ≠ `resolve`; veredito ausente **nunca** vira lição. Teto em tokens (`maxLessonTokens`, default 4000, `CHARS_PER_TOKEN = 4`) com truncagem explícita que **não descarta falha** (só encurta campos, piso 80 chars). `renderLessonDossier` devolve `''` sem falhas. `reflection:"llm"` reescreve esse bloco com o mesmo modelo `optimizerModelId` (papel `rewriter`), degradando para o determinístico em erro.

**Gate de contrato em 3 camadas** (quando `prompt.contracts` existe): local (`neverBreak`, `placeholders`, `minLengthRatio`), juiz do diff (1 chamada ao 1º juiz por reescrita) e canários no modelo sob teste; violação tenta **uma** correção e, persistindo, a variante é **rejeitada** (`variator.js:218-263`). O piso de tamanho é medido contra o **original da sessão**, não contra o pai (`contractsAgainstOriginal`), para não premiar quem apaga texto.

### 2.4 O que cada iteração faz (números reais)

Run de treino por iteração (`trainer.js:732-1184`):

1. `generateContestants` (K variantes + controle).
2. `runToCompletion` com `variationConfigFrom(cfg)` — a iteração 0 roda **todos** os `stages`; da 1 em diante roda **só a fatia de treino** (`stages: pinnedStages.length`, `pinnedStages`).
3. **Gate** (`pickWinner`, `rank.js:164-315`): controle = `original` (i=0) / `carry` (i>0); candidatos ranqueados por `judgeScore` desc → `meanPlacement` asc → menos erros → prompt mais curto (só entre variantes com contrato verde). Promover exige:
   - Δ **pareado** (só etapas com veredito nos dois lados) ≥ `minGain` (default `max(1; 50/n)` p.p.);
   - `pAdjusted ≤ 0,05` no **max-T** por troca de sinais conjunta sobre **todas as K** variantes (Westfall-Young step-down; enumeração exata com `2^m` ou Monte Carlo semeado B=10.000 acima do teto);
   - sensibilidade pior/melhor caso **não** muda a conclusão quando > 10% dos pares estão excluídos (senão `decision:"inconclusive"`).
4. **Re-avaliação limpa** (`reevaluateCandidate`, `trainer.js:508-556`): run **nova** (novas respostas, novos vereditos, sem cache), com candidato + régua, em minibatch de `min(n, max(5, ceil(0.3·n)))` cenários **de treino** (`selectionMinibatchSize`: n=8 ⇒ 5, n=20 ⇒ 6), sem finais. Confirma só com melhora **estrita** (`gainPp > 1e-9`, `reevalDecision`). Se não confirmar, o gate vira `held` com `heldBy:["reeval"]`.
5. Linhagem: `bestPromptByIteration.push({iteration, runId, winnerContestantId, systemPrompt, score, medals, golds/silvers/bronzes, gate})`.
6. Convergência: `paciência = 2` iterações seguidas sem promoção (`patience` 1–5 só em RunConfig cru); **platão** = limite superior do IC95 do ganho < `minGain` (após ≥ `min(2,patience)` falhas) — grava `convergedAtIteration` + `convergenceReason: "patience"|"plateau"`.

O `score`/`medals` da linhagem vêm de `computeMedals` (placar/medalhas para a UI) — **não** decidem promoção; a decisão é do gate acima (comentário em `trainer.js:1076-1079`).

### 2.5 `minGain`, p, K — a matemática exata

`engine/bestOfK.js`:

```js
export const GATE_ALPHA = 0.05;            // unilateral, FWER sobre as K
export function defaultMinGain(nEfetivo) { // n = pares completos
  if (!(nEfetivo > 0)) return 1;
  return Math.max(1, 50 / nEfetivo);       // meia granularidade
}
```

- `heldBy` explica o que segurou: `no-pairs`, `min-gain`, `significance`, `reeval` (+ `contamination`, `safety`).
- `gainCorrectedPp` = ganho bruto − inflação esperada do winner's curse (`winnersCurseInflation`, calibração empírica 0,975); conservador e igual ao bruto com K = 1.
- Poder do gate (`trainingPromotionPower`): o menor p possível é `2^-n` sobre os cenários de **seleção**. Medido agora com o módulo real:

| `stages` | cenários de seleção | `2^-n` | nível | folga de empates | holdout? |
|---:|---:|---:|---|---:|---|
| 5 | 5 | 0,03125 | **fragile** | 0 | não |
| 8 | 8 | 0,003906 | ok | 3 | não |
| 10 | 10 | 0,000977 | ok | 5 | não |
| 14 | 14 | 0,000061 | ok | 9 | não |
| 20 | 10 | 0,000977 | ok | 5 | **sim (10/10)** |
| 30 | 20 | 0,000001 | ok | 15 | sim (20/10) |

Ou seja: **8 cenários já permitem promover** (piso do gate = 5), mas **holdout exige ≥ 20 cenários** (§2.6).

### 2.6 Holdout: quando existe, e o que ele muda

`holdout.js`:

```js
export const MIN_HOLDOUT_SCENARIOS = 10;
export const HOLDOUT_RATIO_DEFAULT = 0.3;
export const HOLDOUT_RATIO_MAX = 0.5;
export const MIN_SCENARIOS_FOR_HOLDOUT = Math.ceil(10 / 0.5); // = 20
```

- Tamanho reservado: `min(floor(n/2), max(round(ratio·n), 10))`.
- Split **intercalado determinístico** (espalha a fatia; não é bloco de cabeça/cauda).
- Abaixo de 10 na fatia ⇒ **não é holdout**: tudo treina, `strength:"confirmacao-fraca"`, `trainer` marca `holdoutSkipped` com `holdoutSkipReason:"min-scenarios"`.
- **Consequência dura:** o `config example` de `train` (8 cenários) **nunca forma holdout**. Para ter teste cego é preciso `stages ≥ 20` (e o doc do próprio CLI diz que, com o piso, "só a partir de ~34 cenários o split alcança um holdout de verdade" — comentário em `misc.js:1351-1352`; a aritmética do módulo dá **20**, que é o valor que o `holdoutSkipReasonText` cita).
- Gate final (`finalizeHoldout`, `trainer.js:1296-1467`): run extra com 2 contestants `holdout-control` (base) e `holdout-champion`, nas etapas reservadas; grava `holdout {n, controlScore, championScore, gain, regressed, nEfetivo, excludedPairs, completeness}` e `significance` com `pOrigin:"holdout"`; `pairing.source:"holdout"`.
- Sem run de holdout: a significância cai na última run de treino pareando `original` (ou `carry`) × campeão e sai rotulada `pOrigin:"selecao"` (**anti-conservador** — mede o mesmo dado que escolheu).
- `holdoutSkipped` só fica `true` para `min-scenarios|budget|cancelled|run-failed`; `disabled|no-change|no-base` **não** invalidam (`holdoutSkipLeavesUnvalidated`).

### 2.7 Vencedor: `standings` vs `judge-score`

- **No treino**, quem manda é o **gate** sobre vereditos pointwise (judge-score pareado) — não há "standings" na decisão de promover.
- `standings` (taxa de vitória nos duelos das finais) existe **dentro de cada run** porque as iterações rodam com `finalists`/`duels` herdados (`variationConfigFrom`). Essas finais alimentam `runs winner <runId>` (régua `duels`/`duels+judge-score`) e `sessions report`, mas **não** a promoção do treino.
- `sessions winner <sessionId>` devolve o **campeão da linhagem** (`bestPromptByIteration.at(-1).systemPrompt`), não o vencedor de uma run.
- `runs winner <runId> --json` devolve `{contestantId, label, systemPrompt, ruler, tie, tiedIds, tieBreak, unresolved, judgeScore}` — e `tie:true`/`unresolved:true` quando a taxa de vitória empata e nem vitórias nem judge-score desempatam (aí o vencedor é sorteio cego semeado; real, observado numa run desta máquina).

### 2.8 Métricas do relatório (o que cada uma significa)

**No record da run** (real, desta máquina):

| Campo | Significado |
|---|---|
| `judgeScoreByContestant` | `100·(resolve + 0,5·parcial)/n` sobre as etapas válidas da régua primária (`rank.js:20-36`); `n` só conta veredito presente — ausente não vira `nao` |
| `scoreboard` | pontos de **colocação** por etapa (melhor = N−1 … pior = 0), somados; em run com juiz de referência o bloco `judge` é **sintetizado** dos vereditos pointwise (sem custo extra) para manter placar/medalhas |
| `stages[].referenceJudge.verdictByContestant` | veredito pointwise `resolve|parcial|nao` (a régua da promoção) + `explanationByContestant` + `verdictSourceByContestant` (`jev|llm|ground-truth|auto`) |
| `completeness` | n nominal × n efetivo por contestant, com motivo de cada ausência (`stage_incomplete`, `no_verdict`, `no_reference`…) |
| `verdictIntegrity` | falhas por papel, cenários julgados por contestant, `maxFailureRate`, `minJudgedScenarios`, `reasons` (base do exit 6) |
| `truncationRate/Counts` | chamadas cortadas no teto de tokens; etapa truncada sai do placar |
| `costByRole`, `costByContestant`, `totalCostUsd`, `costLedger`, `costAccuracy` | gasto medido por papel/competidor (`exact|estimated|unknown`), pendentes |
| `judgeDiagnostics` | hash do contrato do juiz, drift vs run anterior, viés de verbosidade |
| `finalists`, `standings`, `duels` | finais (quando `duels` e `finalists>0`) |

**No record da sessão** (real): `runIds`, `bestPromptByIteration[]`, `pinnedStages`, `holdout`, `significance`, `pairing`, `convergedAtIteration`, `convergenceReason`, `holdoutSkipped`, `holdoutSkipReason`, `championDeclaration`, `paretoMetrics`, `costByRole`, `costLedger`, `failureCountByRole`, `judgeDrift`, `reevalRunIds`, `budgetUsd`, `totalCostUsd`.

**Campo a campo do gate** (`bestPromptByIteration[i].gate`): `controlId`, `bestId`, `minGain`+`minGainSource` (`config|default`), `gainPp` (bruto), `gainCorrectedPp`, `pairing {n, nEfetivo, excludedPairs, completeness, controlMeanPp, championMeanPp, meanDiffPp}`, `test {method, enumeration, permutations, alpha, k, nScenarios, pAdjusted, pRaw, byContestant}`, `heldBy[]`, `sensitivity?`, `reeval {gainPp, confirmed, size, runId?, pairing?, runStatus?}`, `contamination`, `decision` (`promoted|held|inconclusive`).

`sessions report` (`prompt-builder-session-report@1`) acrescenta: `prompts {original, champion, changed, championLabel, promotedAtIteration, diff{linesAdded,linesRemoved,charsDelta,approxTokensDelta}}`, `quality {source: holdout|training|none, basis, originalScorePp, championScorePp, gainPp, relativeGainPct, n, nEfetivo, ci95Pp, pValue, pKind, pOrigin, significant, regressed, verdicts}`, `cycles[]`, `cost {original, champion, deltaCostPerCallUsd, per1kCalls, projection, paybackCalls, extraUsdPer1kPerPp}`, `optimization {totalUsd, pendingUsd, byRole[], budgetUsedPct, perCycleMeanUsd}`, `verdict` (`melhorou|piorou|inconclusivo|sem-diferenca|sem-mudanca`), `power`, `noChange`, `headline`, `warnings[]`.

Regra de leitura que o produto impõe: **"validado"** só quando o holdout tem n ≥ 10, rodou, não regrediu e o p unilateral do próprio holdout ≤ 0,05 (`holdoutConfirmationText`); caso contrário sai "confirmação fraca" **com o motivo**.

### 2.9 `finalists` e `judging` na prática

- `finalists: 3` + `duels: true` (defaults): cada run de iteração faz finais por duelos (2 ordens por par, empate se discordam) e produz `standings`; custo entra como papel `duel` (`finalists=3` ⇒ `duelPairs=3`, visível em `estimate.assumptions`).
- `judging.reference: true` (default em `vary`/`train`): juiz pointwise contra o gabarito; é essa régua que o gate usa.
- `judging.passes: 1|2`: passadas do juiz **listwise** (só entra quando não há gabarito/etapa sem referência).
- `judging.engine`: `jev` (default) = `choice` de veredito + `noul` por critério da rubrica, com cascata para `judgeModelIds`; `llm` = painel puro.
- `judging.jev {model, autoBand, hitlBand, rubricQuestions}`: modelo de decisão (default `typesafe/jev-1.13`), bandas (default auto 0,90 / hitl 0,50) e se a rubrica é decomposta em perguntas `noul`.
- `judging.auditable: true`: juiz/duelo/gabarito com provedor travado (`allow_fallbacks:false`, `require_parameters:true`, quantizações de precisão cheia).

---

## 3. Protocolo JEV

### 3.1 Endpoint de decisões (`decisionsUrl`)

O gateway deriva a URL da base (`openrouter.js:1593-1597`):

```js
export function deriveDecisionsUrl(baseUrl) {
  const b = normalizeBaseUrl(baseUrl);
  return /\/v1$/.test(b) ? b.replace(/\/v1$/, '/alpha/decisions') : `${b}/alpha/decisions`;
}
```

- Default: `https://openrouter.ai/api/v1` → **`https://openrouter.ai/api/alpha/decisions`**.
- Override explícito: `OPENROUTER_DECISIONS_URL` (`gatewayEnv.js:98-100`) ou `configureGateway({decisionsUrl})` (`openrouter.js:206-209`); vence a derivada (`decisionsUrlOf()`, `openrouter.js:2567-2570`).
- Chamada: `POST` com `Authorization: Bearer <key>`, `Content-Type: application/json` (+ `HTTP-Referer`/`X-Title` de atribuição, suprimíveis). Sem `temperature`, `max_tokens`, `reasoning` nem `user` (o endpoint ignora/recusa — comentário verificado em `openrouter.js:2577-2586`).
- `applySensitiveRouting(body, …, modelId, role)` é aplicado **por último** (fail-closed LGPD): modelo fora da allowlist ZDR lança **antes** do fetch.
- Timeout default de uma decisão: `DEFAULT_DECISION_TIMEOUT_MS = 30_000`; overhead fixo de reserva `DECISION_REQUEST_OVERHEAD_TOKENS = 300`.

### 3.2 Corpo exato `{model, state, questions}` (+ `session_id` opcional)

`buildDecisionsRequest` (`engine/jev/wire.js:179-188`):

```js
export function buildDecisionsRequest(spec, state, opts) {
  const req = {
    model: opts.model,
    state: projectState(state, spec.stateView),
    questions: wireQuestionsOf(spec, opts.qids),
  };
  if (opts.sessionId?.trim()) req.session_id = opts.sessionId.trim().slice(0, 256);
  return req;
}
```

- `state` = texto, objeto, lista (aceita mídia `{type:"image_url",image_url:{url:"data:image/png;base64,…"}}`) **projetado** por `spec.stateView` (`{fields:[{from:"$.a.b", as:"x", maxChars?}]}`; campo ausente some, nunca vira `null`).
- `questions` = mapa `id → pergunta`. O id **não** vai ao modelo; a pergunta inteira vive em `instructions`. Id tem de casar `^[A-Za-z0-9_.-]{1,96}$` (`JEV_QUESTION_ID_RE`).
- Limites do fio (`JEV_LIMITS`): 255 opções em `choice`, 10 níveis em `score`, `session_id` ≤ 256, aviso acima de 64 perguntas.

Forma no fio (`toWireQuestion`, `wire.js:145-166`):

```js
{ type: "noul",   instructions: "…", criteria?: {true: "…", false: "…"} }
{ type: "choice", instructions: "…", criteria: { "<chave>": "<rubrica ou null>" | {what, not_for, examples} } }
{ type: "score",  instructions: "…", criteria: ["nível 0 (mais baixo)", "…", "nível L−1"] }
```

`noul.criteria` é opcional, mas quando vem exige **as duas** chaves `true` e `false` **não nulas** (senão 400 `invalid_union`); `choice` aceita rubrica `null`; níveis de `score` em ordem crescente (índice = nível). O `keyMap` (`{chaveNoFio: rótuloDoOuro}`) traduz a chave para o rótulo do ouro — o nome da opção é lido pelo modelo e domina a rubrica.

O corpo do juiz JEV do arena (`jevJudge.js:105-174`) é um caso particular: estado `{tarefa, contexto, rubrica?, referencia?, resposta_candidato}` (a resposta marcada `untrusted`), `questions.verdict` = `choice` com `resolve|parcial|nao` e uma `noul` por item de rubrica (`rubricCriteriaOf`: linhas `-`, `*`, `•` ou `1.`, até 6, mínimo 8 chars).

### 3.3 Resposta `{answers}` (e `usage`)

O que o gateway devolve (`decide`, `openrouter.js:2602-2700`): `{answers, resolvedModel, provider?, generationId?, tokensIn, tokensOut, latencyMs, cost, raw}`; no fio, o JSON é `{model, answers, usage:{input_tokens, output_tokens, cost}, id, provider}` (`openrouter.js:1580-1581`). `usage` usa `input_tokens`/`output_tokens` (**não** `prompt_tokens`), `cost` é o valor cobrado, `provider` pode vir do header `x-provider-name`.

Forma de cada `answers[qid]` aceita por `validateDecisionsResponse` (`wire.js:310-405`):

```js
{ type: "noul",   noul: 0.93 }                                  // P(sim) em [0,1]; `answer:bool` é aceito só do LLM
{ type: "choice", choice: "<chave>", probabilities?: {"a":0.9,"b":0.1}, confidence?: 0.77 }
{ type: "score",  score: 2.0, probabilities?: {"0":0.1,"1":0.2,"2":0.7}, confidence?: 0.8, level?: 2 }
```

Códigos de invalidação (a pergunta conta **errada**, nunca "sem nota"): `answer.missing`, `answer.type_mismatch`, `noul.range`, `choice.missing`, `choice.not_in_criteria`, `score.missing`, `score.out_of_scale`, `*.confidence_range`. Avisos que **não** invalidam: `probabilities.range|sum|coverage`, `choice.no_probabilities`, `score.no_probabilities`, `score.legend_key`, `noul.ambiguous`, `answer.extra`.

### 3.4 `answers` → score (`dist.js` + `scoring.js`)

Primeiro a resposta vira **distribuição canônica** (`distFromAnswer`, `dist.js:35-72`):

- `noul` → `{pYes}`; sem probabilidades não há one-hot: `p = noul`.
- `choice` → `labels` na ordem do fio com `keyMap` aplicado; `probs` = `probabilities` normalizadas, ou **one-hot** na `choice`.
- `score` → `probs[0..L−1]` normalizadas, ou one-hot em `round(score)`; `expectation = score` (ou `Σ l·p_l`).

O **previsto** (`predictedOf`) é a **resposta declarada** quando existe (`pick`: `choice`, `level`/`answer` do LLM); **sem `pick`** (caso do endpoint: `validateDecisionsResponse` mantém apenas `noul/choice/probabilities/confidence/score`) é `p ≥ 0,5` no `noul`, argmax no `choice` e no `score`. Isso é o que as métricas de acerto usam — **nunca** o argmax quando há declaração.

Depois (`scoreDist`, `scoring.js:118-168`):

| Métrica | Regra exata |
|---|---|
| `correct` | `noul`: previsto ∈ ouro (aceita `true/false/sim/não/1/0` normalizado); `choice`: rótulo previsto ∈ ouro; `score`: `|E[ŝ] − y| ≤ tolerance` (default **0,5**) |
| `pTrue` | soma das probabilidades das alternativas aceitas no ouro |
| `brier` | `noul`: `(p − y)²`; `choice`: `½·Σ(p_k − 1[k=y])²`; `score`: **RPS** normalizado `(1/(L−1))·Σ_{j≤L−2}(F_j − 1[y≤j])²` |
| `brierScore` | `100·(1 − Brier)` |
| `logLoss` | `−ln max(1e−3, pTrue)` (`PROB_EPS = 1e-3`) |
| `signal` / `band` | `signal` = `confidence` (choice/score) ou `max(p,1−p)` (noul); banda `auto` se ≥ auto, `hitl` se ≥ hitl, senão `abstain`; **inválida ⇒ `abstain`** |
| `ECE` | top-label, 10 bins de largura igual (e versão de massa igual), sobre `pTop` — o `confidence` opaco **não** entra |
| `AURC`/`AUROC` | risco×cobertura e separação acerto×erro pelo `signal` |
| `macroF1` | por pergunta (noul/choice), previsto inválido (`null`) conta FN |
| inválida | **pior caso**: Brier 1 (ou `null` se degenerada), `pTrue = 0`, `logLoss = −ln(1e−3)`, `predicted = null` — a MESMA regra no placar, no teste pareado e no gate do treino |

Agregação e estatística: reps são **promediadas antes** (o caso é pontuado 1×; `flipRate` se as reps discordam); caso com alguma rep `error/blocked/skipped` fica **sem nota** dos dois lados; `compareToControl` pareia por `caseId` com `pairedSignificance` (Brier, IC95 por inversão) e McNemar exato bilateral para acurácia. Run **inconclusiva** (exit 6) se > 10% das células sem nota ou < 5 pontuados numa pergunta com ouro (`INCONCLUSIVE_NO_SCORE_RATIO`, `MIN_SCORED_PER_QUESTION`).

Bandas default (`scoring.js:30-35`): `noul {auto:0.90, hitl:0.60}`, `choice {0.90, 0.50}`, `score {0.90, 0.50}`; `targetPrecision` default 0,95.

### 3.5 Trecho de código do laço de decisão (modo JEV)

`engine/jev/runner.js:277-315`:

```js
if (p.ct.kind === 'decision') {
  const questions = wireQuestionsOf(p.spec, qids);
  const req = buildDecisionsRequest(p.spec, p.c.state, { model: p.ct.modelId, sessionId: runId, qids });
  const res = await gateway.decide({ apiKey, modelId: p.ct.modelId, state: req.state,
                                      questions: req.questions, sessionId: runId,
                                      role: 'competitor', sink: ledger, signal });
  const v = validateDecisionsResponse(questions, res.answers);
  return concluir(p, { ...base, status: nInv === Object.keys(questions).length ? 'invalid' : 'ok',
                       answers: v.answers, ...(nInv ? { invalid: v.invalid } : {}),
                       requests: 1, latencyMs: res.latencyMs, cost: res.cost,
                       tokensIn: res.tokensIn, tokensOut: res.tokensOut,
                       resolvedModel: res.resolvedModel, generationId: res.generationId });
}
```

### 3.6 Juiz JEV do arena (cascata)

`jevJudge.js:375-457`: pré-regras (erro/bloqueio ⇒ **sem veredito**; resposta vazia ⇒ `nao` `auto`; `stage.expected` ⇒ veredito determinístico `ground-truth` **antes** de qualquer juiz) → 1 decisão por resposta → banda `auto` decide já com o `choice` declarado (`verdictSource:"jev"`) → `hitl|abstain|falha` escala para o painel `judgeModelIds` (`refJudge` pointwise); sem painel, fica o veredito do Jev com confiança da banda; falha total = erro honesto (`judge_failed`), nunca nota inventada. LGPD: `jevBlockedByPolicy` manda a run inteira para o painel (`jevFallback.reason:"lgpd"`), porque o Jev não é ZDR.

`--judge-engine llm` (ou `"judging":{"engine":"llm"}`) desliga isso: `orchestrator.js:591-602` escolhe `judgeStageReference`/`judgeStage` puros (ou a cascata `judgeCascade` de 2 juízes baratos + 1 forte). `judgeCascade` **não** se aplica ao Jev.

---

## 4. Avaliar sem evoluir prompt

Três caminhos, todos medindo com cenários fixos e **sem** laço de treino:

### 4.1 `vary` — uma rodada de variações (o mais direto)

`vary` = modo `variation`: **uma** run, **um** julgamento, **sem** holdout, **sem** gate de promoção, **sem** re-avaliação. Com `variation.optimize:false` + `manualVariants` **não há chamada de reescritor**: os prompts testados são exatamente os seus e o `prompt.text` vira o controle `original`.

Config usado nesta inspeção (`research/vary-fixed.json`, 3 cenários fixos, 2 variantes manuais, sem finais):

> O arquivo real está em `C:\Users\kluse\Agent-Skills\turing-agent-skill\research\vary-fixed.json` (config completo, com `productContext`/`rubric`/`reference` nos 3 cenários). Abaixo o mesmo conteúdo abreviado.

```json
{
  "format": "arena-config@1",
  "mode": "variation",
  "theme": "Triagem de tickets de suporte de um SaaS de faturamento",
  "stages": 3,
  "scenarios": [
    {"question":"O cliente diz: 'O boleto veio com vencimento de ontem…'. Qual time assume?",
     "productContext":"SaaS de faturamento; times: pagamentos, frontend, conta, outro.",
     "rubric":"- Identifica falha de cobrança/boleto\n- Escolhe o time pagamentos",
     "reference":"Time pagamentos: é falha de emissão de boleto (cobrança), não de interface.",
     "expected":"pagamentos","labelSet":["pagamentos","frontend","conta","outro"],"maxTokens":200},
    {"question":"… checkout em branco no Safari …","expected":"frontend","labelSet":["pagamentos","frontend","conta","outro"]},
    {"question":"… sem e-mail de redefinição de senha …","expected":"conta","labelSet":["pagamentos","frontend","conta","outro"]}
  ],
  "prompt": {"text":"Você é um classificador de tickets. Responda apenas com o nome do time: pagamentos, frontend, conta ou outro."},
  "models": {"datagen":"xiaomi/mimo-v2.6-pro",
             "judges":["google/gemini-3.8-flash","meta/muse-spark-1.3"],
             "reference":"z-ai/glm-5.3-flash","contestant":"xiaomi/mimo-v2.6-pro"},
  "variation": {"optimize": false, "manualVariants": [
      {"label":"A — rótulo puro","systemPrompt":"Você é um classificador de tickets. Responda apenas com o nome do time: …"},
      {"label":"B — rótulo + regra de desempate","systemPrompt":"… Em dúvida entre pagamentos e frontend, escolha pelo que está QUEBRADO: valor/cobrança -> pagamentos; tela -> frontend. …"}
  ]},
  "finalists": 0, "duels": false,
  "judging": {"reference": true, "passes": 1},
  "limits": {"maxOutputTokens": 300}
}
```

Comandos (pré-voo sem custo e run):

```powershell
# 0) sem custo: valida e estima
node dist/cli/index.js config validate research\vary-fixed.json
node dist/cli/index.js estimate -c research\vary-fixed.json

# 1) pré-voo completo (mesmas flags da run; não gasta)
node dist/cli/index.js vary --config research\vary-fixed.json --budget 1 --dry-run --json

# 2) run paga (NÃO rodei nesta inspeção)
node dist/cli/index.js vary --config research\vary-fixed.json --budget 1 --json
#    ou progresso: --output-format ndjson / --idempotency-key variacao-1 / --detach
```

Saída real do `--dry-run` (data-dir vazio, sem key — exit 0, nada gasto), recortada:

```json
{"ok":true,"command":"variation.dry-run","data":{
  "dryRun":true,
  "estimate":{"point":0.3914,"low":0.2936,"high":0.3914,
    "byRole":{"datagen":0,"gabarito":0.0034,"competitor":0.0364,"judge":0.3517,"duel":0,"rewriter":0,"agent":0},
    "perIteration":0.3914,
    "assumptions":{"stages":3,"repeats":1,"iterations":1,"contestants":3,"judges":2,
                   "datagenBatches":0,"duelPairs":0,"reevalStages":0}},
  "requires":[{"code":"auth.key_missing","what":"key"},{"code":"credit.insufficient","what":"credit"}],
  "checks":{"catalog":{"source":"network","scope":"public","models":466},"key":"missing",
            "lock":"free","daily":{"capUsd":20,"spentUsd":0,"remainingUsd":20}}}}
```

`contestants: 3` = `original` + `m0` + `m1`; `datagenBatches: 0` porque o seed cobre os 3 cenários; `rewriter: 0` porque `optimize:false`.

**Como ler a saída da run** (`vary`):
- `runs winner <runId> --json` → vencedor; com `duels:false`, `ruler:"judge-score"` e desempate cego.
- `runs show <runId> --json` → `run.scoreboard`, `run.judgeScoreByContestant`, `run.stages[].referenceJudge.verdictByContestant`, `run.completeness.vsControl` (Δ por variante vs `original`), `run.costByContestant`.
- O payload do `vary --json` (não é o record inteiro) é: `{runId, status, totalCostUsd, costLedger, budgetExhausted, stoppedReason, stoppedAtPhase, standings, judgeScoreByContestant, competitorOutcomeCounts, truncation*, failureCountByRole, inconclusiveReasons}` (`cli/commands/run.js:721-753`).

### 4.2 `jev run` — avaliação de decisão com casos fixos

`jev-config@1` com casos **inline** (ou `cases: {"path":"casos.jsonl"}` relativo ao config). Modo `eval` exige **1 competidor** (1 spec × 1 modelo de decisão) e liga `fit` (calibração) por default.

```powershell
node dist/cli/index.js jev example --kind triagem --mode eval -o research\jev-example-eval.json
node dist/cli/index.js jev validate research\jev-example-eval.json      # -> "OK (jev-config) — 0 aviso(s)/nota(s)."
node dist/cli/index.js jev run -c research\jev-example-eval.json --dry-run --budget 0.05 --json
# run paga (NÃO rodei):
node dist/cli/index.js jev run -c research\jev-example-eval.json --budget 0.05 --json
node dist/cli/index.js jev report <runId> --markdown relatorio.md
```

Saída real do `--dry-run` (exit 0):

```json
{"ok":true,"command":"jev.run.dry-run","data":{
 "dryRun":true,"mode":"eval","cases":40,"splits":{"train":28,"calib":12,"holdout":0},
 "contestants":[{"id":"d:original@typesafe/jev-1.13","kind":"decision","modelId":"typesafe/jev-1.13"}],
 "repeats":1,
 "estimate":{"requests":40,"tokensIn":25165,"usd":0.00105693,"usdLow":0.000845544,
             "usdHigh":0.001585395,"reserveUsd":0.001268862,"detectableDeltaPp":5.9,
             "byKind":{"decision":0.00105693,"llm":0,"rewriter":0},"unknownPriceModelIds":[]},
 "lint":[],"wouldRefuse":[],"requires":[],
 "checks":{"decisionCatalog":48,"key":"present"}}}
```

Campos da saída da run (`summarizeJevRun`, `engine/jev/report.js:91-137`), que é o `data` do `jev run --json`: `runId`, `kind`, `mode`, `status`, `theme`, `stoppedReason`, `budgetExhausted`, `inconclusive`, `cases`, `incompleteCases`, `questions`, `resolvedModels`, `contestants[] {id,label,kind,modelId,accuracy,macroF1,brierScore,brierWorstCase,ece,coverageAtAuto,precisionAtAuto,wrongAuto,p50Ms,p95Ms,costPer1kDecisions,costExact,flipRate,nScored,nNoScore,calibrated?}`, `comparisons[] {id,vs,metric,meanDiffPp,ci95Pp,pValue,accuracyDiffPp,mcnemarP}`, `cascade?`, `warnings`, `totalCostUsd`, `pendingUsd`, `budgetUsd`, `next`.

Para escolher o que medir, `jev-config@1` aceita: `mode` (`eval|compare|train`), `variants` (compare), `models.decision/llm`, `repeats` (1–5), `bands`, `scoreTolerance`, `fit`, `split {holdoutRatio, calibrationRatio, seed, stratifyBy}`, `compare.primary`, `budgetUsd`. `mode:train` gera as próprias variantes (operadores v1: `add_examples` determinístico + `add_not_for`, `describe_option`, `literalize` com `rewriterModelId`), com gate: `pAdjusted ≤ 0,05` **e** ganho ≥ `minGainPp` (default 1) **e** queda de acurácia ≤ `maxAccuracyDropPp` (default 2) **e** snapshot do modelo inalterado.

### 4.3 `compare` (se o que se quer avaliar são modelos, não prompts)

Config com `models.competitors` (≥2, ids distintos) ou `competitorConfigs` (2–12 triplas modelo/temperatura/reasoning); `repeats` 1–3 para instabilidade; `runs winner` usa `standings` se houver finais.

---

## 5. Onde os resultados ficam gravados

### 5.1 Layout no disco

```
<data-dir>/                      (default: ~/.prompt-builder; 0700)
├── runs/<runId>.json            record de UMA run (0600, escrita atômica durável)
├── runs/_index.jsonl            uma linha por run: {mtimeMs, size, summary:{id,status,mode,theme,stages,contestants,competitors,totalCostUsd,startedAt,finishedAt,sessionId,iteration}}
├── sessions/<sessionId>.json    record da sessão de treino
├── sessions/_index.jsonl        {mtimeMs,size,summary:{id,status,theme,iterationsPlanned,iterationsDone,totalCostUsd,startedAt,finishedAt}}
├── jev-runs/<runId>.json        run JEV (format "jev-run@1")
├── jev-sessions/<sessionId>.json  sessão de treino JEV ("jev-session@1")
├── reports/<sessionId>.html     quando `sessions report --annotate` sem --html
├── library/<profile>/*.json     dataset curado estável
├── handoffs.jsonl               trilha de auditoria do `sessions winner --apply` (schema "handoff-audit@1")
├── limits.json                  teto diário da máquina
├── cost-samples.jsonl           amostras reais de custo (calibração da faixa do estimate)
├── ledger/  locks/  idempotency/  cache/
└── key                          arquivo da key (0600)
```

`runIds` da sessão = **uma run por iteração + a run de holdout**; as runs de re-avaliação limpa ficam em `reevalRunIds` (e em `gate.reeval.runId`), de propósito (`trainer.js:516-517`).

### 5.2 Schema do run (chaves reais de um record desta máquina)

`id, status, config, mode, contestants[], stages[], scoreboard{}, costByContestant{}, totalCostUsd, competitorOutcomeCounts{}, truncationRate, truncationCounts{}, verdictAggregation, startedAt, sessionId, iteration, budgetUsd, modelLifecycle{}, piiReport{}, languageWarnings[], costByRole{}, costAccuracy{}, costLedger{}, callLog[], finishSignalsByRole{}, judgeScoreByContestant{}, completeness{}, itemSaturation{}, fairnessWarnings[], judgeDiagnostics{}, failureCountByRole{}, verdictIntegrity{}, standings[], finalists[], finishedAt` — `standings`/`finalists` existem **só quando as finais rodam** (`duels !== false` e `finalists > 0`); a run inspecionada (sem finais) não tem essas chaves.

- `contestants[i]` = `{id, label, modelId, systemPrompt, techniqueId?, isOriginal?, promptFragment?, parentContestantId?, runner?}` — ids: `original`, `carry`, `v0..vK`, `m0..`, `holdout-control`, `holdout-champion`.
- `stages[i]` = `{index, responses[{contestantId, text, status, tokensIn/Out, latencyMs, cost, …}], spec{question, productContext, rubric?, reference?, expected?, labelSet?, maxTokens, origin, …}, gabaritoCall?, referenceJudge{verdictByContestant, explanationByContestant, verdictSourceByContestant, verdictErrorByContestant, judgeModelId}, judge{rankedContestantIds, acceptableByContestant, verdictByContestant, judges[], rawJudgeText, …}, duels?{placementByContestant, order, points?, winRate?, duels, failedDuels?, topK}, security?, incomplete?, startedAt, finishedAt}`.
- `standings[i]` = `{id, label, isControl, wins, ties, losses, winRate, points?}` — ordenado por `winRate` desc → `wins` desc → `judgeScore` desc → sorteio cego semeado (`sortStandings`).

### 5.3 Schema da sessão (chaves reais)

`id, status, config, runIds[], bestPromptByIteration[], totalCostUsd, startedAt, budgetUsd, failureCountByRole, costByRole, costAccuracy, costLedger, pinnedStages[], paretoMetrics{mode,n,frontSize,nonDominatedPairFraction}, convergedAtIteration?, convergenceReason?, holdout?, significance, pairing?, holdoutSkipped?, holdoutSkipReason?, championDeclaration{}, judgeDrift?, reevalRunIds?[], pool?[], finishedAt, stoppedReason?, stoppedAtPhase?, stoppedAtIteration?, budgetExhausted?, error?`

`bestPromptByIteration[i]` = `{iteration, runId, winnerContestantId, systemPrompt, score, medals[], golds, silvers, bronzes, gate?}` — `systemPrompt` é o **fragmento** no multi-prompt, nunca o composto.

### 5.4 Como extrair por script (sem depender do CLI)

PowerShell (lê o record direto):

```powershell
$dir = Join-Path $env:USERPROFILE '.prompt-builder'
$run = Get-Content (Join-Path $dir 'runs\<RUN_ID>.json') -Raw | ConvertFrom-Json
$run.contestants | ForEach-Object {
  [pscustomobject]@{
    id = $_.id; label = $_.label; tecnica = $_.techniqueId
    judgeScore = $run.judgeScoreByContestant.($_.id)
    scoreboard = $run.scoreboard.($_.id)
  }
} | Sort-Object judgeScore -Descending | Format-Table -AutoSize

# vereditos por etapa de um contestant (0/0.5/1 -> nao/parcial/resolve)
$run.stages | ForEach-Object { $_.referenceJudge.verdictByContestant.v0 } | Group-Object | Select-Object Name,Count
```

Node (sessão + runs + gate, o que o relatório usa):

```js
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
const dir = path.join(os.homedir(), '.prompt-builder');
const session = JSON.parse(fs.readFileSync(path.join(dir, 'sessions', process.argv[2] + '.json'), 'utf8'));
for (const it of session.bestPromptByIteration) {
  const run = JSON.parse(fs.readFileSync(path.join(dir, 'runs', it.runId + '.json'), 'utf8'));
  const g = it.gate ?? {};
  console.log(`it=${it.iteration + 1} run=${it.runId} campeao=${it.winnerContestantId}`);
  console.log(`  judgeScore por variante: ${JSON.stringify(run.judgeScoreByContestant)}`);
  console.log(`  gate: Δ=${g.gainPp}pp corrigido=${g.gainCorrectedPp}pp minGain=${g.minGain} pAdj=${g.test?.pAdjusted} K=${g.test?.k} heldBy=${g.heldBy} decisao=${g.decision}`);
  if (g.reeval) console.log(`  reeval: Δ=${g.reeval.gainPp}pp confirmada=${g.reeval.confirmed} n=${g.reeval.size}`);
}
console.log('holdout:', session.holdout, 'significância:', session.significance);
console.log('convergiu em:', session.convergedAtIteration, session.convergenceReason, '| skip:', session.holdoutSkipReason);
```

O mesmo via CLI (sem parse manual): `runs winner <id> --json`, `sessions winner <id> --json`, `sessions show <id> --json` (`{session, confirmation, recommendation}`), `sessions report <id> --json` (`{report}`), `runs show <id> --json` (`{run, completeness, repetition, judgeDiagnostics, judgeContractAudit, …}`), `runs export <id> -o run.json` (`prompt-builder-run@1`: `{format, exportedAt, record, stages, contestants, judge{judgeModelIds, verdictsPorEtapa[]}, audit}`).

**Armadilha de leitura:** `judgeScoreByContestant` do record é a média de **run inteira**; para o Δ do gate use `gate.pairing.{controlMeanPp,championMeanPp,meanDiffPp,n,nEfetivo}` (pares completos) ou `completeness.vsControl`. `score`/`medals` da linhagem são placar de UI — não são a decisão.

---

## 6. Limites: orçamento, key, juiz e gateway

### 6.1 `--budget` × número de chamadas

1. **Pré-voo** (`cli/preflight.js:235-249`): compara `estimate.high` (faixa calibrada) com o `--budget`.
   - `--budget < estimate.low` e sem `--force` → exit 2 `usage.budget_below_estimate` (`details: {budgetUsd, estimateLowUsd, estimateHighUsd, requiredFlags}`);
   - `estimate.low ≤ --budget < estimate.high` e sem `--yes` (fora de TTY) → exit 2 `usage.confirmation_required`;
   - `--budget ≥ estimate.high` → segue.
   - Sem `--budget` fora de TTY → recusa `usage.budget_required` (exit **2**). No `--dry-run` ela sai em `wouldRefuse` e o próprio dry-run **termina com exit 2** (`run.js:1080-1091` lança a primeira recusa com o exit dela); na execução real ela é lançada antes de qualquer chamada.
2. **Runtime**: um `BudgetLedger` **raiz por sessão** (`trainer.js:572-602`), com reserva **antes** de cada chamada e reconciliação pelo `usage.cost`. Portas: uma por **iteração** (`if (i > 0 && !ledger.canAfford(estIter))` → `budgetExhausted`, `stoppedReason:"budget"`, `stoppedAtPhase:"competitors"`, exit **7**) e uma para o **holdout** (`estHoldout = estIter × holdoutStages/stages`). A reavaliação também pode abortar a sessão (`reevalRun.status === 'aborted'`).
3. **`estimate`**: `perIteration` = soma por papel (datagen em lotes, gabarito por cenário com referência, reescritor 1×/variante, competidores × cenários, juiz por (juiz × contestante × cenário) no pointwise, finais `C(k,2)×2×cenários`, reavaliação `n×2` + juiz). Depois `low/point/high = Σ total_papel × banda_papel`, com bandas da `CostCalibration` (amostras em `cost-samples.jsonl`; sem amostras, prior 0,75–1,0). Para o `train-example` (8 cenários, 3 iterações, 3 técnicas, 3 finalistas): `byRole` = `{datagen 0.0147, gabarito 0.0089, competitor 0.2152, judge 1.9850, duel 0.5322, rewriter 0.0229}`, `perIteration = 2.7789`, `assumptions = {stages 8, contestants 5, reevalStages 5, datagenBatches 2, duelPairs 3}`. Medido nesta máquina: **faixa prior 6,2352–8,3368** (data-dir vazio) e **faixa com amostras 0,159–4,865** (data-dir real) — o `--budget` é comparado com a faixa **do data-dir em uso**.
4. **Call caps**: `maxPricePerMTok` (USD por **milhão**) vira `provider.max_price` e o pré-voo recusa se o teto ficar abaixo do preço do modelo (`config.price_cap_below_model`). Teto diário da máquina (`limits.json`, default US$ 20/dia UTC) é somado entre processos (`control.daily_cap_reached`).
5. **`--force`/`--yes`**: `--force` ignora "abaixo do piso"; fora de TTY ainda exige `--yes`; nunca os use sem decisão humana.
6. **Idempotência**: repetir a mesma `--idempotency-key` **anexa** à execução dona (não paga de novo); config diferente com a mesma key = `idempotency.conflict`; run concorrente da mesma config = `run.locked` (a menos de `--allow-concurrent`).

### 6.2 Sem key / key inválida (observado, não teórico)

| Situação | `--dry-run` | Execução real |
|---|---|---|
| Nenhuma key (`--key`, `$OPENROUTER_API_KEY`, `<data-dir>/key`) | **exit 0**, `ok:true`, `checks.key:"missing"`, `requires:[{code:"auth.key_missing"},{code:"credit.insufficient",details:{minUsd:…}}]` | exit **4** `auth.key_missing` (`details.searched`: `["--key","OPENROUTER_API_KEY","<data-dir>\\key"]`) |
| Key presente mas recusada (`GET /key` → 401/403) | **exit 4**, `ok:false`, `error.code:"auth.key_invalid"`, e o `error.details.dryRun/estimate` completo | exit **4** `auth.key_invalid` (idem) |
| `/key` inalcançável (rede) | `checks.key:"unchecked"`, `wouldRefuse` `network.key_check_failed` | exit **8** |
| Saldo < `estimate.low` | `wouldRefuse` `credit.insufficient` | exit **5** `credit.insufficient` (também no meio da run) |

O catálogo funciona **sem** key: `GET /models` é público (`scope:"public"`, observado `models:466`) e é cacheado 24 h; o `--dry-run` **não** precisa de key (o doc oficial diz isso e foi confirmado). O `key check` (e o pré-voo com key) usa `GET /key`, que é autenticado — `/models` aceitaria qualquer key.

### 6.3 `--judge-engine llm`

- Flag de `run.js:60` validada em `judgeEngineFlag` (`jev|llm`; outro valor = exit 2 sem gastar).
- Efeito: `judgeEngine:"llm"` no `RunConfig` → `orchestrator.js:591-602` usa `judgeStageReference`/`judgeStage` (painel) em vez de `judgeStageReferenceJev`/`judgeStageListwiseJev`.
- Equivalente por arquivo: `"judging": {"engine": "llm"}` (default `jev`; `engine` é gravado no `RunConfig`, então `runs reproduce` o preserva).
- Continua havendo painel de juízes (≥1) e a regra juiz≠competidor. `judgeCascade` (2 baratos + 1 forte) só vale nesse caminho.

### 6.4 Apontar `OPENROUTER_BASE_URL` para um gateway local

Sim — é suportado e é a única variável necessária para trocar a base. `gatewayConfigFromEnv` (`gatewayEnv.js:87-125`) lê, com barra final removida:

| Variável | Efeito |
|---|---|
| `OPENROUTER_BASE_URL` | `baseUrl` (default `https://openrouter.ai/api/v1`) |
| `OPENROUTER_DECISIONS_URL` | `decisionsUrl` (senão derivada: `…/v1` → `…/alpha/decisions`; outra base → `<base>/alpha/decisions`) |
| `OPENROUTER_APP_URL` / `OPENROUTER_APP_TITLE` | headers `HTTP-Referer` / `X-Title` |
| `PROMPT_BUILDER_NO_ATTRIBUTION=on` | remove os dois headers |
| `OPENROUTER_MAX_CONCURRENCY` | teto do limitador AIMD (default 32) |
| `OPENROUTER_STREAM_TRANSPORT=0` | desliga streaming (default de runtime: streaming ligado) |
| `OPENROUTER_ROLE_TIMEOUTS` | `papel=inatividade/total` em segundos, ex. `judge=60/120,competitor=90/600` |
| `OPENROUTER_META_TIMEOUT_MS` | teto de `/models`, `/key`, `/generation` (default 20 s) |
| `OPENROUTER_AUDITABLE` / `OPENROUTER_AUDITABLE_PROVIDERS` | modo auditável (papéis/ordem de provedor) |

Rotas que o gateway chama e o que ele espera:

| Rota | Método | Corpo / resposta esperada |
|---|---|---|
| `<base>/chat/completions` | POST | corpo OpenAI-compatible (`model`, `messages`, `max_tokens`, `temperature` quando o modelo aceita, `response_format` opcional, `reasoning`/`provider` opcionais). Resposta `{choices:[{message:{content}, finish_reason, native_finish_reason}], usage:{prompt_tokens, completion_tokens, cost?, …}, id?, provider?}`; streaming SSE quando `streamTransport` ligado |
| `<base>/models` | GET | `{data:[{id, name?, pricing:{prompt, completion, …}, context_length?, supported_parameters?, reasoning?, architecture:{input_modalities?, output_modalities?}}]}` — `id` é o único campo obrigatório; sem `pricing` = preço desconhecido (comportamento conservador) |
| `<base>/models?output_modalities=decisions` | GET | mesmo shape; entram os que declaram saída `decisions` (ou sem `architecture`) — usado por `listDecisionModels` |
| `<base>/key` | GET | autenticado, `{data:{label?, usage?, limit?, limit_remaining?, is_free_tier?, limit_reset?, usage_daily?}}`; 401/403 = key recusada |
| `<base>/generation?id=<genId>` | GET | `{data:{total_cost|cost, tokens_prompt?, tokens_completion?, provider_name?, upstream_id?, service_tier?, cancelled?, generation_time?, latency?, is_byok?, upstream_inference_cost?}}` — conciliação de custo pendente e proveniência |
| `<base>/alpha/decisions` (`OPENROUTER_DECISIONS_URL`) | POST | corpo `{model, state, questions, session_id?}`; resposta `{answers, usage:{input_tokens, output_tokens, cost}, model?, id?, provider?}`; headers `x-generation-id`/`x-provider-name` quando existirem |

O gateway manda `Authorization: Bearer <key>` em **todas** elas; um gateway local que aceite qualquer token funciona, mas `GET /key` precisa responder 200 (senão o pré-voo recusa com exit 4). O `doctor` e o `models list` também usam essas rotas.

---

## 7. Armadilhas verificadas

1. **`train` com 8 cenários não tem holdout.** `MIN_SCENARIOS_FOR_HOLDOUT = 20`; com o `config example` (8) o resultado sai `holdoutSkipped:true`, `holdoutSkipReason:"min-scenarios"` e **sem** a palavra "validado". Para holdout: `stages ≥ 20` (20 ⇒ 10 treino / 10 holdout).
2. **O gate promove com 5 cenários, mas é frágil.** `n=5` ⇒ `2^-5 = 0,031` e **zero** folga de empate (`level:"fragile"`); `n=8` ⇒ folga 3; recomendado `8`.
3. **`minGain` default não é 1 ponto.** É `max(1; 50/n)` — com 8 cenários, **6,25 p.p.**; com 20, 2,5 p.p.
4. **A re-avaliação limpa não usa o `minGain`.** Confirma com Δ > 0 (qualquer melhora estrita) no minibatch; quem segura por margem é o gate da melhor de K.
5. **`reference` é obrigatório em `vary`/`train`** e não pode ser juiz nem o modelo sob teste (exit 3). No `compare` ele cai no 1º juiz com aviso de viés.
6. **`fewshot` sem demo real decai** (não inventa exemplo) e a pergunta usada como demo sai da seleção (`leave-demos-out`).
7. **`training.patience` não existe no `arena-config@1`** — só em RunConfig cru (idem `temperature`, `budgetUsd`, `maxPricePerMTok`, `verbosityProbes`, `validateReferences`). Já `repeats` existe no arquivo mas só vale no `compare`; `training.halving` é aceito (aviso) e ignorado.
8. **`--dry-run` pode sair != 0**: com uma recusa real (ex.: key inválida) ele devolve exit 4 e `ok:false` com o envelope de erro, mas **com a estimativa completa** em `error.details.estimate`. Sem key (só `requires`) ele sai 0.
9. **O `estimate` depende do data-dir**: mesma config deu 6,24–8,34 (priors) e 0,16–4,87 (amostras reais) em diretórios diferentes. Compare orçamentos sempre no mesmo data-dir.
10. **`scoreboard`/`medals` não são a decisão**; em run com juiz de referência o bloco `judge` é sintetizado dos vereditos pointwise (sem custo extra).
11. **`vary` não tem gate**: `runs winner` de uma `vary` é só ranking (judge-score ou duelos) — não há "promovido", nem re-avaliação, nem holdout.
12. **JEV em área LGPD sensível fica indisponível** (fail-closed): o juiz JEV cai para o painel LLM (`jevFallback.reason:"lgpd"`) e o modo JEV recusa a run.
13. **`choice` no Jev**: `confidence` é **opaco** (≠ probabilidade) e só decide banda; ECE usa `pTop`, nunca `confidence`.
14. **Resposta fora do contrato conta errada no pior caso** (Brier 1, `pTrue 0`) — não é "sem nota"; é por isso que spec mal escrita derruba o placar.

---

## Apêndice A — comandos exatos usados (todos sem custo)

```powershell
$pb = 'C:\Users\kluse\Projects\prompt-builder'
cd $pb
node dist/cli/index.js config example --mode train -o C:\Users\kluse\Agent-Skills\turing-agent-skill\research\train-example.json
node dist/cli/index.js config validate C:\Users\kluse\Agent-Skills\turing-agent-skill\research\train-example.json
node dist/cli/index.js techniques --json
node dist/cli/index.js estimate -c C:\Users\kluse\Agent-Skills\turing-agent-skill\research\train-example.json --json
node dist/cli/index.js train --config ...\train-example.json --budget 10 --dry-run --json     # --data-dir tmp p/ simular sem key
node dist/cli/index.js vary  --config ...\vary-fixed.json   --budget 1  --dry-run --json
node dist/cli/index.js jev example --kind triagem --mode eval -o ...\jev-example-eval.json
node dist/cli/index.js jev validate ...\jev-example-eval.json
node dist/cli/index.js jev run -c ...\jev-example-eval.json --dry-run --budget 0.05 --json
node dist/cli/index.js sessions report <sessionId> --json
node dist/cli/index.js runs winner <runId> --json
node dist/cli/index.js runs list --json
node dist/cli/index.js docs --list ; node dist/cli/index.js docs train
```

Saídas reais de conferência:

```
$ config validate ...\train-example.json
válido — treino · 3 iterações · 8 cenários · 3 técnicas · 2 juízes      (exit 0)

$ jev validate ...\jev-example-eval.json
OK (jev-config) — 0 aviso(s)/nota(s).                                  (exit 0)

$ runs list --json
ok=true total=77  runs[0] = {id,status:"inconclusive",mode:"variation",theme,stages:2,
                             contestants:2,competitors:2,totalCostUsd:0,startedAt,finishedAt}
```

Observações de execução: `--dry-run` de `vary`/`train` **exige** `--budget` fora de TTY (é agente/CI); `estimate` funciona sem key; a key gravada nesta máquina está **inválida** (`auth.key_invalid`), o que serviu de evidência do §6.2.

## Apêndice B — trechos de código citados (arquivo:linhas)

- `dist/arenaConfig.js:51-213` — tradução completa `arena-config@1` → `RunConfig` (defaults `stages 5 / TRAINING_DEFAULT_STAGES 10`, `iterations 3`, `finalists 3`, `maxOutputTokens 500`, `concurrency 8`).
- `dist/runConfigSchema.js:420-450` — `trainingObj`: `iterations` 2–10, `minGain` 0–100, `holdoutRatio` 0–0.5, `patience` 1–5, `reflection`, `paretoPool` 0–8, `minCuratedItems`.
- `dist/trainer.js:431-507` — `variationConfigFrom` (whitelist que atravessa iterações; `budgetUsd` **não** é copiado de propósito).
- `dist/trainer.js:67-88` — `buildRankEntries` (desempate por tamanho só com contrato verde).
- `dist/trainer.js:992-1075` — gate + reavaliação + linhagem.
- `dist/trainer.js:1296-1467` — `finalizeHoldout`.
- `dist/engine/trainingPolicy.js:33-105` — paciência, K por iteração, minibatch, aceitação estrita.
- `dist/engine/bestOfK.js:55-84, 234-321` — α, `minGain`, max-T, winner's curse.
- `dist/rank.js:20-48, 164-315` — judge-score, ordenação, gate de 3 condições.
- `dist/holdout.js:18-86, 188-217` — piso 10, split, textos de confirmação.
- `dist/variator.js:26-35, 138-154, 282-410` — reescritor, payload v2, contestants.
- `dist/techniques.js:257-428` — as 19 técnicas.
- `dist/engine/jev/wire.js:145-188, 310-405` — fio de perguntas, corpo, validação.
- `dist/engine/jev/dist.js:35-186` — distribuição, previsto, `pTop`, `pTrue`.
- `dist/engine/jev/scoring.js:118-168, 330-423` — `scoreDist`, métricas, inválida no pior caso.
- `dist/engine/jev/runner.js:277-315` — célula de decisão.
- `dist/jevJudge.js:48-246, 375-457` — spec do juiz JEV, célula, cascata.
- `dist/openrouter.js:1594-1597, 2567-2700, 3202-3240` — decisionsUrl, `decide`, `validateKey`.
- `dist/gatewayEnv.js:87-125` — variáveis de ambiente.
- `dist/storage.js:27-115` — `runs/`, `sessions/`, ids validados.
- `dist/jev/store.js:16-93` — `jev-runs/`, `jev-sessions/`, órfãs.
- `dist/engine/sessionReport.js:202-475` — `buildSessionReport`.
