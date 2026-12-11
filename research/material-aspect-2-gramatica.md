# Manual Operacional — Gramática Natural em PT-BR: Registro, Acentuação e Pontuação Pragmática (R0–R3)

> **Fonte primária:** Seção 3 do documento-mãe ("A Engenharia da Gramática Natural em PT-BR"), com os limiares das Seções 4–5 reaproveitados onde sustentam a matriz operacional. Nenhum parágrafo foi copiado: o conteúdo abaixo é reescrito como especificação executável.
>
> **Convenções de leitura:** `[n]` = nota numerada do documento-mãe (mapa no Apêndice A). `[D]` = decisão de engenharia derivada da matriz de registro, sem novo dado empírico — implementável, mas não citável como evidência. Números, faixas e citações foram preservados como no original.
>
> **Público-alvo:** o subagente calibrador de registro, o linter determinístico `ptbr_linter.py` e quem escreve os *few-shots* da skill.

---

## 0. Sumário executivo — 12 regras que resolvem a maior parte dos casos

| # | Regra | Base |
| :-- | :-- | :-- |
| 1 | Nível de registro se escolhe por **canal + público**, nunca por preferência do modelo. Default do sistema: **R1**. | [D] |
| 2 | Informalidade legítima ≠ erro. Só entra o que a norma culta real pratica; traço descontínuo é bloqueado em **todos** os níveis. | [38] |
| 3 | Em bloco curto de chat, **o envio da mensagem já funciona como fronteira sintática**: ponto final vira marca de frieza. | [83] |
| 4 | Em texto multi-período, ponto final volta a ser marcador neutro e é obrigatório. | [85] |
| 5 | Em R3, omite-se **apenas o último ponto do bloco**; os pontos internos entre sentenças permanecem. | [83] |
| 6 | `~` e `ç` não são acento: são fonema. Nunca caem, em nenhum nível. | [93] |
| 7 | Os **33 pares mínimos** contrastivos são bloqueio duro e verificável por linter. | [14] |
| 8 | Relaxamento de acento existe para **27 palavras** de alta frequência, só em **R2 opcional ou R3**, e com consistência lexical dentro do bloco. | [14] |
| 9 | Acentuação fora da lista não soa "descontraída": soa teclado sem layout PT-BR ou texto quebrado. | [93][30] |
| 10 | Cada nível tem teto de conectivo de redação; o teto de R3 é **zero** (`além disso`, `portanto`, `em suma`). | [37] |
| 11 | Densidade de vírgula é o tell mais barato de medir: IA ~9,01/100 palavras contra ~3,05 (R1/R2) e ~2,82 (R3) em humanos. | [14] |
| 12 | Todo ajuste é **local e reversível**: se o portão determinístico reprovar, o trecho volta à versão íntegra. | [D] |

---

## 1. O modelo conceitual: por que "informal" não é "errado"

### 1.1 Duas normas, não uma

- **Norma-padrão prescritiva:** modelo idealizado, codificado entre o fim do século XIX e o início do século XX, frequentemente distante do uso brasileiro efetivo [38].
- **Norma culta real:** variedades urbanas de prestígio, ou seja, a língua efetivamente praticada na fala e na escrita de brasileiros com ensino superior [38].

Consequência operacional: a skill **não** escreve "em norma-padrão" nem "em erro". Ela escreve na norma culta real e **desce** ou **sobe** o gradiente monitorado conforme o canal. O erro só aparece quando o texto cruza para o território estigmatizado — e esse território é pequeno, mas é proibido.

### 1.2 Traços graduais × traços descontínuos (Bortoni-Ricardo, 2004)

| Classe | Definição | Exemplos PT-BR | Política na skill |
| :-- | :-- | :-- | :-- |
| **Gradual** | Circula na escrita cotidiana e semimonitorada de escolarizados; só é substituído em gêneros muito formais. | `ter` existencial (*tem três pontos aqui*), próclise em início absoluto (*Me avisa quando chegar*), mistura de `você` com `te` (*se você quiser, eu te mando*), `que` relativo universal sem preposição (*o projeto que eu trabalhei*), `ele/ela` anafórico como objeto direto em contexto muito solto, contrações correntes (*pra, pro, tá, tô, né, a gente*) [38] | **Liberado por nível** (R2/R3 com naturalidade; R0 só se o gênero permitir) [38] |
| **Descontínuo** | Associado a forte estigma social; marca classe, não registro. | Ausência de concordância nominal/verbal (*os cliente pediu*), desvios ortográficos estigmatizados [38] | **Bloqueado em todos os níveis**, salvo pedido explícito de ficção ou transcrição dialetal [38] |

> **Teste de uma linha:** se a construção aparece na fala de um jornalista entrevistando outro jornalista, é gradual. Se aparece apenas em piada sobre "falar errado", é descontínuo.

### 1.3 O contínuo fala–escrita (Marcuschi) e o internetês

Marcuschi (2001, 2010) e a Análise Multidimensional de registros do PB (Biber / Berber Sardinha) tratam fala e escrita como **contínuo tipológico**, não como oposição [37]. O internetês, nessa leitura, não é caos nem degeneração: é modo legítimo de enunciação, moldado pela heterogeneidade constitutiva da escrita (Corrêa, 2004), em que as escolhas gráficas seguem hipóteses fonológicas e pragmáticas consistentes — retenção seletiva do `-r` infinitivo diante de vogal por sândi externo, quebras de linha no lugar de pontuação terminativa [36].

Consequência: **R3 não é R1 com erros**. É um gênero com gramática própria, mais próxima da fala planejada. A pior saída é pegar um texto R0 e "afrouxar" acentos; a saída correta é reescrever a sintaxe.

### 1.4 A fronteira do proibido (para não confundir com "flexibilização")

A literatura de 2026 registra estudantes pedindo a chatbots que insiram erros deliberados para soar humanos — estratégia que falha: corromper a grafia aleatoriamente produz ruído artificial, quebra o ritmo de leitura e pode criar traços estigmatizados incompatíveis com o público [77][30]. Formalizado:

```
naturalidade  = traço gradual + consistência + adequação ao canal
ruído         = omissão aleatória de acento/concordância + inconsistência interna
```

**Regra de ouro:** o calibrador pode mudar **o que é opcional**; nunca o que é **distintivo**.

---

## 2. Definição operacional dos níveis R0–R3

### 2.0 Como escolher o nível (árvore de decisão)

```
canal = whatsapp | telegram | discord | dm | comentário curto   → R3
canal = slack | x/threads | reddit | e-mail próximo            → R2
canal = blog | newsletter | linkedin | e-mail de trabalho      → R1 (default)
canal = relatório | doc técnica | jurídico | acadêmico | proposta → R0

exceções que sobem um nível:  assunto sensível, cliente externo,
                              dado financeiro, contrato, resposta a auditoria
exceções que descem um nível: conversa interna já em curso, resposta a
                              pergunta rápida, thread onde todos usam R3
```

Regra de consistência: o nível vale **por thread/documento**, não por frase. Se o usuário não declarou nível nem canal, usar **R1** (padrão do sistema) e registrar a suposição no relatório do linter [D].

