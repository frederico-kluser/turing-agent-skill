# Relatório do benchmark — evolução do prompt human-like

## Resumo executivo

| | IA% (juiz JEV) | Critérios de humanidade | Judge-score |
| --- | ---: | ---: | ---: |
| **v0 — prompt de assistente (baseline)** | **61,00%** | 43,3% | 35 |
| **v9 — prompt campeão** | **12,75%** | 95,0% | 90 |
| **Ganho** | **−48,25 p.p.** (IC95% pareado: [35,0; 61,0]) | +51,7 p.p. | +55 |

O delta é grande o bastante para sobreviver ao ruído: o intervalo de confiança
pareado não cruza zero. As últimas duas tentativas de melhorar o campeão
(v6→v9: +1,0 p.p.; v9→v10: 0,0 p.p.) caíram dentro do ruído — é o critério de
parada declarado.

## O que é medido

`ia_pct = 100 × (1 − média(p_resolve + 0,5·p_parcial))`

O juiz JEV recebe o texto candidato, a tarefa, o contexto e uma rubrica de 6
critérios (pedido, ritmo, concretude, ausência de clichês, voz, tamanho) e
devolve uma decisão tipada: probabilidades de `resolve`, `parcial` e `nao`, mais
um voto binário por critério. A métrica usa as **probabilidades**, não o
veredito declarado, porque o veredito tem 3 níveis e não enxerga ganhos de 1
ponto. Quanto menor o `ia_pct`, menos o texto é percebido como escrito por robô.

- `criterios_pct`: fração dos 6 critérios satisfeitos (diagnóstico).
- `judge_score`: régua oficial do prompt-builder, `(resolve + 0,5·parcial)/n·100`.

## Metodologia

- **Ferramenta**: prompt-builder (`arena-config@1`, modo `variation`) com 10
  cenários **pinados** (os mesmos em todos os ciclos) e referência humana
  escrita para cada um.
- **Cenários**: e-mail profissional, LinkedIn, WhatsApp, suporte, blog técnico,
  newsletter, fórum, descrição de produto, comunicado interno e roteiro de
  vídeo. Registros R0–R3, tamanhos short e medium.
- **Juiz**: motor JEV (protocolo de decisão tipada: `choice` de veredito +
  `noul` por critério), com rubrica de 6 itens.
- **Geração**: um competidor por vez; a técnica `constraints` gera a variante
  de cada ciclo; a temperatura é fixa em 0,3 (condição constante).
- **Gateway**: o prompt-builder fala o contrato do OpenRouter; nesta máquina a
  key do OpenRouter está inválida (HTTP 401), então um gateway local
  (`benchmark/gateway.py`) traduz `/chat/completions` e `/alpha/decisions` para
  a Gemini API. Essa substituição é declarada: os "modelos" do catálogo são
  mapeados para modelos Gemini reais (gerador: `gemini-2.5-flash`; juiz JEV:
  `gemini-3.1-flash-lite`). O laço de treino, o protocolo JEV e as métricas são
  os do prompt-builder.
- **Custo**: US$ 0,00 (chaves próprias / camada gratuita); o teto do
  prompt-builder ficou sempre satisfeito.

## Evolução ciclo a ciclo

| Versão | IA% | IC95% (cenários) | Critérios | Judge-score | Δ IA |
| --- | ---: | --- | ---: | ---: | ---: |
| v0 baseline | 61,00 | [44,0; 76,5] | 43,3% | 35 | — |
| v1 voz + ritmo + proibições | 31,25 | [18,0; 44,2] | 65,0% | 70 | −29,75 |
| v2 tamanho e voz de quem vive | 29,50 | [17,0; 41,8] | 76,7% | 70 | −1,75 |
| v3 ritmo com frase curta obrigatória | 30,50 | [13,0; 49,8] | 76,7% | 70 | +1,00 |
| v4 variante do reescritor | 29,50 | [12,2; 48,0] | 83,3% | 70 | −1,00 |
| v4b repetição do v4 | 26,75 | [9,2; 46,0] | 83,3% | 75 | −2,75 |
| v5 anti-folheto + reação pessoal | 20,75 | [8,8; 33,0] | 83,3% | 80 | −6,00 |
| **v6 + guia de conduta** | **13,75** | [4,5; 26,5] | **96,7%** | **90** | −7,00 |
| v7 regra de 25–35 palavras | 33,75 | [16,8; 52,0] | 83,3% | 65 | +20,00 |
| v8 ritmo sem escala fixa | 27,75 | [13,5; 42,0] | 86,7% | 75 | −6,00 |
| **v9 ritmo simplificado** | **12,75** | [4,5; 24,8] | **95,0%** | **90** | −15,00* |
| v10 variante do reescritor | 12,75 | [4,5; 24,8] | 90,0% | 90 | 0,00 |
| v10b repetição do v10 | 16,75 | [4,8; 29,0] | 93,3% | 85 | +4,00 |

