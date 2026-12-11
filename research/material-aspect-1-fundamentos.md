# Dossiê — Material Aspect 1: Fundamentos Científicos e Catálogo de Trejeitos (PT-BR)

> **Uso**: base acionável para implementar a Agent Skill de escrita human-like em português brasileiro (camada de `SKILL.md` + linter determinístico).
> **Fonte primária**: `Skill Multiagente de Escrita Humana.md` (1,09 MB, 758 linhas, PT-BR; PDF convertido, com notas numeradas e 6 imagens embutidas em base64).
> **Escopo lido**: Seção 1 (linhas 23–77) e Seção 2 (linhas 79–148), incluindo a taxonomia em seis dimensões, os sotaques por fornecedor, a deriva temporal e a "textura humana positiva".
> **Método**: reconstrução das linhas (o arquivo quebra parágrafos a cada ~70 caracteres e isola os marcadores de nota em linhas próprias), verificação literal de cada número por busca no texto bruto, e síntese parafraseada. Nenhum parágrafo foi copiado.
> **Convenção**: `[n]` = nota da lista *Works cited* do material, preservada quando o número/afirmação vem dela. Onde o marcador chegou desalinhado na conversão, isso está sinalizado na Seção 6.
> **Nota de registro**: este dossiê usa travessão em registro técnico-documental. A regra FM01 (e a evidência `[33]`) valem para prosa **comercial ou cotidiana** PT-BR, não para documentação técnica; a distinção de registro é ela mesma um item do catálogo (Seção 3 do material).

---

## 0. Sumário executivo (o que decide a arquitetura da skill)

1. **A causa raiz é o pós-treinamento, não o vocabulário.** Comparando modelos-base e suas versões alinhadas sobre os mesmos prefixos humanos, Anand et al. (EMNLP 2026) mostram que o alinhamento reduz a afinidade literal com corpora humanos (medida por sobreposição de n-gramas via *infini-gram*) e eleva a sinalização em **seis detectores distintos** `[18]`. O padrão é uma direção linear no espaço de ativações ("assinatura de alinhamento"), removível em inferência pelo método PASTA `[18]`. Como uma skill sobre API não toca pesos, ela precisa **compensar externamente** `[5]`.
2. **Verbosidade é recompensada, não acidental.** O ganho aparente de preferência no RLHF decorre em boa parte de correlação espúria com comprimento `[20]`; o DPO também explora verbosidade, e controlar o comprimento elevou taxas de vitória ajustadas em **até 20%** `[23]`. Modelos de recompensa supervalorizam **cinco pistas superficiais**: extensão, estruturação ostensiva, jargão, bajulação e vaguidão.
3. **Homogeneização sintática é mensurável.** Arquiteturas distintas (gpt-4o, gemma-3-4b-it, Qwen3-4B-Instruct) convergem para a construção transitiva mais prototípica (objeto direto nominal), com **até +40% acima do padrão humano e ~90% de uso da construção direta** `[26]`. Em narrativa, a distância média do centroide humano ao de IA é **1,6× maior** que entre modelos de IA diferentes `[25]`.
4. **Translationese apaga cultura, não só estilo.** Em experimento com **118 participantes** nos EUA e na Índia, sugestões de IA aproximaram escritores não ocidentais de normas retóricas ocidentais `[27]`. Em línguas não inglesas, o framework MELT (WMT 2026) mede *translationese* superficialmente fluente sobre mimetismo do inglês; pós-edição condicionada por trechos nativos reduz o erro de calibração para **3,9 pp** `[17]`.
5. **LLM não sabe se autoavaliar.** Precisão média de **0,16** e recall de **0,03** ao autoidentificar *slop* `[24]`. Consequência direta: **não use o próprio gerador como detector**; o linter e o juiz precisam ser externos.
6. **Humanizadores rasos trocam palavra, não estrutura.** No teste do catálogo AgentsSkillsHub (out/2026, juiz em três textos), a skill mais estrelada (blader/humanizer, **76,9 mil estrelas**) tirou mediana **3,0/5**; a melhor reescritora (**4,5/5**) mexia sobretudo em vocabulário; só uma skill dedicada *exclusivamente à inspeção* apontou vícios estruturais (lições explícitas, fechos engessados) `[2]`.
7. **Humanizar por edição cria uma segunda assinatura.** Textos humanos editados por IA não perdem rastro estatístico: ganham **queda de entropia + aumento de densidade lexical** `[6]`. Ou seja: "passar o humanizador" pode tornar o texto *mais* detectável.
8. **Superfície é barata; profundidade é caro.** Nove métricas superficiais separam IA de humano e são capturáveis por código; removidos esses atalhos, o texto sintético continua desviando em **cinco sinais de fluxo semântico-discursivo**: conclusões genéricas, redundância semântica, aberturas formulaicas, progressão engessada e alta previsibilidade de fluxo `[42]`.
9. **Os maiores desvios de superfície são de arquitetura e concretude, não de palavra isolada** `[42]`: parágrafos de **71,0** palavras (IA) vs **115,1** (humano), *d* = −0,907; vírgulas **6,48** vs **4,62**/100 palavras, *d* = +0,602; expressões numéricas concretas **0,88** vs **1,67**/100 palavras, *d* = −0,389.
10. **O vício profundo é explicitude.** A IA soletra a tese/moral em **77%** das narrativas (contra **52%**) e recorre a alusões vagas em **72%** (contra **50%**); ocupa apenas **7,1%** do decil superior de originalidade contra **24,7%** dos humanos `[25]`.
11. **Cada fornecedor tem sotaque.** 18 features estilométricas separam GPT de Claude com **AUC 0,96** `[71]`. O travessão é tell de **Claude**, não de "IA": 5,41 vs 1,08 por 1.000 palavras `[71]`; GPT-4.1 mede 10,62/1.000, Gemini 2.5 Pro 3,53/1.000, Llama 3.1/3.3 **0,00/1.000** `[61]`.
12. **Limpar vícios não basta.** Sem **textura humana positiva** o resultado é prosa estéril ("soulless") `[66]`. Quatro adições convergem nos guias testados: concretude verificável, posição/ambivalência explícita, assimetria deliberada de ritmo (**≤8** palavras alternadas com **25–35**) e **2–3 parágrafos de amostra autoral** do usuário como âncora `[60]`.

---

## 1. Fundamentos: por que o texto de IA é reconhecível

### 1.1 Causa raiz: pós-treinamento e alinhamento

| Mecanismo | O que foi medido | Números exatos | Nota |
| :---- | :---- | :---- | :---- |
| Afinidade a corpora humanos cai | Comparação base vs. alinhado sobre os mesmos prefixos humanos, família/domínio/extensão controlados | extensão controlada dentro de **±20%** do texto humano; queda de sobreposição de n-gramas (*infini-gram*) | `[18]` |
| Sinalização sobe | Taxas de sinalização em detectores | elevação "acentuada" em **6 detectores distintos** | `[18]` |
| Padrão é direcional | Direção linear no espaço de ativações | remoção direcional (PASTA) restaura phrasing natural sem degradar coerência/relevância | `[18]` |
| Skill não altera pesos | API comercial | compensação tem de ser **externa** (prompt + linter + edição) | `[5]` |

**Implicação de projeto**: nenhuma regra de prompt "desaliniza" o modelo. O ganho vem de (a) restringir o espaço de escolha lexical/sintática, (b) medir o resultado fora do modelo, (c) editar cirurgicamente. As três camadas precisam existir.

### 1.2 Verbosidade e utilidade performática

| Achado | Número | Nota |
| :---- | :---- | :---- |
| Preferência no RLHF correlaciona com comprimento | "boa parte do ganho aparente" é correlação espúria com o comprimento da resposta | `[20]` |
| DPO também explora verbosidade | controlar o comprimento elevou taxas de vitória ajustadas em **até 20%** | `[23]` |
| Modelos de recompensa supervalorizam 5 pistas | extensão, estruturação ostensiva, jargão, bajulação (*sycophancy*), vaguidão | — |
| Efeito no texto | LLM infla explicações óbvias e anexa conclusões moralizantes | — |

