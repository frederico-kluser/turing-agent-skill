# Arquitetura da Agent Skill e Fluxo Multi-Agent — extração fiel da Seção 5

**Fonte**: `Skill Multiagente de Escrita Humana.md` (1.087.698 bytes, 758 linhas, PT-BR), Seção 5 — linhas **286–467**: *"Arquitetura da Agent Skill e Fluxo Multi-Agent (Padrão agentskills.io + Subagents)"*.
**Escopo desta extração**: componentes, papéis e contratos; estrutura de diretórios portável; frontmatter; integração MCP opcional; protótipo do linter determinístico; fluxos, pontos de decisão e critérios de parada; riscos e anti-padrões.
**Método**: leitura integral da Seção 5, mais as seções 2, 3, 4 e 6 na medida em que fixam limiares e contratos citados pela Seção 5. O diagrama da arquitetura (imagem embutida em base64, `image4`) foi decodificado e é reproduzido em `img/image4.png`.

## Legenda de fidelidade

| Marca | Significado |
| :-- | :-- |
| **[M]** | Explícito no material, com referência de linha (`L###`). |
| **[C]** | **Completado**: o material não fixa o ponto; a decisão é declarada e justificada aqui. |
| **[!]** | Inconsistência interna do material, registrada sem correção silenciosa. |

**Achado central desta extração**: a Seção 5 **não contém código**. O "Protótipo Validado do Linter Determinístico PT-BR" (L446–466) traz apenas uma **tabela de métricas medidas** em três amostras e a descrição textual do que o script faz. O código Python completo apresentado na §5 abaixo foi portanto **construído a partir da especificação** e validado por testes (`selftest.py`, cinco execuções). O que é do material e o que foi completado está marcado linha a linha.

---

## 1. Visão de conjunto: quatro primitivas ortogonais e seis estágios

### 1.1 As quatro camadas [M L288–300]

| Primitiva | O que é | Onde roda | Papel na arquitetura |
| :-- | :-- | :-- | :-- |
| **Agent Skill (`SKILL.md`)** | Diretório versionável de conhecimento procedimental portátil, carregado sob demanda por *progressive disclosure* em 3 níveis | Contexto da sessão | Muda **como** o agente executa o trabalho |
| **Subagent** (`.claude/agents/*.md` ou worker equivalente) | Janela de contexto isolada, *system prompt* dedicado, ferramentas restritas e modelo configurável | Contexto separado | Muda **onde** o trabalho acontece; devolve só o diagnóstico condensado, sem poluir o histórico principal |
| **Scripts determinísticos (`scripts/`)** | Shell/Python para tudo que não admite variação probabilística: contagem de palavras, CV, 33 pares ortográficos, regex de clichês | Local, *sandboxed* | Injeta no contexto apenas a saída estruturada |
| **Hooks de ciclo de vida** (`PostToolUse`, `SubagentStop`, `Stop`) | *Enforcement* determinístico em runtime; script retorna **código de saída 2**, bloqueia a finalização e devolve o diagnóstico | Runtime do cliente | Garante regra inviolável (ex.: banda de ±10%) |

### 1.2 O fluxo em seis estágios [M, diagrama `img/image4.png`]

```
Pedido do Usuário (Tema, Tamanho, Registro)
  → 1. Orquestrador e Planejador  (SKILL.md · Orçamento e Rota)
  → 2. Redator Base               (Rascunho Estruturado y0)
  → 3. Linter Python Determinístico (Métricas, Clichês e Extensão)
  → 4. Auditoria Paralela — Contextos Isolados
        ├ Auditor Retórico e de Slop
        ├ Auditor de Naturalidade PT-BR
        └ Calibrador de Registro e Ortografia
  → 5. Editor Cirúrgico In-Place  (Reescrita Localizada por Trecho → y1)
  → 6. Portão de Fidelidade e Tamanho (Entailment Semântico + Re-check)
  → Texto Humanizado Final
```

![Arquitetura em seis estágios, com preservação da versão íntegra e rollback seguro](img/image4.png)

O diagrama anota duas realimentações pontilhadas: **"Preserva Versão Íntegra"** (o texto original sobrevive ao ciclo de auditoria) e **"Rollback Seguro"** (o portão devolve o trecho íntegro em vez de aceitar a edição). O desenho é **orquestração plana de um nível** [M L342]: `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`.

### 1.3 Contrato econômico que justifica a topologia [M L336–355]

| Topologia | Tokens por requisição | Latência modelada | Mult. vs. baseline |
| :-- | --: | --: | --: |
| A. Prompt único (baseline, 1 chamada frontier) | 3.150 | 4,50 s | 1,0× |
| B. Via Rápida — modo short (3 chamadas + linter) | 4.640 | 4,55 s | 1,5× |
| **C. Híbrida paralela — medium (7 chamadas + linter)** | **13.750** | **12,98 s** | **4,4×** |
| D. Cadeia sequencial de 6 agentes (todos frontier) | 19.500 | 27,00 s | 6,2× |

Ganho da híbrida sobre a sequencial: **−51,9% de latência** e **−29,5% de tokens**. Âncoras externas citadas: agente individual ≈ 4× mais tokens que um chat; multi-agent ≈ **15×**; a híbrida fica em 4,4×, "muito distante do teto de 15× de arquiteturas multi-agent irrestritas". A sobrecarga de coordenação degrada desempenho em **39%–70%** quando a tarefa fragmenta raciocínio com menos de 10–15 ferramentas num único domínio [M L338]. Um subagent genérico pode carregar toda a hierarquia de `CLAUDE.md` na partida — **>111 mil tokens** antes da primeira chamada de ferramenta [M L340]. Os números de tokens/latência são **projeção arquitetural modelada**, não benchmark de laboratório [M L345].

---

## 2. Camadas: entrada, saída, contrato, poderes e falha

### 2.1 Regra-mãe: separação estrita entre leitura e escrita [M L313–321]

Subagents **leem, analisam e sinalizam**; apenas **um único componente central altera o texto**. Quando vários subagents editam o mesmo rascunho, em sequência ou em paralelo, "proliferam conflitos de voz, perda de coesão e *over-editing*". Evidência empírica: Prajapati & Mohite (jul/2026, *"Two Calls Beat Five Agents"*) — pipeline de cinco agentes em Qwen2.5-7B-Instruct; a exigência de **JSON rígido entre papéis** foi o principal fator de falha, com recuperação de **37 pontos percentuais** ao migrar para **texto estruturado simples**; auto-refinamento em duas chamadas superou os cinco papéis em matemática (**+4,2%**) com **7,4× menos tokens**. Consequência de projeto: os subagents devolvem **blocos compactos de trechos rotulados (*labeled spans*)** em formato enxuto — Markdown estruturado leve **ou** JSON mínimo validado — contendo apenas **trecho exato, categoria, severidade e sugestão curta**.

### 2.2 Tabela mestra das oito camadas [M L325–332]

| # | Componente | Entrada | Saída (contrato) | Pode | Não pode | Falha / limite |
| :-: | :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | **Orquestrador + Planejador** (`SKILL.md`) | Prompt do usuário + parâmetros (`length`, `register`, `voice_sample`) | Plano de tópicos, lista de fatos/números âncora, orçamento de palavras por seção | Ler `references/`, invocar `scripts/` e subagents | — | Máx. **1 turno** de planejamento; aciona **Via Rápida** se `length=short` |
| 2 | **Redator Base** (passo do orquestrador ou worker) | Plano + fatos âncora + `references/ptbr-tells.md` + amostra do usuário | **Rascunho y0**, evitando proativamente clichês desde a geração | Gerar rascunho | Sem escrita externa | **1 passada** (ou seção por seção com *claim ledger* no modo long) |
| 3 | **Linter Determinístico PT-BR** (`scripts/ptbr_linter.py`) | y0 + modo (short/medium/long) + registro (R0–R3) | **Relatório JSON**: palavras e delta vs. meta, CV, Burstiness *B*, MATTR, pontuação/100p, ocorrências Tiers 1–3, gerúndios em cadeia, travessões, negrito/bullets | Executar local, *sandboxed*, 0 tokens de LLM | Julgar semântica, reescrever, opinar sobre estilo | Execução determinística rápida, **sem estado** |
| 4 | **Subagent 1 — Auditor Retórico e de *Slop*** (`slop-auditor.md`) | y0 + resumo do linter | Trechos rotulados: *staging* (Grupo A), paralelismo negativo, falsos espectros, conclusões genéricas, redundância semântica, exposição vazia, alegação sem fonte | Ler `references/ptbr-tells.md`; **votar "manter"** se a remoção achatar a frase | **Edit / Write** | `maxTurns: 2`; **máx. 12** apontamentos priorizados |
| 5 | **Subagent 2 — Auditor de Naturalidade PT-BR** (`ptbr-naturalness.md`) | y0 | Trechos com decalques do inglês (*endereçar*, *é sobre*, passiva anglófona), falsas elegâncias (*possuir*, *encontrar-se*, *o qual*), nominalizações pesadas, gerúndio decorativo, ordem SVO mecânica | Somente leitura de `references/ptbr-tells.md` | Edit / Write | `maxTurns: 2`; **instruções redigidas integralmente em PT-BR nativo** para evitar viés de raciocínio em inglês (lição do MELT) |
| 6 | **Subagent 3 — Calibrador de Registro e Ortografia** (`register-calibrator.md`) | y0 + `register` + `length` | Ajustes de traços graduais (*ter* existencial, próclise, contrações), ponto final conforme extensão, vírgulas opcionais, relaxamento de acentos **só fora da zona de bloqueio** | Ler `references/register-matrix.md` + lista dos 33 pares | Edit / Write | `maxTurns: 2`; **veto estrito** a traços descontínuos e a perda de `~`, `ç` ou pares mínimos |
| 7 | **Editor Cirúrgico *In-Place*** (passo do orquestrador) | y0 + fatos âncora + lista consolidada **sem conflito** (descarta sobreposições com **IoU ≥ 0,5**) | **Versão y1** preservando integralmente os trechos limpos | Escrever y1 | Reescrever trecho sem flag | **Só executa com ≥1 flag de severidade alta/média**; teto rígido de **1 a 2 ciclos** |
| 8 | **Portão de Fidelidade e Tamanho** (`ptbr_linter.py --verify` + NLI) | y0 (e fatos âncora) vs. y1 | 3 portões: (1) não-degradação métrica + contagem ±10%; (2) NLI bidirecional; (3) "o que ainda parece IA?" | Re-executar linter, rodar NLI local (mDeBERTa-v3-xnli) ou auditor rápido *cross-family* | Editar o texto | **Rollback automático** ao trecho íntegro de y0 se a fidelidade factual falhar |

### 2.3 Tiers de modelo e permissões [M L325–332]

- **Frontier** (Sonnet / Opus / GPT-5.x): orquestrador, redator e editor — são os pontos que decidem e escrevem.
- **Rápido** (Haiku / Flash-tier): os três auditores — leitura e sinalização, com `disallowedTools: Edit, Write` e `maxTurns: 2`.
- **N/A**: o linter é Python puro (+ spaCy `pt_core_news_sm` opcional), sem LLM.
- O subagent 2 tem uma restrição de **idioma do prompt**, não de ferramenta: instruções em PT-BR nativo.

### 2.4 Como cada camada falha