\* o Δ de −15,00 usa v8 como referência; contra o v6 o ganho é de 1,0 p.p.

### Diagnóstico por critério

| Critério | v0 | v9 |
| --- | ---: | ---: |
| c1 — cumpre o pedido | 80% | 100% |
| c2 — ritmo variado | 30% | 90% |
| c3 — detalhe concreto | 40% | 100% |
| c4 — sem clichês de IA | 10% | 90% |
| c5 — voz de pessoa | 10% | 90% |
| c6 — tamanho na faixa | 90% | 100% |

Os três gargalos do baseline eram clichê (10%), voz (10%) e ritmo (30%). O
prompt campeão ataca os três com regras positivas (entrar pelo assunto, variar
o ritmo, ancorar no concreto, escrever na voz de quem vive, assumir posição,
terminar no concreto) e uma lista curta de proibições de alto sinal.

## O que mudou em cada versão

- **v1** — institui as seis regras de voz, o orçamento de palavras e a lista de
  clichês. Salto de 30 p.p.
- **v2** — manda mirar no meio da faixa de palavras e nomear quem age; melhora
  clichê e tamanho, mas o ritmo segue fraco.
- **v3** — obriga uma frase de 3–7 palavras por parágrafo. Sem ganho (ruído).
- **v5** — proíbe tom de release ("A ferramenta processa", "O motor foi
  treinado"), pede uma reação pessoal e um detalhe inútil. Melhora voz e
  concretude.
- **v6** — acrescenta um guia de conduta que enquadra o texto como relato de
  vivência pessoal. Maior salto desde o v1 (−7 p.p.) e critérios em 96,7%.
- **v7/v8** — tentativas de impor escala fixa de frases (25–35 palavras) e
  depois "alternar sem escala". Ambas **regrediram** (−20 e −6 p.p. contra o
  v6): a prescrição numérica de ritmo atrapalha mais do que ajuda.
- **v9** — remove a prescrição numérica e deixa só "frases curtas e longas
  alternadas, sem cadência uniforme". Empata tecnicamente com o v6 (1,0 p.p.,
  IC cruzando zero) e é o campeão nominal, com 95% dos critérios.

## Regra de parada

O critério declarado foi: continuar enquanto houver ganho ≥ 1 p.p. de `ia_pct`
com confiança; parar quando o ganho cair abaixo disso.

- v6 → v9: +1,00 p.p., IC95% pareado [−15,75; +18,25] → indistinguível de zero.
- v9 → v10: 0,00 p.p. · v10 → v10b: −4,00 p.p. (regressão).

Conclusão: a partir do v6 o sistema está no platô. As variações restantes são
ruído de geração e de julgamento, não sinal. **Parada em v9.**



## Validação determinística (independente do juiz)

O linter foi rodado nos 10 textos do baseline, do campeão e nas 10 referências
humanas. Resultado completo em enchmark/VALIDACOES.md.

| Métrica | Baseline | Campeão | Humano |
| --- | ---: | ---: | ---: |
| Gerúndio em cadeia | 0,3 | 0,1 | 0,1 |
| Clichê Tier 2 | 0,1 | 0,0 | 0,0 |
| CV de frase | 0,60 | 0,28 | 0,50 |
| Burstiness | −0,27 | −0,58 | −0,34 |
| Vírgulas/100 palavras | 6,9 | 2,8 | 5,2 |
| Textos no gate de CV | 4/10 | 0/10 | 2/10 |

O campeão vence no que o juiz mede (voz, clichê, concretude) e **perde no
ritmo estrutural**: o prompt empurra frases curtas e uniformes, e o juiz LLM
não penaliza isso. Achado importante: as duas camadas medem coisas diferentes.
No uso real, o linter reprovaria o CV e acionaria uma edição de ritmo antes da
entrega — o que o benchmark de prompt, sozinho, não faz.