### 2.1 Retratos por dimensão

Cada nível é um *pacote* de seis decisões acopladas. Trocar uma sem as outras produz o efeito "fantasia": R3 com léxico de R0 (corporativês em chat) ou R0 com contrações de R3 (relatório com "tá").

#### R0 — Formal / Institucional
- **Canais:** relatórios executivos, documentação técnica, jurídico, acadêmico, propostas formais [78].
- **Léxico:** norma-padrão limpa, **sem juridiquês nem falsas elegâncias** (`possuir`, `encontrar-se`) [64]; voz ativa preferencial [96]; zero gíria; zero marcador conversacional.
- **Sintaxe:** períodos completos, subordinação explícita, sem elipse de sujeito em cadeia. Variação de tamanho existe, mas o piso é mais alto.
- **Pontuação:** normativa completa; zero abuso de travessão duplo e de ponto e vírgula mecânico [39].
- **Acentuação/crase:** 100% da ortografia oficial (Novo Acordo) [93]; crase integral [78].
- **Tratamento:** impessoal (`informamos`, `o(a) senhor(a)`, `prezado(a)`), 1ª pessoa do plural institucional.
- **Oralidade:** ~0%. Nenhuma contração oral (`para`, `está`, `nós` — não `pra`, `tá`, `a gente`) [D].

#### R1 — Profissional / Editorial (padrão do sistema)
- **Canais:** artigos de blog, newsletters, LinkedIn, e-mails de trabalho, roteiros explicativos [D].
- **Léxico:** norma culta real; aceita `ter` existencial leve, verbos diretos, períodos de tamanhos bem variados [38]; zero traço descontínuo [38]; gíria pesada proibida [55].
- **Sintaxe:** voz ativa, orações coordenadas curtas ao lado de desenvolvimentos longos; uma ideia por parágrafo, parágrafos assimétricos.
- **Pontuação:** vírgula limpa e econômica; ponto final normal; parênteses ou vírgula no lugar de travessões em série [40].
- **Acentuação/crase:** 100% padrão e crase obrigatória [78].
- **Tratamento:** `você` genérico, `a gente` ocasional, 1ª pessoa do plural para o "nós" editorial.
- **Oralidade:** baixa e calculada — contração sutil ocasional (`pra` em trecho conversacional de newsletter), sem gíria pesada [55].

#### R2 — Digital fluido / conversacional
- **Canais:** posts opinativos (X/Threads/Reddit), Slack de equipe, respostas de comunidade, e-mails próximos [D].
- **Léxico:** norma culta real **solta**: próclise inicial (`Me chama`), `a gente`, `ter` existencial, `que` relativo leve [38]; alguma gíria de nicho, nunca empilhada.
- **Sintaxe:** frase começa pelo que importa; elipse de sujeito e de verbo; fragmento curto é legítimo quando carrega informação.
- **Pontuação:** dispensa vírgula após adjunto curto deslocado; dispensa ponto final no último período se a resposta for curta [85]; permite quebras de linha rítmicas [83].
- **Acentuação/crase:** mantém `~`, `ç` e os 33 pares protegidos; admite omissão leve e opcional de crase não ambígua, ou de acento em 1–2 candidatos seguros, **se o usuário pedir estilo solto** [14].
- **Tratamento:** `você`/`vocês`, `a gente`, imperativo direto (`manda`, `olha`).
- **Oralidade:** média — `pra, pro, tá, tô, né, tipo, na real` com moderação coerente com o público [55].

#### R3 — Chat rápido / mensagem direta
- **Canais:** WhatsApp, Telegram, Discord, DM, comentário rápido informal [83].
- **Léxico:** sintaxe de oralidade planejada (Marcuschi) [37]; frases diretas, elipses naturais, **zero conectivos de redação** (`além disso`, `portanto`, `em suma`) [37].
- **Sintaxe:** 1–2 blocos curtos; o assunto entra na primeira linha; reticências e quebra de linha substituem subordinação.
- **Pontuação:** sem ponto final na última frase/bloco [83]; blocos separados por quebra de linha; vírgula só onde evita ambiguidade [89].
- **Acentuação/crase:** mantém `~` e `ç` (salvo modo ASCII explícito) e **protege 100% dos 33 pares**; relaxa seletivamente agudos/circunflexos da lista de 27 (`voce`, `tambem`, `ja`, `so`, `facil`, `rapido`) [14].
- **Tratamento:** `você`, `vc` só com abreviação ativada; marcadores naturais (`cara`, `olha`, `enfim`) [55].
- **Oralidade:** alta — contrações frequentes (`tá, tô, pra`) e, se ativado, abreviação (`pq`, `vc`) [55].

### 2.2 A mesma ideia nos quatro níveis

**Ideia A — "o relatório atrasa dois dias por causa do fechamento contábil"**

| Nível | Texto | O que mudou |
| :-- | :-- | :-- |
| R0 | `A entrega do relatório fica postergada em dois dias úteis, em razão do fechamento contábil do período.` | passiva + locução prepositiva + nominalização |
| R1 | `O relatório atrasa dois dias: o fechamento contábil travou a consolidação dos números.` | voz ativa, dois-pontos fazendo o trabalho de um parágrafo |
| R2 | `O relatório vai atrasar uns dois dias. O fechamento contábil travou tudo.` | `vai atrasar`, dois períodos, `uns` |
| R3 | `relatório atrasa 2 dias, fechamento contábil travou tudo aqui` | zero conectivo, minúscula inicial [D], sem ponto final [83], `2` em dígito |

**Ideia B — "não entrego hoje; amanhã de manhã entrego"**

| Nível | Texto | O que mudou |
| :-- | :-- | :-- |
| R0 | `Não será possível concluir a entrega hoje; o compromisso fica mantido para amanhã pela manhã.` | futuro formal + ponto e vírgula único |
| R1 | `Hoje não dá. Entrego amanhã de manhã, até as 10h.` | `não dá` (norma culta real), hora concreta |
| R2 | `hoje não rola. amanhã cedo eu mando, prometo` | minúscula, `rola`, promessa coloquial |
| R3 ❌ | `hoje nao rola, amanha cedo te mando` | **contraexemplo:** acentos fora da lista de 27 → proibido; a forma correta em R3 é `hoje não rola, amanhã cedo te mando` [14] |

> **Nota de calibração (importante):** a linha R3 acima existe para mostrar o erro típico. `não` e `amanhã` **não** estão na lista de 27 palavras [14]; flexioná-las é violação, não estilo. Em R3, o ganho de naturalidade vem da sintaxe e do léxico, não da queda de acento.

**Ideia C — "o bug é de concorrência, não de rede"**

| Nível | Texto | O que mudou |
| :-- | :-- | :-- |
| R0 | `A causa raiz foi identificada no controle de concorrência, e não na camada de rede.` | `causa raiz`, `identificada no`, coordenação corretiva |
| R1 | `O bug é de concorrência. A rede não tem nada a ver.` | frase nominal curta + negação direta |
| R2 | `não é rede, é concorrência — dois workers pegando o mesmo lock` | travessão único explicativo + exemplo concreto |
| R3 | `é concorrência, não é rede. dois worker pegando o mesmo lock` | dois blocos, sem conectivo |