| Camada | Modo de falha previsto no material | Mitigação explícita |
| :-- | :-- | :-- |
| Subagents inexistentes no cliente | Cliente sem suporte a subagents | **Degradação graciosa**: as mesmas três lentes rodam **linearmente** no `SKILL.md` [M L397–398] |
| Portão NLI | Ambiente leve sem PyTorch local | Recua para **conferência determinística de entidades** (números, R$, datas, nomes próprios, URLs) + revisão semântica rápida [M L382] |
| Portão de fidelidade | y1 omite fato ou inventa dado | **Rollback seguro** do trecho; nunca aceitar a edição que degrada [M L385] |
| Hook `Stop` | Regra inviolável violada na entrega | Script retorna **exit 2**, bloqueia finalização e devolve diagnóstico [M L299, L414] |
| Hook `Stop` em loop | Reentrada infinita do hook | Guarda **`stop_hook_active`** contra loops [M L414] |
| Editor | *Over-editing* de trecho correto | Edição mínima por trecho; rollback no portão; teto de 1–2 ciclos [M L369–371] |
| Auditor | Apontamento que achataria a prosa | O auditor **pode votar "manter"** [M L328] |
| Inicialização de subagent | Carregar hierarquia gigante de `CLAUDE.md` (>111k tokens) | Subagents customizados **isolam instruções** e omitem carregamentos desnecessários [M L340] |
| Linter (exceção, saída malformada, auditor mudo) | **[C]** o material não define | Tratar como **"lente ausente"**: repetir 1×; se persistir, seguir em modo linear e registrar `auditoria_parcial: true` no relatório; **falha de auditor nunca bloqueia a entrega** — só os portões 1–3 bloqueiam |

---

## 3. Contratos de saída dos subagents

### 3.1 Formato: *labeled spans*, não JSON rígido [M L317–321]

O material **não publica um JSON Schema**. Ele fixa quatro campos — **trecho exato, categoria, severidade, sugestão curta** — e recomenda **Markdown estruturado leve** ou **JSON mínimo validado**, porque a exigência de JSON rígido entre papéis foi o principal fator de falha do pipeline de cinco agentes (recuperação de 37 p.p. ao trocar por texto estruturado). O contrato abaixo é a **normalização [C]** desses campos, desenhada para ser validável sem parser frágil.

**Formato primário — Markdown de trechos rotulados** (1 linha por achado):

```markdown
## slop-auditor | medium | R1 | 7 achados (3 alta, 3 média, 1 baixa)
- [alta] "É importante notar que a governança é o alicerce" :: staging :: cortar o preâmbulo e afirmar direto :: L1
- [media] "não apenas tecnologia, mas pessoas" :: negative_parallelism :: virar afirmação simples :: L4
- [baixa] "garantindo lições aprendidas" :: decorative_gerund :: avaliar se há causa real :: L3
- [manter] "O time de dados apresenta o modelo" :: — :: remover achataria o concreto :: L2
```

Regras de forma [C]: uma linha por achado; `[severidade]` ∈ `{alta, media, baixa}`; `::` como separador; `[manter]` é voto legítimo do auditor; sem parágrafos de justificativa; sem reescrita do trecho inteiro (a sugestão é curta).

**Formato alternativo — JSON mínimo validado [C]** (envelope derivado dos campos do material):

```json
{
  "schema": "labeled-spans/1.0",
  "agent": "slop-auditor",
  "text_id": "y0-8f2c1a",
  "mode": "medium",
  "register": "R1",
  "verdict": "edit",
  "findings": [
    {
      "id": "F1",
      "span": "É importante notar que a governança é o alicerce",
      "category": "staging",
      "severity": "alta",
      "suggestion": "cortar o preâmbulo e afirmar direto",
      "line": 1
    }
  ],
  "truncated": false
}
```

Campos além dos quatro do material (`id`, `line`, `schema`, `text_id`, `verdict`, `truncated`) existem para deduplicação por IoU, rastreio e detecção de truncamento — **[C]**, não são exigidos pela fonte.

### 3.2 Severidade e efeito operacional [M L331, C]

| Severidade | Efeito | Exemplos |
| :-- | :-- | :-- |
| `alta` | **Habilita o Editor**; entra na lista consolidada | *staging* claro, clichê Tier 1, conclusão genérica, decalque forte, perda de `~`/`ç`, par mínimo violado, número/data alterado |
| `media` | **Também habilita o Editor** (≥1 alta/média é a condição de execução) | cluster Tier 2, gerúndio em cadeia, paralelismo negativo isolado, travessão duplo, nominalização pesada |
| `baixa` | Informativo; não obriga edição | intensificador vago, variação elegante, um gerúndio isolado, censo de pares mínimos |

Limite duro: **no máximo 12 apontamentos priorizados** por subagent [M L328]; o excedente é truncado com `truncated: true`, priorizando `alta` → `media` → `baixa`.

### 3.3 Vocabulário de categorias por lente [M L328–330, C para os códigos]

| Lente | Categorias canônicas |
| :-- | :-- |
| `slop-auditor` | `staging`, `negative_parallelism`, `false_spectrum`, `generic_conclusion`, `semantic_redundancy`, `empty_exposition`, `unsourced_claim`, `forced_triad`, `elegant_variation`, `importance_inflation`, `rhetorical_question`, `one_line_dramatic_close` |
| `ptbr-naturalness` | `translationese`, `false_elegance`, `heavy_nominalization`, `decorative_gerund`, `mechanical_svo`, `passive_anglophone`, `missing_contractions`, `connector_absence`, `copula_avoidance` |
| `register-calibrator` | `register_drift`, `pronoun_placement`, `contraction_policy`, `final_period`, `comma_optional`, `accent_relaxation`, `pair33_veto`, `dash_continuity`, `existential_ter` |

### 3.4 Regras de validação e deduplicação [C, ancoradas em M L331]

1. **`span` tem de ser substring literal de y0** (após normalização de espaços). Se não for, o achado é **descartado individualmente** — nunca o lote inteiro.
2. `severity` fora do enum → descarta o achado; `category` desconhecida → rebaixa para `baixa` e marca `unknown_category`.
3. **Deduplicação por IoU de trechos**: sobreposições com **IoU ≥ 0,5** são descartadas, mantendo a de maior severidade [M L331]. O Editor recebe a **lista consolidada sem conflito**.
4. Achados de lentes diferentes sobre o mesmo span com sugestões incompatíveis → prevalece `alta`; empate → vence o `slop-auditor` (é a lente de maior sinal: *staging* "é o grupo mais forte: uma única ocorrência clara justifica edição" [M L119]).
5. O subagent **não recebe** o texto inteiro duas vezes nem histórico de turnos anteriores: o histórico acumulado é justamente o mecanismo que corrompe conteúdo já correto [M L361–363].

---

## 4. Estrutura de diretórios portável, frontmatter e MCP

### 4.1 Portabilidade: o que é universal e o que é extensão [M L391–398]

Teste empírico de compatibilidade (maio/2026) com 10 skills em **Claude Code, Codex CLI, Cursor, Gemini CLI, GitHub Copilot (agent mode) e OpenClaw**: 8/10 funcionaram integralmente em todos. Conclusão crítica: **apenas `name` e `description` no YAML frontmatter são universais**; `context: fork`, `agent`, `allowed-tools` e `hooks` são **extensões específicas** (sobretudo Claude Code e OpenClaw). No Claude Code, subagents distribuídos **dentro de um plugin ignoram** `hooks`, `mcpServers` e `permissionMode` do frontmatter do agente — esses controles precisam ficar em `hooks/hooks.json` ou `.claude/settings.json`.

### 4.2 Estrutura de diretórios [M L404–414]

| Caminho | Nível de carregamento | Papel | Regra de tamanho / implementação |
| :-- | :-- | :-- | :-- |
| `human-writer-ptbr/SKILL.md` | Nível 1 (frontmatter ~100 tok) + Nível 2 (corpo sob disparo) | Orquestrador: parâmetros (short/medium/long, R0–R3), protocolo passo a passo, delegação paralela **com fallback linear automático** | `name` 1–64 chars `a-z0-9-`; `description` ≤1.024 chars com gatilhos e anti-gatilhos; corpo **<450 linhas (<4.500 tokens)** |
| `references/ptbr-tells.md` | Nível 3 (sob demanda) | Catálogo dos 6 grupos de trejeitos (Tiers 1–3, gerúndios, paralelismos, decalques, falsas elegâncias, *staging*) com antes/depois | Lido pelo Redator e pelos Subagents 1 e 2; evita inflar o `SKILL.md` |
| `references/register-matrix.md` | Nível 3 | Matriz R0–R3, 33 pares mínimos, política de `~`/`ç`, ponto final por tamanho, 27 candidatos seguros | Carregado quando `register` for R2/R3 ou pelo Subagent 3 |
| `references/length-budgets.md` | Nível 3 | Orçamento de palavras por modo, modelo de *claim ledger* por seção, assimetria de parágrafos | Planejamento de medium; **obrigatório em long** |
| `scripts/ptbr_linter.py` | Nível 3 (execução shell — só stdout entra no contexto) | Contagem de palavras/parágrafos, CV, Burstiness *B*, MATTR, `root_ttr`, pontuação/100p, regex Tiers 1–3, 33 pares, preservação de números/datas/entidades | **Zero dependências obrigatórias** no núcleo (`re`, `math`, `statistics`, `json`); `--deep` opcional carrega spaCy e mDeBERTa |
| `assets/voice-template.md` | Nível 3 | 2–3 parágrafos de referência da voz do usuário + termos de marca | Evita achatar a escrita em "prosa limpa genérica" |
| `evals/evals.json` | Offline / CI | ≥30 casos funcionais (short/medium/long × R0–R3 + bordas reguladas) e 20 consultas de disparo | Compatível com skill-creator e regressão contínua |
| `.claude/agents/slop-auditor.md` (+ `ptbr-naturalness.md`, `register-calibrator.md`) | Opcional (Claude Code / OpenClaw) | Definição dos 3 subagents read-only, `model: haiku` (ou equivalente), `disallowedTools: Edit, Write`, `maxTurns: 2` | Em Cursor, Codex e Gemini CLI, o `SKILL.md` roda as 3 lentes sequencialmente |
| `.claude/settings.json` (ou `hooks/hooks.json`) | Runtime determinístico (opcional) | Hook `Stop`/`PostToolUse` executando `ptbr_linter.py --gate`; inclui guarda `stop_hook_active` | Garante cumprimento determinístico de regras invioláveis |

**[C]** Todas as referências ficam a **1 nível de profundidade** a partir do `SKILL.md`, como recomenda a especificação.

### 4.3 Carregamento progressivo em três níveis e limites [M L290, L406, L490]

| Nível | Conteúdo | Quando entra no contexto | Limite declarado |
| :-- | :-- | :-- | :-- |
| 1 | `name` + `description` | Sempre (descoberta) | **~100 tokens** |
| 2 | Corpo do `SKILL.md` | Ao ser ativada | Especificação: **<5.000 tokens ou <500 linhas**; a tabela do projeto fixa **<450 linhas (<4.500 tokens)**; a Fase 1 do roadmap manda escrever **<400 linhas** |
| 3 | `scripts/`, `references/`, `assets/` | Só quando necessário | Sem teto; só o `stdout` do script entra no contexto |

**[!] Três limites diferentes para o mesmo corpo** (500, 450 e 400 linhas). Não é contradição de mérito — são a especificação aberta, o orçamento do projeto e a meta do MVP —, mas a implementação deve adotar **um** número como portão de CI. Recomendação: portão em **400 linhas** e alerta em 450.

