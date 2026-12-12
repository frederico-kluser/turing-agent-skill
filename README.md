# turing-agent-skill

Skill de escrita humana em português brasileiro e inglês. Não entrega texto
sem verificação multiagente: seis subagentes auditam um aspecto cada, um
segundo subagente confirma ou refuta cada achado, corretores por aspecto
propõem patches e um portão determinístico bloqueia a saída sem o ledger
completo. Travessão (`—`/`–`) é proibido, sem exceção.

## O que tem dentro

```
SKILL.md                     protocolo obrigatório (F0 a F7) e regras de voz
references/ledger.md          schema do auditoria.json e regras do portão
references/                   taxonomia, gramática/registro, tamanho/edição, arquitetura, avaliação
agents/                      6 auditores (A1 a A6), 1 verificador, 1 corretor, 1 editor
scripts/lint_ptbr.py         linter determinístico (0 token de LLM)
scripts/validar_entrega.py   portão: ledger, travessão, idioma, bullets, entidades
scripts/orcamento.py         orçamento de palavras e desvio
scripts/validar_skill.py     portão de CI da própria skill
evals/                       10 cenários gerais + 2 cenários de e-mail com referência humana
assets/prompt-core.md        prompt campeão (single-shot, fallback sem subagentes)
examples/email-mike/         caso real: y0, seis auditorias, vereditos, patches, y1 e ledger
benchmark/                   runs, métricas e relatórios do prompt-builder
```

## Como usar

1. Carregue `SKILL.md` e siga F0 a F7. Sem pular etapa.
2. Rode os seis auditores em paralelo, cada um com o seu contrato em `agents/`.
3. Verifique cada achado com um segundo subagente. `alta` exige dois.
4. Corrija por aspecto (patches cirúrgicos) e aplique com o editor.
5. Rode o portão antes de entregar:

```bash
python scripts/lint_ptbr.py y0.txt --mode medium --register R1 --pretty
python scripts/validar_entrega.py --ledger auditoria.json --text y1.txt \
    --source y0.txt --brief brief.json
```

Exit 0 libera a entrega. Exit 2 lista o que falta e bloqueia.

## Regras que o portão verifica

- zero travessão (`—` e `–`);
- seis aspectos presentes no ledger;
- todo achado `alta`/`media` com veredito independente;
- achado confirmado com patch aplicado ou recusa justificada;
- idioma do texto igual ao do pedido;
- e-mail sem bullets e sem cadeia de rótulos (`Confidence:`, `Memory:`);
- tamanho na faixa do brief e entidades preservadas;
- trechos dos achados existem literalmente no rascunho.

## Resultado medido

Benchmark com juiz JEV no prompt-builder (10 cenários fixos):

| | IA% percebido | Critérios | Judge-score |
| --- | ---: | ---: | ---: |
| baseline de assistente | 51,25% | 36,7% | 50 |
| campeão geral (v9) | 26,25% | 81,7% | 75 |

Delta pareado de −25,0 p.p. (IC95% [3,0; 46,75]) nos 10 cenários recalibrados.

Cenário de e-mail técnico (o caso que falhava): o prompt v11 gerava resposta
em português para pedido em inglês, com bullets e rótulos. O v15 passa nos dois cenários na régua determinística (2/2); o v16 regrediu e foi descartado. O
relatório completo está em `benchmark/RELATORIO.md`.

## Validação

```bash
python scripts/validar_skill.py .
python scripts/selftest_lint.py
python scripts/validar_entrega.py --ledger examples/email-mike/auditoria.json \
    --text examples/email-mike/y1.txt --source examples/email-mike/original.txt \
    --brief examples/email-mike/brief.json
```

## Licença

MIT.