**Ideia D — "podemos marcar a revisão para quinta às 15h?"**

| Nível | Texto | O que mudou |
| :-- | :-- | :-- |
| R0 | `Solicitamos confirmar a disponibilidade para a revisão, proposta para quinta-feira, às 15h.` | impessoal + particípio |
| R1 | `Podemos marcar a revisão para quinta, 15h?` | pergunta direta, hora sem `às` |
| R2 | `quinta 15h funciona pra revisão?` | inversão + `pra` |
| R3 | `quinta 15h tá bom pra revisão?` | `tá` (contração) mantendo a interrogação [D] |

### 2.3 Erros de nível (mais comuns que erro de gramática)

| Defeito | Sintoma | Correção |
| :-- | :-- | :-- |
| **Vazamento de R0 para R3** | `Diante do exposto, sugiro avaliarmos a possibilidade de...` em DM | reescrever a sintaxe, não só tirar acento |
| **Vazamento de R3 para R0** | `a gente precisa dar um jeito` em relatório | subir para `é necessário corrigir o processo` |
| **Nível oscilante no mesmo bloco** | `A gente valida. Posteriormente, encaminharemos.` | escolher um nível por bloco |
| **Informalidade cenográfica** | `mano`, `véio`, `topzera` em R2 de LinkedIn | gíria de nicho, não de personagem |
| **Acentuação como sotaque** | `voce`, `tambem` em R1 | acento integral [78] |

---

## 3. Pontuação pragmática

### 3.1 Ponto final: o único sinal com efeito experimental comprovado

A psicolinguística da comunicação mediada por computador (CMC) sustenta a decisão com experimentos [84]. Gunraj et al. (2016) e Houghton et al. (2018) mostraram que respostas curtas terminadas por ponto final eram avaliadas como **menos sinceras ou mais abruptas** — efeito ausente em bilhetes manuscritos [84]. Em 2025, Kemp et al. (*Telematics and Informatics*) replicaram e ampliaram o paradigma, testando como a **extensão da mensagem interage com a presença do ponto final** [85]. Os dados quantitativos vêm de amostras universitárias anglófonas, mas a pragmática do ponto seco em mensageiros converge com a análise discursiva do WhatsApp no Brasil [83].

**Regra de engenharia (decisão por extensão, não por gosto):**

```
se bloco tem 1 período curto (≤ ~25 palavras) e é mensagem de chat:
    → NÃO terminar com ponto final  [83]
se bloco tem vários períodos:
    → ponto final é neutro; usar normalmente, inclusive no fim  [85]
se o texto tem 1–2 blocos e é R3:
    → omitir SOMENTE o último ponto, preservando os internos  [83]
se o texto é R0/R1:
    → ponto final em todas as fronteiras sintáticas  [D]
```

**O que soa seco (evitar em chat):** `Ok.` / `Entendido.` / `Obrigado.` / `Vou verificar.` — a frase de uma palavra com ponto lê como encerramento de assunto. Alternativas: `ok, já vejo aqui`, `entendido, obrigado`, `valeu!`.

**O que é erro, não estilo:**
- Omitir pontos **internos** e emendar sentenças (`chegou o pedido vou conferir te aviso`) — vira sopa, não informalidade.
- Usar ponto final para marcar ênfase raivosa (`Não. Vou. Fazer.`).
- Ponto + reticências (`....`).

### 3.2 Vírgula: clareza estrutural acima do preciosismo

Em R2/R3 é natural dispensar a vírgula **após adjunto adverbial curto deslocado no início da frase** (`Hoje eu resolvo isso`, `Na prática funciona bem`), **antes de `e`** sem risco de ambiguidade, e **ao redor de marcadores conversacionais breves** (`olha cara`, `na real`) [89].

Permanecem invioláveis em **todos** os registros [89]:
- vírgulas que evitam ambiguidade entre verbo e substantivo homógrafo — os clássicos de Cláudio Moreno: `Quem ama, cobra` e `Quem quiser, peça` [89];
- separação de itens enumerados;
- isolamento de apostos longos;
- **proibição** de vírgula entre sujeito e verbo ou entre verbo e complemento direto [89].

**Calibração de densidade** (tell mais barato do linter): IA padrão marcou **9,01 vírgulas/100 palavras**, contra **3,05** em humano semi-formal R1/R2 e **2,82** em humano digital R3 [14].

### 3.3 Reticências

Função legítima: suspensão, hesitação, continuidade de lista, corte de citação. Em chat, também amortece uma recusa (`acho que não vai dar...`). Regras [D]:
- máximo **1** ocorrência por bloco;
- nunca substitui o argumento que falta;
- nunca em R0 (salvo citação com corte);
- nunca `...` + `!`/`?` empilhados (`?!...`).

### 3.4 Travessão (—): o tell mais dependente de gênero

Números que ancoram a política: no corpus PT-BR controlado do StyGenAI (2026), os textos humanos registraram **zero travessões**, contra uso consistente no ChatGPT-4o [33]. O preprint de Freeburg (mar. 2026, ~240 mil palavras em 12 modelos contra 57.232 palavras humanas) mediu **10,62 travessões/1.000 palavras** no GPT-4.1 — 3,3× o controle humano pareado de **3,23/1.000** —, com Gemini 2.5 Pro em 3,53/1.000 e Llama 3.1/3.3 em 0,00/1.000 [61]. No estudo pareado GPT vs. Claude, a família Claude usou ~5× mais travessões (**5,41 vs. 1,08/1.000**, *d* = −1,14) [71]. Em PT-BR, o travessão explicativo duplo em texto comercial ou cotidiano continua sinal diagnóstico relevante [33].

**Política por nível:**
- **R0:** zero travessão duplo [39].
- **R1:** no lugar de travessões em série, usar parênteses ou vírgula [40]; travessão único para inciso curto é aceitável, um por texto.
- **R2:** travessão único explicativo é natural (`não é rede, é concorrência — dois workers pegando o mesmo lock`); nunca em pares decorativos.
- **R3:** praticamente zero; a quebra de linha faz o papel.
- **Sempre legítimo:** diálogo (fala de personagem), inciso com função de aparte real.

### 3.5 Dois-pontos

Claude usou **1,76/1.000** contra **0,19/1.000** nos modelos GPT [71]. Regra [D]: máximo **1 por bloco/parágrafo**; nunca dois no mesmo parágrafo; nunca `Veja:` seguido de lista quando a prosa já explica. Uso bom: substituir um parágrafo de transição (`O relatório atrasa dois dias: o fechamento contábil travou a consolidação`).

### 3.6 Parênteses

Função: aparte, ressalva, unidade, tradução de sigla. Em R1 são o substituto preferencial de travessões em série [40]. Em R3 carregam ironia e contextualização (`chegou hoje (sexta, claro)`). Nunca aninhar; nunca parêntese com frase inteira quando a frase merece parágrafo.