### 4.4 Frontmatter completo [M L422–438, verbatim]

```yaml
---
name: human-writer-ptbr
description: >
  Escreve e humaniza textos em português brasileiro com ritmo, vocabulário e
  registro naturais (R0 formal a R3 chat informal), controlando extensão
  (short, medium ou long) e removendo vícios estruturais de IA. Use quando o
  usuário pedir para redigir, reescrever ou humanizar posts, e-mails, artigos,
  mensagens ou roteiros em PT-BR com som humano. Não use para gerar código,
  documentação de API estrita, extração de dados ou traduções juramentadas.
metadata:
  version: "1.0.0"
  language: "pt-BR"
  modes: "short,medium,long"
  registers: "R0,R1,R2,R3"
---
```

| Campo | Semântica | Regra |
| :-- | :-- | :-- |
| `name` | Identificador da skill | 1–64 chars, `a-z0-9-`; **universal** entre clientes |
| `description` | Gatilhos **e anti-gatilhos** (quando usar / quando não usar) | ≤1.024 chars; **universal**; é o que decide o disparo |
| `metadata.version` | Versão semântica do pacote | Extensão de metadata; não controla carregamento |
| `metadata.language` | Idioma de operação | `pt-BR` |
| `metadata.modes` | Modos suportados | `short,medium,long` |
| `metadata.registers` | Registros suportados | `R0,R1,R2,R3` |

Campos **deliberadamente ausentes** por não serem portáveis: `context: fork`, `agent`, `allowed-tools`, `hooks`, `mcpServers`, `permissionMode` [M L393–395].

### 4.5 Acionamento e resolução de argumentos [M L440]

Linguagem natural (*"Escreve um texto medium em R2 explicando por que projetos de IA travam na governança"*) ou comando explícito (`/human-writer-ptbr --length=medium --register=R2`). O corpo resolve os argumentos com **padrões `length=medium` e `register=R1`**, lê `assets/voice-template.md` se preenchido e despacha o fluxo correspondente.

### 4.6 Integração MCP opcional [M L442–444, C para o esqueleto]

Para times que precisem expor o linter e o verificador NLI a clientes **sem execução de shell local** (interfaces web ou IDEs corporativas), a camada determinística pode ser servida por **MCP (Model Context Protocol)** em Python com **FastMCP** (`@mcp.tool()`). A divisão é explícita: **a skill entrega a inteligência procedimental; o MCP entrega a conectividade das ferramentas**. Esqueleto **[C]** (o material não traz código MCP):

```python
# mcp_server.py — linter determinístico sem shell local  [C]
from fastmcp import FastMCP
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent / "scripts"))
import ptbr_linter as L

mcp = FastMCP("human-writer-ptbr")

@mcp.tool()
def lint_ptbr(text: str, mode: str = "medium", register: str = "R1") -> dict:
    """Relatório determinístico PT-BR (0 tokens de LLM)."""
    return L.build_report(text, mode, register, False, False, None, False)

@mcp.tool()
def verify_entities(baseline: str, candidate: str) -> dict:
    """G_nli determinístico: números, R$, datas, URLs, nomes."""
    return L.verify_entities(baseline, candidate)

mcp.run()
```

**[C]** Consequência de contrato: o relatório JSON do linter passa a ser **superfície de API** — os nomes de campo da §5.6 tornam-se versionados (`schema: "ptbr-linter/1.0"`), e o modo `--gate` continua sendo do hook, não do MCP (MCP não tem código de saída).

---

## 5. Protótipo do linter determinístico PT-BR

### 5.1 O que existe no material — e o que foi completado

> **O material não publica código.** A subseção "Protótipo Validado do Linter Determinístico PT-BR" (L446–466) contém: (a) a descrição do experimento com três amostras equivalentes sobre adoção corporativa de IA (texto típico de IA, humano semi-formal R1/R2, mensagem humana digital R3); (b) a **tabela de métricas medidas**; (c) a nota de que, a partir da Fase 3, `--deep` acopla spaCy e um subconjunto enxuto de métricas inspiradas no NILC-Metrix.

O código abaixo é a **implementação completa [C]** derivada dessa especificação e dos contratos das §4 e §5, arquivo `ptbr_linter.py` (768 linhas, zero dependências obrigatórias). Ele foi validado por: análise AST, `selftest.py` (aritmética da tabela do material) e cinco execuções com amostras PT-BR. Cada limiar traz `[MATERIAL]` ou `[COMPLETADO]` em comentário no próprio código, e a origem está repetida na tabela da §5.4.

Ordem interna: contratos de modo/registro e limiares (`MODES`, `TH`); léxicos e regex (`TIER1–3`, `TRANSITIONS`, `CHATBOT`, `NEG_PARALLEL`, `STAGING`); política ortográfica (`TIL_CEDILLA_LOSS`, `SAFE27`, `PAIRS33`); utilidades de texto (`words`, `sentences`, `paragraphs`, `mattr`, `trigram_repeat`, `cv_and_burstiness`, `moving_window_cv`); `--verify` de entidades; contrato de achado (`finding`); `--deep` opcional; relatório (`build_report`); CLI.

### 5.2 Código completo
```python
"""
ptbr_linter.py — linter determinístico PT-BR da skill `human-writer-ptbr`.

Implementa a Seção 5 do material: contagem de palavras e banda de ±10%, CV de
frase, Burstiness de Goh-Barabási (B), MATTR, root_ttr (--deep), pontuação por
100 palavras, léxico Tiers 1–3, gerúndios em cadeia, paralelismo negativo,
travessões, artefatos de chatbot, 33 pares mínimos e preservação de entidades.

Núcleo sem dependências obrigatórias (re, math, statistics, json). O modo
--deep tenta spaCy pt_core_news_sm e degrada graciosamente. Saída: JSON no
stdout; com --gate, exit 2 reprova (contrato de hook) e 0 aprova.

Uso:
    python ptbr_linter.py texto.txt --mode medium --register R1
    python ptbr_linter.py y1.txt --gate --baseline y0.txt --mode medium
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import Counter
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

SCHEMA = "ptbr-linter/1.0"
VERSION = "1.0.0"

# 1. Contratos de modo e registro (Seção 4 do material)
MODES: Dict[str, Dict[str, Any]] = {
    # alvo padrão, faixa do modo, tolerância, mínimo de frases p/ CV, parágrafos
    "short":  {"target": 90,   "range": (40, 140),   "tol": 0.10, "cv_min_sent": None, "paragraphs": (1, 2)},
    "medium": {"target": 380,  "range": (220, 550),  "tol": 0.10, "cv_min_sent": 8,    "paragraphs": (3, 6)},
    "long":   {"target": 1400, "range": (800, 2200), "tol": 0.10, "cv_min_sent": 8,    "paragraphs": (8, 18)},
}
REGISTERS = ("R0", "R1", "R2", "R3")

# Limiares. [MATERIAL] = declarado no material; [COMPLETADO] = calibração
# inicial proposta aqui porque o material não fixa o número.
TH = {
    "cv_min": 0.48,                     # [MATERIAL §4] alvo CV >= 0.48
    "cv_band": (0.50, 0.75),            # [MATERIAL §4] faixa humana típica
    "b_min": -0.35,                     # [MATERIAL §4] B de Goh-Barabási
    "trigram_repeat_max": 0.05,         # [MATERIAL §4] modo long
    "tier2_cluster_per_par": 2,         # [MATERIAL §2] cluster >= 2/parágrafo
    "short_probe_max_words": 8,         # [MATERIAL §4] >= 1 frase <= 8 palavras
    "max_findings": 12,                 # [MATERIAL §5] Subagent 1: máx. 12
    "tau_deg": 0.5,                     # [MATERIAL §5] tolerância do G_surf
    "commas_per_100w_max": 6.0,         # [COMPLETADO] (amostras: IA 9.01 vs 2.8-3.05)
    "transitions_per_100w_max": 2.0,    # [COMPLETADO]
    "em_dash_max": 1,                   # [COMPLETADO] (humanos PT-BR: 0 travessões)
    "decorative_markup_max": 3,         # [COMPLETADO] negrito + bullets
    "paragraph_cv_min": 0.15,           # [COMPLETADO] evita blocos simétricos
}

# 2. Léxicos (Seção 2 do material; lista completa em references/ptbr-tells.md)
# Tier 1 — alerta imediato; uma ocorrência já justifica edição.
TIER1 = [
    r"mergulh(?:ar|e|ando)\s+(?:em|no|na|fundo)", 'tape[çc]aria',
    r"cen[áa]rio\s+em\s+constante\s+evolu[çc][ãa]o",
    r"mundo\s+cada\s+vez\s+mais\s+conectado", r"papel\s+crucial", 'meticulos[oa]s?',
    'imprescind[íi]vel', 'inestim[áa]vel', 'desbloque(?:ar|ia|ando)',
    'catalisador(?:a|as)?', r"testemunho\s+(?:de|do|da)",
    r"jornada\s+(?:de|do|da|transformadora)",
]
# Tier 2 — alerta em cluster (>= 2 por parágrafo).
TIER2 = [
    'robust[oa]s?', 'abrangente', 'multifacetad[oa]', 'alavanc(?:ar|ando|ou)',
    'potencializ(?:ar|ando|ou)', 'intrincad[oa]', 'ecossistema', 'hol[íi]stic[oa]',
    'sinergia', 'paradigma',
]
# Tier 3 — densidade de intensificadores vagos e adjetivação inflada.
TIER3 = [
    'extremamente', 'incrivelmente', 'significativamente', 'verdadeiramente',
    'profundamente', 'absolutamente', 'fundamental(?:mente)?', 'essencial(?:mente)?',
    'crucial(?:mente)?', 'relevante(?:mente)?',
]

# Transições formulaicas — "frases clichê / 100 palavras".
TRANSITIONS = [
    r"al[ée]m\s+disso", r"por\s+outro\s+lado", r"em\s+suma", r"vale\s+ressaltar",
    r"cabe\s+destacar", r"[ée]\s+importante\s+notar", r"nesse\s+sentido",
    r"diante\s+do\s+exposto", r"em\s+conclus[ãa]o", 'adicionalmente',
    r"nesse\s+contexto", r"em\s+[úu]ltima\s+an[áa]lise", r"vale\s+lembrar",
    r"[ée]\s+fundamental\s+destacar", r"de\s+forma\s+geral",
]

# Artefatos de chatbot (Dimensão 6).
CHATBOT = [
    r"espero\s+que\s+(?:isso\s+)?ajude", r"[óo]tima\s+pergunta",
    r"com\s+certeza\s*[!.]", r"excelente\s+ponto", r"claro,?\s+aqui\s+est[áa]",
    r"como\s+posso\s+ajudar",
    r"se\s+precisar(?:es)?,?\s+estou\s+[àa]\s+disposi[çc][ãa]o",
    r"minha\s+data\s+de\s+corte", r"como\s+modelo\s+de\s+linguagem",
]

# Paralelismo negativo ("Not X, but Y") e staging.
NEG_PARALLEL = [
    r"n[ãa]o\s+(?:se\s+trata|é)\s+(?:apenas|s[óo]|somente)",
    r"n[ãa]o\s+(?:apenas|s[óo]|somente)\b[^.!?]{0,120}?\bmas\s+(?:tamb[ée]m\b)?",
    r"n[ãa]o\s+estou\s+dizendo\s+que",
]
STAGING = [
    r"o\s+resultado\s*\?", r"e\s+isso\s+muda\s+tudo",
    r"especialistas\s+(?:apontam|dizem|afirmam)", r"apesar\s+dos\s+desafios",
    r"o\s+futuro\s+[ée]\s+promissor", r"em\s+um\s+mundo\s+cada\s+vez",
]

# 3. Política ortográfica (Seção 3 do material)
# 3.1 Perda de ~ ou ç: formas que NÃO existem em português -> erro duro.
TIL_CEDILLA_LOSS = {
    'nao': 'não', 'coracao': 'coração', 'atencao': 'atenção',
    'informacao': 'informação', 'acao': 'ação', 'organizacao': 'organização',
    'solucao': 'solução', 'inovacao': 'inovação', 'educacao': 'educação',
    'comunicacao': 'comunicação', 'comeca': 'começa', 'comecou': 'começou',
    'preco': 'preço', 'servico': 'serviço', 'espaco': 'espaço', 'esforco': 'esforço',
    'forca': 'força', 'crianca': 'criança', 'criancas': 'crianças',
    'mudanca': 'mudança', 'licenca': 'licença', 'consequencia': 'consequência',
    'frequencia': 'frequência', 'urgencia': 'urgência', 'agencia': 'agência',
    'audiencia': 'audiência', 'paciencia': 'paciência', 'inteligencia': 'inteligência',
    'experiencia': 'experiência',
}

# 3.2 As 27 palavras de altíssima frequência relaxáveis (R2 --loose / R3).
SAFE27 = {
    'voce': 'você', 'tambem': 'também', 'ninguem': 'ninguém', 'alguem': 'alguém',
    'alem': 'além', 'atraves': 'através', 'facil': 'fácil', 'dificil': 'difícil',
    'otimo': 'ótimo', 'logico': 'lógico', 'basico': 'básico', 'rapido': 'rápido',
    'proximo': 'próximo', 'ultimo': 'último', 'unico': 'único', 'possivel': 'possível',
    'impossivel': 'impossível', 'necessario': 'necessário', 'horario': 'horário',
    'video': 'vídeo', 'pagina': 'página', 'musica': 'música', 'cafe': 'café',
    'ja': 'já', 'so': 'só', 'saude': 'saúde', 'saida': 'saída',
}
SAFE27_ACCENTED = {v: k for k, v in SAFE27.items()}  # acentuada -> relaxada

# 3.3 Os 33 pares mínimos. O material exige bloqueio da omissão, mas NÃO define
# um algoritmo determinístico de desambiguação (a forma sem acento costuma ser
# palavra válida). O linter emite CENSO de candidatos; o veto é do Subagent 3.
PAIRS33: List[Tuple[str, str]] = [
    ("é", "e"), ("está", "esta"), ("dá", "da"), ("nós", "nos"), ("pôr", "por"),
    ("pôde", "pode"), ("têm", "tem"), ("vêm", "vem"), ("país", "pais"),
    ("público", "publico"), ("dúvida", "duvida"), ("análise", "analise"),
    ("prática", "pratica"), ("prático", "pratico"), ("crítica", "critica"),
    ("cópia", "copia"), ("fábrica", "fabrica"), ("história", "historia"),
    ("secretária", "secretaria"), ("sábia", "sabia"), ("sabiá", "sabia"),
    ("avô", "avo"), ("avó", "avo"), ("negócio", "negocio"),
    ("número", "numero"), ("cálculo", "calculo"), ("trânsito", "transito"),
    ("líquido", "liquido"), ("médico", "medico"), ("amará", "amara"),
    ("falará", "falara"), ("carnê", "carne"), ("cocô", "coco"),
    ("doído", "doido"), ("até", "ate"),
]
# Subconjunto de alto risco mas de baixo ruído: formas cujo par sem acento é
# substantivo/adjetivo comum, não função gramatical onipresente.
PAIRS33_CENSUS = {
    'pais', 'publico', 'duvida', 'analise', 'pratica', 'pratico', 'critica', 'copia',
    'fabrica', 'historia', 'secretaria', 'sabia', 'avo', 'negocio', 'numero', 'calculo',
    'transito', 'liquido', 'medico', 'carne', 'coco', 'doido', 'ate',
}

# 4. Utilidades de texto
WORD_RE = re.compile(r"[0-9]+(?:[.,][0-9]+)*|[^\W\d_]+(?:[-'][^\W\d_]+)*", re.UNICODE)
SENT_SPLIT = re.compile(r"(?<=[.!?…])[\"'”’)\]]*\s+")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
HEADING_RE = re.compile(r"(?m)^#{1,6}\s+.*$")


def words(text: str) -> List[str]:
    return WORD_RE.findall(text)


def style_text(raw: str) -> str:
    """Remove cercas de código e headings: eles não entram nas métricas."""
    t = FENCE_RE.sub(" ", raw)
    t = HEADING_RE.sub(" ", t)
    return t


def sentences(text: str) -> List[str]:
    parts = SENT_SPLIT.split(text)
    out: List[str] = []
    for p in parts:
        for q in re.split(r"\n{2,}", p):
            q = q.strip()
            if len(words(q)) >= 2:
                out.append(q)
    return out


def paragraphs(text: str) -> List[str]:
    out = []
    for block in re.split(r"\n\s*\n", text):
        b = block.strip()
        if b and len(words(b)) >= 8 and not b.startswith(("#", "```", "|")):
            out.append(b)
    return out