**Tradução para regra**: todo texto gerado tende a ser **mais longo, mais estruturado e mais moralizante** que o necessário. A skill deve ter um *orçamento de extensão* explícito e um passo de "corte de conclusão".

### 1.3 Homogeneização sintática e regressão à média

| Achado | Número | Nota |
| :---- | :---- | :---- |
| Convergência para a construção transitiva prototípica | até **+40%** acima do padrão humano; **~90%** de uso de objeto direto nominal | `[26]` |
| Modelos testados | gpt-4o, gemma-3-4b-it, Qwen3-4B-Instruct (arquiteturas distintas, mesmo viés) | `[26]` |
| Narrativa: convergência entre 5 LLMs | distância média humano→IA é **1,6×** a distância IA→IA | `[25]` |
| Sintaxe "achatada" | profundidade sintática máxima **−2,13** (IA) vs **−1,88** (medRxiv); sílabas/palavra sobem | `[54]` |

**Leitura**: o modelo escolhe a construção **mais frequente do corpus**, e isso produz uniformidade entre modelos diferentes. É por isso que "soa igual" mesmo quando o conteúdo difere. A variação precisa ser **injetada**, não esperada.

### 1.4 Translationese e homogeneização cultural

| Achado | Número | Nota |
| :---- | :---- | :---- |
| Sugestões de IA ocidentalizam a retórica | **118 participantes** (EUA e Índia); apaga nuances culturais de forma e conteúdo | `[27]` |
| Translationese em línguas não inglesas | fluência superficial sobre mimetismo sintático e lexical do inglês; artefatos em **5 línguas** | `[17]` |
| Pós-edição condicionada por trechos nativos | erro de calibração cai para **3,9 pp** | `[17]` |
| Ordem SVO rígida | mantida em inglês e espanhol (Simón et al., citado em survey de 2025) | `[72]` |

**Nota PT-BR**: o efeito é **mais forte para leitor nativo** do que para detector automático `[56]`. Um brasileiro identifica decalque em uma linha; o classificador, não. O linter precisa de listas PT-BR específicas, não traduzidas.

### 1.5 Cegueira de autoavaliação e efeito colateral dos humanizadores

| Achado | Número | Nota |
| :---- | :---- | :---- |
| Autoidentificação de *slop* | precisão média **0,16**, recall **0,03** | `[24]` |
| Ranking de skills de humanização (out/2026) | blader/humanizer **76,9 mil** estrelas → mediana **3,0/5**; melhor reescritora (**sloptrim**) **4,5/5**, mas mexia sobretudo em vocabulário | `[2]` |
| Só inspeção pega estrutura | apenas a skill dedicada à inspeção (humanizer-skill) sinalizou lições explícitas e fechos engessados de forma consistente | `[2]` |
| Edição por IA de texto humano | não elimina rastro: produz **segunda assinatura** = queda de entropia + aumento de densidade lexical | `[6]` |
| Reformuladores adversariais | paráfrases artificiais por negação, incongruências de gênero, redistribuição anômala de clíticos | `[30]` |

**Consequência dura**: a arquitetura não pode ser "gerar → pedir ao modelo para revisar". Precisa de (a) **inspetor separado e somente leitura**, (b) linter determinístico, (c) editor com portão de fidelidade. É exatamente o desenho que o material recomenda nas seções 4–5 e que os dados de `[2]` e `[6]` justificam.

### 1.6 A base empírica real para PT-BR (e seus limites)

| Item | Número | Nota |
| :---- | :---- | :---- |
| Série temporal massiva existe só em inglês | **>15 milhões** de resumos biomédicos (PubMed) | `[31]` |
| Estudo controlado PT-BR | ChatGPT-4o, **~1,2 mil a 2 mil palavras por condição** (StyGenAI 2026) | `[33]` |
| Classificador em corpus brasileiro | **98,18%** de acurácia binária; **97,7%** em três classes (ENIAC 2025), sem decomposição explícita das features no resumo | `[34]` |
| Métricas de complexidade PT-BR | **200 métricas** do NILC-Metrix (ICMC/USP) | `[35]` |
| Base sociolinguística | literatura brasileira (Bagno, Faraco, Castilho, Bortoni-Ricardo) | `[36]` |
| Catálogos editoriais nativos | listas de vícios em PT-BR | `[39]` |

**Regra de calibração**: não importar listas do inglês como dogma. Combinar regras verificáveis com calibração contínua em corpus próprio de PT-BR, e tratar todo limiar como **provisório** até haver amostra local ≥30 textos.

---

## 2. Catálogo completo de trejeitos em seis dimensões

### Como ler as tabelas

- **Camada**: `L` = linter determinístico (regex/contagem, custo zero de token); `A` = auditoria semântica (subagent/juiz); `P` = regra de prompt.
- **Sinal**: força empírica declarada no material (forte/fraco/contextual).
- Os exemplos entre aspas e marcados com `†` foram **inventados** para este dossiê (o material não os fornece); os demais vêm do material.
- O material separa explicitamente **atalhos de superfície** (capturáveis barato) de **vícios retóricos e estruturais profundos** (sobrevivem à paráfrase e exigem auditoria semântica) `[5]`.

### D1. Léxico em excesso e deriva temporal

Fonte da dimensão: `[31]` `[19]` `[54]` `[39]` `[43]` `[46]`.

| # | Vício | Como se manifesta | Exemplo PT-BR | Antídoto | Camada |
| :-- | :---- | :---- | :---- | :---- | :-- |
| D1.1 | **Tier 1** (alerta imediato) | verbos/adjetivos abstratos de alta carga: *delve, tapestry, pivotal, crucial, meticulous, seamless, groundbreaking, showcase, underscore* | "Vamos **mergulhar** nos detalhes **cruciais** deste **cenário**" † | trocar por verbo + objeto concreto ("ler os 40 laudos de março") | L |
| D1.2 | **Tier 2** (cluster ≥2/parágrafo) | *furthermore, holistic, leverage, foster, robust, multifaceted, paradigm* | "uma abordagem **holística** que **alavanca** resultados **robustos**" † | no máximo 1 por parágrafo; se 2+, reescrever a frase | L |
| D1.3 | Onda **meados de 2026** (GPT-6) | clichês antigos trocados por termos "moderados": *challenge, clearer, dependable, echoed, foster, leverage, matters, multifaceted, practical, prioritize, quietly, steady, universally* | "uma melhoria **prática** que **prioriza** o que **importa**" † | lista datada; recalibrar por versão de modelo | L |
| D1.4 | Abstração traduzida | *tapeçaria, jornada, ecossistema, cenário em constante evolução, mundo cada vez mais conectado* | "num **mundo cada vez mais conectado**, a **jornada** do cliente..." † | nomear o concreto ("num app com 3 milhões de usuários") | L/P |
| D1.5 | Inflação de importância | *papel crucial, imprescindível, inestimável, catalisador, testemunho, divisor de águas* | "o relatório teve **papel crucial** e foi **imprescindível**" † | apagar; se a importância for real, provar com consequência | A |
| D1.6 | Adjetivo decorativo em série | *intrincado, multifacetado, abrangente, meticuloso, robusto* empilhados | "análise **abrangente e multifacetada**" † | 1 adjetivo por substantivo, e só se falseável | L |
| D1.7 | Rotação de sinônimos (*elegant variation*) | mesmo referente trocado a cada frase | "o cliente... o usuário... o consumidor... o comprador" † | repetir o termo; pronome quando couber | A |
| D1.8 | Jargão de palco | *alavancar, potencializar, desbloquear, fomentar* onde caberia "aumentar", "abrir", "financiar" | "**desbloquear** o potencial e **potencializar** a sinergia" † | verbo comum; se soar "simples demais", o problema é a ideia | L |
| D1.9 | Deriva temporal do léxico | marcadores sobem e recuam por coevolução entre modelo e detectores | listas de 2023 já não pegam GPT-5/6 | versionar a lista; nunca congelar | P |

