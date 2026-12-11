# turing-agent-skill

Skill de escrita human-like em português brasileiro: gera, audita e revisa
textos para que soem escritos por uma pessoa — e mede o resultado com um juiz
JEV e um linter determinístico.

## O que tem dentro

```
SKILL.md                     orquestrador (o que carregar e quando)
references/                  taxonomia, gramática/registro, tamanho/edição, arquitetura, avaliação
agents/                      3 lentes read-only + 1 editor cirúrgico
scripts/lint_ptbr.py         linter determinístico (0 token de LLM)
scripts/orcamento.py         orçamento de palavras e verificação de desvio
scripts/validar_skill.py     portão de CI da própria skill
evals/cenarios-benchmark.json  10 cenários com referência humana e rubrica
assets/prompt-core.md        prompt campeão para uso sem subagentes
benchmark/                   runs, métricas e relatório da evolução do prompt
```

## Como usar

1. Carregue `SKILL.md`.
2. Resolva `length` (`short`/`medium`/`long`) e `register` (`R0`–`R3`).
3. Siga o laço P0–P8: planejar, escrever, lintar, auditar com três lentes,
   editar só os trechos flagrados, passar o portão triplo.
4. Rode o linter antes de entregar:

```bash
python scripts/lint_ptbr.py texto.txt --mode medium --register R1 --pretty
python scripts/lint_ptbr.py y1.txt --gate --baseline y0.txt --mode medium
```

Sem subagentes? Rode as três lentes em sequência no mesmo contexto. Sem NLI?
O portão cai para conferência de entidades. A entrega nunca é bloqueada por
falta de infraestrutura.

## Resultado medido

O prompt foi evoluído em 10 ciclos no prompt-builder, com juiz JEV e 10
cenários fixos:

| | IA% percebido | Critérios | Judge-score |
| --- | ---: | ---: | ---: |
| baseline | 61,0% | 43,3% | 35 |
| campeão | 12,75% | 95,0% | 90 |

Delta pareado de −48,25 p.p. (IC95% [35,0; 61,0]). Metodologia, limitações e
todos os ciclos em [`benchmark/RELATORIO.md`](benchmark/RELATORIO.md).

## Validação

```bash
python scripts/validar_skill.py .
python research/selftest.py
```

## Licença

MIT.
