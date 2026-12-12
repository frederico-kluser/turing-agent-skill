# Validações da skill e do benchmark

Tudo abaixo foi executado nesta máquina em 2026-12-11. Os comandos são
reprodutíveis a partir da raiz da skill.

## 1. Especificação da skill

```bash
python scripts/validar_skill.py .
```

```
skill: turing-agent-skill
  corpo: 143 linhas, ~1934 tokens
  erros: 0 · avisos: 0
RESULTADO: APROVADO
```

Cobre: frontmatter portável (6 campos), `name` igual ao diretório, `description`
com 587 chars, corpo dentro de 500 linhas / 5.000 tokens, links internos
válidos, referências a 1 nível, unicode invisível (Tags/bidi/zero-width),
placeholders, JSON dos cenários e compilação dos scripts.

## 2. Linter determinístico

```bash
python scripts/selftest_lint.py
```

```
RESULTADO: TODOS OS TESTES PASSARAM
```

18 asserções que provam a aritmética das métricas (CV, burstiness de
Goh-Barabási, contagens por 100 palavras, normalização de pontuação) contra a
tabela do material de origem.

Portão de hook:

```bash
python scripts/lint_ptbr.py texto.txt --gate --baseline y0.txt --mode medium
# exit 0 = passa; exit 2 = reprova e devolve o diagnóstico
```

## 3. Linter nos textos do benchmark (baseline × campeão × humano)

Média por cenário (10 cenários; `--loose` para não penalizar a faixa de
palavras específica de cada cenário):

| Métrica | Baseline (v0) | Campeão (v9) | Referência humana |
| --- | ---: | ---: | ---: |
| Clichês Tier 1 | 0,0 | 0,0 | 0,0 |
| Clichês Tier 2 | 0,1 | 0,0 | 0,0 |
| Artefatos de chat | 0,0 | 0,0 | 0,0 |
| Paralelismo negativo | 0,0 | 0,0 | 0,0 |
| Staging | 0,0 | 0,0 | 0,0 |
| Gerúndio em cadeia | 0,3 | 0,1 | 0,1 |
| **CV de frase** | 0,60 | **0,28** | **0,50** |
| **Burstiness** | −0,27 | −0,58 | −0,34 |
| Vírgulas/100 palavras | 6,9 | 2,8 | 5,2 |
| Travessões | 0,2 | 0,0 | 0,8 |
| Textos no gate de CV (≥0,48) | 4/10 | **0/10** | 2/10 |

Leitura honesta:

- O campeão **elimina** gerúndio, clichê Tier 2 e artefatos de chat — o que o
  baseline ainda tinha.
- O campeão **piora o ritmo estrutural**: CV 0,28 contra 0,50 do humano e 0,60
  do baseline. O prompt empurra frases curtas e uniformes ("staccato"), e o
  juiz LLM não penaliza isso — pelo contrário, dá 90/100.
- A referência humana tem vírgulas em 5,2/100 palavras e travessões 0,8; o
  campeão tem 2,8 e 0,0. O pêndulo passou do outro lado.

Consequência de projeto: **o juiz LLM não substitui o linter**. A skill usa os
dois: o juiz mede percepção (voz, clichê, concretude) e o linter mede estrutura
(CV, burstiness, densidade de vírgula). É exatamente por isso que o laço P3–P7
existe: no uso real, o linter reprovaria o CV e acionaria uma edição de ritmo.

## 4. Benchmark JEV (10 cenários fixos)

```bash
python benchmark/consolidar_metricas.py
```

| Versão | IA% | IC95% | Critérios | Judge-score |
| --- | ---: | --- | ---: | ---: |
| v0 baseline | 61,00 | [44,0; 76,5] | 43,3% | 35 |
| v9 campeão | 12,75 | [4,5; 24,8] | 95,0% | 90 |

Delta pareado (bootstrap, 20.000 reamostragens): **−48,25 p.p. [−61,0; −35,0]**.

## 5. Repetibilidade

Duas execuções do mesmo prompt, mesma configuração:

| Prompt | Run A | Run B |
| --- | ---: | ---: |
| v4 (variante v3) | 29,50 | 26,75 |
| v6 (= variante v5) | 13,75 | 13,75 |
| v10 (= variante v9) | 12,75 | 16,75 |

O ruído entre execuções idênticas varia de 0 a 4 p.p. (um caso isolado de
8 p.p. no ciclo 9). Por isso: (a) a temperatura foi fixada em 0,3; (b) a
comparação usa bootstrap pareado; (c) ganhos abaixo de 1 p.p. são tratados
como platô.

## 6. Validação de orçamento

```bash
python scripts/orcamento.py --mode medium --secoes 4 --rascunho texto.txt
```

- Rateio por maiores restos, piso de 1 palavra por seção, total exato.
- `PASS` dentro de ±10%; `MICRO` até 25%; `REESCRITA` acima; exit 2 fora da
  banda.

## 7. Limites conhecidos

- Um provedor de modelo (Gemini via gateway local); a comparação entre versões
  é válida, a generalização para outros modelos não é afirmada.
- 10 cenários: IC largo; só efeitos grandes são conclusivos.
- O juiz LLM tem viés de estilo (prefere frases curtas) e não mede burstiness.
- Sem holdout estatístico (o prompt-builder exige ≥20 cenários).


## 8. Caso PT: e-mail da Marina (2026-12-12)

- 6 auditores, 22 achados; 9 verificadores; 1 desempate de alta; 3 corretores;
  7 patches de conteúdo e 2 de formato.
- Portão bloqueou uma vez (alta empatada + entidade do brief na grafia errada)
  e liberou depois: `153 palavras · travessões: 0`.
- O linter PT-BR no `y1` só aponta `SIZE_OUT_OF_BAND` porque a banda genérica
  do modo `short` é 90 palavras; a faixa do cenário é 120-190.