### 3.7 Ponto e vírgula

A literatura registra **queda** de ponto e vírgula em abstracts científicos (−0,47 a −1,02) e uso mecânico empilhado entre orações simples como vício de IA [39][54]. Regra [D]: em R0, no máximo 1 por página, sempre entre itens de enumeração longa; em R1–R3, evitar; se a frase pede ponto e vírgula, provavelmente pede ponto final.

### 3.8 Interrogação, exclamação, emoji

| Sinal | R0 | R1 | R2 | R3 |
| :-- | :-- | :-- | :-- | :-- |
| `?` | sempre | sempre | sempre (inclusive em pergunta curta) [D] | sempre; omitir só em pergunta retórica de continuação [D] |
| `!` | 0 | ≤1 por texto | ≤2 | livre, ≤1 por bloco [D] |
| emoji | 0 | 0 em texto analítico [39] | ≤1 por 100 palavras [D] | ≤2 por bloco [D] |
| CAIXA ALTA | 0 | 0 | só sigla | ênfase pontual, nunca frase inteira [D] |

### 3.9 Tabela de decisão: aceitável × erro

| Caso | R0 | R1 | R2 | R3 | Veredito |
| :-- | :-- | :-- | :-- | :-- | :-- |
| Omitir último ponto do bloco | erro | erro | aceitável se short [85] | **recomendado** [83] | estilo, não erro |
| Omitir pontos internos | erro | erro | erro | erro | **erro** |
| Vírgula após adjunto curto | preferida | preferida | dispensável [89] | dispensável [89] | estilo |
| Vírgula entre sujeito e verbo | erro | erro | erro | erro | **erro** [89] |
| Vírgula desambiguadora (`Quem ama, cobra`) | exigida | exigida | exigida | exigida | **erro** se faltar [89] |
| Travessão duplo decorativo | erro [39] | erro | erro | erro | **erro/tell** |
| Travessão único em diálogo | ok | ok | ok | ok | correto |
| Dois-pontos em série | erro | erro | erro | erro | **erro/tell** [71] |
| Reticências para amaciar recusa | erro | evitar | ok | ok | estilo |
| `...` no lugar de argumento | erro | erro | erro | erro | **erro** |
| Ponto e vírgula empilhado | erro [39] | evitar | evitar | evitar | **erro/tell** |
| Emoji em análise | erro [39] | erro | ok moderado | ok | estilo |
| Ponto final após `ok` em chat | — | — | soa seco | soa seco [83] | evitar |

### 3.10 Normalizador de pontuação (pseudocódigo implementável)

```python
def normalize_punctuation(text, register, mode, channel):
    # 1. nunca tocar em pontos internos entre sentenças
    sentences = split_sentences(text)            # só a última fronteira pode cair
    # 2. R3/R2-short: remover apenas o último ponto do bloco final
    if register in ("R2", "R3") and is_short_message(text) and channel in ("chat", "dm"):
        text = strip_final_period(text)          # [83][85]
    # 3. colapsar pontuação empilhada
    text = re.sub(r"[.…]{3,}", "…", text)
    text = re.sub(r"([!?])\1{2,}", r"\1", text)  # !!! -> !
    # 4. pares de travessão -> parênteses/vírgula (R1) ou vírgula (R2/R3)
    if register in ("R0", "R1") and count_em_dashes(text) > 1:
        text = collapse_double_dash(text)        # [39][40]
    # 5. teto de dois-pontos por parágrafo
    for p in text.split("\n\n"):
        if p.count(":") > 1:
            p = p.replace(":", ",", 1)           # [71]
    # 6. nunca inserir vírgula entre sujeito e verbo (heurística: não criar)
    return text
```

---

## 4. Acentuação e ortografia: princípio, travas e zonas

### 4.1 Por que a acentuação importa (e por que não é enfeite)

No PB, a acentuação gráfica obedece ao **princípio da economia linguística** [90]: como a maioria das palavras tônicas é paroxítona terminada em `-a, -e, -o, -em`, essas palavras dispensam acento; os acentos marcam seletivamente **desvios** desse padrão (oxítonas, proparoxítonas, hiatos) e diferenciam **pares mínimos homógrafos** [90].

A leitura fluente depende de fixações foveais breves — a cada **0,2 a 0,3 segundos**, capturando **3–4 caracteres à esquerda** e **7–8 à direita** do ponto de fixação —, sustentadas pela automatização da tonicidade e pela memória visual das palavras [90]. Tradução operacional: acento errado ou ausente **não** é ruído cosmético; ele força refixação e quebra o ritmo. É exatamente o oposto de "soar humano".

### 4.2 As três travas determinísticas

**Trava 1 — Diacríticos fonêmicos (`~` e `ç`): proteção absoluta.** O til (nasalização vocálica) e a cedilha (fricativa diante de `a, o, u`) alteram **fonemas**, não apenas a sílaba tônica — contraste entre *maca* e *maçã* [93]. Tirar til ou cedilha (`nao`, `coracao`, `atencao`) não é informalidade: teclado virtual e navegador repõem esses caracteres sozinhos, então o leitor interpreta como texto quebrado ou teclado sem layout PT-BR [93]. `~` e `ç` ficam protegidos **até em R3**, salvo pedido explícito de modo ASCII [93].

**Trava 2 — Lista de bloqueio dos 33 pares mínimos contrastivos** (extensível no dicionário da skill). Critério: se remover o acento produz **outra palavra que já existe** no português — outra classe gramatical, outro tempo verbal, outro sentido —, a omissão gera ambiguidade real e tropeço de leitura [14]. O linter e o calibrador bloqueiam qualquer omissão:

| # | Par | # | Par | # | Par |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | é / e | 12 | análise / analise | 23 | número / numero |
| 2 | está / esta | 13 | prática / pratica | 24 | cálculo / calculo |
| 3 | dá / da | 14 | prático / pratico | 25 | trânsito / transito |
| 4 | nós / nos | 15 | crítica / critica | 26 | líquido / liquido |
| 5 | pôr / por | 16 | cópia / copia | 27 | médico / medico |
| 6 | pôde / pode | 17 | fábrica / fabrica | 28 | amará / amara · falará / falara (futuro vs. mais-que-perfeito) |
| 7 | têm / tem | 18 | história / historia | 29 | carnê / carne |
| 8 | vêm / vem | 19 | secretária / secretaria | 30 | cocô / coco |
| 9 | país / pais | 20 | sábia / sabia / sabiá | 31 | doído / doido |
| 10 | público / publico | 21 | avô / avó / avo | 32 | até / ate |
| 11 | dúvida / duvida | 22 | negócio / negocio | 33 | crase: `à noite` / `a noite` |

> Total: **33 entradas** [14]. A 33ª é a **crase desambiguadora** (`chegou à noite` vs. `chegou a noite`), que fica na mesma lista porque a omissão produz ambiguidade real, embora o mecanismo seja sintático, não acentual. O par 28 agrupa os dois paradigmas de futuro (`amará/amara`, `falará/falara`).