def count_patterns(text: str, patterns: Sequence[str]) -> int:
    n = 0
    for pat in patterns:
        n += len(re.findall(r"\b(?:%s)\b" % pat, text, flags=re.IGNORECASE))
    return n


def spans_of(text: str, patterns: Sequence[str], limit: int = 5) -> List[str]:
    found: List[str] = []
    for pat in patterns:
        for m in re.finditer(r"\b(?:%s)\b" % pat, text, flags=re.IGNORECASE):
            s = m.group(0)
            if s not in found:
                found.append(s)
            if len(found) >= limit:
                return found
    return found


def mattr(tokens: Sequence[str], window: int = 50) -> float:
    """MATTR: média da TTR em janelas móveis de `window` tokens."""
    toks = [t.lower() for t in tokens]
    n = len(toks)
    if n == 0:
        return 0.0
    w = min(window, n)
    if n <= w:
        return len(set(toks)) / n
    vals = [len(set(toks[i:i + w])) / w for i in range(n - w + 1)]
    return statistics.mean(vals)


def trigram_repeat(tokens: Sequence[str]) -> float:
    """Proporção de trigramas repetidos sobre o total de trigramas."""
    toks = [t.lower() for t in tokens]
    if len(toks) < 3:
        return 0.0
    tri = list(zip(toks, toks[1:], toks[2:]))
    c = Counter(tri)
    repeated = sum(v - 1 for v in c.values() if v > 1)
    return repeated / len(tri)


def sentence_lengths(text: str) -> List[int]:
    return [len(words(s)) for s in sentences(text)]


def cv_and_burstiness(lengths: Sequence[int]) -> Tuple[float, float, float, float]:
    """Retorna (média, desvio-padrão amostral, CV, B de Goh-Barabási).

    B = (σ − μ) / (σ + μ), equivalente a (CV − 1) / (CV + 1). O material
    exige reportar CV e B explicitamente para impedir calibração invertida.
    """
    if not lengths:
        return 0.0, 0.0, 0.0, 0.0
    mu = statistics.mean(lengths)
    sd = statistics.stdev(lengths) if len(lengths) > 1 else 0.0
    cv = (sd / mu) if mu else 0.0
    b = ((sd - mu) / (sd + mu)) if (sd + mu) else 0.0
    return mu, sd, cv, b


def moving_window_cv(text: str, window: int = 10) -> Tuple[float, int]:
    """Menor CV em janelas móveis de `window` frases (modo long)."""
    lens = sentence_lengths(text)
    if len(lens) < window:
        return (cv_and_burstiness(lens)[2], len(lens))
    worst = 1e9
    for i in range(len(lens) - window + 1):
        cv = cv_and_burstiness(lens[i:i + window])[2]
        worst = min(worst, cv)
    return worst, window


def normalize_for_lookup(s: str) -> str:
    return re.sub(r"\s+", " ", s.replace("\u00a0", " ")).strip()


# 5. Verificação de preservação de entidades (--verify)
ENTITY_PATTERNS = {
    "numeros": re.compile(r"\b\d+(?:[.,]\d+)*%?\b"),
    "moeda": re.compile(r"R\$\s?\d[\d.,]*"),
    "datas": re.compile(r"\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d{4}\b"),
    "urls": re.compile(r"https?://\S+"),
    "emails": re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),
}
MONTHS = ("janeiro|fevereiro|março|abril|maio|junho|julho|agosto|setembro|"
          "outubro|novembro|dezembro")
MONTH_RE = re.compile(r"\b(?:%s)\b" % MONTHS, re.IGNORECASE)
CAP_RE = re.compile(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ][\wÀ-ÿ]{2,}\b")
SENT_START_WORDS = {
    "O", "A", "Os", "As", "Um", "Uma", "Uns", "Umas", "Este", "Esta", "Esse",
    "Essa", "Isso", "Ele", "Ela", "Eles", "Elas", "Nós", "Você", "Vocês",
    "Mas", "Porém", "Contudo", "Então", "Assim", "Além", "Também", "Quando",
    "Se", "Como", "Para", "Com", "Sem", "Depois", "Antes", "Hoje", "Agora",
    "No", "Na", "Nos", "Nas", "De", "Do", "Da", "Em", "E", "Ou", "Que",
}


def entities(text: str) -> Dict[str, set]:
    out: Dict[str, set] = {}
    for name, pat in ENTITY_PATTERNS.items():
        out[name] = set(pat.findall(text))
    out["meses"] = set(m.group(0) for m in MONTH_RE.finditer(text))
    proper = set()
    for s in sentences(text):
        toks = words(s)
        for i, tok in enumerate(toks):
            if i == 0 or tok in SENT_START_WORDS:
                continue
            if CAP_RE.fullmatch(tok):
                proper.add(tok)
    out["nomes_proprios"] = proper
    return out


def verify_entities(baseline: str, candidate: str) -> Dict[str, Any]:
    base, cand = entities(baseline), entities(candidate)
    missing, invented = {}, {}
    for key in base:
        miss = sorted(base[key] - cand.get(key, set()))
        new = sorted(cand.get(key, set()) - base[key])
        if miss:
            missing[key] = miss
        if new:
            invented[key] = new
    return {
        "ok": not missing and not invented,
        "missing": missing,
        "invented": invented,
    }


# 6. Achados (contrato de saída: trecho exato, categoria, severidade, sugestão)
def finding(code: str, span: str, severity: str, suggestion: str,
            metric: Optional[str] = None, value: Optional[float] = None) -> Dict[str, Any]:
    return {
        "code": code,
        "span": normalize_for_lookup(span)[:160],
        "severity": severity,
        "suggestion": suggestion,
        "metric": metric,
        "value": value,
    }


def cluster_per_paragraph(text: str, patterns: Sequence[str]) -> Tuple[int, int]:
    """(parágrafos com cluster, maior cluster encontrado)."""
    hit, worst = 0, 0
    for p in paragraphs(text):
        n = count_patterns(p, patterns)
        worst = max(worst, n)
        if n >= TH["tier2_cluster_per_par"]:
            hit += 1
    return hit, worst