**Evidência de força**: Kobak et al. (2025): *delves* **r = 28,0**, *underscores* **r = 13,8**, *showcasing* **r = 10,7** `[31]`. Reinhart et al. (PNAS 2025): *camaraderie* **162×** e *tapestry* **155×** a taxa humana, com *tapestry* em **23% das saídas do GPT-4o** `[19]`. Geng & Trotta (2025): palavras-marcadoras evoluem em coevolução `[54]`. **Sinal forte em cluster, fraco isoladamente** `[46]`.

### D2. Sintaxe, morfologia e verbos

Fonte: `[53]` `[54]` `[26]` `[5]` `[39]`.

| # | Vício | Como se manifesta | Exemplo PT-BR | Antídoto | Camada |
| :-- | :---- | :---- | :---- | :---- | :-- |
| D2.1 | Gerúndio decorativo em cadeia (*trailing -ing*) | oração participial final que comenta em vez de informar | "A empresa cresceu 30%, **destacando** seu modelo, **garantindo** eficiência e **promovendo** inovação" † | cortar o gerúndio; se a causa importa, virar oração com sujeito | L |
| D2.2 | Nominalização excessiva | ação vira substantivo abstrato | "**a implementação da política**" em vez de "**implementar a política**" | desnominalizar; verbo finito | L |
| D2.3 | Evitação de cópula (*copula avoidance*) | foge de ser/estar/ter | "**atua como**", "**serve como**", "**destaca-se como**", "**possui**", "**encontra-se**" | usar "é", "está", "tem" | L |
| D2.4 | Transitiva prototípica saturada | objeto direto nominal em quase toda oração | "A equipe aprovou o plano. O time revisou o escopo. A área ajustou o prazo." † | inserir complemento oracional (que/para/porque) a cada 3 orações | L/A |
| D2.5 | Paralelismo negativo | molde retórico de negação dupla | "**Não se trata apenas de** custo, **mas de** cultura" † | afirmar direto | L |
| D2.6 | Regra dos três (*forced triads*) | trio de adjetivos/substantivos sempre que há 1 ou 2 | "**rápido, intuitivo e escalável**" † | cortar para o item verdadeiro | L |
| D2.7 | Empilhamento Not X. Not Y. Just Z. | fragmentos negativos em sequência | "Não é magia. Não é sorte. É método." † | 1 frase, sem anáfora negativa | L |
| D2.8 | Passiva sem agente | esconde quem fez | "**foi decidido** que o prazo mudaria" † | nomear o agente | A |
| D2.9 | Queda de profundidade sintática | menos encaixe, mais coordenação plana | parágrafos com 5 orações justapostas de 12 palavras † | 1 subordinada encaixada por parágrafo | A/L |
| D2.10 | Sílabas por palavra em alta | vocabulário mais longo e latino | "**implementação operacional**" onde caberia "**operação**" † | palavra curta; PT-BR nativo prefere germânico/curto | L |

**Evidência**: Reinhart et al. (PNAS 2025, via síntese técnica `[53]`): participiais **2–5×** (5,3× no GPT-4o); nominalizações **1,5–2×** (2,1× no GPT-4o); passivas sem agente **~0,5×** no GPT-4o (a IA usa *menos*, nesse recorte). Hubarava & Ineichen (EMNLP 2026): profundidade máxima **−2,13** (IA) vs **−1,88** (medRxiv) e alta de sílabas/palavra `[54]`. LREC 2026: objeto direto prototípico até **90%** `[26]`. **Sinal muito forte e resiliente a paráfrase** `[5]`.

### D3. Retórica, encenação (*staging*) e fluxo discursivo

Fonte: `[43]` `[45]` `[42]` `[51]` `[39]` `[24]`.

| # | Vício | Como se manifesta | Exemplo PT-BR | Antídoto | Camada |
| :-- | :---- | :---- | :---- | :---- | :-- |
| D3.1 | Encenação em vez de afirmação | anuncia o ato de dizer em vez de dizer | "Vou te contar o que ninguém fala sobre precificação" † | apagar o palco; começar pelo fato | A |
| D3.2 | Preâmbulo *announce-then-answer* | "primeiro vou explicar X, depois Y" | "Antes de responder, é preciso contextualizar" † | responder; contexto só se faltar dado | L |
| D3.3 | Vazamento de raciocínio (*reasoning leak*) | mostra o rascunho mental | "Deixa eu pensar: se A, então B, o que nos leva a..." † | entregar a conclusão e a evidência | A |
| D3.4 | Empilhamento de premissas | cadeia de "e isso implica que" antes de qualquer dado | "Se a IA melhora, e as ferramentas evoluem, e o mercado amadurece..." † | 1 premissa + 1 dado | A |
| D3.5 | Contagem compulsiva | anuncia número de itens | "**Cinco fatores** explicam o sucesso" † | cortar a contagem; deixar a lista falar | L |
| D3.6 | Prosa enumerada | ordinal em cada frase | "**O primeiro** ponto... **O segundo**... **O terceiro**..." † | transição por conteúdo, não por ordinal | L |
| D3.7 | Falso espectro | "de X a Y" sem escala real | "**De startups locais a gigantes globais**" | nomear 2 casos reais com números | L |
| D3.8 | Atribuição vaga | autoridade fantasma | "**Especialistas apontam** que..." † | nome + data + veículo, ou apagar | A |
| D3.9 | Inflação de importância | eleva o comum a marco | "um **divisor de águas** para o setor" † | consequência concreta no lugar do superlativo | A |
| D3.10 | Pergunta retórica auto-respondida | pergunta + resposta na linha seguinte | "**O resultado?** Devastador." | afirmar | L |
| D3.11 | Fecho dramático de uma linha | frase curta de efeito no fim | "**E isso muda tudo.**" | terminar na última informação útil | L |
| D3.12 | Conclusão genérica / moral | lição explícita no fim | "No fim, o que importa é a jornada" † | cortar; a história já mostrou | A |
| D3.13 | Seção "Desafios e perspectivas futuras" | bloco obrigatório de hedge | "Apesar dos desafios, o futuro é promissor" | substituir por 1 risco concreto e 1 condição | L/A |
| D3.14 | Adversário imaginário | debate com quem não está na sala | "**Não estou dizendo que** X, **mas**..." † | assumir a tese | L |
| D3.15 | Conectivo de muleta | abertura de parágrafo padronizada | "**Vale ressaltar que**...", "**Cabe destacar que**...", "**É importante notar**...", "**Nesse sentido**...", "**Diante do exposto**...", "**Em suma**..." | apagar o conectivo e ver se a frase sobrevive | L |
| D3.16 | Bajulação de abertura | elogio ao interlocutor | "**Ótima pergunta!**", "**Com certeza!**", "**Excelente ponto!**" † | começar pela resposta | L |

**Evidência**: no catálogo blader/humanizer v3, *Staging* (Grupo A) é o **grupo mais forte**: uma única ocorrência clara já justifica edição `[45]`. EMNLP 2026: removidos os atalhos superficiais, **conclusões genéricas e redundância semântica** são as maiores brechas `[42]`. Chakrabarty et al. (CHI 2025, corpus LAMP com **>8.000 edições**): escolha lexical desajeitada **28–29%**, estrutura fraca **20%**, exposição redundante **17–20%**, clichês **17–18%** `[51]`.

### D4. Formatação, pontuação e ruído visual

Fonte: `[33]` `[54]` `[43]` `[70]` `[39]`.