**Trava 3 — Zona de relaxamento seguro: 27 palavras de altíssima frequência, sem colisão homográfica** [14]. Só quando o usuário pede tom solto sem rigidez ortográfica, e só em **R2 opcional ou R3 digital informal** [14]:

| # | Padrão → relaxado | # | Padrão → relaxado | # | Padrão → relaxado |
| :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | você → voce | 10 | lógico → logico | 19 | necessário → necessario |
| 2 | também → tambem | 11 | básico → basico | 20 | horário → horario |
| 3 | ninguém → ninguem | 12 | rápido → rapido | 21 | vídeo → video |
| 4 | alguém → alguem | 13 | próximo → proximo | 22 | página → pagina |
| 5 | além → alem | 14 | último → ultimo | 23 | música → musica |
| 6 | através → atraves | 15 | único → unico | 24 | café → cafe |
| 7 | fácil → facil | 16 | possível → possivel | 25 | já → ja |
| 8 | difícil → dificil | 17 | impossível → impossivel | 26 | só → so |
| 9 | ótimo → otimo | 18 | saúde → saude | 27 | saída → saida |

**Consistência obrigatória:** mesmo em R3, a escolha precisa manter consistência lexical dentro do mesmo bloco — não alternar `também` e `tambem` na mesma frase [14].

### 4.3 Crase

| Nível | Política |
| :-- | :-- |
| R0 | Integral, inclusive em locuções (`à medida que`, `às vezes`) [78] |
| R1 | Obrigatória [78] |
| R2 | Omissão **leve e opcional** apenas quando não ambígua e mediante pedido de estilo solto [14] |
| R3 | Mesma regra; **nunca** na crase desambiguadora (`chegou à noite` ≠ `chegou a noite`) [14] |

### 4.4 O que NUNCA se flexibiliza (bloqueio duro, qualquer nível)

| Categoria | Exemplos de violação | Por quê |
| :-- | :-- | :-- |
| **Crase desambiguadora** | `chegou a noite` (por `à noite`) | muda o sentido [14] |
| **Concordância nominal/verbal** | `os cliente pediu`, `fazem dois anos` | traço descontínuo, estigma social [38] |
| **Nomes próprios e marcas** | `Sao Paulo` (por São Paulo), `Github` (por GitHub), `iphone` (por iPhone) | identidade e busca; nunca "estilizar" |
| **Termos técnicos e siglas** | `API`, `LLM`, `Kubernetes`, `iptables` | grafia canônica; errar = parecer leigo |
| **Números, datas, valores** | `R$ 1.200`, `12/03`, `v2.4.1` | fidelidade factual [D] |
| **URLs, e-mails, código** | `https://…`, `user@host`, `snake_case` | não é texto corrido |
| **`~` e `ç`** | `nao`, `coracao`, `atencao` | fonema [93] |
| **33 pares mínimos** | `da` por `dá`, `esta` por `está` | ambiguidade real [14] |
| **Acentuação em R0/R1** | `voce`, `tambem` | 100% padrão [78][93] |
| **Crase em R0/R1** | `vou na reunião` em relatório | crase integral/obrigatória [78] |
| **Pontuação de citação** | aspas e dois-pontos de citação alterados | fidelidade da fonte [D] |

### 4.5 O que PODE relaxar (e sob que condição)

| Item | R2 | R3 | Condição |
| :-- | :-- | :-- | :-- |
| Acento agudo/circunflexo em palavras da lista de 27 | até 2 candidatos [14] | seletivo [14] | usuário pediu estilo solto; consistência no bloco |
| Crase não ambígua | opcional [14] | opcional [14] | nunca em caso desambiguador |
| Vírgula após adjunto curto | dispensável [89] | dispensável [89] | sem prejuízo de clareza |
| Ponto final do último bloco | dispensável se short [85] | recomendado omitir [83] | pontos internos preservados |
| Contrações (`pra`, `tá`, `tô`, `né`, `a gente`) | moderadas [55] | frequentes [55] | coerência com público |
| Abreviação (`vc`, `pq`, `tb`) | não | só se ativada [55] | precisa de flag explícita |
| Minúscula inicial de bloco | não | sim [D] | só em chat/DM |
| Gíria | ≤2 por 300 palavras [D] | livre, ≤1 por bloco [D] | gíria de nicho, não de personagem |
| Emoji | ≤1/100 palavras [D] | ≤2 por bloco [D] | nunca em análise técnica [39] |
| `...` para amaciar | ok | ok | máx. 1 por bloco [D] |

### 4.6 Dois ajustes de implementação (não alteram a contagem do corpus)

1. **Colisão verbal rara dentro da lista de 27:** `página → pagina` (forma de *paginar*), `saúde → saude` (subjuntivo de *saudar*) e `vídeo → video` colidem com formas verbais existentes. Recomendação [D]: manter as 27 como estão no corpus [14], mas **desativar o relaxamento** quando a palavra estiver em contexto verbal inequívoco (`ele pagina o relatório`, `que eu saude o time`).
2. **Modo ASCII explícito:** quando o usuário pede ASCII puro (`--ascii`), a Trava 1 é suspensa por decisão do usuário, não por calibração — e o texto deve ser marcado como `ascii_mode: true` no relatório do linter [93][D].

---

## 5. Matriz operacional R0–R3 (dimensão × nível)

### 5.1 Matriz qualitativa (herdada da Seção 3)

| Nível | Gêneros / canais | Morfossintaxe | Acentos e crase | Pontuação | Contrações e marcadores |
| :-- | :-- | :-- | :-- | :-- | :-- |
| **R0** Formal / institucional | relatórios executivos, documentação técnica, jurídico, acadêmico, propostas formais [78] | norma-padrão limpa, sem juridiquês nem falsas elegâncias (`possuir`, `encontrar-se`) [64]; voz ativa preferencial [96] | 100% ortografia oficial (Novo Acordo) [93]; crase integral | normativa completa; zero abuso de travessão duplo e ponto e vírgula mecânico [39] | nenhuma contração oral (`para`, `está`, `nós`) |
| **R1** Profissional / editorial (padrão) | blog, newsletter, LinkedIn, e-mail de trabalho, roteiro explicativo | norma culta real; `ter` existencial leve, verbos diretos, períodos bem variados [38]; zero traço descontínuo [38] | 100% acentuação padrão; crase obrigatória [78] | vírgula limpa e econômica; ponto final normal; parênteses/vírgula no lugar de travessões em série [40] | contrações sutis ocasionais (`pra` em trecho conversacional), sem gíria pesada [55] |
| **R2** Digital fluido | X/Threads/Reddit, Slack de equipe, respostas de comunidade, e-mails próximos | norma culta real solta: próclise inicial (`Me chama`), `a gente`, `ter` existencial, `que` relativo leve [38] | mantém `~`, `ç` e os 33 pares; omissão leve/opcional de crase não ambígua ou acento em 1–2 candidatos seguros, se pedido [14] | dispensa vírgula após adjunto curto; dispensa ponto final no último período se short [85]; quebras de linha rítmicas [83] | `pra, pro, tá, tô, né, tipo, na real` com moderação [55] |
| **R3** Chat rápido | WhatsApp, Telegram, Discord, DM, comentário rápido [83] | sintaxe de oralidade planejada (Marcuschi); frases diretas, elipses naturais, zero conectivos de redação [37] | mantém `~` e `ç` (salvo ASCII explícito); protege 100% dos 33 pares; relaxa agudos/circunflexos em candidatos seguros (`voce, tambem, ja, so, facil, rapido`) [14] | sem ponto final na última frase/bloco [83]; blocos por quebra de linha; vírgula só onde evita ambiguidade [89] | contrações frequentes (`tá, tô, pra`) e `pq/vc` se ativado; marcadores (`cara, olha, enfim`) [55] |