def gerund_chains(text: str) -> Tuple[int, List[str]]:
    """Frases com >= 2 gerúndios (cadeia '..., destacando..., garantindo...')."""
    chains, samples = 0, []
    for s in sentences(text):
        g = re.findall(r"\b[^\W\d_]{3,}ndo\b", s, flags=re.IGNORECASE)
        if len(g) >= 2:
            chains += 1
            if len(samples) < 3:
                samples.append(s[:160])
    return chains, samples


def punctuation_counts(text: str) -> Dict[str, int]:
    return {
        "virgulas": text.count(","),
        "pontos": text.count("."),
        "ponto_virgula": text.count(";"),
        "dois_pontos": text.count(":"),
        "travessoes": text.count("—") + text.count("–"),
        "exclamacoes": text.count("!"),
        "interrogacoes": text.count("?"),
    }


def counted(text: str, count: int) -> float:
    w = len(words(text))
    return round(count * 100.0 / w, 2) if w else 0.0


def orthography(text: str, register: str, loose: bool) -> Dict[str, Any]:
    toks = [t.lower() for t in words(text)]
    freq = Counter(toks)
    til_loss = {k: {"count": freq[k], "fix": v}
                for k, v in TIL_CEDILLA_LOSS.items() if freq.get(k)}
    safe_used = {k: {"count": freq[k], "fix": v}
                 for k, v in SAFE27.items() if freq.get(k)}
    # consistência: forma acentuada e relaxada no mesmo texto
    mixed = {}
    for acc, plain in SAFE27_ACCENTED.items():
        if freq.get(acc) and freq.get(plain):
            mixed[acc] = {"acentuada": freq[acc], "relaxada": freq[plain]}
    census = {k: freq[k] for k in PAIRS33_CENSUS if freq.get(k)}
    return {
        "til_cedilha_perdidos": til_loss,
        "safe27_usados": safe_used,
        "safe27_permitido": _safe27_allowed(register, loose),
        "safe27_inconsistencia": mixed,
        "pares33_censo": census,
        "pares33_total": sum(census.values()),
    }


def _safe27_allowed(register: str, loose: bool) -> bool:
    """R0/R1 exigem acentuação padrão; R2 só com --loose; R3 é solto por padrão."""
    if register in ("R0", "R1"):
        return False
    if register == "R2":
        return bool(loose)
    return True  # R3


def paragraph_symmetry(text: str) -> Dict[str, Any]:
    counts = [len(words(p)) for p in paragraphs(text)]
    if len(counts) < 3:
        return {"n": len(counts), "cv": 0.0, "symmetric": False}
    mean = statistics.mean(counts)
    sd = statistics.stdev(counts)
    cv = sd / mean if mean else 0.0
    symmetric = cv < TH["paragraph_cv_min"]
    return {"n": len(counts), "cv": round(cv, 3), "symmetric": symmetric,
            "lengths": counts}


# 7. Modo --deep (spaCy opcional; nunca obrigatório)
def deep_metrics(text: str) -> Dict[str, Any]:
    try:
        import spacy  # type: ignore
        nlp = spacy.load("pt_core_news_sm")
    except Exception as exc:  # pragma: no cover - ambiente sem spaCy
        return {"available": False, "reason": f"{type(exc).__name__}: {exc}"}

    doc = nlp(text)
    depth = 0
    for sent in doc.sents:
        stack = [(sent.root, 1)]
        while stack:
            tok, d = stack.pop()
            depth = max(depth, d)
            stack.extend((c, d + 1) for c in tok.children)
    lemmas = [t.lemma_.lower() for t in doc if t.is_alpha]
    root_ttr = (len(set(lemmas)) / len(lemmas)) if lemmas else 0.0
    pron1 = sum(1 for t in doc if t.pos_ == "PRON" and t.morph.get("Person") == ["1"])
    alpha = sum(1 for t in doc if t.is_alpha) or 1
    return {
        "available": True,
        "root_ttr": round(root_ttr, 3),
        "max_dependency_depth": depth,
        "pronomes_1a_pessoa_por_100p": round(pron1 * 100.0 / alpha, 2),
    }


# 8. Relatório
def build_report(raw: str, mode: str, register: str, loose: bool,
                 gate: bool, baseline: Optional[str], deep: bool) -> Dict[str, Any]:
    cfg = MODES[mode]
    text = style_text(raw)
    toks = words(text)
    n_words = len(toks)
    target = cfg["target"]
    delta = (n_words - target) / target if target else 0.0
    within = abs(delta) <= cfg["tol"]
    sents = sentences(text)
    lengths = [len(words(s)) for s in sents]
    mu, sd, cv, b = cv_and_burstiness(lengths)
    cv_active = cfg["cv_min_sent"] is not None and len(lengths) >= cfg["cv_min_sent"]
    punct = punctuation_counts(text)
    tier1 = count_patterns(text, TIER1)
    tier2 = count_patterns(text, TIER2)
    tier3 = count_patterns(text, TIER3)
    transitions = count_patterns(text, TRANSITIONS)
    chatbot = count_patterns(text, CHATBOT)
    neg = count_patterns(text, NEG_PARALLEL)
    staging = count_patterns(text, STAGING)
    chains, chain_samples = gerund_chains(text)
    tier2_par, tier2_worst = cluster_per_paragraph(text, TIER2)
    tri_rep = trigram_repeat(toks)
    para = paragraph_symmetry(text)
    orth = orthography(text, register, loose)
    bold = len(re.findall(r"\*\*[^*\n]+\*\*", text))
    bullets = len(re.findall(r"(?m)^\s*[-*•]\s+", text))
    numbered = len(re.findall(r"(?m)^\s*\d+[.)]\s+", text))

    findings: List[Dict[str, Any]] = []

    # --- Portão de tamanho -------------------------------------------------
    if not within:
        findings.append(finding(
            "SIZE_OUT_OF_BAND",
            f"{n_words} palavras (alvo {target}, banda {int(target*0.9)}–{int(target*1.1)})",
            "alta", "Reescrever para a banda de ±10% antes de qualquer edição.",
            "palavras", float(n_words)))

    # --- Portão de cadência ------------------------------------------------
    if mode == "short":
        short_probe = [l for l in lengths if l <= TH["short_probe_max_words"]]
        if not short_probe:
            findings.append(finding(
                "SHORT_NO_CONTRAST",
                "nenhuma frase ≤ 8 palavras",
                "media",
                "Criar ao menos uma frase curta (contraste mínimo no modo short).",
                "short_probe", 0.0))
        if tier1 > 0:
            findings.append(finding(
                "TIER1_IN_SHORT", f"{tier1} ocorrência(s) Tier 1",
                "alta", "Modo short não admite clichê Tier 1: substituir.",
                "tier1", float(tier1)))
    elif cv_active:
        if cv < TH["cv_min"]:
            findings.append(finding(
                "CV_LOW", f"CV={cv:.3f} (B={b:.3f})",
                "alta", "Variar comprimento de frase: quebrar bloco metronômico.",
                "cv", round(cv, 3)))
        elif cv > TH["cv_band"][1]:
            findings.append(finding(
                "CV_HIGH", f"CV={cv:.3f}",
                "baixa", "Variação excessiva: verificar se há fragmentos empilhados.",
                "cv", round(cv, 3)))

    # --- Léxico e retórica -------------------------------------------------
    if tier1:
        findings.append(finding(
            "TIER1_LEXICON", "; ".join(spans_of(text, TIER1, 4)),
            "alta", "Substituir por verbo ou substantivo concreto.",
            "tier1", float(tier1)))
    if tier2_par:
        findings.append(finding(
            "TIER2_CLUSTER", f"{tier2_par} parágrafo(s), cluster máx. {tier2_worst}",
            "media", "Dispersar ou trocar o jargão inflado do parágrafo.",
            "tier2", float(tier2)))
    if transitions > 0 and counted(text, transitions) > TH["transitions_per_100w_max"]:
        findings.append(finding(
            "TRANSITIONS_DENSE",
            "; ".join(spans_of(text, TRANSITIONS, 4)),
            "media", "Cortar transições formulaicas: justapor as ideias.",
            "transicoes_100p", counted(text, transitions)))
    if neg >= 2:
        findings.append(finding(
            "NEGATIVE_PARALLELISM", f"{neg} ocorrência(s)",
            "alta", "Trocar 'não é X, mas Y' por afirmação direta.",
            "neg_parallel", float(neg)))
    if staging:
        findings.append(finding(
            "STAGING", "; ".join(spans_of(text, STAGING, 3)),
            "alta", "Encenar menos, afirmar mais: remover o palco retórico.",
            "staging", float(staging)))

    # --- Sintaxe -----------------------------------------------------------
    if chains >= 2:
        findings.append(finding(
            "GERUND_CHAIN", chain_samples[0] if chain_samples else f"{chains} frases",
            "alta", "Substituir o gerúndio decorativo por oração finita.",
            "gerund_chains", float(chains)))
    elif chains == 1:
        findings.append(finding(
            "GERUND_CHAIN_SOFT", chain_samples[0] if chain_samples else "1 frase",
            "baixa", "Avaliar se o gerúndio acrescenta causa ou só decora.",
            "gerund_chains", 1.0))

    # --- Formatação --------------------------------------------------------
    if punct["travessoes"] > TH["em_dash_max"]:
        findings.append(finding(
            "EM_DASH", f"{punct['travessoes']} travessões",
            "media", "Trocar travessão duplo por vírgula, parêntese ou ponto.",
            "travessoes", float(punct["travessoes"])))
    if bold + bullets + numbered >= TH["decorative_markup_max"]:
        findings.append(finding(
            "DECORATIVE_MARKUP", f"{bold} negritos, {bullets} bullets, {numbered} numerados",
            "media", "Converter listas decorativas em prosa quando o fluxo permitir.",
            "markup", float(bold + bullets + numbered)))
    if counted(text, punct["virgulas"]) > TH["commas_per_100w_max"]:
        findings.append(finding(
            "COMMA_DENSITY", f"{counted(text, punct['virgulas'])} vírgulas/100p",
            "media", "Eliminar vírgulas que só segmentam respiração artificial.",
            "virgulas_100p", counted(text, punct["virgulas"])))
    if chatbot:
        findings.append(finding(
            "CHATBOT_ARTIFACT", "; ".join(spans_of(text, CHATBOT, 3)),
            "alta", "Remover resíduo de assistente: não é fala humana.",
            "chatbot", float(chatbot)))

    # --- Estrutura ---------------------------------------------------------
    if mode in ("medium", "long") and para["symmetric"]:
        findings.append(finding(
            "PARAGRAPH_SYMMETRY", f"CV de parágrafos={para['cv']:.3f} em {para['n']} blocos",
            "media", "Assimetrizar: um bloco curto de 1–2 frases + blocos densos.",
            "paragraph_cv", para["cv"]))
    if mode == "long":
        if tri_rep >= TH["trigram_repeat_max"]:
            findings.append(finding(
                "TRIGRAM_REPEAT", f"{tri_rep:.3f} de trigramas repetidos",
                "media", "Reescrever repetições e checar redundância entre seções.",
                "trigram_repeat", round(tri_rep, 3)))
        worst_cv, win = moving_window_cv(text)
        if win == 10 and worst_cv < TH["cv_min"]:
            findings.append(finding(
                "WINDOW_CV_LOW", f"janela de 10 frases com CV={worst_cv:.3f}",
                "media", "Ritmar a seção: a janela local colapsou em cadência uniforme.",
                "window_cv", round(worst_cv, 3)))

    # --- Ortografia --------------------------------------------------------
    if orth["til_cedilha_perdidos"]:
        sample = ", ".join(f"{k}→{v['fix']}" for k, v in
                           list(orth["til_cedilha_perdidos"].items())[:5])
        findings.append(finding(
            "TIL_CEDILLA_LOSS", sample, "alta",
            "Restaurar ~ e ç: proteção absoluta em todos os registros (salvo ASCII explícito).",
            "til_cedilha", float(sum(v["count"] for v in orth["til_cedilha_perdidos"].values()))))
    if orth["safe27_usados"] and not orth["safe27_permitido"]:
        sample = ", ".join(f"{k}→{v['fix']}" for k, v in
                           list(orth["safe27_usados"].items())[:5])
        findings.append(finding(
            "ACCENT_RELAX_FORBIDDEN", sample, "alta",
            f"Registro {register} exige acentuação padrão: restaurar acentos.",
            "safe27", float(sum(v["count"] for v in orth["safe27_usados"].values()))))
    if orth["safe27_inconsistencia"]:
        findings.append(finding(
            "ACCENT_RELAX_INCONSISTENT",
            ", ".join(list(orth["safe27_inconsistencia"])[:4]), "media",
            "Manter consistência lexical: não alternar acentuada e relaxada.",
            "safe27_mixed", float(len(orth["safe27_inconsistencia"]))))
    if orth["pares33_total"]:
        findings.append(finding(
            "PAIRS33_CENSUS",
            ", ".join(f"{k}×{v}" for k, v in list(orth["pares33_censo"].items())[:6]),
            "baixa",
            "Censo para o Subagent 3 decidir: o linter não desambigua par mínimo.",
            "pares33", float(orth["pares33_total"])))

    # --- Verificação de preservação (y0 -> y1) -----------------------------
    verification = None
    if baseline is not None:
        verification = verify_entities(baseline, raw)
        if not verification["ok"]:
            findings.append(finding(
                "ENTITY_DRIFT",
                f"faltando={list(verification['missing'])[:3]} novos={list(verification['invented'])[:3]}",
                "alta", "Rollback do trecho: número, data, valor ou nome foi alterado.",
                "entidades", 1.0))

    order = {"alta": 0, "media": 1, "baixa": 2}
    findings.sort(key=lambda f: order.get(f["severity"], 3))
    counts = Counter(f["severity"] for f in findings)

    gate_reasons: List[str] = []
    if gate:
        if not within:
            gate_reasons.append(f"palavras {n_words} fora da banda ±10% de {target}")
        if tier1 > 0:
            gate_reasons.append(f"{tier1} clichê(s) Tier 1")
        if chatbot:
            gate_reasons.append(f"{chatbot} artefato(s) de chatbot")
        if orth["til_cedilha_perdidos"]:
            gate_reasons.append("perda de ~ ou ç")
        if cv_active and cv < TH["cv_min"]:
            gate_reasons.append(f"CV {cv:.3f} < {TH['cv_min']}")
        if verification is not None and not verification["ok"]:
            gate_reasons.append("deriva de entidades vs. baseline")

    report: Dict[str, Any] = {
        "schema": SCHEMA,
        "linter_version": VERSION,
        "meta": {
            "mode": mode,
            "register": register,
            "loose": loose,
            "target_words": target,
            "band": [int(target * (1 - cfg["tol"])), int(target * (1 + cfg["tol"]))],
            "mode_range": list(cfg["range"]),
            "words": n_words,
            "delta_pct": round(delta * 100, 2),
            "within_band": within,
            "sentences": len(lengths),
            "paragraphs": len(paragraphs(text)),
            "cv_active": cv_active,
        },
        "metrics": {
            "mean_sentence_words": round(mu, 2),
            "sd_sentence_words": round(sd, 2),
            "cv": round(cv, 3),
            "burstiness_b": round(b, 3),
            "cv_band": list(TH["cv_band"]),
            "b_min": TH["b_min"],
            "mattr": round(mattr(toks), 3),
            "root_ttr": None,
            "trigram_repeat": round(tri_rep, 3),
            "punctuation": {k: {"count": v, "per_100w": counted(text, v)}
                            for k, v in punct.items()},
            "tier1": tier1,
            "tier2": tier2,
            "tier3": tier3,
            "tier2_paragraphs": tier2_par,
            "transitions": {"count": transitions,
                            "per_100w": counted(text, transitions)},
            "chatbot_artifacts": chatbot,
            "negative_parallelism": neg,
            "staging": staging,
            "gerund_chains": chains,
            "bold": bold,
            "bullets": bullets,
            "numbered": numbered,
            "paragraphs": para,
            "orthography": orth,
        },
        "findings": findings[: TH["max_findings"] * 3],
        "counts": {
            "alta": counts.get("alta", 0),
            "media": counts.get("media", 0),
            "baixa": counts.get("baixa", 0),
        },
        "gate": {"active": gate, "pass": not gate_reasons, "reasons": gate_reasons},
    }
    if deep:
        report["deep"] = deep_metrics(text)
        if report["deep"].get("available"):
            report["metrics"]["root_ttr"] = report["deep"]["root_ttr"]
    if verification is not None:
        report["verify"] = verification

    # Contrato de parada: o editor só roda com ao menos uma flag alta/média.
    report["edit_required"] = counts.get("alta", 0) + counts.get("media", 0) > 0
    return report


