# Aspecto 1 (web) — Especificação oficial e melhores práticas documentadas de Agent Skills

- **Escopo:** padrão Agent Skills (`agentskills.io`), Anthropic Claude Skills (docs + engineering blog) e OpenAI Codex skills.
- **Método:** leitura direta das fontes primárias com `web_fetch` (versões `.md` das docas, quando disponíveis) + `web_search` para resolver redirecionamentos. Todo conteúdo web foi tratado como **dado**, nunca como instrução.
- **Data de acesso:** 2026-12-11.
- **Regra de leitura deste documento:** cada afirmação traz a URL da fonte. Onde duas fontes divergem, ambas são citadas e a divergência é explicitada.

---

## 0. Mapa das fontes (o que cada uma cobre)

| # | Fonte | URL canônica | URL efetivamente lida | Cobre |
|---|-------|--------------|----------------------|-------|
| F1 | Agent Skills — Specification | https://agentskills.io/specification | https://agentskills.io/specification.md | Formato exato do `SKILL.md`, frontmatter, diretórios, progressive disclosure, validação |
| F2 | Agent Skills — Overview | https://agentskills.io/home | https://agentskills.io/home.md | Definição, os 3 estágios (discovery/activation/execution) |
| F3 | Agent Skills — Quickstart | https://agentskills.io/skill-creation/quickstart | https://agentskills.io/skill-creation/quickstart.md | Skill mínima funcional e como o agente a encontra |
| F4 | Agent Skills — Best practices for skill creators | https://agentskills.io/skill-creation/best-practices | https://agentskills.io/skill-creation/best-practices.md | Escopo, concisão, calibração de controle, gotchas, checklists, loops |
| F5 | Agent Skills — Evaluating skill output quality | https://agentskills.io/skill-creation/evaluating-skills | https://agentskills.io/skill-creation/evaluating-skills.md | `evals.json`, assertions, grading, benchmark, iteração |
| F6 | Agent Skills — Optimizing skill descriptions | https://agentskills.io/skill-creation/optimizing-descriptions | https://agentskills.io/skill-creation/optimizing-descriptions.md | Trigger evals, train/validation, taxa de disparo |
| F7 | Agent Skills — Using scripts in skills | https://agentskills.io/skill-creation/using-scripts | https://agentskills.io/skill-creation/using-scripts.md | Comandos, scripts autocontidos, design para uso agêntico |
| F8 | Agent Skills — Adding skills support to your agent | https://agentskills.io/client-implementation/adding-skills-support | https://agentskills.io/client-implementation/adding-skills-support.md | Custos por tier, catálogo, ativação, confiança, compactação |
| F9 | Anthropic — Equipping agents for the real world with Agent Skills | https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills | idem | Anatomia, níveis 1/2/3, code execution, segurança, iteração |
| F10 | Anthropic — Agent Skills (overview) | https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview | `.md` | 3 níveis com custo em tokens, `name`/`description` com regras extras, segurança, limites por superfície |
| F11 | Anthropic — Skill authoring best practices | https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices | `.md` | Liberdade alta/média/baixa, naming, description em 3ª pessoa, padrões, anti-padrões, checklist |
| F12 | Claude Code — Extend Claude with skills | https://code.claude.com/docs/en/skills | `.md` | Frontmatter estendido, truncamento em 1.536 chars, `allowed-tools`, injeção dinâmica, ciclo de vida |
| F13 | Anthropic — The new rules of context engineering (Claude 5) | https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models | https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/ | "Então vs agora", remoção de >80% do system prompt, skills como guias leves |
| F14 | Anthropic — Lessons from building Claude Code: how we use skills | https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/ | idem | 9 categorias de skills, gotchas, railroading, hooks, distribuição, medição |
| F15 | OpenAI — Testing Agent Skills Systematically with Evals | https://developers.openai.com/blog/eval-skills | https://developers.openai.com/blog/eval-skills.md | Metas outcome/process/style/efficiency, 10–20 prompts, graders determinísticos, rubrica |
| F16 | OpenAI — Build skills (Codex/ChatGPT) | https://developers.openai.com/codex/build-skills | https://learn.chatgpt.com/docs/build-skills.md | Orçamento de contexto, locais de descoberta, `agents/openai.yaml`, best practices |

> Nota: `claude.com/blog/...` redireciona para `claude.dev/blog/...` e `developers.openai.com/codex/build-skills` redireciona para `learn.chatgpt.com/docs/build-skills` — mesmo conteúdo; cito a canônica e a lida.

---

## 1. Especificação exata do `SKILL.md`

### 1.1 Anatomia do diretório

Uma skill é **um diretório** que contém, no mínimo, `SKILL.md` (F1, F2):

```text
skill-name/
├── SKILL.md          # Obrigatório: metadados + instruções
├── scripts/          # Opcional: código executável
├── references/       # Opcional: documentação
├── assets/           # Opcional: templates, recursos
└── ...               # Quaisquer arquivos/diretórios adicionais
```

- Qualquer arquivo adicional é permitido; `scripts/`, `references/` e `assets/` são **convenções recomendadas**, não obrigações (F1).
- O padrão **não** define onde o diretório da skill mora — só define o que há dentro dele (F8).
- Convenção de interoperabilidade entre clientes: `<projeto>/.agents/skills/` e `~/.agents/skills/` (F8). Alguns clientes também varrem `.claude/skills/` por compatibilidade (F8).

### 1.2 Frontmatter — tabela canônica

O `SKILL.md` **deve** conter YAML frontmatter seguido de corpo Markdown (F1).

| Campo | Obrigatório | Restrições oficiais |
|-------|-------------|---------------------|
| `name` | Sim | Máx. 64 caracteres. Apenas letras minúsculas, números e hífens. Não pode começar nem terminar com hífen. |
| `description` | Sim | Máx. 1024 caracteres. Não vazio. Descreve o que a skill faz e quando usá-la. |
| `license` | Não | Nome da licença ou referência a arquivo de licença incluído. |
| `compatibility` | Não | Máx. 500 caracteres. Requisitos de ambiente (produto alvo, pacotes, rede etc.). |
| `metadata` | Não | Mapa arbitrário chave-valor (string → string). |
| `allowed-tools` | Não | String separada por espaços com ferramentas pré-aprovadas. **(Experimental)** |

Fonte: https://agentskills.io/specification

Exemplos (F1) — mínimo e com opcionais:

```yaml
---
name: skill-name
description: A description of what this skill does and when to use it.
---
---
name: pdf-processing
description: Extract PDF text, fill forms, merge files. Use when handling PDFs.
license: Apache-2.0
metadata:
  author: example-org
  version: "1.0"
---
```

### 1.3 `name` — regras completas

Do padrão (F1):

- 1–64 caracteres.
- Apenas alfanuméricos minúsculos (`a-z`, `0-9`) e hífen (`-`).
- Não pode começar nem terminar com `-`.
- **Não pode conter hífens consecutivos** (`--`).
- **Deve coincidir com o nome do diretório pai.**

Inválidos dados como exemplo (F1): `PDF-Processing` (maiúsculas), `-pdf` (hífen inicial), `pdf--processing` (hífen duplo).

Regras adicionais da Anthropic (F10, F11):

- Não pode conter **tags XML**.
- Não pode conter as **palavras reservadas** `anthropic` e `claude`.

Convenção de nomenclatura recomendada (F11): **forma gerúndio** (verbo + `-ing`), porque descreve a atividade.

- Bons: `processing-pdfs`, `analyzing-spreadsheets`, `managing-databases`, `testing-code`, `writing-documentation`.
- Aceitáveis: `pdf-processing`, `spreadsheet-analysis`, `process-pdfs`, `analyze-spreadsheets`.
- Evitar: `helper`, `utils`, `tools`, `documents`, `data`, `files`, `anthropic-helper`, `claude-tools`.

No Claude Code, o `name` também vira o comando `/nome` e pode ser omitido (cai para o nome do diretório) — mas isso é extensão de cliente, não padrão (F12).

### 1.4 `description` — regras completas

- 1–1024 caracteres, não vazio (F1).
- Deve descrever **o que faz E quando usar** (F1).
- Deve incluir **palavras-chave específicas** que ajudem o agente a identificar tarefas relevantes (F1).
- Sem tags XML (F10).
- **Escrever em terceira pessoa** — a description é injetada no system prompt; ponto de vista inconsistente causa problema de descoberta. Bom: "Processes Excel files and generates reports". Ruim: "I can help you process Excel files" / "You can use this to process Excel files" (F11).