### 5.2 Matriz quantitativa (valores-alvo e limiares de disparo)

Legenda: `alvo` = faixa desejada; `gatilho` = valor que faz o linter acusar. Valores com `[14]` vêm do protótipo validado; os demais são derivados da matriz `[D]`.

| Dimensão (métrica) | R0 | R1 | R2 | R3 | Gatilho de alerta |
| :-- | :-- | :-- | :-- | :-- | :-- |
| **Palavras por frase** (média) | 22–30 | 15–20 (ref. 16,38) [14] | 12–18 | 6–14 | > 22 em R1/R2/R3; < 8 em R0 |
| **CV de comprimento de frase** (σ/μ) | 0,45–0,60 [D] | 0,50–0,75; piso do portão 0,48 [14] | 0,50–0,75 [14] | n/a (< 8 frases) → contraste mínimo: 1 frase ≤ 8 palavras [14] | < 0,48 em textos ≥ 8 frases [14]; IA medida: 0,241 [14] |
| **Burstiness Goh-Barabási (B)** | > −0,35 [14] | > −0,35 [14] | > −0,35 [14] | n/a | −0,611 é a assinatura de IA [14] |
| **Vírgulas / 100 palavras** | 4–7 | 2,5–4,5 (humano 3,05) [14] | 2–4 | 1–3 (humano 2,82) [14] | > 7 (IA: 9,01) [14] |
| **Transições formulaicas / 100 palavras** | ≤ 1,0 | 0–0,5 (humano 0,00) [14] | 0 | 0 | > 0,5 em R1; qualquer em R2/R3; IA: 4,50 [14] |
| **Travessões / 1.000 palavras** | 0–1 (zero duplo) [39] | ≤ 1 (humano PT-BR 0) [33] | ≤ 1 único | 0 | ≥ 3; IA: 10,62, Claude 5,41, humano pareado 3,23 [61][71] |
| **Dois-pontos / 1.000 palavras** | 1–3 | 1–2 | ≤ 1 | 0–1 | > 2; Claude 1,76 vs. GPT 0,19 [71] |
| **Pontos finais / 1.000 tokens** | 60–90 [D] | 70–100 [D] | 50–85 [D] | 20–60 (último omitido) [83] | humano traduzido 86,7 vs. IA 108,2 [33] |
| **Densidade lexical (MATTR)** | 0,48–0,54 | 0,46–0,50 (humano 0,485) [33] | 0,44–0,50 | 0,40–0,48 | > 0,52; IA 0,540 (+3% MATTR) [33] |
| **Zipf médio** | ≥ 3,60 | ≥ 3,60 (humano 3,70) [33] | ≥ 3,55 | ≥ 3,50 | < 3,55; IA 3,51 [33] |
| **Gírias / 300 palavras** | 0 | 0 (máx. 1 coloquialismo) | ≤ 2 | ≤ 3 | > 2 em R2 [D] |
| **Taxa de contração oral** (`pra/tá/tô/né/a gente`) | 0% [D] | ≤ 1 por 500 palavras [D] | 1–3 por 300 palavras [D] | 3–8 por 100 palavras [D] | 0% em R3 = robô; > 0% em R0 = erro |
| **Marcadores conversacionais** (`tipo, na real, cara, olha, enfim`) | 0 | 0–1 por texto | ≤ 3 por 300 palavras | livre (≤ 1 por bloco) | cluster ≥ 3 no mesmo parágrafo em R1 |
| **Gerúndios em cadeia / paralelismo negativo** | 0 | 0 | 0 | 0 | ≥ 1 (IA: 1/2) [14] |
| **Léxico Tier 1 PT-BR** (clichês) | 0 | 0 | 0 | 0 | ≥ 1 (IA: 9 ocorrências) [14] |
| **Emoji** | 0 | 0 em análise [39] | ≤ 1/100 palavras | ≤ 2/bloco | qualquer em R0 |
| **Comprimento de bloco** | parágrafos 60–120 palavras | 40–90 | 15–40 | 10–35 | parágrafos simétricos em R0/R1 |

### 5.3 Dimensões sociais (não métricas, mas decisivas)

| Dimensão | R0 | R1 | R2 | R3 |
| :-- | :-- | :-- | :-- | :-- |
| **Tratamento** | impessoal (`informamos`), `o(a) senhor(a)`, `prezados` | `você` genérico, `nós` editorial, `a gente` ocasional | `você/vocês`, `a gente`, imperativo direto | `você`; `vc` só com flag de abreviação [55] |
| **Abertura** | `Informamos que...`, `Este relatório...` | dado, cena ou pergunta concreta; nunca `No mundo atual` [39] | afirmação direta, minúscula inicial opcional | assunto na 1ª linha, sem saudação |
| **Fecho** | `Permanecemos à disposição` (evitar) → `O prazo de resposta é 48h` | próximo passo concreto | pergunta ou convite | sem fecho, ou `me avisa` |
| **Pedido** | `solicitamos que` + verbo | imperativo + `por favor` uma única vez | imperativo direto | imperativo + `?` |
| **Discordância** | `divergimos quanto a` | `vejo de outro jeito: ...` | `discordo, e o motivo é X` | `não curti muito` + hedge |

### 5.4 Perfil de registro em formato de configuração

```json
{
  "R0": {"avg_sentence_words": [22, 30], "cv_min": 0.45, "commas_per_100w": [4, 7],
         "formulaic_transitions_per_100w": 1.0, "em_dash_per_1k": 1, "colons_per_1k": [1, 3],
         "contractions": 0.0, "slang_per_300w": 0, "emoji_per_100w": 0,
         "accent_policy": "full", "crase": "integral", "final_period": "always",
         "sentence_case": "standard", "max_double_dash": 0},
  "R1": {"avg_sentence_words": [15, 20], "cv_min": 0.48, "commas_per_100w": [2.5, 4.5],
         "formulaic_transitions_per_100w": 0.5, "em_dash_per_1k": 1, "colons_per_1k": [1, 2],
         "contractions": 0.002, "slang_per_300w": 0, "emoji_per_100w": 0,
         "accent_policy": "full", "crase": "mandatory", "final_period": "always",
         "sentence_case": "standard", "max_double_dash": 1},
  "R2": {"avg_sentence_words": [12, 18], "cv_min": 0.48, "commas_per_100w": [2, 4],
         "formulaic_transitions_per_100w": 0, "em_dash_per_1k": 1, "colons_per_1k": 1,
         "contractions": 0.01, "slang_per_300w": 2, "emoji_per_100w": 1,
         "accent_policy": "full_optional_2", "crase": "optional_unambiguous",
         "final_period": "omit_last_if_short", "sentence_case": "standard"},
  "R3": {"avg_sentence_words": [6, 14], "cv_min": null, "commas_per_100w": [1, 3],
         "formulaic_transitions_per_100w": 0, "em_dash_per_1k": 0, "colons_per_1k": 1,
         "contractions": 0.05, "slang_per_300w": 3, "emoji_per_100w": 3,
         "accent_policy": "safe_27_only", "crase": "optional_unambiguous",
         "final_period": "omit_last", "sentence_case": "lowercase_ok",
         "abbreviations": "only_if_flag"}
}
```