| # | Vício | Como se manifesta | Exemplo PT-BR | Antídoto | Camada |
| :-- | :---- | :---- | :---- | :---- | :-- |
| D4.1 | Travessão duplo (—) | aposto explicativo em série | "O plano — que já estava atrasado — custou caro" | vírgula, parêntese ou ponto; em PT-BR comercial o humano mediu **0** `[33]` | L |
| D4.2 | Negrito decorativo no início do item | *bold-first bullets* | "• **Agilidade:** Permite mais agilidade..." | negrito só para termo definido | L |
| D4.3 | Lista onde prosa flui | fragmentação do raciocínio | 6 bullets de 1 linha para uma ideia só † | prosa com 3 frases | A |
| D4.4 | *Title Case* em PT-BR | capitalização inglesa | "**Como A Inteligência Artificial Transforma O Mercado**" | caixa de frase | L |
| D4.5 | Emoji em texto analítico | 🚀💡✅ como pontuação | "Resultado: ✅ aprovado 🚀" † | remover; exceção: canal social declarado | L |
| D4.6 | Fragmentos empilhados | ênfase fabricada por frases de 2 palavras | "**Sem fila. Sem burocracia. Sem dor de cabeça.**" | 1 frase completa | L |
| D4.7 | Parágrafos simétricos | blocos quase do mesmo tamanho | 5 parágrafos de ~70 palavras † | variar 40–180 palavras | L |
| D4.8 | Ponto e vírgula mecânico | `;` entre orações simples ou queda total | "A equipe cresceu; o produto mudou; o preço subiu" † | ponto final | L |
| D4.9 | Dois-pontos em excesso | `:` como conector universal | "O resultado é claro: crescemos" 3× por página † | 1 a cada 500 palavras | L |
| D4.10 | Aspas curvas automáticas | `“ ”` em contexto de código/terminal | "use o parâmetro `“id”`" † | aspas retas em código | L |

**Evidência**: StyGenAI 2026 em PT-BR: **0 travessões** nos textos humanos (originais e traduções) contra uso consistente no ChatGPT-4o `[33]`. EMNLP 2026: ponto e vírgula cai em abstracts científicos (**−0,47 a −1,02**) e dois-pontos sobe `[54]`. Wikipédia moveu o travessão para *indicador histórico* em set/2026 `[43]`. **Sinal contextual** (varia por modelo e gênero) `[70]`.

### D5. Decalques do inglês (*translationese*) e falsas elegâncias

Fonte: `[17]` `[55]` `[56]` `[72]` `[39]`.

| # | Vício | Como se manifesta | Exemplo PT-BR | Antídoto | Camada |
| :-- | :---- | :---- | :---- | :---- | :-- |
| D5.1 | Colocação literal | verbo inglês traduzido com seu objeto | "**endereçar um problema**" | "resolver o problema" | L |
| D5.2 | Expressão idiomática decalcada | frase feita do inglês | "**no final do dia**" | "no fim das contas" | L |
| D5.3 | "é sobre" sem sujeito | *it's about* | "**Isso é sobre** confiança" † | "Isso tem a ver com confiança" | L |
| D5.4 | Ordem SVO rígida | 3+ frases na mesma ordem | "A empresa lançou o app. O time mediu o uso. O board aprovou o corte." † | adjunto inicial, clivagem, topicalização | A/L |
| D5.5 | Passiva/impessoal anglófona | agente apagado por estilo | "**Foi identificado que**..." † | voz ativa com sujeito | A |
| D5.6 | Hipercorreção de "culto" | troca por variante mais formal sem motivo | *possuir* por *ter*; *encontrar-se* por *estar*; *o qual* por *que*; *porém* por *mas* | forma simples | L |
| D5.7 | Zero marcadores nativos | nenhum *pra/tá/a gente* em registro conversacional | "**para** você **está** vendo" † | em R1/R2, usar contração e "a gente" | A |
| D5.8 | Falsa elegância lexical | palavra difícil para parecer técnico | "**efetivar a concretização**" † | verbo concreto | L |
| D5.9 | "fazer sentido" em excesso | muleta de tradução | "isso **faz sentido**" 4× por texto † | variar: "fecha", "bate", "confere" | L |

**Evidência**: MELT (WMT 2026): mimetismo estrutural do inglês gera artefatos detectáveis em **5 línguas**; pós-edição condicionada por trechos nativos reduz erro de calibração para **3,9 pp** `[17]`. Simón et al.: SVO rígida em inglês e espanhol `[72]`. **Sinal muito forte para leitores nativos de PT-BR** `[56]`.

### D6. Assinatura estilométrica, estatística e artefatos de chat

Fonte: `[33]` `[74]` `[73]` `[71]` `[43]`.

| # | Vício | Como se manifesta | Exemplo PT-BR | Antídoto | Camada |
| :-- | :---- | :---- | :---- | :---- | :-- |
| D6.1 | Baixa *burstiness* | frases de tamanho quase igual, cadência metronômica | 6 frases seguidas com 18–20 palavras † | alternar ≤8 e 25–35 palavras | L |
| D6.2 | Banda de colapso 15–22 | frases presas na faixa | "A ferramenta permite que a equipe organize o trabalho de forma mais eficiente." (17) † | quebrar em 2 ou fundir em 1 longa | L |
| D6.3 | Onda GPT-6: 8–20 palavras | frases rigidamente curtas + mais pontos e vírgulas | 5 frases de 11 palavras seguidas † | idem D6.1 | L |
| D6.4 | Densidade lexical inflada | vocabulário mais denso que o humano | 0,540 vs 0,485 em PT-BR | banda alvo 0,47–0,51 | L |
| D6.5 | Palavras mais raras (*Zipf* menor) | termo raro onde caberia comum | Zipf 3,51 (IA) vs 3,70 (humano) | substituir 1 termo raro por 1 comum a cada 50 palavras | L/A |
| D6.6 | MATTR alto | diversidade de tipos acima do alvo | +3% sobre o humano | informativo; não otimizar isolado | L |
| D6.7 | Excesso de pontos finais | mais sentenças, mais curtas | 108,2 vs 86,7 pontos/1k tokens (tradução) | fundir 2 frases a cada 5 | L |
| D6.8 | Achatamento temporal | pouca variação cognitivo-emocional | CV humano maior em **70–80%** das features (AUC 0,98) | injetar 1 pico e 1 vale de intensidade | A |
| D6.9 | Artefato de chat | resíduo de interface | "Espero que isso ajude!", "Ótima pergunta!", aviso de data de corte | remover 100% | L |
| D6.10 | Fecho de assistente | oferecimento de serviço | "Se precisar de mais alguma coisa, estou à disposição" † | cortar | L |

**Evidência**: StyGenAI (2026, PT-BR): ChatGPT-4o mais denso (**0,540 vs 0,485**), MATTR **+3%**, Zipf menor (**3,51 vs 3,70**), frases mais curtas; em tradução, **108,2 vs 86,7** pontos finais/1k tokens `[33]`. Estudo temporal (2026): humanos com CV maior em **70–80%** das features cognitivo-emocionais (AUC **0,98**) `[74]`. **Sinal forte em textos ≥200 palavras** `[73]`.

### 2.7 Sotaques por fornecedor (não trate "IA" como um bloco)

| Fornecedor / modelo | Assinatura declarada | Números | Nota |
| :---- | :---- | :---- | :---- |
| GPT vs. Claude (genérico) | separáveis por estilo de prosa | **AUC 0,96** em 18 features livres de conteúdo | `[71]` |
| Família Claude | mais travessões e dois-pontos | **5,41 vs 1,08** travessões/1.000 (*d* = −1,14); **1,76 vs 0,19** dois-pontos/1.000 | `[71]` |
| Família GPT | frases mais longas e uniformes, mais *hedging* e passiva | **19,4 vs 17,0** palavras; *burstiness* **0,27 vs 0,37** | `[71]` |
| GPT-4.1 | travessão muito acima do controle | **10,62/1.000** (3,3× o controle humano de 3,23/1.000) | `[61]` |
| Gemini 2.5 Pro | travessão perto do controle | **3,53/1.000** | `[61]` |
| Llama 3.1 / 3.3 | travessão zero | **0,00/1.000** | `[61]` |
| Claude Sonnet 4.6 (narrativa) | voz uniforme, escalada contida, epílogos recorrentes | qualitativo | `[25]` |
| GPT-5.4 (narrativa) | reduz travessões, mantém separabilidade narrativa | qualitativo | `[25]` |
| Gemini 3 Flash (narrativa) | privilegia descrição externa de personagens | qualitativo | `[25]` |
| DeepSeek V3.2 (narrativa) | descrições somáticas de emoção ("garganta apertada") | qualitativo | `[25]` |