# 9. CLI
def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(
        description="Linter determinístico PT-BR (0 tokens de LLM).")
    ap.add_argument("path", help="arquivo de texto a auditar ('-' para stdin)")
    ap.add_argument("--mode", choices=sorted(MODES), default="medium")
    ap.add_argument("--register", choices=REGISTERS, default="R1")
    ap.add_argument("--loose", action="store_true",
                    help="permite os 27 relaxamentos em R2 (R3 já é solto)")
    ap.add_argument("--gate", action="store_true",
                    help="contrato de hook: exit 2 quando o portão reprova")
    ap.add_argument("--baseline", help="arquivo y0 para --verify de entidades")
    ap.add_argument("--deep", action="store_true",
                    help="tenta spaCy pt_core_news_sm (opcional)")
    ap.add_argument("--pretty", action="store_true", help="JSON indentado")
    args = ap.parse_args(argv)

    if args.path == "-":
        raw = sys.stdin.read()
    else:
        with open(args.path, encoding="utf-8") as fh:
            raw = fh.read()
    baseline = None
    if args.baseline:
        with open(args.baseline, encoding="utf-8") as fh:
            baseline = fh.read()

    report = build_report(raw, args.mode, args.register, args.loose,
                          args.gate, baseline, args.deep)
    print(json.dumps(report, ensure_ascii=False,
                     indent=2 if args.pretty else None))
    if args.gate and not report["gate"]["pass"]:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