---

## 6. Pares "antes (robotizado) → depois (humano)"

Uso duplo: *few-shot* no prompt do calibrador e **caso de teste** do linter (o "antes" deve disparar gatilhos; o "depois" deve passar). A coluna Ref. aponta a regra violada.

### 6.1 R0 — formal/institucional

| # | Antes (robotizado) | Depois (humano) | Defeito dominante | Ref. |
| :-- | :-- | :-- | :-- | :-- |
| 1 | `Vale ressaltar que a implementação da política possui como objetivo o aumento da eficiência.` | `A política busca aumentar a eficiência operacional.` | preâmbulo + nominalização + `possui` | [39][64] |
| 2 | `Não se trata apenas de reduzir custos, mas de promover uma transformação cultural profunda.` | `Reduzir custos resolve parte do problema. A mudança cultural sustenta o resultado.` | paralelismo negativo | [39] |
| 3 | `O relatório apresenta três pilares fundamentais: agilidade, transparência e escalabilidade.` | `O relatório trata de três pontos: prazo, custo e risco.` | trio de adjetivos + `pilares` | [39] |
| 4 | `A equipe vem desenvolvendo esforços no sentido de otimizar os processos.` | `A equipe está revisando os processos.` | perífrase `no sentido de` | [64] |
| 5 | `Em suma, diante do exposto, conclui-se que a medida é imprescindível.` | `A medida é necessária. Os números da seção 4 mostram por quê.` | fecho formulaico + superlativo | [39] |
| 6 | `O projeto foi finalizado com sucesso, garantindo maior robustez e promovendo a integração entre as áreas.` | `O projeto terminou em março. As duas áreas passaram a usar o mesmo painel.` | gerúndio em cadeia | [118] |

### 6.2 R1 — profissional/editorial

| # | Antes (robotizado) | Depois (humano) | Defeito dominante | Ref. |
| :-- | :-- | :-- | :-- | :-- |
| 7 | `No mundo cada vez mais conectado, as empresas precisam se adaptar para não ficarem para trás.` | `Quem vende online já sabe: adaptar deixou de ser projeto e virou rotina.` | abertura `mundo cada vez mais` + ameaça genérica | [39] |
| 8 | `Além disso, é importante notar que a IA generativa oferece oportunidades significativas.` | `A IA generativa abre duas frentes concretas: atendimento e suporte interno.` | transição formulaica + vagueza | [14][39] |
| 9 | `O time possui uma cultura consolidada de experimentação.` | `O time testa antes de decidir.` | falsa elegância `possui` | [64] |
| 10 | `A ferramenta serve como um facilitador do processo de onboarding.` | `A ferramenta encurta o onboarding: o primeiro dia já rende.` | `serve como` + nominalização | [39] |
| 11 | `O cliente, o usuário e o consumidor esperam respostas rápidas.` | `Quem compra quer resposta rápida.` | variação elegante artificial | [39] |
| 12 | `A migração foi realizada pela equipe de dados.` | `A equipe de dados fez a migração.` | passiva sem agente | [96] |
| 13 | `Espero que este artigo tenha ajudado! 😊` | `Se você já rodou isso no seu time, me conta o que funcionou.` | artefato de chatbot | [33] |
| 14 | `A empresa enfrenta desafios, mas o futuro é promissor.` | `A empresa perdeu 8% de receita em 2025. O plano de 2026 depende de dois contratos.` | conclusão genérica `apesar dos desafios` | [39] |

### 6.3 R2 — digital fluido/conversacional

| # | Antes (robotizado) | Depois (humano) | Defeito dominante | Ref. |
| :-- | :-- | :-- | :-- | :-- |
| 15 | `Não obstante, cabe destacar que o prazo permanece inalterado.` | `O prazo continua o mesmo, aliás.` | conectivo de redação em Slack | [37][39] |
| 16 | `Realizamos a análise dos dados e constatamos a existência de um erro.` | `Olhei os dados: tem um erro na base de junho.` | nominalização + `constatar a existência` | [118] |
| 17 | `O referido problema foi solucionado pela equipe responsável.` | `já resolvi, era o cache` | `referido` + passiva + formalidade no canal | [39] |
| 18 | `Diante do exposto, sugiro que avaliemos a possibilidade de migrar.` | `Sugiro migrar. O custo atual não fecha.` | `diante do exposto` + hedge | [39] |
| 19 | `Achamos interessante a sua proposta e gostaríamos de agradecer o envio.` | `Boa a proposta. Obrigado por mandar.` | cortesia corporativa empilhada | [39] |
| 20 | `Estou à disposição para esclarecimentos.` | `Se ficar dúvida, chama aqui.` | fecho padrão de e-mail | [39] |
| 21 | `O resultado foi extremamente satisfatório e superou todas as expectativas.` | `Ficou acima do que a gente esperava: 12% a mais.` | intensificadores vazios | [39] |
| 22 | `É fundamental que a equipe esteja alinhada quanto aos próximos passos.` | `Antes de seguir, precisamos fechar quem faz o quê.` | `é fundamental que` + abstração | [39] |

### 6.4 R3 — chat rápido/mensagem direta

| # | Antes (robotizado) | Depois (humano) | Defeito dominante | Ref. |
| :-- | :-- | :-- | :-- | :-- |
| 23 | `Entendido. Vou verificar e retorno em breve.` | `beleza, vou ver aqui e te falo` | ponto final + `retorno em breve` | [83] |
| 24 | `Não será possível comparecer à reunião de amanhã.` | `amanhã não vou conseguir ir na reunião` | futuro formal em DM | [37] |
| 25 | `Obrigado pela informação.` | `valeu, ajudou demais` | ponto final seco + `informação` | [83] |
| 26 | `Por favor, poderia me enviar o arquivo novamente?` | `me manda o arquivo de novo? sumiu aqui` | pedido em 3 camadas de cortesia | [37] |
| 27 | `Compreendo perfeitamente a sua situação.` | `entendi, faz sentido` | verbo de compreensão + advérbio | [37] |
| 28 | `Solicito a gentileza de confirmar o horário.` | `confirma o horário pra mim?` | nominalização de pedido | [37] |
| 29 | `Estou no aguardo.` | `me avisa quando sair` | fecho burocrático | [39] |
| 30 | `Não concordo com a abordagem proposta.` | `não curti muito o caminho, mas posso estar errado` | discordância sem hedge em canal próximo | [37] |