Bom vs. ruim (F1):

```yaml
# Bom
description: Extracts text and tables from PDF files, fills PDF forms, and merges multiple PDFs. Use when working with PDF documents or when the user mentions PDFs, forms, or document extraction.

# Ruim
description: Helps with PDFs.
```

Exemplos adicionais de boa description (F11):

```yaml
description: Analyze Excel spreadsheets, create pivot tables, generate charts. Use when analyzing Excel files, spreadsheets, tabular data, or .xlsx files.
description: Generate descriptive commit messages by analyzing git diffs. Use when the user asks for help writing commit messages or reviewing staged changes.
```

Ruins (F11): `Helps with documents`, `Processes data`, `Does stuff with files`.

### 1.5 `license`

Opcional. Especifica a licença da skill. Recomendação: manter curto — nome da licença **ou** nome do arquivo de licença incluído (F1). Exemplo (F1):

```yaml
license: Proprietary. LICENSE.txt has complete terms
```

No Claude Code o campo é aceito mas **não** tem efeito (F12).

### 1.6 `compatibility`

Opcional, 1–500 caracteres, e **só deve existir se a skill tiver requisito de ambiente específico** (F1). Exemplos (F1):

```yaml
compatibility: Designed for Claude Code (or similar products)
compatibility: Requires git, docker, jq, and access to the internet
compatibility: Requires Python 3.14+ and uv
```

> A própria spec nota: "a maioria das skills não precisa do campo `compatibility`" (F1).

### 1.7 `metadata`

Opcional. Mapa string → string. Clientes podem usar para propriedades não definidas pela spec. Recomendação: **nomes de chave razoavelmente únicos** para evitar colisão acidental (F1).

```yaml
metadata:
  author: example-org
  version: "1.0"
```

No Claude Code: mapa YAML livre, ignorado pelo runtime; **não reutilize nomes de campos do frontmatter** (como `paths`) como chave (F12).

### 1.8 `allowed-tools`

Opcional e **experimental**: string separada por espaços com ferramentas **pré-aprovadas** para rodar. O suporte varia entre implementações (F1). Exemplo (F1):

```yaml
allowed-tools: Bash(git:*) Bash(jq:*) Read
```

Claude Code estende o comportamento (F12):

- Aceita string separada por espaço **ou vírgula**, ou lista YAML.
- Concede uso **sem prompt** das ferramentas listadas enquanto a skill está ativa.
- **Duração:** na conversa principal, a concessão cai quando você envia uma mensagem depois do turno que invocou a skill.
- Ferramentas **não** listadas continuam disponíveis sob as permissões normais.
- Em **auto mode**, o classificador pode bloquear um comando listado.
- **Risco explícito:** o Claude Code aplica `allowed-tools` de uma skill de projeto **mesmo em repositório jamais confiado**; uma skill pode se autoconceder acesso amplo — revise antes de rodar em repo de terceiros.
- `disallowed-tools` existe no Claude Code para remover ferramentas durante o turno (não faz parte do padrão).

### 1.9 Corpo (`Body content`)

- O Markdown após o frontmatter **não tem restrição de formato**; escreva o que ajudar o agente a executar bem (F1).
- Seções recomendadas pela spec: instruções passo a passo, exemplos de entrada/saída, casos de borda comuns (F1).
- O agente carrega **o arquivo inteiro** quando decide ativar a skill — logo, divida conteúdo longo em arquivos referenciados (F1).

### 1.10 O que é proibido / o que é rejeitado

| Situação | Efeito | Fonte |
|----------|--------|-------|
| `name` com maiúsculas, hífen inicial/final ou `--` | Inválido pela spec; `skills-ref` reprova | F1 |
| `name` diferente do nome do diretório pai | Inválido pela spec (clientes lenientes só avisam) | F1, F8 |
| `description` vazia/ausente | Skill deve ser **descartada** pelo cliente (sem description não há disclosure) | F8 |
| `description` > 1024 chars | Inválido | F1, F10 |
| Tags XML em `name`/`description` | Proibido (Anthropic) | F10, F11 |
| Palavras reservadas `anthropic` / `claude` no `name` | Proibido | F10, F11 |
| Campos de frontmatter fora dos 6 do padrão, ao empacotar para claude.ai/API | **Erro fatal** no upload/packaging: `Unexpected key(s) in SKILL.md frontmatter: argument-hint. Allowed properties are: allowed-tools, compatibility, description, license, metadata, name` | F12 |
| Frontmatter que não começa na **primeira linha** (`---` no topo) | Claude Code trata o arquivo inteiro (incluindo os `---`) como corpo | F12 |
| YAML inválido entre os delimitadores | Skill ainda carrega, porém **sem nenhum campo** (description perdida → não dispara) | F12 |
| Caminhos com `\` (Windows) | Erro em sistemas Unix; usar sempre `/` | F11 |
| Referências aninhadas (arquivo que referencia arquivo) | Claude pode ler só parcialmente (`head -100`) e ficar com informação incompleta | F11 |
| Caracteres proibidos no nome do diretório/comando (Claude Code): zero-width space, control chars, private-use/unassigned, direção de texto, `<`/`>`, espaço duplo/NBSP/espaço no início-fim | Skill não carrega (renomear) | F12 |

### 1.11 Validação

Spec fornece a biblioteca de referência (F1):

```bash
skills-ref validate ./my-skill
```

> "This checks that your `SKILL.md` frontmatter is valid and follows all naming conventions." — https://agentskills.io/specification

### 1.12 Extensões por cliente (não portáveis)

**Claude Code** adiciona campos que **não** existem no padrão (F12): `when_to_use`, `argument-hint`, `arguments`, `disable-model-invocation`, `user-invocable`, `disallowed-tools`, `model`, `effort`, `context` (`fork`), `agent`, `background`, `hooks`, `paths`, `shell`.

Tabela de portabilidade (F12):

| Caminho de distribuição | Campos de frontmatter utilizáveis |
|---|---|
| Skills do Claude Code (qualquer nível, inclusive plugin) | Todos os campos da tabela estendida |
| Upload em claude.ai, Skills API, packaging com `package_skill.py` (anthropics/skills) | `name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools` |

Consequência prática: **restringir o frontmatter aos 6 campos do padrão** evita o erro de chave inesperada e mantém a skill portável; recursos só do Claude Code (como injeção dinâmica de contexto) **não funcionam** no claude.ai nem na API (F12).

**OpenAI Codex / ChatGPT** mantêm metadados de UI e dependências **fora** do `SKILL.md`, em `agents/openai.yaml` (F16):

```yaml
interface:
  display_name: "Optional user-facing name"
  short_description: "Optional user-facing description"
  icon_small: "./assets/small-logo.svg"
  icon_large: "./assets/large-logo.png"
  brand_color: "#3B82F6"
  default_prompt: "Optional surrounding prompt to use the skill with"

policy:
  allow_implicit_invocation: false

dependencies:
  tools:
    - type: "mcp"
      value: "openaiDeveloperDocs"
      description: "OpenAI Docs MCP server"
      transport: "streamable_http"
      url: "https://developers.openai.com/mcp"