**Regra**: uma regra de prompt calibrada para GPT pode ser falso positivo em Llama (travessão 0,00) e falso negativo em Claude. O linter deve ter **perfis por fornecedor** e o prompt deve declarar o modelo-alvo.

### 2.8 Deriva temporal (listas envelhecem)

| Período | O que mudou | Números | Nota |
| :---- | :---- | :---- | :---- |
| até 2025 | travessão tratado como tell universal | GPT-4.1 10,62/1.000 | `[61]` |
| set/2026 | Wikipédia rebaixa o travessão a "indicador histórico" | — | `[43]` |
| meados 2026+ (GPT-6) | menos clichês antigos; entram termos "moderados" (*clearer, dependable, practical, prioritize, quietly, steady*) | frases rigidamente curtas, **8–20** palavras, mais pontos e vírgulas | `[43]` |
| 2026 | marcadores coevoluem com detectores | listas de 2023 perdem recall | `[54]` |
| sempre | prosa literária clássica também usa travessão | **10,13/1.000** em *Huckleberry Finn* (700 mil palavras) | `[70]` |

**Consequência**: o travessão **não** é discriminador universal (Twain marca 10,13/1.000). É discriminador **de gênero e de registro**: em PT-BR comercial/cotidiano, o humano mediu 0 `[33]`.

---

## 3. Textura humana positiva (o que a IA não tem)

Remover vícios produz prosa estéril ("soulless writing") `[66]`. O material converge em **quatro adições indispensáveis** `[60]`:

| # | Propriedade | O que significa na prática | Exemplo concreto (contraste) |
| :-- | :---- | :---- | :---- |
| T1 | **Concretude verificável** | números, datas, nomes e unidades **fornecidos pelo usuário**, nunca inventados | IA: "grande crescimento no setor" → Humano: "4,2% em março, o pior mês desde 2022" |
| T2 | **Posição explícita ou ambivalência honesta** | assume tese, ou nomeia o conflito | IA: "há prós e contras" → Humano: "não vale a pena abaixo de 50 pedidos/mês; acima, vale" |
| T3 | **Assimetria deliberada de ritmo** | alterna frases **≤8** palavras com desenvolvimentos de **25–35** | "Deu errado. O time passou três semanas refazendo o pipeline de ingestão porque o fornecedor mudou o schema sem avisar, e ninguém tinha contrato que obrigasse a notificação prévia." |
| T4 | **Âncora de voz** | **2 a 3 parágrafos** de amostra autoral do usuário quando disponível | usar como referência de ritmo e léxico, não para copiar conteúdo |

**O que os dados dizem que falta (lado negativo da mesma moeda)**:

| Lacuna | Humano | IA | Nota |
| :---- | :---- | :---- | :---- |
| Soletra a tese/moral | 52% | **77%** | `[25]` |
| Alusões vagas | 50% | **72%** | `[25]` |
| Decil superior de originalidade narrativa | **24,7%** | 7,1% | `[25]` |
| Expressões numéricas concretas/100 palavras | **1,67** | 0,88 | `[42]` |
| Palavras por parágrafo | **115,1** | 71,0 | `[42]` |

**Síntese operacional**: texto humano tem **especificidade assimétrica**. Ele sabe mais sobre menos, admite o que não sabe, e o ritmo segue a ênfase (não a média). Texto de IA é **uniformemente competente**: cobre tudo, não se compromete, e cadencia igual.

---

## 4. Números, limiares e métricas para virar código

### 4.1 Tabela mestra (medido vs. alvo humano)

| Métrica | Humano | IA | Efeito | Fonte | Uso |
| :---- | :---- | :---- | :---- | :---- | :-- |
| Palavras/parágrafo | 115,1 | 71,0 | *d* = −0,907 | `[42]` | flag se média < 85 |
| Vírgulas/100 palavras | 4,62 | 6,48 | *d* = +0,602 | `[42]` | flag se > 5,5 |
| Expressões numéricas concretas/100 palavras | 1,67 | 0,88 | *d* = −0,389 | `[42]` | flag se < 1,2 |
| Comprimento médio de frase | 17,0 (Claude) / 19,4 (GPT) | — | — | `[71]` | banda de referência 15–22 |
| *Burstiness* (CV de comprimento) | 0,37 | 0,27 | — | `[71]` | flag se < 0,32 |
| Travessões/1.000 palavras | 3,23 (controle) / **0** (PT-BR) | 10,62 (GPT-4.1); 3,53 (Gemini); 5,41 (Claude) | *d* = −1,14 | `[61]` `[70]` `[71]` `[33]` | flag se > 1,0 em PT-BR comercial |
| Dois-pontos/1.000 | 0,19 (GPT) | 1,76 (Claude) | — | `[71]` | flag se > 1,0 |
| Pontos finais/1k tokens | 86,7 | 108,2 | — | `[33]` | flag se > 100 |
| Densidade lexical | 0,485 | 0,540 | — | `[33]` | banda 0,47–0,51 |
| MATTR (delta relativo) | 0 | +3% | — | `[33]` | informativo |
| Zipf | 3,70 | 3,51 | — | `[33]` | informativo |
| Banda de frases | — | 15–22 (GPT-6: 8–20) | — | `[33]` `[43]` | flag se > 40% na banda |
| Participiais/gerúndios | 1× | 2–5× (5,3× GPT-4o) | — | `[53]` | flag se > 1 por parágrafo |
| Nominalizações | 1× | 1,5–2× (2,1× GPT-4o) | — | `[53]` | flag se > 2/100 palavras |
| Objeto direto prototípico | linha de base | até 90% (+40%) | — | `[26]` | flag se > 80% |
| Profundidade sintática máxima | −1,88 (medRxiv) | −2,13 | — | `[54]` | informativo |
| Tese soletrada | 52% | 77% | +25 pp | `[25]` | auditoria semântica |
| Alusões vagas | 50% | 72% | +22 pp | `[25]` | auditoria semântica |
| Originalidade (decil superior) | 24,7% | 7,1% | 3,5× | `[25]` | avaliação cega |
| Distância ao centroide humano | — | 1,6× a distância IA↔IA | — | `[25]` | avaliação cega |
| Separação GPT vs. Claude | — | AUC 0,96 | — | `[71]` | perfil por fornecedor |
| Detector PT-BR (binário / 3 classes) | — | 98,18% / 97,7% | — | `[34]` | teto de referência |
| Autoavaliação de *slop* | — | precisão 0,16; recall 0,03 | — | `[24]` | **proíbe** autodetecção |
| Amostra mínima para métrica | — | ≥200 palavras | — | `[73]` | gate do linter |
| Cluster Tier 2 | — | ≥2/parágrafo | — | `[46]` | flag |
| Correção por trecho nativo | — | 3,9 pp de erro | — | `[17]` | tradução |
| Amostra PT-BR controlada | — | 1,2–2 mil palavras/condição | — | `[33]` | limite de generalização |
| Métricas de complexidade PT-BR | 200 (NILC-Metrix) | — | — | `[35]` | catálogo de features |
| Corpus de edição profissional | >8.000 edições (LAMP) | — | — | `[51]` | taxonomia |

### 4.2 Limiares propostos para o linter