### 6.5 Bônus — acentuação e ortografia como *test case* (correção, não humanização)

Estes oito casos não pertencem ao conjunto de 30 pares de humanização; servem para a suíte de testes do validador ortográfico — `C1`–`C8` evitam colisão com a numeração dos "33 pares".

| # | Entrada | Saída | Regra |
| :-- | :-- | :-- | :-- |
| C1 | `Vou da uma olhada e te aviso.` | `Vou dar uma olhada e te aviso.` | infinitivo `dar`, não a forma `dá` [14] |
| C2 | `Ele não pode vir porque esta doente.` | `Ele não pode vir porque está doente.` | par `está/esta` [14] |
| C3 | `A reunião foi adiada por que o cliente não confirmou.` | `A reunião foi adiada porque o cliente não confirmou.` | `por que/porque` [D] |
| C4 | `Fazem dois anos que o time mudou de processo.` | `Faz dois anos que o time mudou de processo.` | concordância com `fazer` impessoal [38] |
| C5 | `Chegou a noite e ninguém avisou.` | `Chegou à noite e ninguém avisou.` | crase desambiguadora [14] |
| C6 | `ja te mando, so falta o print` | `já te mando, só falta o print` (R1/R2) · `ja te mando, so falta o print` (R3, lista de 27) [14] | política de acento por nível |
| C7 | `nao sei se da tempo` | `não sei se dá tempo` | `~` protegido + par `dá/da` [93][14] |
| C8 | `os cliente pediu prazo maior` | `os clientes pediram prazo maior` | traço descontínuo, bloqueado em todos os níveis [38] |

---

## 7. Checklist de QA (rodar antes de entregar qualquer texto)

1. **Nível declarado = nível executado?** Léxico, sintaxe, pontuação e acentuação contam a mesma história [D].
2. **Nenhum traço descontínuo** (`os cliente pediu`, desvio ortográfico estigmatizado) [38].
3. **`~` e `ç` intactos** em 100% das palavras [93].
4. **33 pares mínimos verificados** por linter, não por leitura [14].
5. **Relaxamento de acento** só da lista de 27, só em R2/R3, consistente no bloco [14].
6. **Crase**: integral em R0, obrigatória em R1, desambiguadora sempre [78][14].
7. **Ponto final do bloco** coerente com a extensão e o canal [83][85].
8. **Zero pontos internos omitidos** [D].
9. **Vírgulas/100 palavras** dentro da faixa do nível (< 7) [14].
10. **Transições formulaicas** = 0 em R2/R3 [14][37].
11. **Travessão duplo** = 0; dois-pontos ≤ 1 por parágrafo [39][71].
12. **Nomes próprios, termos técnicos, números, URLs** preservados [D].
13. **Nível não oscila** dentro do mesmo bloco [D].

## 8. Erros fatais (reprovam o texto, não importa o nível)

| Erro | Por que reprova |
| :-- | :-- |
| Flexibilizar acento fora da lista de 27 | soa teclado quebrado, não informalidade [93] |
| Omitir `~`/`ç` "para parecer digital" | altera fonema; nenhum humano atual escreve assim [93] |
| Inserir erro de concordância "para humanizar" | traço descontínuo, estigma social [38] |
| Copiar `vc/pq` sem o usuário ativar abreviação | quebra o contrato de registro [55] |
| Travessão duplo como respiro estilístico | tell mais medido em PT-BR [33][39] |
| Fecho moralizante (`no fim, o que importa é...`) | conclusão genérica [39] |
| Ponto final em `ok.`/`obrigado.` em chat | lê como frieza [83] |
| Alternar `também` e `tambem` na mesma frase | inconsistência lexical [14] |

---

## Apêndice A — Mapa de citações usadas

| Nota | Fonte (documento-mãe) | Uso neste manual |
| :-- | :-- | :-- |
| [14] | Base interna do protótipo `ptbr_linter.py` (registro `unknown_url`) | 33 pares, 27 palavras, métricas do linter (CV, vírgulas/100, transições/100, 22,20/16,38/17,75 palavras por frase) |
| [30] | Análise forense de textos "humanizados" | ruído artificial de erro deliberado |
| [33] | StyGenAI 2026, amostra controlada PT-BR | zero travessões humanos, densidade 0,540 vs. 0,485, Zipf 3,51 vs. 3,70, 108,2 vs. 86,7 pontos/1k, artefatos de chat |
| [36] | Estudo sobre internetês (SciELO) | escrita digital como modo legítimo |
| [37] | Marcuschi e o contínuo tipológico | oralidade planejada em R3, zero conectivo de redação |
| [38] | Norma-padrão vs. norma culta; Bortoni-Ricardo (2004) | traços graduais/descontínuos, bloqueio duro |
| [39] | Vícios de linguagem de IA em 2026 | preâmbulos, gerúndio, trio, travessão duplo, ponto e vírgula |
| [40] | SKILL.md Zero-Lero | parênteses no lugar de travessões em série |
| [54] | Deriva temporal da prosa científica | queda de ponto e vírgula, alta de dois-pontos |
| [55] | Guia de detecção PT-BR | gíria, contrações, ausência de `pra/tá/a gente` |
| [61] | Freeburg (mar. 2026) | 10,62 / 3,23 / 3,53 / 0,00 travessões por 1.000 palavras |
| [64] | Falsas elegâncias (Ufra) | `possuir`, `encontrar-se`, `no sentido de` |
| [71] | Estudo pareado GPT vs. Claude | travessões 5,41 vs. 1,08; dois-pontos 1,76 vs. 0,19; frases 19,4 vs. 17,0 |
| [77] | Integridade acadêmica e detecção | demanda por erros deliberados |
| [78] | Norma culta (Blog CRIA) | R0/R1, crase obrigatória |
| [83] | "A morte do ponto final no WhatsApp" | ponto seco, último ponto do bloco, quebras de linha |
| [84] | Gunraj et al. (2016) / Houghton et al. (2018) | efeito do ponto final em mensagens curtas |
| [85] | Kemp et al. (2025), *Telematics and Informatics* | extensão da mensagem × ponto final |
| [89] | Cláudio Moreno, *Guia Prático do Português Correto* | vírgula: adjuntos, `Quem ama, cobra`, proibições |
| [90] | Cadernos ABRALIN | economia linguística, fixações 0,2–0,3 s, 3–4/7–8 caracteres |
| [93] | Acentuação gráfica (concurso) | `~`/`ç` como fonema, Novo Acordo |
| [96] | STE80 Humanizer | voz ativa preferencial |
| [118] | Tabela de dimensões (Seção 2) | gerúndio em cadeia, nominalização, `serve como` |

**Nota de fidelidade:** os percentuais e faixas acima são os do documento-mãe. Quando um valor foi interpolado para um nível que o original não media (ex.: R0 com 22–30 palavras por frase), ele está marcado `[D]` e deve ser recalibrado contra o corpus PT-BR de 30–50 textos R0–R3 previsto na Fase 0.