```
### 5.3 O que o material mediu (tabela verbatim, L452–460)

| Métrica | IA padrão (111 pal.) | Humano R1/R2 (131 pal.) | Humano R3 (71 pal.) | Interpretação operacional |
| :-- | --: | --: | --: | :-- |
| Tamanho médio de frase | 22,20 | 16,38 | 17,75 | IA tende a frases mais longas e homogêneas |
| **CV de comprimento (σ/μ)** | 0,241 | **0,637** | 0,241 | Forte discriminador em R1/R2 (**≥8 frases**); inconfiável em short (**<8 frases**) |
| **Burstiness Goh-Barabási (B)** | −0,611 | **−0,222** | −0,612 | Confirma desativar o portão de CV no modo short |
| Vírgulas / 100 palavras | **9,01** | 3,05 | 2,82 | Reproduz o excesso de vírgulas da literatura |
| Ocorrências léxico Tier 1 | **9** | 0 | 0 | Detecção instantânea, sem consumo de tokens |
| Transições formulaicas / 100 | **4,50** | 0,00 | 0,00 | Captura "além disso, vale ressaltar, por outro lado, em suma" |
| Paralelismo negativo / gerúndios em cadeia | **1 / 2** | 0 / 0 | 0 / 0 | Encaminha trechos exatos ao Editor *In-Place* |

**Aritmética interna reconstruída [C]**: a tabela é coerente com contagens inteiras e revela as regras de contagem que o script usa — palavras por tokenização, frases por pontuação terminal, normalização por 100 palavras, CV amostral e `B = (σ−μ)/(σ+μ)`.

| Amostra | Frases = palavras ÷ média | Vírgulas = (por/100 × palavras) ÷ 100 | Transições = (por/100 × palavras) ÷ 100 |
| :-- | :-- | :-- | :-- |
| IA (111 pal.) | 111 ÷ 22,20 = **5,0** | **10** | **5** |
| Humano R1/R2 (131 pal.) | 131 ÷ 16,38 = **8,0** | **4** | **0** |
| Humano R3 (71 pal.) | 71 ÷ 17,75 = **4,0** | **2** | **0** |

Ou seja: o humano R1/R2 tem **exatamente 8 frases** — o mínimo que o material exige para ligar o portão de CV —, e o R3 tem 4 frases com CV 0,241 **idêntico ao da IA**, o que fundamenta a regra "CV não decide em short". Os três textos-amostra **não são publicados** no material; logo os valores exatos não são reproduzíveis — apenas a aritmética e as definições são (ver `selftest.py`, §5.6).

### 5.4 Métrica por métrica: definição, limiar e diagnóstico

| Métrica | Como o script calcula | Limiar | Diagnóstico que habilita |
| :-- | :-- | :-- | :-- |
| **Palavras** | `WORD_RE` sobre o texto sem headings/cercas | Banda **±10%** do alvo: short 90 (81–99), medium 380 (342–418), long 1.400 (1.260–1.540); faixas de modo 40–140 / 220–550 / 800–2.200 **[M]** | `SIZE_OUT_OF_BAND` (alta) → reescrever antes de editar |
| **Frases** | split em `.!?…` + quebra de parágrafo, mínimo 2 palavras | ≥**8** para ligar o CV **[M]** | `cv_active` falso ⇒ CV não opina |
| **Média/desvio de frase** | `statistics.mean` / `stdev` amostral **[C]** | — | Base do CV e do B |
| **CV (σ/μ)** | desvio amostral ÷ média | **≥0,48**, faixa 0,50–0,75 **[M]** | `CV_LOW` (alta): cadência metronômica; `CV_HIGH` (baixa): fragmentação |
| **Burstiness B** | `(σ−μ)/(σ+μ)` ≡ `(CV−1)/(CV+1)` | **> −0,35** **[M]** | Reportado **sempre junto do CV**, para impedir calibração invertida (L276–282) |
| **MATTR** | média da TTR em janelas móveis de 50 tokens **[C]** | Sem limiar no material; IA tende a **+3%** vs. humano **[M]** | `mattr` informativo; entra na não-degradação do portão |
| **root_ttr** | TTR sobre lemas spaCy (`--deep`) **[C]** | — | Diversidade lexical independente de flexão |
| **Trigramas repetidos** | `1 − únicos/total` sobre trigramas **[C]** | **<0,05** no long **[M]** | `TRIGRAM_REPEAT` (média) |
| **Pontuação/100p** | vírgulas, pontos, `;`, `:`, travessões, `!`, `?` | Vírgulas >**6,0**/100 **[C]** (amostras: IA 9,01 vs. 2,8–3,05) | `COMMA_DENSITY` (média) |
| **Transições/100p** | regex de 15 conectivos formulaicos | >**2,0**/100 **[C]** (IA 4,50 vs. 0) | `TRANSITIONS_DENSE` (média) |
| **Tier 1** | regex de 12 padrões (mergulhar, tapeçaria, papel crucial…) | **≥1** já é alta **[M]** | `TIER1_LEXICON` (alta); no modo `--gate`, bloqueia a entrega |
| **Tier 2** | regex de 10 padrões (robusto, abrangente, alavancar…) | **cluster ≥2 por parágrafo** **[M]** | `TIER2_CLUSTER` (média) |
| **Tier 3** | 10 intensificadores vagos / adjetivação inflada **[C]** | Densidade; sem corte fixo | `TIER3` informativo |
| **Gerúndios em cadeia** | frases com ≥2 palavras em `-ndo` | ≥2 frases = alta; 1 = baixa **[C]** | `GERUND_CHAIN` → trecho exato ao Editor |
| **Paralelismo negativo** | "não é apenas X, mas Y", "não se trata", "não estou dizendo" | ≥2 = alta **[C]** | `NEGATIVE_PARALLELISM` |
| **Staging** | "O resultado?", "E isso muda tudo", "especialistas dizem", "apesar dos desafios" | ≥1 = alta **[M]** (Grupo A: 1 ocorrência justifica edição) | `STAGING` |
| **Artefatos de chatbot** | "Espero que ajude", "Ótima pergunta", "Claro, aqui está"… | ≥1 = alta **[M]** | `CHATBOT_ARTIFACT`; bloqueia no hook |
| **Travessões** | conta `—` e `–` | >1 = média **[C]** (humanos PT-BR: 0) | `EM_DASH` |
| **Negrito/bullets** | `**…**`, linhas `- `, `1. ` | ≥3 no total = média **[C]** | `DECORATIVE_MARKUP` |
| **Parágrafos** | contagem e CV de comprimento | CV <0,15 com ≥3 blocos = simetria **[C]** | `PARAGRAPH_SYMMETRY` (média) |
| **Ortografia** | perda de `~`/`ç` (erro duro), 27 relaxáveis por registro, censo dos 33 pares | `~`/`ç` = **alta sempre**; 27 em R0/R1 = alta; mistura = média; pares = baixa **[M]** | `TIL_CEDILLA_LOSS`, `ACCENT_RELAX_*`, `PAIRS33_CENSUS` |
| **Entidades (`--verify`)** | números, R$, datas, URLs, e-mails, meses, nomes próprios | **100% de preservação** **[M]** | `ENTITY_DRIFT` (alta) → rollback |
| **`--deep`** | profundidade máxima da árvore, pronomes de 1ª pessoa/100p, `root_ttr` **[M L464]** | Informativo | Diagnóstico sintático local, sem custo de API |

**Duas notas de fidelidade sobre métricas**

1. **CV ≠ B.** O material é explícito: não misturar as duas fórmulas sob o nome "burstiness" (L276–282). O script reporta ambos e o `selftest.py` prova a conversão: CV 0,25 ↔ B −0,600; CV 0,422 ↔ −0,406; CV 0,65 ↔ −0,212; CV 0,241 ↔ −0,611; CV 0,637 ↔ −0,222.
2. **O CV é desligado em short** porque <8 frases não dão massa estatística — e não porque o texto curto seja "bom". O substituto é o **contraste mínimo**: ao menos 1 frase ≤8 palavras **e** zero clichê Tier 1 **[M L273]**.

### 5.5 Contrato das flags (interface com hook, MCP e CI)

| Flag | Efeito | Código de saída |
| :-- | :-- | :-- |
| `--mode` (short, medium ou long) | Define alvo, banda, mínimo de frases e parágrafos | — |
| `--register R0..R3` | Liga a política de acentuação (27 relaxáveis) | — |
| `--loose` | Permite os 27 relaxamentos em **R2** (R3 já é solto por padrão) | — |
| `--gate` | Portão de hook: bloqueia fora da banda, Tier 1, artefato de chatbot, perda de `~`/`ç`, CV baixo (quando ativo) e deriva de entidades | **2** reprova, **0** aprova **[M L299]** |
| `--baseline y0.txt` | Ativa `--verify` (entidades de y0 vs. y1) | 2 se houver deriva |
| `--deep` | Tenta spaCy `pt_core_news_sm`; se ausente, **degrada graciosamente** (`deep.available=false`) | 0 |
| `--pretty` | JSON indentado para leitura humana | — |

O relatório é **um objeto JSON** (`schema: "ptbr-linter/1.0"`) com `meta`, `metrics`, `findings[]`, `counts`, `gate`, `edit_required`, e opcionalmente `verify` e `deep`. `edit_required` implementa a regra do Editor: **só editar com ≥1 achado alta/média** [M L331].

### 5.6 Evidência de validação

**`selftest.py` — aritmética da tabela do material (18 asserções; excerto verbatim, todas PASS)**

```text
PASS  B(CV=0.25): got=-0.6000 want=-0.6000
PASS  B(CV=0.422): got=-0.4065 want=-0.4060
PASS  B(CV=0.241): got=-0.6116 want=-0.6110
PASS  B(CV=0.637): got=-0.2217 want=-0.2220
PASS  IA padrão: vírgulas inteiras: got=10.0000 want=10.0000
PASS  IA padrão: transições/100 recomputado: got=4.5045 want=4.5000
PASS  Humano R1/R2: média de frase: got=16.3750 want=16.3800
PASS  short: 4 frases < 8 -> portão de CV corretamente desativado
RESULTADO: TODOS OS TESTES PASSARAM
```

**Cinco execuções reais (amostras PT-BR de 52–136 palavras)**

| Amostra | Modo/registro | Palavras | Frases | CV | B | MATTR | Tier 1 | Vírg./100 | Gate |
| :-- | :-- | --: | --: | --: | --: | --: | --: | --: | :-- |
| `sample_ia_padrao.txt` | medium / R1 | 136 | 5 | 0,143 | −0,749 | 0,870 | **8** | **18,38** | **reprova** (banda + Tier 1) |
| `sample_humano_r1r2.txt` | medium / R1 | 128 | 8 | **0,512** | **−0,323** | 0,806 | 0 | 4,69 | reprova só por banda |
| `sample_r3_digital.txt` | short / R3 | 52 | 4 | 0,243 | −0,609 | 0,867 | 0 | 11,54 | (sem `--gate`; CV desligado) |
| `sample_compliant_short.txt` | short / R1 | 83 | 8 | 0,338 | −0,495 | 0,822 | 0 | 7,23 | **aprova** (exit 0) |
| `y1.txt` vs. `y0.txt` | short / R1 | 20 | 1 | — | — | — | 0 | 0,00 | **reprova** (`18%` → `19%`) |

A execução `y1` prova o portão de fidelidade: `verify.ok=false`, `missing.numeros=["18"]`, `invented.numeros=["19"]`, achado `ENTITY_DRIFT` e exit 2 — exatamente o gatilho de **rollback** descrito em L385.

### 5.7 O que foi completado (e por quê)

| Lacuna no material | Decisão [C] | Risco assumido |
| :-- | :-- | :-- |
| Nenhum código publicado | Implementação integral derivada das tabelas e do texto | Pode divergir do script original não publicado |
| Janela do MATTR | 50 tokens | MATTR varia com a janela; comparar só com o mesmo valor |
| Desvio padrão amostral vs. populacional | Amostral (`stdev`) | Limiares de CV precisam recalibração se o original usou `pstdev` |
| Lista do Tier 3 | 10 intensificadores vagos | Tier 3 é o mais fraco dos três; serve para densidade, não para veto |
| Algoritmo dos 33 pares | Censo de candidatos + veto do Subagent 3 | Sem POS, desambiguar é impossível: a forma sem acento costuma ser palavra válida |
| Limiares de vírgula, transição, travessão, markup, simetria | 6,0 / 2,0 / 1 / 3 / CV 0,15 | Calibráveis em um único dicionário `TH` |
| Falha de subagent/linter | "Lente ausente": repetir 1×, marcar `auditoria_parcial` | Auditoria incompleta nunca deve bloquear entrega; portões bloqueiam |
| Contrato MCP | `lint_ptbr` + `verify_entities` | Superfície mínima; cresce por necessidade |

---

## 6. Fluxos: pedido → plano → escrita → auditoria → edição → verificação

### 6.1 Roteamento por tamanho [M L274]

| Modo | Rota | Sequência |
| :-- | :-- | :-- |
| **short** (<150 pal.) | **Via Rápida** | Redator → Linter Python → **1 Auditor Combinado** rápido → Editor condicional (sem planejador separado, zero preâmbulo) |
| **medium** (220–550) | **Fluxo Híbrido Paralelo Completo** | Planejador → Redator → Linter → **3 subagents paralelos** → Editor *in-place* → Portão de Fidelidade |
| **long** (800–2.200) | **Fluxo Híbrido Seccionado** | Planejador com orçamento por seção → redação **por seção com *claim ledger*** → Linter global + 3 subagents → Editor localizado → Portão |

### 6.2 Passo a passo com pontos de decisão

| Passo | Ação | Ponto de decisão | Critério |
| :-: | :-- | :-- | :-- |
| **P0** | Interpretar o pedido: tema, `length`, `register`, `voice_sample` | **D1** — o modo está claro? | Sem `length` → `medium`; sem `register` → **R1** [M L440]. `length=short` ⇒ Via Rápida [M L325] |
| **P1** | Planejar: tópicos, fatos/números âncora, orçamento por seção | **D2** — precisa de plano? | short **dispensa** planejador; medium 1 bloco (tese + 3–5 pontos + orçamento); long exige orçamento por seção e *ledger* [M L272] |
| **P2** | Escrever y0 (uma passada; ou seção por seção no long) | **D3** — cabe na banda? | Se o desvio de palavras passar de **10%** do alvo ⇒ **não editar ainda**: reescrever/expandir/comprimir [M L375] |
| **P3** | Rodar linter (0 tokens) e anexar o relatório ao contexto | **D4** — há o que auditar? | Se `tier1=0` **e** `edit_required=false` ⇒ **parar**: entregar y0 (economia máxima) |
| **P4** | Fan-out: 3 auditores em contextos isolados (ou 3 lentes lineares) | **D5** — algum achado alta/média? | **Sem** achado alta/média ⇒ **não abrir o Editor** [M L331]; devolver y0 com o relatório |
| **P5** | Consolidar achados: validar spans, deduplicar por **IoU ≥ 0,5**, ordenar por severidade | **D6** — há conflito de voz? | Sobreposição ≥0,5 descarta a menor severidade; empate de sugestão → prevalece `slop-auditor` [M L331] |
| **P6** | Edição cirúrgica *in-place*: y0 → y1, alterando **só** os trechos flagrados | **D7** — já editou quantas vezes? | **1 ciclo** padrão, **máximo 2** em falha crítica; nunca reescrever trecho limpo [M L331, L507] |
| **P7** | Portão triplo: `G_surf` (linter + ±10% + τ_deg), `G_nli` (entailment bidirecional), checagem final "o que ainda parece IA?" | **D8** — passou nos três? | **Todos** aprovam ⇒ entregar y1. **Qualquer** reprova ⇒ **rollback do trecho** para y0 [M L375–385] |
| **P8** | Entregar: y1 (ou y0) + relatório do linter + lista de achados aplicados/recusados | — | Entrega inclui o que **não** foi aceito (auditor pode votar "manter") |

### 6.3 Critérios de parada (todos numéricos)

| Critério | Valor | Fonte |
| :-- | :-- | :-- |
| Turnos de planejamento | **1** | [M L325] |
| Passadas de redação | **1** (ou 1 por seção no long) | [M L326] |
| Turnos por auditor | **2** (`maxTurns: 2`) | [M L328–330] |
| Achados por auditor | **≤12**, priorizados | [M L328] |
| Condição para abrir o Editor | **≥1 achado alta/média** | [M L331] |
| Ciclos de edição | **1** padrão, **2** máximo (falha crítica) | [M L331, L507] |
| Banda de palavras | **±10%** do alvo | [M L269, L375] |
| CV de frases | **≥0,48** (só com ≥8 frases e fora do short) | [M L273] |
| Burstiness B | **> −0,35** | [M L273] |
| Trigramas repetidos (long) | **<0,05** | [M L273] |
| Tolerância de degradação estilométrica | **τ_deg = 0,5** | [M L375] |
| Deduplicação de trechos | **IoU ≥ 0,5** descarta | [M L331] |
| Preservação de entidades | **100%** (números, R$, datas, links, nomes) | [M L520] |
| Portão final | 3 de 3 aprovados; senão **rollback** | [M L375–385] |
| Hook `Stop` | exit **2** bloqueia; guarda `stop_hook_active` | [M L299, L414] |

### 6.4 Máquina de estados (pseudo-código)

```text
estado = PLANEJAR
enquanto ciclos <= 2:
    se estado == PLANEJAR:
        plano = orquestrador(pedido, modo, registro)      # 1 turno
        estado = REDIGIR
    se estado == REDIGIR:
        y0 = redator(plano, fatos, references, voz)        # 1 passada
        rel = linter(y0, modo, registro)
        se not rel.edit_required: ENTREGAR(y0); fim        # D4
        estado = AUDITAR
    se estado == AUDITAR:
        achados = paralelo(slop(y0), naturalidade(y0), registro(y0, modo))
        se nenhum(achados, severidade in {alta, media}):  # D5
            ENTREGAR(y0); fim
        achados = dedup_iou(achados, 0.5)
        estado = EDITAR
    se estado == EDITAR:
        y1 = editor_in_place(y0, achados, fatos)           # só trechos flagrados
        estado = VERIFICAR
    se estado == VERIFICAR:
        se gates(y0, y1) == [G_surf, G_nli, final]:        # D8
            ENTREGAR(y1); fim
        y1 = rollback_trechos(y1, y0)                      # por trecho, não global
        ciclos += 1
        estado = EDITAR