> Todos derivados das linhas acima, mas **calibração local obrigatória** (a amostra PT-BR é pequena: 1,2–2 mil palavras/condição, um modelo `[33]`).

| ID | Regra determinística | Limiar inicial | Severidade |
| :-- | :---- | :---- | :-- |
| L01 | Travessão duplo por 1.000 palavras | > 1,0 = warn; > 3,0 = error | error em PT-BR comercial |
| L02 | Dois-pontos por 1.000 palavras | > 1,0 | warn |
| L03 | CV do comprimento de frase | < 0,32 | warn |
| L04 | % de frases entre 15 e 22 palavras | > 40% | warn |
| L05 | Média de palavras por parágrafo | < 85 | warn |
| L06 | Vírgulas por 100 palavras | > 5,5 | warn |
| L07 | Expressões numéricas concretas por 100 palavras | < 1,2 | warn |
| L08 | Densidade lexical (types/tokens, lema) | < 0,47 ou > 0,51 | info |
| L09 | Gerúndios/participiais por parágrafo | > 1 | error |
| L10 | Nominalizações por 100 palavras | > 2 | warn |
| L11 | Ocorrências de lista Tier 1 | ≥ 1 | error |
| L12 | Ocorrências de Tier 2 por parágrafo | ≥ 2 | error |
| L13 | Conectivos de muleta (`Vale ressaltar`, `Nesse sentido`, `Em suma`, `Diante do exposto`) | ≥ 1 | error |
| L14 | Moldes de paralelismo (`não se trata apenas de`, `não é só`, `não apenas`) | ≥ 1 | error |
| L15 | Trio de adjetivos (`X, Y e Z`) | ≥ 2 no texto | warn |
| L16 | `Title Case` em heading PT-BR | ≥ 1 | warn |
| L17 | Emoji em texto analítico | ≥ 1 | error |
| L18 | Artefato de chat (`Espero que isso ajude`, `Ótima pergunta`) | ≥ 1 | error |
| L19 | Fecho moralizante (`No fim`, `Em última análise`, `o que importa é`) | ≥ 1 | warn |
| L20 | Parágrafos com desvio-padrão de comprimento | < 25 palavras | info |
| L21 | Frases com mais de 45 palavras | > 10% | info (evitar o oposto) |
| L22 | Repetição do mesmo início de frase | 3 seguidas | warn |

### 4.3 Pseudocódigo do linter (esqueleto)

```python
def lint_ptbr(text, profile="gpt", register="R2"):
    if word_count(text) < 200:
        return Verdict(skip=True, reason="amostra < 200 palavras [73]")

    m = {
        "words": word_count(text),
        "sent_len": [len(s.split()) for s in split_sentences(text)],
        "paras": [len(p.split()) for p in split_paragraphs(text)],
        "commas": text.count(",") / word_count(text) * 100,
        "dashes": count_dashes(text) / word_count(text) * 1000,
        "colons": text.count(":") / word_count(text) * 1000,
        "numerics": count_concrete_numbers(text) / word_count(text) * 100,
        "lex_density": lexical_density(text),
        "gerunds": count_gerund_chains(text),
        "nominalizations": count_nominalizations(text) / word_count(text) * 100,
    }

    # perfil por fornecedor: limiares de travessão mudam (Llama 0,00 / Claude 5,41)
    dash_limit = {"gpt": 1.0, "claude": 2.0, "llama": 0.0}.get(profile, 1.0)

    checks = [
        ("L01", m["dashes"] > dash_limit, "error"),
        ("L03", cv(m["sent_len"]) < 0.32, "warn"),
        ("L04", share_in_band(m["sent_len"], 15, 22) > 0.40, "warn"),
        ("L05", mean(m["paras"]) < 85, "warn"),
        ("L06", m["commas"] > 5.5, "warn"),
        ("L07", m["numerics"] < 1.2, "warn"),
        ("L08", not (0.47 <= m["lex_density"] <= 0.51), "info"),
        ("L09", m["gerunds"] > 1, "error"),
        ("L10", m["nominalizations"] > 2, "warn"),
    ]
    # ... lexicon tiers (L11/L12), rhetoric (L13-L19), formatting (L16-L17)
    return Verdict(metrics=m, violations=dedupe(checks))
```

### 4.4 O que **não** usar como regra (armadilhas)

| Armadilha | Por quê |
| :---- | :---- |
| Travessão como tell universal | Twain mede 10,13/1.000 `[70]`; Llama mede 0,00 `[61]` |
| Lista de palavras congelada de 2023 | coevolução; GPT-6 já trocou o léxico `[43]` `[54]` |
| Pedir ao modelo para se autoavaliar | precisão 0,16 / recall 0,03 `[24]` |
| Otimizar densidade lexical isolada | MATTR +3% e Zipf 3,51 são **sintoma**, não alvo `[33]` |
| Rodar métrica em texto < 200 palavras | ruído `[73]` |
| "Humanizar" com reescrita por IA | cria segunda assinatura: entropia↓ + densidade↑ `[6]` |
| Feedback de detector como verdade | reformulação adversarial degrada detectores e cria artefatos forenses `[30]` |

---

## 5. Regras operacionais (system prompt + linter)

> Formato: `FAÇA X / NUNCA Y`. `[P]` = só prompt; `[L]` = só linter; `[P+L]` = ambos. 60 regras.

### Léxico (LX)

| ID | Regra | Camada |
| :-- | :---- | :-- |
| LX01 | NUNCA use o Tier 1 abstrato (`mergulhar`, `tapeçaria`, `crucial`, `meticuloso`, `imprescindível`, `inestimável`, `multifacetado`, `robusto`, `cenário em constante evolução`) nem, em registro comercial/casual, `testemunho`, `catalisador`, `desbloquear`, `intrincado`. | [L] |
| LX02 | NUNCA empilhe dois marcadores Tier 2 no mesmo parágrafo (`alavancar`, `potencializar`, `fomentar`, `holístico`, `abrangente`, `paradigma`). | [L] |
| LX03 | FAÇA: se a palavra pode ser apagada sem perda factual, apague; no máximo 1 adjetivo por substantivo, e só se ele for falseável. | [P] |
| LX04 | NUNCA use `papel crucial`, `mundo cada vez mais conectado`, `jornada`, `ecossistema` para descrever algo comum. | [L] |
| LX05 | FAÇA: substitua abstração por verbo + objeto concreto ("mergulhar no tema" → "ler os 40 laudos"). | [P] |
| LX06 | NUNCA trate listas de léxico como eternas: recalibre a cada versão de modelo (GPT-6: `clearer`, `dependable`, `practical`, `prioritize`, `quietly`, `steady`). | [P] |
| LX07 | FAÇA: mantenha densidade lexical na banda 0,47–0,51 (humano 0,485; IA 0,540). | [L] |
| LX08 | FAÇA: use o mesmo termo para o mesmo referente; NUNCA rotacione sinônimos para "variar". | [P+L] |

### Sintaxe (SX)

| ID | Regra | Camada |
| :-- | :---- | :-- |
| SX01 | NUNCA encadeie gerúndios decorativos ("destacando..., garantindo..., promovendo..."): máximo 1 por parágrafo. | [L] |
| SX02 | NUNCA use `Não se trata apenas de X, mas de Y` / `Não é só X, é Y`. | [L] |
| SX03 | NUNCA use trio de adjetivos coordenados; corte para 1. | [L] |
| SX04 | FAÇA: prefira `é/está/tem` a `atua como/serve como/destaca-se como/possui/encontra-se`. | [L] |
| SX05 | FAÇA: pelo menos 1 complemento oracional (que/para/porque) a cada 3 orações transitivas (IA satura objeto direto em até 90%). | [P+L] |
| SX06 | NUNCA use passiva sem agente para esconder responsabilidade; nomeie quem decidiu. | [P] |
| SX07 | FAÇA: pelo menos 1 subordinada encaixada por parágrafo (profundidade máxima cai −2,13 vs −1,88). | [P] |
| SX08 | NUNCA passe de 2 nominalizações por 100 palavras. | [L] |
| SX09 | NUNCA comece 3 frases seguidas com o mesmo conector ou a mesma estrutura. | [L] |
| SX10 | NUNCA deixe passar frase com mais de 45 palavras; quebre ou reescreva. | [L] |