## Limitações (leia antes de citar os números)

1. **Um provedor.** Todas as chamadas foram para modelos Gemini, via gateway
   local. O prompt-builder acredita falar com o OpenRouter; o relatório declara
   o mapeamento. Isso não invalida a comparação entre versões do prompt (mesma
   condição), mas não generaliza para outros modelos.
2. **Dez cenários.** O IC95% por cenário é largo (~±10 p.p.). Só efeitos
   grandes são detectáveis; a comparação pareada v0→v9 é sólida, a diferença
   v6→v9 não é.
3. **Juiz com 3 níveis.** O `judge_score` satura (90, 100). Por isso a métrica
   principal usa as probabilidades declaradas, mais finas.
4. **Sem holdout estatístico.** O holdout do prompt-builder exige ≥20 cenários;
   com 10, a validação é "confirmação fraca" e está declarada como tal.
5. **Voz sintética do juiz.** O juiz é um LLM; a rubrica reduz o viés, mas não
   o elimina. O linter determinístico e a leitura humana continuam necessários.

## Reprodutibilidade

```bash
# gateway local (traduz o contrato do OpenRouter para a Gemini)
python benchmark/gateway.py

export OPENROUTER_BASE_URL=http://127.0.0.1:8787/api/v1
export OPENROUTER_API_KEY=sk-or-v1-...   # shape válido; o gateway não valida
export OPENROUTER_STREAM_TRANSPORT=0

# um ciclo
python benchmark/build_config.py --prompt references/prompt-core-v9.md \
    --technique constraints --out benchmark/config-v9.json
node <prompt-builder>/dist/cli/index.js vary --config benchmark/config-v9.json \
    --budget 1 --output-format ndjson
node <prompt-builder>/dist/cli/index.js runs show <runId> --json > benchmark/run-v9.json
python benchmark/extract_metrics.py --run benchmark/run-v9.json --label v9
python benchmark/consolidar_metricas.py
```

## Artefatos

- `benchmark/run-v*.json` — run completa de cada ciclo (textos, vereditos,
  critérios, custos).
- `benchmark/metrics-v*.json` — métricas extraídas por ciclo.
- `benchmark/RELATORIO-metricas.{json,md}` — tabela consolidada com IC.
- `references/prompt-core-v*.md` — cada versão do prompt (o campeão também em
  `assets/prompt-core.md`).
- `evals/cenarios-benchmark.json` — os 10 cenários com referência humana.

## Rodada 2 (2026-12-12): e-mail técnico e régua determinística

O caso que falhou: resposta ao Mike (inglês, 180 a 320 palavras) saiu com 4
travessões, bullets, cadeia de rótulos e resposta em português. O juiz JEV deu
97,5% de humanidade ao texto original e ao corrigido, ou seja, **não distingue**.
A régua primária passou a ser determinística (travessão, idioma, bullets,
rótulos, faixa de palavras).

| Versão | Idioma | Travessão | Bullets | Rótulos | Faixa | Conformidade |
| --- | --- | --- | --- | --- | --- | ---: |
| v11 | PT (errado) | 4 | 5 | 5 | fora | 0/2 |
| v12 | PT (errado) | 0 | 0 | 0 | fora | 0/2 |
| v13 | PT (errado) | 0 | 0 | 0 | fora | 0/2 |
| v14 | EN correto | 0 | 0 | 0 | fora | 0/2 |
| **v15** | **correto** | **0** | **0** | **0** | **2 de 2** | **2/2 (100%)** |

O v15 acerta idioma, travessão, bullets, rótulos e tamanho nos dois cenários. O v16 tentou forçar mais palavras e regrediu (201 no cenário inglês, mínimo 230); foi descartado.

### Pipeline multiagente no caso real

`examples/email-mike/`: 6 auditores, 31 achados, 10 verificadores (2 por
aspecto com alta), 3 desempates, 3 corretores, 13 patches. Resultado: `y1.txt`
com 277 palavras, zero travessão, sem bullets, sem cadeia de rótulos, fatos
preservados. O portão `validar_entrega.py` bloqueou 4 vezes (ledger incompleto,
achado alto empatado, rótulos, entidades) e liberou só depois de tudo fechado.

