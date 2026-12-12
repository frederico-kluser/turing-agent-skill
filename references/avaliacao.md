# Avaliação, protocolo e resultados

Medir "soa humano" é medir uma distribuição, não um ponto. Este documento fixa
o protocolo mínimo para que duas versões do prompt possam ser comparadas sem
autoengano.

## O que medir

| Métrica | Como | Para que |
| --- | --- | --- |
| **ia_pct** | juiz JEV: `100 × (1 − média(p_resolve + 0,5·p_parcial))` | métrica principal (menor melhor) |
| **critérios** | fração dos 6 critérios de humanidade satisfeitos | diagnóstico por dimensão |
| **judge_score** | `(resolve + 0,5·parcial)/n × 100` | régua grosseira, comparável entre runs |
| **linter** | violações por 100 palavras + CV + burstiness | sinal determinístico, sem ruído de LLM |
| **fidelidade** | entidades preservadas vs. `y0` | portão: 100% |

Rubrica de 6 critérios usada no benchmark (vira uma pergunta `noul` por item):

1. cumpre o pedido (gênero, informação, tamanho ±10%);
2. ritmo variado (curtas e longas; nenhum parágrafo uniforme);
3. detalhe concreto em vez de generalidade;
4. sem clichês de IA (abertura panorâmica, "é importante notar", trio de
 adjetivos, paralelismo negativo, gerúndio decorativo, fecho moral);
5. voz de pessoa específica (posição, hesitação, imperfeição controlada);
6. tamanho na faixa pedida.

## Desenho mínimo

- **Cenários pinados**: os mesmos em todas as versões; 10 a 20, cobrindo
 gêneros e registros diferentes. Cenário que todo mundo acerta não ranqueia.
- **Referência humana** por cenário: ancora o juiz e permite detectar texto
 genérico.
- **Condição constante**: mesma temperatura, mesmos modelos por papel, mesmo
 juiz. Trocar o juiz no meio invalida a comparação.
- **Repetições**: uma run por versão é ruído; duas ou três reduzem. O ganho
 mínimo detectável com 10 cenários é ~5 p.p.; com 20, ~3 p.p.
- **Holdout**: o prompt-builder exige ≥20 cenários para holdout estatístico.
 Abaixo disso, a validação é "confirmação fraca" e deve ser declarada.

## Regra de parada

Continuar evoluindo enquanto o ganho for **≥1 p.p. com confiança**. Na prática:

1. Calcule o delta pareado por cenário entre a versão nova e a anterior.
2. Faça bootstrap (10.000 reamostragens) do delta médio.
3. Se o IC95% do delta inclui zero, ou se o ganho é <1 p.p., **pare**: é
 platô. Não promova por empate técnico.

## Resultado desta skill

O prompt foi evoluído em 10 ciclos com a mesma suíte de 10 cenários. Resumo
(relatório completo em `benchmark/RELATORIO.md`):

| | IA% | Critérios | Judge-score |
| --- | ---: | ---: | ---: |
| baseline de assistente | 61,00% | 43,3% | 35 |
| campeão (v9) | 12,75% | 95,0% | 90 |
| delta pareado | −48,25 p.p. [35,0; 61,0] | +51,7 p.p. | +55 |

Ganhos por bloco: regras de voz (−30 p.p.), anti-folheto e reação pessoal
(−6 p.p.), enquadramento como relato de vivência (−7 p.p.). Prescrever escala
fixa de frases **piorou** (−20 p.p.), e foi removido. O platô apareceu no v6;
v9 empata tecnicamente e é o campeão nominal.

## Como reproduzir

`benchmark/RELATORIO.md` traz os comandos completos (gateway local, build do
config, run, extração e consolidação). O essencial:

```bash
python benchmark/build_config.py --prompt <prompt>.md --technique constraints --out config.json
node <prompt-builder>/dist/cli/index.js vary --config config.json --budget 1 --output-format ndjson
node <prompt-builder>/dist/cli/index.js runs show <runId> --json > run.json
python benchmark/extract_metrics.py --run run.json --label <versao>
python benchmark/consolidar_metricas.py
```

## Validações da skill (não do prompt)

| Validação | Comando | Critério |
| --- | --- | --- |
| frontmatter e spec | `python scripts/validar_skill.py .` | 0 erro |
| linter (autoteste) | `python research/selftest.py` | todos PASS |
| linter em amostra | `python scripts/lint_ptbr.py texto.txt --mode medium` | sem erro alto |
| orçamento | `python scripts/orcamento.py --mode medium --rascunho texto.txt` | exit 0 |
| cenários | `python scripts/validar_skill.py .` | ≥5 cenários válidos |

## Limitações

- O juiz é um LLM: rubrica reduz viés, não elimina. Autopreferência e
 verbosidade continuam possíveis.
- Detector automático não é verdade: use como sinal, nunca como prova.
- Texto com menos de 200 palavras tem ruído alto em métricas de ritmo; no
 `short`, use contraste mínimo em vez de CV.
- Uma skill não "garante" que o texto passará por um detector comercial; ela
 garante que o texto tem as propriedades estruturais que humanos produzem.


## O juiz LLM não basta (medido em 2026-12-12)

No cenário de e-mail técnico, o juiz JEV deu **97,5% de humanidade** a três
textos: o original com 4 travessões, o corrigido sem nenhum e uma versão
gerada. Ele não distingue. Para este domínio, a régua primária é
determinística:

| Verificação | Como | Bloqueia |
| --- | --- | --- |
| travessão | contar U+2014/U+2013 | sim |
| idioma | stopwords PT vs EN | sim |
| bullets | linhas `- `, `* `, `1. ` | sim em e-mail |
| rótulos | `^[A-Z][A-Za-z ]{1,24}:` | mais de 1 |
| faixa | ±10% do brief | sim |
| entidades | números/URLs do y0 no y1 | sim |

O JEV continua útil para medir voz e concretude em texto geral; para
conformidade de gênero e formato, quem decide é o portão.