### Retórica e fluxo (RT)

| ID | Regra | Camada |
| :-- | :---- | :-- |
| RT01 | NUNCA anuncie o que vai dizer ("Vou explicar três pontos"). Responda. | [P] |
| RT02 | NUNCA abra com concordância ou elogio ("Ótima pergunta!", "Com certeza!"). | [L] |
| RT03 | NUNCA use `Vale ressaltar que`, `Cabe destacar que`, `É importante notar`, `Nesse sentido`, `Diante do exposto`, `Em suma`. | [L] |
| RT04 | NUNCA invente espectro ("de startups locais a gigantes globais") sem escala real. | [P] |
| RT05 | NUNCA atribua a "especialistas dizem" sem nome, data e veículo. | [P] |
| RT06 | NUNCA faça pergunta retórica e responda na linha seguinte. | [L] |
| RT07 | NUNCA feche com frase dramática de uma linha ("E isso muda tudo."). | [L] |
| RT08 | NUNCA escreva seção "Desafios e perspectivas futuras" nem "Apesar dos desafios, o futuro é promissor". | [L] |
| RT09 | NUNCA soletre a moral (IA: 77% vs humano: 52%) nem repita a tese em abertura e fecho ao mesmo tempo: se a cena já mostra, não escreva "no fim, aprendi que...". | [P] |
| RT10 | NUNCA debata adversário imaginário ("Não estou dizendo que X, mas..."). | [L] |
| RT11 | NUNCA numere o que não precisa ("Cinco fatores", "O primeiro... O segundo..."). | [L] |
| RT12 | FAÇA: cada afirmação carrega consequência prática ou número; se não houver, corte. | [P] |
| RT13 | NUNCA use superlativo histórico (`marco`, `divisor de águas`, `sem precedentes`) sem data de comparação. | [P+L] |

### Formatação e pontuação (FM)

| ID | Regra | Camada |
| :-- | :---- | :-- |
| FM01 | NUNCA use travessão duplo (—) em texto comercial/casual PT-BR; alvo ≤1/1.000 (humano PT-BR: 0). | [L] |
| FM02 | NUNCA use negrito no início de cada bullet. | [L] |
| FM03 | NUNCA transforme em lista o que é prosa: lista só com 4+ itens paralelos e comparáveis. | [P] |
| FM04 | NUNCA use *Title Case* em título PT-BR; use caixa de frase. | [L] |
| FM05 | NUNCA use emoji em texto analítico. | [L] |
| FM06 | NUNCA empilhe fragmentos curtos para ênfase ("Sem fila. Sem burocracia."). | [L] |
| FM07 | NUNCA deixe parágrafos com tamanho quase idêntico; varie 40–180 palavras (média alvo ≥85). | [L] |
| FM08 | NUNCA use `;` entre orações simples nem dois-pontos mais de 1×/500 palavras. | [L] |

### Translationese (TR)

| ID | Regra | Camada |
| :-- | :---- | :-- |
| TR01 | NUNCA `endereçar um problema`; use `resolver`. | [L] |
| TR02 | NUNCA `no final do dia`; use `no fim das contas` ou `afinal`. | [L] |
| TR03 | NUNCA `isso é sobre X` sem sujeito; use `isso tem a ver com X`. | [L] |
| TR04 | NUNCA hipercorrija: `possuir` por `ter`, `encontrar-se` por `estar`, `o qual` por `que`, `porém` por `mas`. | [L] |
| TR05 | FAÇA: em R1/R2, use contração e marcador nativo (`pra`, `tá`, `a gente`, `né`); nunca zero em texto conversacional. | [P] |
| TR06 | NUNCA mantenha SVO em 3 frases seguidas; varie com adjunto inicial, clivagem ou topicalização. | [P+L] |
| TR07 | FAÇA: em texto traduzido, condicione com trechos em PT-BR nativo (reduz erro de calibração para 3,9 pp). | [P] |
| TR08 | NUNCA use `fazer sentido` mais de 1× por 500 palavras. | [L] |

### Estilometria e ritmo (ES)

| ID | Regra | Camada |
| :-- | :---- | :-- |
| ES01 | FAÇA: CV de comprimento de frase ≥0,32 (humano 0,37; IA 0,27). | [L] |
| ES02 | NUNCA deixe mais de 40% das frases na banda 15–22 palavras. | [L] |
| ES03 | FAÇA: alterne frases ≤8 palavras com desenvolvimentos de 25–35 palavras. | [P+L] |
| ES04 | NUNCA escreva parágrafo médio abaixo de 85 palavras (humano 115,1; IA 71,0). | [L] |
| ES05 | FAÇA: vírgulas entre 3,5 e 5,2 por 100 palavras (humano 4,62; IA 6,48). | [L] |
| ES06 | FAÇA: ≥1,2 expressões numéricas concretas por 100 palavras (humano 1,67; IA 0,88). | [L] |
| ES07 | NUNCA rode métricas em texto com menos de 200 palavras; marque `skip`. | [L] |

### Textura positiva (TX)

| ID | Regra | Camada |
| :-- | :---- | :-- |
| TX01 | FAÇA: ≥1 número, data, nome ou unidade verificável por parágrafo; NUNCA invente dado (se faltar, marque `[DADO]`) e NUNCA deixe o número virar enfeite: cada um sustenta a tese ou sai. | [P] |
| TX02 | FAÇA: assuma posição em 1 frase explícita, ou nomeie a ambivalência ("vale acima de X, não abaixo"). | [P] |
| TX03 | NUNCA escreva "depende" sem dizer de quê, com qual limiar e em qual direção. | [P] |
| TX04 | FAÇA: inclua 1 detalhe de atrito real (custo, exceção, o que deu errado) que só quem viveu saberia. | [P] |
| TX05 | FAÇA: use 2–3 parágrafos de amostra autoral do usuário como âncora de voz, quando existirem. | [P] |
| TX06 | FAÇA: inclua 1 inferência própria (não presente no pedido), marcada com hedge honesto. | [P] |

---

## 6. Riscos, contradições e lacunas (para o lead decidir)

| # | Item | Detalhe | Ação sugerida |
| :-- | :---- | :---- | :---- |
| R1 | **Notas desalinhadas na conversão** | O PDF isola marcadores em linhas próprias; alguns marcadores chegaram trocados. `[14]` (citado como suporte do "linter Python") aparece como `unknown_url` na lista. O preprint de Freeburg sobre travessão é atribuído a `[61]`, mas `[61]` é um blog sobre "signs of AI writing"; `[70]` e `[71]` batem com os dados de travessão. | Tratar `[14]`, `[61]` e `[66]`/`[60]` como **rastreabilidade incerta**; não citar em material publicado sem reconferir. |
| R2 | **Passiva: sinal ambíguo** | Reinhart (via `[53]`) diz passiva sem agente **~0,5×** no GPT-4o (IA usa menos); `[71]` diz GPT usa **mais** passiva que Claude. | Não usar passiva como regra isolada; usar como comparador **entre fornecedores**, não contra humano. |
| R3 | **Travessão não é universal** | Twain 10,13/1.000 `[70]`; Llama 0,00 `[61]`; humano PT-BR 0 `[33]`. | Regra só para PT-BR comercial/casual, com perfil por fornecedor. |
| R4 | **Base PT-BR é pequena** | 1,2–2 mil palavras/condição, um modelo (ChatGPT-4o) `[33]`; classificador com 98,18% mas sem decomposição de features `[34]`. | Limiares da §4.2 são **provisórios**; exigir calibração local. |
| R5 | **Edição por IA piora o rastro** | Texto humano editado ganha entropia↓ + densidade↑ `[6]`; reformulação adversarial cria artefatos forenses `[30]`. | O editor deve ser **cirúrgico e auditado**, nunca "reescreva para parecer humano". |
| R6 | **Autoavaliação é inútil** | 0,16 de precisão `[24]`; melhor humanizador 4,5/5 ainda é superficial `[2]`. | Inspetor separado, somente leitura, + linter determinístico. |
| R7 | **Contagem de "nove métricas" não é listada** | O material cita nove métricas superficiais `[42]` mas não enumera quais. | Se a skill precisar das nove, buscar no PDF `2026.emnlp-main.2177`. |
| R8 | **Geng & Trotta** | Citado como `[54]`, que é o artigo de drift de prosa científica (Hubarava & Ineichen). | Verificar autoria antes de publicar; provável nota duplicada. |