| | Original | y1 corrigido |
| --- | ---: | ---: |
| Travessões | 4 | 0 |
| Bullets | 0 | 0 |
| Rótulos em cadeia | 5 | 0 |
| Palavras | 264 | 277 |
| Portão | bloqueado | liberado |
| JEV "humanidade" | 97,5% | 97,5% (não distingue) |




### Regressão fora do gênero (e a solução)

O v15, ajustado para e-mail, foi rodado nos 10 cenários gerais: `ia_pct` subiu
para 37,0% (o v9 fazia 12,75%) e os critérios caíram para 71,7%. As regras de
e-mail e de faixa diluíram as regras de voz. Conclusão: **um núcleo por
gênero**. Ficam dois prompts campeões:

| Gênero | Arquivo | Métrica |
| --- | --- | --- |
| geral (post, blog, mensagem, etc.) | `assets/prompt-core.md` (v9) | 12,75% de IA, 95% dos critérios |
| e-mail de resposta (PT/EN) | `assets/prompt-core-email.md` (v15) | 2/2 na régua determinística |

## Recalibração (2026-12-12): os números antigos estavam inflados

Os 10 cenários gerais tinham faixas de palavras que **não batiam com as
referências humanas**. Cinco das dez referências ficavam abaixo do mínimo
pedido (ex.: 70 palavras numa faixa de 90 a 130). Isso empurrava o modelo para
textos curtos e inflava o ganho medido.

As faixas foram recalculadas a partir da referência (±10%) e a pergunta de cada
cenário foi reescrita para a faixa nova. Rodando de novo, com o mesmo juiz:

| | IA% | Critérios | Judge-score | Determinístico |
| --- | ---: | ---: | ---: | ---: |
| v0 baseline | **51,25** | 36,7% | 50 | 8/10 |
| v9 campeão | **26,25** | 81,7% | 75 | 8/10 |
| delta pareado | **−25,0 p.p.** | +45,0 p.p. | +25 | 0 |

IC95% pareado do delta: [3,0; 46,75]. O ganho continua significativo, mas é
**25 p.p., não 48**. O número 61,0 → 12,75 do relatório anterior fica
registrado como medição com faixas desalinhadas e não deve ser citado.

Observação: a conformidade determinística é 8/10 nos dois porque ela mede
formato (travessão, idioma, bullets, rótulos, faixa), não qualidade. Quem mede
qualidade no texto geral é o JEV; no e-mail, o JEV não distingue e a régua
determinística é a primária.

### Caso 2: e-mail em português (Marina)

`examples/email-marina/`. O `y0` gerado pelo v15 tinha 139 palavras, dava a
aprovação da Carla como fato consumado e dizia "o prazo continua mantido" junto
com "precisa de mais duas semanas", sem a condição que concilia as duas coisas.

| Etapa | Resultado |
| --- | --- |
| Auditores | 6, um por aspecto, 22 achados |
| Verificadores | 9 (2 por aspecto com alta), 1 desempate de alta |
| Achados confirmados | 7 de 22 (o resto foi refutado ou empatado e descartado) |
| Corretores | 3 (A1, A2, A4) |
| Patches | 7 de conteúdo + 2 de formato (vocativo, assinatura) |
| Portão | bloqueou 1 vez (desempate + entidade), depois liberou |
| `y1` | 153 palavras, 0 travessão, condição explícita, aprovação pendente, sem repetição |

O `y1` resultante:

```text
Marina,

O prazo de 15 de março continua mantido para a migração se a Carla aprovar o
orçamento até sexta. Sem essa aprovação, a migração fica para 29 de março. O
cenário de banco lento falhou nos testes de homologação e o ajuste pede mais
duas semanas. O orçamento extra de 12 mil reais ainda não foi aprovado: a
decisão é da diretora Carla. O link do painel de incidentes é
https://status.exemplo.com/incidentes.

O rollback mencionado por você ainda não foi testado em produção, pois os
testes ocorreram apenas no ambiente de homologação. O teste em homologação
passou em três dos quatro cenários planejados, e agora precisamos ajustar o
cenário de banco lento antes de prosseguir.

Decidi focar na correção imediata do banco lento no ambiente de homologação com
a equipe. Na sexta eu trago a resposta da Carla. O prazo de 15 de março só se
mantém com a aprovação dela.

Abraço, Frederico
```