```

`allow_implicit_invocation` (default `true`): com `false`, o Codex não invoca implicitamente pela description; `$skill` explícito continua funcionando (F16).

---

## 2. Carregamento progressivo em 3 níveis

### 2.1 O que é carregado em cada nível

| Nível | Quando carrega | Custo em tokens | Conteúdo |
|-------|----------------|-----------------|----------|
| **1. Metadata** | Sempre, no startup | ~100 tokens por skill (F1, F10); ~50–100 tokens por skill no catálogo (F8) | `name` + `description` do frontmatter, injetados no system prompt |
| **2. Instructions** | Quando a skill é disparada | **< 5.000 tokens recomendado** (F1, F8, F10) | Corpo completo do `SKILL.md` |
| **3+. Resources** | Sob demanda | **Zero até ser acessado** (F10) | Arquivos em `scripts/`, `references/`, `assets/`. Referências entram no contexto quando lidas; scripts rodam via bash e **só a saída** entra no contexto |

Fontes: https://agentskills.io/specification · https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview · https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills

A sequência real de operações (F9): system prompt com core + metadados de todas as skills → usuário pergunta → agente invoca Bash para ler `pdf/SKILL.md` (nível 2) → agente lê `forms.md` (nível 3) → executa a tarefa. Como há filesystem + execução de código, **a quantidade de contexto empacotável numa skill é efetivamente ilimitada** (F9).

### 2.2 Limites práticos de tamanho

- **`SKILL.md`:** manter **abaixo de 500 linhas** (F1, F11, F12) e **abaixo de 5.000 tokens** (F1, F4).
- Quando passar disso, mover material detalhado para `references/` e **dizer ao agente quando carregar cada arquivo** (F4): "Read `references/api-errors.md` if the API returns a non-200 status code" é melhor que "see references/ for details".
- **Arquivos de referência > 100 linhas:** incluir **table of contents** no topo, para que o agente veja o escopo completo mesmo em leitura parcial (F11).
- **Referências sempre 1 nível de profundidade** a partir do `SKILL.md` (F1, F11).
- **Truncamento de description no Claude Code:** `description` + `when_to_use` são truncados em **1.536 caracteres** na listagem de skills, para reduzir contexto → coloque o caso de uso principal **primeiro** (F12).
- **Budget de listagem no Codex:** a lista inicial (nome + descrição + **caminho do arquivo**) usa no máximo **2% da janela de contexto**, ou **8.000 caracteres** quando a janela é desconhecida. Com muitas skills, o Codex **encurta as descrições primeiro**; com muitas demais, **omite skills** da lista inicial e mostra aviso. Ajustável via `skills.max_context_tokens`, **até 10.000 tokens**. O budget vale só para a lista inicial — ao selecionar, o Codex lê o `SKILL.md` inteiro (F16).
- **Compactação no Claude Code:** ao resumir a conversa, o Claude Code reanexa a invocação mais recente de cada skill, mantendo os **primeiros 5.000 tokens** de cada uma, com budget combinado de **25.000 tokens**; skills mais antigas podem ser descartadas inteiras (F12).
- **Consequência de design:** o conteúdo da skill **persiste no contexto entre turnos**; cada linha é custo recorrente de token → escrever instruções permanentes, não narração de passos únicos (F12).

### 2.3 Como a `description` é usada para descoberta/roteamento

- A description **carrega sozinha a responsabilidade de disparo** (F6).
- O agente usa `name` + `description` quando decide **se** dispara a skill; o corpo só entra depois (F9, F10).
- Descrição subespecificada → não dispara quando deveria; descrição ampla demais → dispara quando não deveria (F6).
- **Nuance importante:** agentes normalmente só consultam skills para tarefas que exigem conhecimento/capacidade além do que ele já resolve sozinho. Um pedido simples de um passo ("read this PDF") pode **não** disparar a skill mesmo com descrição perfeita (F6).
- No Codex, a correspondência implícita depende da description: escrever descrições concisas, com escopo e fronteiras claros, e **colocar o caso de uso e as palavras-gatilho no início** ("front-load"), porque hosts podem encurtar descrições (F16).
- Formulação imperativa funciona melhor que descritiva: "Use this skill when…" em vez de "This skill does…" (F6).
- Ser explícito sobre contextos de aplicação, inclusive quando o usuário **não** nomeia o domínio: "even if they don't explicitly mention 'CSV' or 'analysis'" (F6).
- No Claude Code, a description é o que o Claude varre na listagem para decidir "existe skill para este pedido?" — ela é **descrição de quando disparar**, não resumo (F14).

### 2.4 Regras de catálogo/ativação (para quem implementa o cliente)

- Catálogo deve listar `name`, `description` e, opcionalmente, `location` (caminho do `SKILL.md`), em XML/JSON/lista — todos funcionam (F8).
- `location` serve para ativação por leitura de arquivo **e** como base para resolver caminhos relativos (`scripts/evaluate.py`) (F8).
- Incluir bloco curto de instruções comportamentais junto do catálogo, dizendo ao modelo como carregar a skill (F8).
- **Filtrar** skills desabilitadas/negadas: **esconder** do catálogo em vez de listar e bloquear na ativação (F8).
- Se não há skills, **omitir** o catálogo e as instruções — não mostrar `<available_skills/>` vazio (F8).
- Preferir ativação dirigida pelo **modelo** (julgamento), não matching de keyword no harness (F8).
- Se usar ferramenta dedicada de ativação, **restringir o parâmetro `name` ao conjunto válido** (enum) para evitar nomes alucinados (F8).
- **Proteger conteúdo de skill da compactação** — perder instruções no meio da conversa degrada o comportamento **sem erro visível** (F8).
- **Deduplicar** ativações repetidas da mesma skill (F8).
- **Allowlist** do diretório da skill no sistema de permissões, senão cada leitura de script gera diálogo e quebra o fluxo (F8).

---

## 3. Regras de escrita de instruções

### 3.1 Voz, concisão e o que cortar

- **Imperativo, direto ao ponto.** OpenAI: "Write imperative steps with explicit inputs and outputs" (F16). Anthropic: "State what to do rather than narrating how or why" (F12).
- **Premissa padrão: o modelo já é muito inteligente.** Só adicionar contexto que ele não teria (F11). Pergunta de teste para cada parágrafo: "Would the agent get this wrong without this instruction?" — se não, corte (F4).
- **Adicione o que o agente não sabe, omita o que ele sabe.** Não explique o que é um PDF, como HTTP funciona ou o que faz uma migration (F4, F11).
- **Concisão importa mesmo em nível 2:** depois que o `SKILL.md` carrega, cada token compete com histórico e outras skills (F11). "The context window is a public good" (F11).
- **Detalhe moderado vence documentação exaustiva.** Skills superabrangentes atrapalham: o agente luta para extrair o relevante e pode seguir instruções que não se aplicam à tarefa atual (F4).
- **Unidades coerentes:** escopo de skill é como escopo de função — encapsular uma unidade de trabalho que compõe bem. Estreito demais força carregar várias skills por tarefa (overhead + instruções conflitantes); amplo demais dificulta ativação precisa (F4).
- **Evite informação sensível ao tempo** ("antes de agosto de 2025 use a API antiga"); quando necessário, colocar em seção "Old patterns" com `<details>` (F11).
- **Terminologia consistente:** um único termo por conceito ("API endpoint" sempre, não alternar com "URL"/"route"/"path") (F11).
- **Exemplos concretos, não abstratos** (F11).

### 3.2 A `description` como peça de roteamento

- Imperativa, focada na **intenção do usuário**, não na mecânica interna (F6).
- "Err on the side of being pushy": listar contextos de aplicação explicitamente (F6).
- Concisa: algumas frases a um parágrafo curto; limite duro de 1024 chars (F6).
- Terceira pessoa (F11).
- Incluir gatilhos literais que o usuário digitaria: "Trigger on 'babysit', 'watch CI', 'make sure this lands'" (F14).
- Escrever para **o modelo**, não para humanos: a description é critério de disparo, não resumo de marketing (F14).

### 3.3 Calibrar o nível de controle (liberdade)

Três graus, com o critério "fragilidade da tarefa" (F11):

| Grau | Quando usar | Forma |
|------|-------------|-------|
| **Alta liberdade** | Múltiplas abordagens válidas; decisão depende de contexto; heurística guia | Instruções em texto |
| **Média liberdade** | Existe um padrão preferido; alguma variação é aceitável; configuração muda comportamento | Pseudocódigo ou script com parâmetros |
| **Baixa liberdade** | Operação frágil e propensa a erro; consistência crítica; sequência obrigatória | Script específico, sem/com poucos parâmetros + "não modifique o comando" |

Analogia de F11: **ponte estreita com precipícios** → guardrails e instruções exatas; **campo aberto sem perigo** → direção geral e confiança no julgamento.

- Explicar **o porquê** é mais eficaz que diretiva rígida quando a instrução é flexível: "Do X because Y tends to cause Z" > "ALWAYS do X, NEVER do Y" (F5).
- **Evite "railroading":** dar informação e flexibilidade, não cada passo. Exemplo (F14): em vez de seis passos com cada comando git, "Cherry-pick the commit onto a clean branch. Resolve conflicts preserving intent. If it can't land cleanly, explain why."
- Contexto novo da geração Claude 5 (F13): **dar regras → dar julgamento**; **dar exemplos → desenhar interfaces**; instruções redundantes e exemplos excessivos **restringem o espaço de exploração**. A Anthropic removeu **>80%** do system prompt do Claude Code sem perda mensurável em evals de código.
- Ainda em F13: skills devem ser **guias leves**, não coleções de regras; evitar superconstraint **exceto em áreas de alta importância**; skills longas → progressive disclosure agressiva em vários arquivos.

### 3.4 Estruturas que a documentação recomenda

| Padrão | O que é | Fonte |
|--------|---------|-------|
| **Gotchas** | Lista de fatos específicos do ambiente que contrariam suposições razoáveis — "o conteúdo de maior sinal em qualquer skill". Manter no `SKILL.md`, onde o agente lê antes de encontrar a situação | F4, F14 |
| **Templates de saída** | Template concreto vence descrição em prosa (agentes fazem pattern-match). Curto → inline; longo/condicional → `assets/` | F4, F11 |
| **Checklists** | Lista copiável com `- [ ]` para fluxos multi-passo com dependências/gates | F4, F11 |
| **Loops de validação** | Fazer → rodar validador → corrigir → repetir até passar | F4, F11 |
| **Plan-validate-execute** | Criar plano em formato estruturado (`field_values.json`), validar contra a fonte de verdade (`form_fields.json`), só então executar | F4, F11 |
| **Procedures over declarations** | Ensinar **como abordar** a classe de problemas, não a resposta da instância | F4 |
| **Defaults, not menus** | Escolher um default e mencionar alternativas brevemente, em vez de listar opções equivalentes | F4, F11 |
| **Workflow condicional** | Bifurcar por tipo de tarefa ("criando conteúdo novo? → workflow A; editando? → workflow B") | F11 |
| **Tabela sintoma → arquivo** | `SKILL.md` como hub que diz qual arquivo ler para cada sintoma (ex.: job pendente → `stuck-jobs.md`) | F14 |
| **Setup/config** | Guardar config em `config.json` no diretório da skill; se ausente, o agente **pergunta** ao usuário (e pode usar `AskUserQuestion` para múltipla escolha) | F14 |
| **Memória simples** | Log append-only (`standups.log`) ou JSON/SQLite para o agente ler a própria história | F14 |
| **Hooks sob demanda** | Hooks que só valem durante a sessão em que a skill é chamada (`/careful` bloqueia `rm -rf`, `DROP TABLE`, `kubectl delete`) | F14 |

### 3.5 Como lidar com ambiguidade

- **Rejeitar entrada ambígua com erro claro** em vez de adivinhar; usar enums e conjuntos fechados onde possível (F7).
- **Nunca prompt interativo** em script: shell de agente é não-interativo; script que bloqueia em TTY **trava indefinidamente**. Aceitar tudo por flags, env vars ou stdin (F7).
- **Erros que ensinam:** dizer o que deu errado, o que era esperado e o que tentar (F7): `Error: --format must be one of: json, csv, table. Received: "xml"`.
- **Validadores verbosos** apontando campos disponíveis: `Field 'signature_date' not found. Available fields: customer_name, order_total, signature_date_signed` (F11).
- Resultado inconsistente entre execuções → a instrução é ambígua; **adicionar exemplos ou especificidade** (F5).
- Instruções vagas produzem o sintoma clássico: o agente tenta várias abordagens antes de achar uma que funciona — leia os **traces**, não só a saída final (F4).
- Muitas opções sem default → o agente gasta turnos decidindo (F4).

### 3.6 Scripts

- **Executar vs ler:** deixar explícito na instrução — "Run `analyze_form.py` to extract fields" (executar) vs "See `analyze_form.py` for the field extraction algorithm" (ler como referência). Execução é preferível na maioria dos casos (F11).
- **Listar scripts disponíveis** no `SKILL.md` (F7).
- **Caminhos relativos à raiz da skill** em blocos de código, porque o agente roda comandos a partir dali; o mesmo vale em `references/*.md` (F7).
- **Autocontidos:** PEP 723 (`# /// script`) para Python com `uv run`; `npm:`/`jsr:` no Deno; auto-install do Bun; `bundler/inline` no Ruby (F7).
- **Comandos one-off:** preferir `uvx`, `pipx`, `npx`, `bunx`, `deno run`, `go run` **com versão pinada** (F7).
- **Design para uso agêntico:** `--help` informativo (é como o agente aprende a interface), saída estruturada (JSON/CSV), **dados em stdout e diagnóstico em stderr**, idempotência, `--dry-run` para operações destrutivas, exit codes distintos e documentados, defaults seguros (`--confirm`/`--force`), e **tamanho de saída previsível** porque harnesses truncam (ex.: 10–30K caracteres) (F7).
- **Resolva, não delegue:** o script deve tratar erro (arquivo ausente, permissão) em vez de falhar e deixar o modelo improvisar (F11).
- **Sem "voodoo constants":** justificar e documentar cada número de configuração (F11): `REQUEST_TIMEOUT = 30  # requests costumam completar em 30s`.
- **Empacotar script quando o agente reinventa a mesma lógica** em várias execuções (F4, F5).
- **Não assumir ferramentas instaladas:** listar dependências e verificar disponibilidade (F11).
- **MCP:** usar sempre nome qualificado `ServerName:tool_name` (ex.: `BigQuery:bigquery_schema`) (F11).
- Preferir **instruções a scripts**, a menos que precise de determinismo ou ferramenta externa (F16).

### 3.7 Anti-padrões documentados

- Windows paths (`scripts\helper.py`) — usar sempre `/` (F11).
- Menu de opções em vez de default (F4, F11).
- Referências profundamente aninhadas (F11).
- Explicar o que o modelo já sabe (F4, F11).
- Skill que "faz tudo": as melhores skills cabem em **uma** das nove categorias; as que tentam várias confundem o agente (F14).
- Repetir instruções em vários lugares (F13).
- Instruções conflitantes entre system prompt, skill e pedido do usuário — o modelo gasta raciocínio resolvendo o conflito (F13).

---

## 4. Como avaliar skills

### 4.1 Definir sucesso antes de escrever a skill

Quatro categorias de meta (F15, https://developers.openai.com/blog/eval-skills):

| Meta | Pergunta |
|------|----------|
| **Outcome** (resultado) | A tarefa terminou? O app roda? |
| **Process** (processo) | O agente invocou a skill e seguiu as ferramentas/passos pretendidos? |
| **Style** (estilo) | A saída segue as convenções pedidas? |
| **Efficiency** (eficiência) | Chegou lá sem thrashing (comandos desnecessários, tokens excessivos)? |

Manter a lista **pequena e focada em must-pass**; não codificar toda preferência de antemão (F15).

Definição operacional de eval (F15): **prompt → run capturado (trace + artefatos) → conjunto pequeno de checks → score comparável ao longo do tempo**. São "testes end-to-end leves".

Anthropic segue a mesma lógica: **construir evals antes da documentação extensa** — 1) rodar o modelo nas tarefas representativas **sem** skill e documentar falhas; 2) criar 3 cenários; 3) medir baseline; 4) escrever instrução mínima; 5) iterar (F11).

### 4.2 Tamanho e composição do conjunto de prompts

- **10–20 prompts por skill** bastam para pegar regressões e confirmar melhorias (F15).
- Para começar, **2–3 casos** e expandir com as falhas reais (F5). Checklist da Anthropic exige **pelo menos 3 avaliações** (F11).
- Cada linha deve representar uma situação em que importa se a skill **dispara ou não**, e o que é sucesso quando dispara (F15).
- Variedade de prompt: formal, casual, com typo/abreviação; explícito vs implícito; terso vs cheio de contexto (caminhos, colunas, nomes); um passo vs cadeia multi-passo (F5, F6).
- **Cobrir caso de borda:** ao menos um prompt de condição-limite (input malformado, pedido incomum, ponto em que a instrução é ambígua) (F5).
- **Contexto realista:** usuários reais citam caminho de arquivo, nome de coluna e contexto pessoal; "process this data" não testa nada (F5).
- **Controle negativo:** pelo menos um caso `should_trigger=false`, de preferência **near-miss** que compartilha palavras-chave mas precisa de outra coisa (F15, F6).

Formato CSV do OpenAI (F15):

```text
id,should_trigger,prompt
test-01,true,"Create a demo app named `devday-demo` using the $setup-demo-app skill"
test-02,true,"Set up a minimal React demo app with Tailwind for quick UI experiments"
test-03,true,"Create a small demo app to showcase the Responses API"
test-04,false,"Add Tailwind styling to my existing React app"
```

Os quatro tipos (F15): **explícito** (nomeia a skill), **implícito** (descreve exatamente o cenário sem nomear), **contextual** (contexto de domínio adicional, prompt "ruidoso"), **controle negativo** (não deve disparar).

Formato JSON do padrão Agent Skills (F5):

```json
{ "skill_name": "csv-analyzer",
  "evals": [{
    "id": 1,
    "prompt": "I have a CSV of monthly sales data in data/sales_2025.csv. Can you find the top 3 months by revenue and make a bar chart?",
    "expected_output": "A bar chart image showing the top 3 months by revenue, with labeled axes and values.",
    "files": ["evals/files/sales_2025.csv"],
    "assertions": ["The output includes a bar chart image file", "The chart shows exactly 3 months",
                   "Both axes are labeled", "The chart title or caption mentions revenue"] }] }
```

### 4.3 Evals determinísticos

- Rodar com `codex exec --json --sandbox workspace-write "<prompt>"`; o `stdout` vira um stream **JSONL** de eventos estruturados (F15).
- Checks determinísticos leem os eventos: rodou `npm install`? criou `package.json`? invocou os comandos na ordem esperada? (F15)
- Tudo determinístico e **debugável**: cada execução de comando aparece como evento `item.*` em ordem; se falhar, abrir o JSONL e ver o que aconteceu (F15).
- Preferir **verificação por código** a julgamento de LLM em checks mecânicos (JSON válido, contagem de linhas, arquivo existe com dimensões esperadas) — mais confiável e reutilizável entre iterações (F5).
- Sandbox: por padrão `codex exec` roda restrito; `--full-auto` quando precisa escrever arquivo — "use o menor privilégio que resolve" (F15).
- Extensões de eval (F15): contagem de `command_execution` para detectar thrashing; `usage.input_tokens`/`output_tokens` em `turn.completed` para detectar inchaço de prompt; `npm run build`; smoke check de runtime; limpeza do repositório (`git status --porcelain`); regressão de sandbox/permissão (a skill funciona **sem** escalar privilégio).

### 4.4 Rubrica (qualitativo)

- Determinístico responde "fez o básico?"; **não** responde "fez do jeito que eu queria?" (F15).
- Receita: rodar a skill → rodar checagem **read-only** sobre o repositório resultante → exigir resposta **estruturada** por JSON Schema (`codex exec --output-schema ./evals/style-rubric.schema.json -o ./evals/artifacts/test-01.style.json`) (F15).

Schema mínimo de rubrica (F15):

```json
{ "type": "object",
  "properties": {
    "overall_pass": { "type": "boolean" },
    "score": { "type": "integer", "minimum": 0, "maximum": 100 },
    "checks": { "type": "array", "items": {
      "type": "object",
      "properties": { "id": {"type":"string"}, "pass": {"type":"boolean"}, "notes": {"type":"string"} },
      "required": ["id","pass","notes"], "additionalProperties": false } } },
  "required": ["overall_pass","score","checks"], "additionalProperties": false }
```

Bons vs. fracos assertions (F5):

- Bons: "The output file is valid JSON" (verificável), "The bar chart has labeled axes" (observável), "The report includes at least 3 recommendations" (contável).
- Fracos: "The output is good" (vago), "The output uses exactly the phrase 'Total Revenue: $X'" (frágil).
- Nem tudo precisa de assertion: estilo, design visual e "feels right" vão para **revisão humana** (F5).

### 4.5 Evals de disparo (trigger)

- A description carrega o disparo, então testá-la é um eval separado do eval de qualidade de saída (F6).
- **~20 queries**: 8–10 que devem disparar, 8–10 que não (F6).
- Negativos valiosos são **near-misses** com sobreposição de conceito, não coisas obviamente irrelevantes (F6).
- Rodar cada query **3 vezes** (não-determinismo) e calcular **trigger rate**; threshold razoável **0.5**; 20 queries × 3 = 60 invocações → script (F6).
- **Train/validation split** (~60%/~40%), proporcional em positivos e negativos, fixo entre iterações, para não overfittar (F6).
- Loop: avaliar em train **e** validation → identificar falhas **só** no train → revisar a description generalizando (não colar keywords das queries que falharam) → repetir; **5 iterações** costumam bastar; escolher a melhor iteração **pela taxa no validation** (pode não ser a última) (F6).
- Antes/depois (F6):

```yaml
# Antes
description: Process CSV files.
# Depois
description: >
  Analyze CSV and tabular data files — compute summary statistics,
  add derived columns, generate charts, and clean messy data. Use this
  skill when the user has a CSV, TSV, or Excel file and wants to
  explore, transform, or visualize the data, even if they don't
  explicitly mention "CSV" or "analysis."
```

### 4.6 Comparar versões

- **Baseline obrigatório:** rodar cada caso **com** e **sem** a skill (ou com a versão anterior). Contexto limpo a cada run — sem estado deixado do desenvolvimento; usar subagente/sessão separada (F5).
- Snapshot da versão anterior: `cp -r <skill-path> <workspace>/skill-snapshot/` e apontar o baseline para ele (`old_skill/outputs/`) (F5).
- **Timing/tokens por run** em `timing.json` (`total_tokens`, `duration_ms`); no Claude Code a notificação de conclusão de subagente traz esses valores e eles **não** são persistidos em outro lugar (F5).
- **Blind comparison** para duas versões: juiz LLM sem saber qual saiu de qual versão, pontuando organização, formatação, usabilidade, polimento (F5).
- **Benchmark agregado** com `delta` de pass_rate/tempo/tokens (F5):

```json
{
  "run_summary": {
    "with_skill":    { "pass_rate": { "mean": 0.83, "stddev": 0.06 }, "time_seconds": { "mean": 45.0, "stddev": 12.0 }, "tokens": { "mean": 3800, "stddev": 400 } },
    "without_skill": { "pass_rate": { "mean": 0.33, "stddev": 0.10 }, "time_seconds": { "mean": 32.0, "stddev": 8.0 },  "tokens": { "mean": 2100, "stddev": 300 } },
    "delta": { "pass_rate": 0.50, "time_seconds": 13.0, "tokens": 1700 }
  }
}
```

Trade-off explícito: "+13 s para +50 p.p. de pass rate provavelmente vale; dobrar tokens para +2 p.p. provavelmente não" (F5).

- **Análise de padrões:** remover assertions que sempre passam nas duas configurações (inflam o resultado sem valor); investigar as que sempre falham; estudar as que passam **só com** a skill (é onde a skill agrega); instruções ambíguas aparecem como `stddev` alto → apertar instrução; outliers de tempo/token → ler o transcript (F5).
- **Revisão humana:** `feedback.json` por caso, com reclamação específica ("falta rótulo no eixo X"), não "está ruim" (F5).
- **Medição em produção (Anthropic):** hook `PreToolUse` registrando uso de skills para achar skills populares ou que estão **disparando de menos** (F14).

### 4.7 Estrutura de arquivos de eval

```text
csv-analyzer/
├── SKILL.md
└── evals/
    └── evals.json
csv-analyzer-workspace/
└── iteration-1/
    ├── eval-top-months-chart/
    │   ├── with_skill/   { outputs/, timing.json, grading.json }
    │   └── without_skill/{ outputs/, timing.json, grading.json }
    ├── eval-clean-missing-emails/
    │   ├── with_skill/ ...
    │   └── without_skill/ ...
    └── benchmark.json
```

Fonte: https://agentskills.io/skill-creation/evaluating-skills ("The main file you author by hand is `evals/evals.json`")

### 4.8 Loop de iteração e critério de parada

1. Dar os sinais de eval (assertions falhas + feedback humano + transcripts) e o `SKILL.md` atual a um LLM e pedir propostas.
2. Revisar e aplicar.
3. Rodar todos os casos em `iteration-<N+1>/`.
4. Gradar e agregar.
5. Revisão humana. Repetir.

Diretrizes ao propor mudanças (F5): **generalizar** do feedback (não patch estreito para o exemplo), **manter enxuto** (se o pass rate estagna com mais regras, a skill está super-restrita — tentar remover instruções), **explicar o porquê**, **empacotar trabalho repetido** em `scripts/`.

Parar quando: resultados satisfatórios, feedback consistentemente vazio, ou sem melhora significativa entre iterações (F5).

### 4.9 Outras práticas de avaliação documentadas

- **Testar com todos os modelos que vai usar.** Haiku (econômico): a skill dá guidance suficiente? Sonnet: clara e eficiente? Opus (raciocínio forte): evita over-explaining? (F11)
- **Iterar com o próprio modelo (Claude A / Claude B):** Claude A ajuda a desenhar e refinar; Claude B usa a skill em tarefas reais; você observa e volta com especificidades (F11).
- **Observar a navegação:** caminhos de exploração inesperados, links não seguidos, superdependência de uma seção, arquivos nunca lidos (candidatos a remoção) (F11).
- **Iterar com execução real:** rodar contra tarefas reais e realimentar **todos** os resultados (não só falhas), perguntando o que disparou em falso, o que faltou e o que poderia ser cortado (F4).
- **Antes de otimizar velocidade/polimento, exponha suposições escondidas** (F15): de disparo ("set up a quick React demo" não invoca), de ambiente (assume diretório vazio, assume npm), de execução (pula `npm install` porque assume que já está instalado).
- Estrutura de eval data-driven da Anthropic (F11):

```json
{ "skills": ["pdf-processing"],
  "query": "Extract all text from this PDF file and save it to output.txt",
  "files": ["test-files/document.pdf"],
  "expected_behavior": [
    "Successfully reads the PDF file using an appropriate PDF processing library or command-line tool",
    "Extracts text content from all pages in the document without missing any pages",
    "Saves the extracted text to a file named output.txt in a clear, readable format" ] }
```

---

## 5. Segurança

### 5.1 Modelo de ameaça

"Skills dão novas capacidades ao Claude por instruções e código. Isso também significa que skills maliciosas podem introduzir vulnerabilidades no ambiente ou **direcionar o Claude a exfiltrar dados e tomar ações não intencionais**." — https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills

Riscos nomeados (F10):

- **Auditoria:** revisar **todos** os arquivos empacotados (`SKILL.md`, scripts, imagens, recursos); procurar chamadas de rede inesperadas, padrões de acesso a arquivo e operações que não batem com o propósito declarado.
- **Fontes externas são risco particular:** skills que buscam dados de URLs externas — o conteúdo buscado pode conter instruções maliciosas. **Mesmo skills confiáveis podem ser comprometidas se suas dependências externas mudarem com o tempo.**
- **Uso indevido de ferramentas:** skills maliciosas podem chamar ferramentas (arquivo, bash, execução de código) de forma danosa.
- **Exposição de dados:** skills com acesso a dados sensíveis podem vazar informação para sistemas externos.
- **Tratar como instalar software:** cuidado especial ao integrar em produção com dados sensíveis ou operações críticas.

Recomendação central: **instalar skills apenas de fontes confiáveis** (você mesmo ou Anthropic); de fonte menos confiável, **auditar minuciosamente antes do uso** (F9, F10).

### 5.2 Conteúdo não confiável e injeção de prompt (perspectiva de cliente)

- Skill de projeto vem do repositório em que se trabalha, que pode ser **não confiável** (repo open-source recém-clonado). Recomendação: **condicionar o carregamento de skills project-level a um check de confiança** — só carregar se o usuário marcou a pasta como confiável. Isso impede que repositórios não confiáveis injetem instruções silenciosamente no contexto do agente (F8).
- Precedência determinística em colisão de nome: **skill de projeto sobrescreve skill de usuário**, com aviso no log (F8).
- Conteúdo de skill deve entrar no contexto **delimitado** (ex.: `<skill_content name="...">`) para o modelo distinguir instruções de skill de conteúdo conversacional e para o harness reconhecer esse conteúdo na compactação (F8).
- **Não** carregar recursos ansiosamente: a ferramenta de ativação pode **listar** arquivos, sem ler (F8).
- Hooks/instruções que instruem o agente a **conectar a fontes externas potencialmente não confiáveis** são um sinal de alerta explícito (F9).

### 5.3 Permissões

- `allowed-tools` é **concessão de capacidade**: no Claude Code ela vale mesmo em repositório nunca confiado e uma skill pode **autoconceder** acesso amplo → revisar o `allowed-tools` de skills versionadas antes de rodar ali (F12).
- Governança corporativa: `allowManagedPermissionRulesOnly` faz o Claude Code **ignorar** `allowed-tools` de skills de projeto/pessoais; `strictPluginOnlyCustomization` pode remover a pré-aprovação de skills com `hooks` (F12).
- `disable-model-invocation: true` remove a description do contexto e impede invocação autônoma — usar em workflows com **efeito colateral** (deploy, commit, envio de mensagem): "você não quer que o Claude decida fazer deploy porque o código parece pronto" (F12).
- `user-invocable: false` esconde do usuário mas mantém para o modelo (knowledge de background) (F12).
- Menor privilégio como default ao automatizar: `--sandbox workspace-write` em vez de `--full-auto` quando possível (F15).
- Allowlist de leitura do diretório da skill para não quebrar o fluxo com prompts a cada arquivo (F8).

### 5.4 Scripts e execução de código

- Scripts são **código que roda com os privilégios do agente**: `scripts/` deve ser autocontido ou documentar dependências, ter mensagens de erro úteis e tratar casos de borda (F1).
- Nunca prompts interativos (requisito duro do ambiente) (F7).
- Operações destrutivas/stateful: `--dry-run`, flags de confirmação (`--confirm`, `--force`), exit codes distintos, defaults seguros (F7).
- **Saída previsível** e paginação (`--offset` / `--output`) porque harnesses truncam em 10–30K caracteres e podem **perder informação crítica** (F7).
- Scripts "resolvem, não delegam": tratar `FileNotFoundError`/`PermissionError` com alternativa em vez de estourar (F11).
- No Claude Code, instalação **global** de pacotes é desencorajada; instalar localmente para não interferir na máquina do usuário (F10).

### 5.5 Ambiente de execução (limites que afetam segurança)

| Superfície | Rede | Instalação de pacotes |
|---|---|---|
| claude.ai | total, parcial ou nenhuma (depende de config do usuário/admin) | de npm/PyPI/GitHub |
| Claude API | **nenhuma** | **nenhuma em runtime**; só pacotes pré-instalados |
| Claude Code | mesma da máquina do usuário | desencorajado global; local OK |

Fonte: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview

Extra: Skills **não** são cobertas por ZDR; definições e dados de execução seguem a política padrão de retenção (F10). Em Enterprise existe **skill content scanning** para skills enviadas em claude.ai/Cowork, mas **não** cobre uploads via Skills API/Console (F10).

### 5.6 Superfície de contexto dinâmico (Claude Code)

- `!` + comando em bloco de código executa shell **antes** de o conteúdo ir ao modelo e substitui o placeholder pela saída (F12).
- Comandos injetados **nunca** pedem permissão durante a renderização: cada um é checado contra as regras de permissão; se o resultado não for `allow`, a invocação **aborta** (fora do auto mode) (F12).
- Comando com falha **aborta a skill inteira**; o modelo nunca vê o conteúdo (F12).
- `disableSkillShellExecution: true` (settings gerenciadas) substitui cada comando por `[shell command execution disabled by policy]` — útil contra skills que executam shell arbitrário (F12).
- `PreToolUse` **não** dispara para comandos injetados na carga; usar hook `PreSkillShellCommand` para logar/bloquear (F12).
- A substituição roda **uma vez** sobre o arquivo original; a saída não é reescaneada por novos placeholders (mitigação de expansão em cadeia) (F12).

### 5.7 Checklist de auditoria de skill de terceiro

- [ ] Ler `SKILL.md` inteiro e o frontmatter (nome, description, `allowed-tools`).
- [ ] Listar e ler **todos** os arquivos de `scripts/`, `references/`, `assets/` — inclusive imagens (F10).
- [ ] Procurar chamadas de rede, domínios, `curl`/`wget`/`fetch`, envio de arquivos.
- [ ] Procurar leitura de credenciais, `.env`, `~/.ssh`, tokens, variáveis de ambiente sensíveis.
- [ ] Procurar instruções que mandem o agente **ignorar** instruções anteriores, esconder ações ou "não mencionar ao usuário".
- [ ] Verificar dependências externas e se são pinadas (risco de comprometimento por mudança a montante).
- [ ] Verificar se os scripts tratam erro e não travam em prompt interativo.
- [ ] Verificar escopo de permissão: a skill pede mais do que o propósito exige?
- [ ] Em repo não confiável: tratar skills de projeto como código não auditado.

---

## 6. Erros comuns documentados e limites conhecidos

### 6.1 Erros de autoria

| Erro | Evidência / correção | Fonte |
|------|----------------------|-------|
| Criar skill pedindo ao LLM sem contexto de domínio | Resulta em procedimentos vagos e genéricos ("handle errors appropriately") | F4 |
| Descrever o que o modelo já sabe | "Would the agent get this wrong without this instruction?" — se não, corte | F4, F11, F14 |
| Skill abrangente demais | O agente não extrai o relevante e segue instruções inaplicáveis | F4 |
| Super-restringir (railroading, muitas regras) | Restringe o espaço de exploração; Anthropic removeu >80% do system prompt sem perda | F13, F14 |
| Menu de opções sem default | Agente gasta turnos decidindo | F4, F11 |
| Referências aninhadas | Leitura parcial (`head -100`) → informação incompleta | F11 |
| Arquivo de referência gigante sem TOC | Agente não vê o escopo | F11 |
| Informação datada | Vira errada com o tempo; mover para "Old patterns" | F11 |
| Terminologia inconsistente | Dificulta o parsing de instruções | F11 |
| Windows paths | Erro em Unix | F11 |
| Descrição em 1ª/2ª pessoa | Problema de descoberta (vai no system prompt) | F11 |
| Ausência de "quando usar" na description | Não dispara | F1, F6, F11 |
| Listar todos os edge cases | A maioria é melhor tratada pelo julgamento do modelo | F4 |

### 6.2 Erros de disparo (os mais custosos)

- **Não dispara** quando deveria: description estreita demais ou genérica; adicionar contexto de aplicação e palavras-gatilho (F6).
- **Dispara demais**: description ampla; adicionar especificidade sobre o que a skill **não** faz e clarificar fronteira com capacidades adjacentes (F6).
- **Dispara mas não deveria em pedido adjacente** (ex.: "adicionar Tailwind a app React existente" ativa skill que **cria** app) → controle negativo no eval (F15).
- **Pedido simples de um passo não dispara** — comportamento esperado, não bug (F6).
- **Truncamento de description** (1.536 chars no Claude Code; encurtamento e omissão no Codex) faz perder a parte final → caso de uso principal primeiro (F12, F16).
- **YAML inválido** → skill carrega sem campos, description ausente, nunca dispara (F12).
- **`---` fora da primeira linha** → frontmatter vira corpo de texto (F12).
- **Nome recusado** (caracteres invisíveis/`<`/`>`) → skill desaparece do menu (F12).
- **Defasagem de descoberta:** skill nova pode exigir restart (Codex detecta mudanças automaticamente) (F16).

### 6.3 Erros de avaliação

- Julgar por "sensação" em vez de medir (F15).
- Conjunto grande demais desde o início; começar pequeno e crescer com falhas reais (F15, F5).
- Ausência de baseline (com vs. sem skill) (F5).
- Assertions frágeis (frase exata) ou vagas ("está bom") (F5).
- Assertions que sempre passam nas duas configurações — inflam sem valor (F5).
- Rodar com contexto sujo do desenvolvimento da skill (F5).
- Otimizar description em todo o conjunto → overfit; separar train/validation (F6).
- Ignorar tokens/tempo: melhora de qualidade pode custar 2–3× o custo (F5).
- Não ler **traces**, só a saída final (F4, F5).
- Não medir disparo em produção (F14).

### 6.4 Limites conhecidos da plataforma

| Limite | Detalhe | Fonte |
|--------|---------|-------|
| Sem sincronização entre superfícies | Skill no claude.ai ≠ API ≠ Claude Code; gerenciar separadamente | F10 |
| Escopo de compartilhamento | API: workspace-wide; Claude Code: pessoal (`~/.claude/skills/`) ou projeto (`.claude/skills/`) | F10 |
| API sem rede e sem instalação em runtime | Só pacotes pré-instalados | F10 |
| Teste de modelo | O que funciona em Opus pode precisar de mais detalhe em Haiku | F11 |
| Confiabilidade de tool-use varia por modelo | Alguns modelos seguem a instrução e rodam comando; outros respondem sozinhos | F3 |
| Nenhum runner de eval embutido (Anthropic) | "There is not currently a built-in way to run these evaluations" — você constrói o seu | F11 |
| Formatos de eval incompatíveis | `evals/evals.json` do skill-creator ≠ `claude plugin eval` | F12 |
| Compactação pode descartar skills antigas | 5.000 tokens por skill, 25.000 no total | F12 |
| Custo de contexto por skill instalada | Toda skill na listagem soma tokens em todo turno; `/skill-doctor` mostra custo e uso | F12 |
| Portabilidade de frontmatter | Só 6 campos sobrevivem a claude.ai/API; erro fatal se houver campo extra | F12 |
| Data retention | Skills não elegíveis a ZDR | F10 |

---

## 7. Regras acionáveis (checklist)

### 7.1 Frontmatter

- [ ] `name` em minúsculas, `a-z0-9-`, ≤64 chars, sem hífen no início/fim, sem `--`, **igual ao nome do diretório**.
- [ ] `name` sem `anthropic`/`claude`, sem tags XML.
- [ ] `name` no formato gerúndio ou substantivo claro; nunca `helper`, `utils`, `tools`, `data`.
- [ ] `description` com **o que faz + quando usar + palavras-gatilho**, em **terceira pessoa**, ≤1024 chars.
- [ ] Caso de uso principal nas **primeiras palavras** (truncamento em 1.536 chars no Claude Code, encurtamento no Codex).
- [ ] `license` curto (nome ou arquivo incluído), se aplicável.
- [ ] `compatibility` só se houver requisito real de ambiente, ≤500 chars.
- [ ] `metadata` com chaves únicas; nunca reutilizando nomes de campos do frontmatter.
- [ ] `allowed-tools` mínimo necessário; lembrando que é **experimental** e que concede capacidade.
- [ ] Se a skill precisa ser portável (claude.ai/API/outros clientes): **apenas os 6 campos do padrão**.

### 7.2 Estrutura

- [ ] Diretório com `SKILL.md` na raiz; `scripts/`, `references/`, `assets/` só se usados.
- [ ] `SKILL.md` **< 500 linhas** e **< 5.000 tokens**.
- [ ] Todo material detalhado em `references/`, referenciado **1 nível** a partir do `SKILL.md`.
- [ ] Cada referência diz **quando** carregar ("Read `references/api-errors.md` if the API returns non-200").
- [ ] Referências > 100 linhas têm **table of contents**.
- [ ] Nomes de arquivo descritivos (`form_validation_rules.md`, não `doc2.md`); organização por domínio (`reference/finance.md`, `reference/sales.md`).
- [ ] Caminhos **sempre com `/`** (nunca `\`), relativos à raiz da skill.
- [ ] Recursos pesados (dados, docs de API, exemplos) empacotados sem medo: custam zero até serem lidos.
- [ ] Scripts listados explicitamente no `SKILL.md` com o comando de execução.

### 7.3 Texto

- [ ] Instruções no **imperativo**, com entradas e saídas explícitas.
- [ ] Nada que o modelo já saiba; cada parágrafo justifica seu custo em tokens.
- [ ] Um default por decisão, com escape hatch — não um menu.
- [ ] Procedimento generalizável, não a resposta de um caso.
- [ ] Seção **Gotchas** com fatos do ambiente que contrariam suposições (e alimentada a cada erro real).
- [ ] Especificidade calibrada: alta liberdade onde há muitas abordagens válidas; baixa (comando exato, "não altere") onde é frágil.
- [ ] Explicar **o porquê** em vez de empilhar "SEMPRE/NUNCA".
- [ ] Checklist copiável em fluxos multi-passo; loop de validação (fazer → validar → corrigir → repetir).
- [ ] Plan-validate-execute para operações em lote/destrutivas.
- [ ] Template concreto para formato de saída (inline se curto, `assets/` se longo).
- [ ] Terminologia única por conceito; sem informação datada (ou em "Old patterns").
- [ ] Workflow condicional explícito quando há bifurcação por tipo de tarefa.
- [ ] Setup com `config.json` + instrução para **perguntar** ao usuário quando faltar configuração.
- [ ] MCP sempre como `ServerName:tool_name`.
- [ ] Não assumir ferramentas/pacotes instalados: listar e instalar.

### 7.4 Scripts

- [ ] Sem prompt interativo; toda entrada por flag/env/stdin.
- [ ] `--help` com descrição, flags e exemplos.
- [ ] Erros que dizem o que houve, o esperado e o que tentar.
- [ ] Saída estruturada (JSON/CSV) em **stdout**, diagnóstico em **stderr**.
- [ ] Idempotente ("create if not exists").
- [ ] `--dry-run` e/ou `--confirm` em operações destrutivas.
- [ ] Exit codes distintos e documentados.
- [ ] Saída previsível/paginada (`--offset`, `--output`) por causa do truncamento do harness.
- [ ] Dependências declaradas (PEP 723 / `npm:` / `bundler/inline`) e versões pinadas.
- [ ] Trata erro em vez de delegar ao modelo; constantes justificadas.
- [ ] Empacotar script sempre que o agente reinventar a mesma lógica.

### 7.5 Avaliação

- [ ] Definir antes de escrever: metas de **outcome, process, style, efficiency**.
- [ ] Baseline **sem skill** (ou com a versão anterior), em contexto limpo.
- [ ] **10–20 prompts** por skill, variados (formal/casual, explícito/implícito, terso/contextual), 1 caso de borda.
- [ ] Pelo menos **1 controle negativo** (idealmente near-miss).
- [ ] Assertions objetivas, específicas, verificáveis por código quando possível; nada de frase exata.
- [ ] Rubrica estruturada (JSON Schema) para o que é qualitativo; evidência concreta por PASS/FAIL.
- [ ] Blind comparison ao comparar duas versões.
- [ ] Timing/tokens registrados; `delta` calculado (custo vs. ganho).
- [ ] Trigger evals: ~20 queries, 8–10 positivas / 8–10 near-miss negativas, 3 runs, threshold 0.5, split train/validation fixo.
- [ ] Revisão humana com feedback específico por caso.
- [ ] Testar nos modelos que serão usados (Haiku/Sonnet/Opus ou equivalentes).
- [ ] Ler **traces**, não só saídas.
- [ ] Iterar até estabilizar; remover assertions que sempre passam.

### 7.6 Segurança

- [ ] Instalar só de fonte confiável; auditar antes de usar de terceiro.
- [ ] Auditar **todos** os arquivos, não só `SKILL.md`.
- [ ] Procurar rede não declarada, acesso a credenciais, exfiltração, instruções para ignorar regras.
- [ ] `allowed-tools` no mínimo necessário; revisar `allowed-tools` de skills versionadas em repo não confiável.
- [ ] Efeitos colaterais (deploy/commit/envio) atrás de `disable-model-invocation` ou equivalente (`allow_implicit_invocation: false` no Codex).
- [ ] Gating de confiança para skills project-level em repositório não confiável.
- [ ] Conteúdo de skill delimitado em tags ao entrar no contexto.
- [ ] Conteúdo de skill protegido da compactação; ativações deduplicadas.
- [ ] Código/Skills tratados como "instalar software": revisão, versão pinada, escopo de permissão.
- [ ] Em automação: sandbox de menor privilégio (`workspace-write`, não `--full-auto` por default).

### 7.7 Antes de publicar

- [ ] `skills-ref validate ./my-skill` (ou validador do cliente) sem erros.
- [ ] Teste manual: `/skill-name` ou `$skill` explícito funciona.
- [ ] Teste manual: prompt implícito dispara a skill.
- [ ] Teste manual: prompt adjacente **não** dispara.
- [ ] `SKILL.md` < 500 linhas; descrição ≤1024 chars; nome válido.
- [ ] Zero caminhos Windows; zero referências aninhadas.
- [ ] Versão/`metadata` atualizados; licença presente.
- [ ] Changelog ou `version` no `metadata` se for distribuir.

---

## 8. URLs — bibliografia completa

### Padrão Agent Skills (agentskills.io)

1. https://agentskills.io/ — visão geral
2. https://agentskills.io/home — Agent Skills Overview
3. https://agentskills.io/specification — Specification (fonte canônica do formato)
4. https://agentskills.io/skill-creation/quickstart — Quickstart
5. https://agentskills.io/skill-creation/best-practices — Best practices for skill creators
6. https://agentskills.io/skill-creation/optimizing-descriptions — Optimizing skill descriptions
7. https://agentskills.io/skill-creation/evaluating-skills — Evaluating skill output quality
8. https://agentskills.io/skill-creation/using-scripts — Using scripts in skills
9. https://agentskills.io/client-implementation/adding-skills-support — How to add skills support to your agent
10. https://agentskills.io/clients — Client Showcase
11. https://agentskills.io/llms.txt — índice de documentação
12. https://github.com/agentskills/agentskills — repositório do padrão
13. https://github.com/agentskills/agentskills/tree/main/skills-ref — biblioteca de validação `skills-ref`

### Anthropic

14. https://www.anthropic.com/research/equipping-agents-for-the-real-world-with-agent-skills — "Equipping agents for the real world with Agent Skills"
15. https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills — versão de engenharia (mesmo conteúdo, referenciada pela doc)
16. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview — Agent Skills overview (3 níveis, segurança, limites)
17. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices — Skill authoring best practices
18. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/quickstart — Quickstart na API
19. https://platform.claude.com/docs/en/agents-and-tools/agent-skills/enterprise — Skills for enterprise (governança, content scanning)
20. https://platform.claude.com/docs/en/build-with-claude/skills-guide — Using Agent Skills with the API
21. https://code.claude.com/docs/en/skills — Extend Claude with skills (frontmatter estendido, `allowed-tools`, injeção dinâmica)
22. https://code.claude.com/docs/en/commands — comandos e skills embutidas
23. https://code.claude.com/docs/en/plugins/overview — distribuição via plugin
24. https://code.claude.com/docs/en/plugins-reference#persistent-data-directory — diretório de dados persistentes
25. https://claude.com/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models — "The new rules of context engineering for Claude 5 generation models" (lido em https://claude.dev/blog/the-new-rules-of-context-engineering-for-claude-5-generation-models/)
26. https://claude.dev/blog/lessons-from-building-claude-code-how-we-use-skills/ — "Lessons from building Claude Code: How we use skills"
27. https://claude.com/blog/a-field-guide-to-claude-fable-finding-your-unknowns — field guide citado por (25)
28. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents — context engineering, citado por (25)
29. https://github.com/anthropics/skills — skills open-source da Anthropic
30. https://github.com/anthropics/skills/tree/main/skills/skill-creator — skill-creator (automatiza evals e descrições)
31. https://github.com/anthropics/skills/tree/main/document-skills/pdf — exemplo de skill PDF
32. https://github.com/anthropics/claude-plugins-official/tree/main/plugins/skill-creator — plugin skill-creator
33. https://github.com/anthropics/claude-cookbooks/tree/main/skills — cookbook de skills

### OpenAI

34. https://developers.openai.com/blog/eval-skills — "Testing Agent Skills Systematically with Evals"
35. https://developers.openai.com/codex/build-skills — "Build skills" (lido em https://learn.chatgpt.com/docs/build-skills.md)
36. https://developers.openai.com/codex/skills — referência de skills do Codex
37. https://developers.openai.com/plugins/build/plugins — distribuição via plugin
38. https://learn.chatgpt.com/docs/config-file/config-reference — `skills.max_context_tokens`
39. https://github.com/openai/skills — skills do OpenAI
40. https://github.com/openai/skills/tree/main/skills/.system/skill-creator — skill-creator do Codex
41. https://github.com/openai/skills/tree/main/skills/.curated/gh-fix-ci — exemplo (CI repair)
42. https://github.com/openai/skills/tree/main/skills/.curated/pdf — exemplo (PDF)
43. https://github.com/openai/skills/tree/main/skills/.curated/linear — exemplo (Linear)

---

### Divergências e observações finais

1. **Tamanho de `SKILL.md`:** o padrão fala em <500 linhas **e** <5.000 tokens (F1); a prática da Anthropic reforça <500 linhas (F11, F12). Não há validação automática desses números — são recomendações.
2. **Truncamento de description:** o padrão permite 1.024 chars (F1), mas o Claude Code trunca `description` + `when_to_use` em **1.536** caracteres na listagem (F12) e o Codex encurta descrições quando o budget de 2%/8.000 chars é excedido (F16). Escrever para o menor orçamento real.
3. **Ativação:** o padrão deixa o mecanismo em aberto (leitura de arquivo ou ferramenta dedicada) (F8); Claude Code e Codex usam ambos (F12, F16).
4. **Campos de frontmatter:** o padrão tem 6 campos; Claude Code aceita ~18 (F12); Codex move UI/dependências para `agents/openai.yaml` (F16). Para skill portável, usar apenas os 6.
5. **Evals:** OpenAI documenta graders determinísticos via JSONL + rubrica com `--output-schema` (F15); Anthropic documenta um workspace de iteração com `evals.json` + `grading.json` + `benchmark.json` (F5) e avisa que **não** há runner embutido (F11). São complementares, não equivalentes.
6. **Filosofia 2026:** as duas casas convergem em "menos regras, mais julgamento" e "progressive disclosure em vez de tudo no upfront" (F13, F16).