---

## 7. Referências com URL (as mais importantes para este recorte)

> Preservadas como o material as fornece. Acesso em: 11/12/2026.

**Núcleo científico (seções 1–2)**

1. `[18]` Measuring, Localizing, and Reducing the AI-Like Writing Style of LLMs — EMNLP 2026 — https://aclanthology.org/2026.emnlp-main.708.pdf
2. `[42]` (2026.emnlp-main.2177) — nove métricas superficiais + cinco sinais de fluxo — https://aclanthology.org/2026.emnlp-main.2177.pdf
3. `[25]` StoryScope: Investigating idiosyncrasies in AI fiction — https://jenna-russell.github.io/assets/pdf/storyscope.pdf
4. `[19]` Do LLMs write like humans? Variation in grammatical and stylistic patterns — PNAS 2025 — https://www.pnas.org/doi/10.1073/pnas.2422455122
5. `[26]` LREC 2026 (homogeneização sintática) — https://aclanthology.org/2026.lrec-1.836.pdf
6. `[54]` Accelerated Drift of Scientific Prose in the LLM Era — EMNLP 2026 — https://aclanthology.org/2026.emnlp-main.2237.pdf
7. `[17]` Verified Training-Free Post-Editing for LLM Translationese — WMT 2026 — https://www2.statmt.org/wmt26/pdf/2026.wmt-1.25.pdf
8. `[27]` AI Suggestions Homogenize Writing Toward Western Styles — CHI 2025 — https://arxiv.org/abs/2409.11360
9. `[24]` Measuring AI "Slop" in Text — https://arxiv.org/html/2509.19163v3
10. `[6]` EMNLP 2026 (segunda assinatura estilométrica após edição por IA) — https://aclanthology.org/2026.emnlp-main.1725.pdf
11. `[30]` AI detector degradation through adversarial reformulation (análise forense) — https://www.researchgate.net/publication/408362151_AI_detector_degradation_through_adversarial_reformulation_a_forensic_linguistic_analysis_of_humanized_AI-generated_texts
12. `[20]` A Long Way to Go: Investigating Length Correlations in RLHF — https://openreview.net/forum?id=G8LaO1P0xv
13. `[23]` DPO vs RLHF — https://kili-technology.com/blog/dpo-vs-rlhf
14. `[31]` Delving into LLM-assisted writing in biomedical publications — https://pmc.ncbi.nlm.nih.gov/articles/PMC12219543/

**PT-BR e estilometria**

15. `[33]` A Stylometric Study of LLM Generation and Translation (StyGenAI 2026) — https://aclanthology.org/2026.stygenai-1.5.pdf
16. `[34]` ENIAC 2025 (classificador PT-BR) — https://sol.sbc.org.br/index.php/eniac/article/download/38755/38528/
17. `[35]` NILC-Metrix — https://eprints.whiterose.ac.uk/id/eprint/182458/1/2201.03445v1.pdf
18. `[36]` Sociolinguística brasileira (SciELO) — https://www.scielo.br/j/ld/a/DV6yJCjDWsXq7ZsQKkKZZkm/?lang=pt
19. `[39]` Os 12 maiores vícios de linguagem de IA em 2026 — https://envox.com.br/marketing-de-conteudo/vicios-linguagem-ia-2026-exemplos-reais/
20. `[56]` Humanizar texto IA em português (HumanTone) — https://humantone.io/languages/portuguese/

**Travessão e sotaques**

21. `[71]` Every Model Has an Accent: GPT and Claude Are 96% Distinguishable by Prose Style Alone — https://www.researchgate.net/publication/407469089_Every_Model_Has_an_Accent_GPT_and_Claude_Are_96_Distinguishable_by_Prose_Style_Alone_-_and_the_Em-Dash_Is_a_Claude_Tell_Not_an_AI_Tell
22. `[70]` Is the Em Dash an AI Tell? We Measured Dash Density — https://slopdetector.org/blog/em-dash-ai-tell-data
23. `[43]` Wikipedia:Signs of AI writing — https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing
24. `[45]` Humanizer: The 25 Tells That Give Away AI Writing — https://scalr.sg/blog/humanizer-remove-ai-tells-from-writing/
25. `[47]` Tropes — AI Writing Pattern Directory — https://tropes.fyi/
26. `[50]` Can AI writing be salvaged? (CHI 2025, corpus LAMP) — https://www.researchgate.net/publication/384266387_Can_AI_writing_be_salvaged_Mitigating_Idiosyncrasies_and_Improving_Human-AI_Alignment_in_the_Writing_Process_through_Edits
27. `[51]` (alphaXiv) — https://www.alphaxiv.org/abs/2409.14509
28. `[53]` Signs of AI Writing: How to Tell if Text Is AI-Written — https://isthisaiwritten.com/blog/signs-of-ai-writing/
29. `[60]` Palavras Mais Comuns do ChatGPT — https://gowinston.ai/pt-br/most-common-chatgpt-words/
30. `[66]` Humanizer-zh — https://staging.cola.app/skills/humanizer-zh/
31. `[2]` Best Humanizer, Unslop & Anti-Slop Skills (2026): 41 Tested — https://agentskillshub.top/best/anti-slop/
32. `[5]` Wikipedia's Signs of AI Writing is a better guide than most AI detectors — https://dailycodesolutions.com/blog/the-best-guide-to-spotting-ai-writing-comes-from-wikipedia
33. `[72]` arXiv 2510.05136 (survey de translationese) — https://arxiv.org/pdf/2510.05136
34. `[74]` Temporal Flattening in LLM-Generated Text — https://arxiv.org/html/2604.12097v1
35. `[61]` Wikipedia's Signs of AI Writing: The Full List + Prompt — https://humanizeai.com/blog/wikipedias-signs-of-ai-writing-list-plus-a-prompt-you-can-turn-into-a-skill/
36. `[73]` LLM Output Detection and Humanization — https://multiple.chat/ai-detector-working-principles

---

## 8. O que este recorte entrega para a implementação

| Artefato | De onde sai | Estado |
| :---- | :---- | :---- |
| Lista de léxico em 3 tiers (PT-BR) | §D1, §LX | pronta para YAML |
| Regex de sintaxe (gerúndio, paralelismo, trio, cópula) | §D2, §SX | pronta para linter |
| Checklist retórico de 16 itens | §D3, §RT | pronta para subagent auditor |
| Contadores de formatação | §D4, §FM | pronta para linter |
| Lista de decalques PT-BR | §D5, §TR | pronta (ampliável) |
| Métricas + limiares | §4.1, §4.2 | provisórias, exigem calibração local |
| Regras de textura positiva | §3, §TX | pronta para prompt |
| Avisos de armadilha | §4.4, §6 | bloqueiam 7 erros de projeto |

**Próximo passo sugerido (fora deste recorte)**: as seções 3–6 do material tratam de registro R0–R3, controle de tamanho, arquitetura multi-agent e o protótipo do linter; este dossiê cobre apenas o "porquê" e o "o quê", não o "como orquestrar".