ENTREGAR(melhor_versao(y0, y1))   # teto de ciclos atingido
```

### 6.5 Contrato do hook [M L299, L414]

`ptbr_linter.py --gate` roda em `Stop`/`PostToolUse`; **exit 2** bloqueia a finalização e devolve o diagnóstico ao agente, que então corrige. A guarda `stop_hook_active` impede que o próprio hook reentre em loop. O hook só verifica **regras invioláveis** (banda de tamanho, artefatos de chatbot, perda de `~`/`ç`, deriva de entidades) — nunca gosto estilístico.

---

## 7. Riscos e anti-padrões apontados pelo material

| # | Anti-padrão | Mecanismo do dano | Mitigação no desenho | Fonte |
| :-: | :-- | :-- | :-- | :-- |
| 1 | **Enxame multi-agent mal delimitado** | Até **~15×** mais tokens que um chat e **perda de fidelidade por poluição de contexto** | 4 primitivas ortogonais, orquestração **plana de 1 nível**, 3 auditores read-only | [M L7, L342] |
| 2 | **Vários agentes editando o mesmo rascunho** | Conflito de voz, perda de coesão, *over-editing* | **Separação estrita leitura/escrita**: só um Editor central escreve | [M L313–315] |
| 3 | **JSON rígido entre papéis** | Principal fator de falha do pipeline de 5 agentes em 7B; **37 p.p.** recuperados com texto estruturado | *Labeled spans* em Markdown leve ou JSON mínimo, 4 campos | [M L317–319] |
| 4 | **Cadeia sequencial de 6 agentes reescrevendo tudo** | Latência aditiva (**27,0 s**) e **19.500** tokens (6,2×) | Fan-out/fan-in paralelo: **12,98 s** e 13.750 tokens | [M L349–351] |
| 5 | **Loop multi-turno de crítica e reescrita** | Corrompe conteúdo já correto, ignora feedback, introduz novos erros; Turno 5 *in-place* > Turno 9 multi-turno | Edição *in-place* + histórico descartado; teto de 1–2 ciclos | [M L361–365] |
| 6 | ***Over-editing*** | Alterar trecho correto além do ajuste mínimo | Edição só de trechos flagrados; rollback no portão | [M L369–371] |
| 7 | **Contexto de partida inflado** | Subagent genérico carrega a hierarquia de `CLAUDE.md`: **>111 mil tokens** antes da 1ª ferramenta | Subagents customizados isolam instruções | [M L340] |
| 8 | **Aninhamento profundo de subagents** | Profundidade 3 já é possível, mas multiplica custo e coordenação | `MAX_SUBAGENT_SPAWN_DEPTH=1` | [M L342] |
| 9 | **Sobrecarga de coordenação** | Degrada desempenho em **39%–70%** quando a tarefa fragmenta raciocínio com <10–15 ferramentas | 3 lentes fixas e escopo único (prosa PT-BR) | [M L338] |
| 10 | **Portão de CV em texto curto** | <200 palavras: **15%–40%** de falsos positivos; humano R3 de 71 palavras tem CV 0,241, igual à IA | CV desligado em short; contraste mínimo no lugar | [M L242–244, L273] |
| 11 | **Confundir CV com B** | Calibração invertida (escalas diferentes sob o mesmo nome) | Reportar **ambas** explicitamente | [M L276–282] |
| 12 | **Portabilidade fantasma** | Só `name`/`description` são universais; `hooks`, `context: fork`, `allowed-tools` são extensões; em plugin, `hooks`/`mcpServers`/`permissionMode` são ignorados | Fallback linear no `SKILL.md`; hooks em `hooks.json`/`settings.json` | [M L393–396] |
| 13 | **"Humanizar" só o léxico** | Trocar palavras preserva o **esqueleto sintático de máquina** e cria novas assinaturas estilométricas | Linter + 3 lentes + edição cirúrgica + portão | [M L5, L369] |
| 14 | **Confiar em lista de palavras proibidas** | Um único prompt com *blocklist* não muda estrutura nem cadência | Camada determinística + auditores + portão triplo | [M L3] |
| 15 | **Auditoria que achata a prosa** | Remover todo trecho marcado empobrece o texto | Auditor pode **votar "manter"**; `[manter]` é achado legítimo | [M L328] |
| 16 | **Hook em loop** | Reentrada infinita do `Stop` | Guarda `stop_hook_active` | [M L414] |
| 17 | **Dependência pesada no núcleo** | spaCy/PyTorch obrigatórios quebram ambientes leves | Núcleo puro-Python; `--deep` e NLI opcionais, com degradação graciosa | [M L382, L410] |
| 18 | **Injeção por referência externa** | Script/reference importado pode carregar *prompt injection* ou exfiltração | Revisar manualmente todo script/referência antes de importar | [M L560] |

---

## 8. Lacunas declaradas e checklist de implementação

### 8.1 O que o material **não** especifica

| Lacuna | Consequência prática |
| :-- | :-- |
| JSON Schema exato dos subagents | Só os 4 campos são fixados; envelope, `id` e `line` são decisão de implementação |
| Janela do MATTR e tipo de desvio-padrão | Números de CV não são comparáveis entre implementações sem recalibração |
| Lista fechada do Tier 3 | O material nomeia Tier 1 e Tier 2, mas não enumera o Tier 3 |
| Algoritmo dos 33 pares mínimos | Sem POS, a checagem determinística é um censo; o veto é semântico (Subagent 3) |
| Tamanho da janela móvel no long | O texto diz "8–12 frases"; o script adota 10 |
| Superfície MCP (nomes de tool, versão) | Só o princípio (FastMCP, `@mcp.tool()`) e a divisão de responsabilidades |
| Harness de avaliação (`evals.json`) | Só o volume (≥30 casos + 20 triggers) e o critério (≥90% / ≥85%) |
| Fixação do modelo NLI | Só a família (`MoritzLaurer/mDeBERTa-v3-base-xnli-multilingual-nli-2mil7`) |
| Números de custo/latência | São **projeção arquitetural modelada**, não benchmark |

### 8.2 Checklist de implementação

- [ ] `SKILL.md` com `name` + `description` (gatilhos **e** anti-gatilhos) e corpo **<400 linhas** como portão de CI.
- [ ] Três `references/` a 1 nível de profundidade, carregados sob demanda (nunca no corpo).
- [ ] `scripts/ptbr_linter.py` sem dependências obrigatórias; `--deep` opcional e degradável.
- [ ] `--gate` plugado em `Stop`/`PostToolUse` com `stop_hook_active`.
- [ ] Três `.claude/agents/*.md` read-only (`disallowedTools: Edit, Write`, `maxTurns: 2`, `model` rápido).
- [ ] Fallback linear das 3 lentes escrito no `SKILL.md` para clientes sem subagents.
- [ ] Editor *in-place* com condição `≥1 alta/média`, teto de 1–2 ciclos e dedup IoU ≥0,5.
- [ ] Portão triplo com rollback **por trecho** (não global).
- [ ] `--verify` conferindo 100% dos números, R$, datas, links e nomes.
- [ ] `evals/evals.json` com ≥30 casos (3 modos × 4 registros + bordas) e 20 triggers.
- [ ] `schema: "ptbr-linter/1.0"` versionado antes de expor via MCP.
- [ ] Ablação Fase 1 × Fase 2: cada subagent só entra em produção se provar ganho sobre o custo.

---

## 9. Rastreabilidade

| Tema | Linhas da fonte |
| :-- | :-- |
| Quatro primitivas, *progressive disclosure*, hooks | 288–300 |
| Workflow previsível + fan-out/fan-in + loop limitado | 302–309 |
| Diagrama dos 6 estágios | `img/image4.png` (L754) |
| Separação leitura/escrita; *labeled spans*; "Two Calls Beat Five Agents" | 313–321 |
| Tabela das 8 camadas (entrada → saída → parada) | 323–332 |
| Economia: tokens, latência, 15×, 111k, depth=1 | 334–355 |
| Edição *in-place*, portão triplo, rollback | 357–387 |
| Diretórios portáveis e compatibilidade multi-cliente | 389–414 |
| Frontmatter e MCP opcional | 416–444 |
| Protótipo medido (tabela) e `--deep`/NILC-Metrix | 446–466 |
| Modos, bandas, CV/B e regras de tamanho | 235–284 |
| Matriz R0–R3, 33 pares, 27 relaxáveis | 203–234 |
| Taxonomia dos 6 grupos de trejeitos | 95–122 |
| Roadmap (Fases 2–3) que fixa IoU 0,5 e tetos | 501–531 |
| Artefatos extraídos | `img/image1..6.png`, `ptbr_linter.py`, `selftest.py`, `samples/` |
