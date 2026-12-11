# Tamanho, orçamento e edição cirúrgica

## Contrato de tamanho

| Modo | Faixa | Alvo | Banda ±10% | Tokens aprox. (1,55/pal.) |
| --- | --- | --- | --- | --- |
| short | 40–140 palavras | 90 | 81–99 | 62–217 |
| medium | 220–550 | 380 | 342–418 | 341–852 |
| long | 800–2.200 | 1.400 | 1.260–1.540 | 1.240–3.410 |

O alvo não é sugestão: é o eixo do julgamento. Texto 30% abaixo entrega menos
do que foi pedido; 30% acima é verbosidade. Se o pedido fixar faixa própria,
ela manda.

## Orçamento por seção

Antes de escrever, rateie o alvo entre as seções com pesos (tese 1,0, cada
argumento 1,0, fecho 0,5) e arredonde por maiores restos. `scripts/orcamento.py`
faz o rateio e verifica o desvio:

```bash
python scripts/orcamento.py --mode long --secoes 6
python scripts/orcamento.py --mode medium --secoes 4 --rascunho rascunho.md
```

Regras de execução:

1. `short` dispensa plano escrito: decida o alvo e escreva.
2. `medium` tem 1 bloco de plano: tese, 3–5 pontos, orçamento.
3. `long` exige orçamento por seção e um **claim ledger**: para cada seção,
   os fatos que ela precisa sustentar. Nenhuma seção resume a anterior.
4. No `long`, cada seção é escrita uma vez, com voz consistente; não reescreva
   a seção inteira depois.
5. Desvio >10% → ajuste antes de auditar. Depois de auditar, não infle.

## Vieses de extensão

O pós-treinamento empurra o modelo para respostas longas, simétricas e
"completas". Sinais típicos: preâmbulo antes de responder, três a cinco
parágrafos de ~70 palavras, explicação do óbvio, conclusão moralizante. O
antídoto é estrutural: alvo explícito, corte de preâmbulo e fecho no concreto.

## Modo long

- Divida em 8–18 parágrafos com sub-orçamentos.
- Cada seção tem um fato âncora próprio; não repita o mesmo dado.
- Mantenha a mesma voz do começo ao fim (uma pessoa, um humor, uma posição).
- Proibido: "como vimos", "conforme dito anteriormente", resumo de seção.
- O fecho retoma a cena ou o fato mais concreto, não a tese.

## Edição in-place

Só o editor escreve. As lentes leem e apontam. A edição é cirúrgica:

1. Ordenar achados por severidade.
2. Substituir apenas o trecho flagrado, com o menor delta possível.
3. Preservar 100% dos fatos âncora (números, valores, datas, nomes, siglas,
   URLs, citações).
4. Não introduzir clichê, moral ou informação nova.
5. Rodar o linter com `--baseline y0` para detectar deriva de entidades.
6. Teto de 1 ciclo (2 em falha crítica). Depois disso, entregue a melhor
   versão.

## Portão triplo

| Portão | O que verifica | Critério |
| --- | --- | --- |
| **G_surf** | métricas e tamanho | linter sem erro, desvio ≤10%, nenhuma métrica degradou mais que τ |
| **G_nli** | fidelidade semântica | cada fato de `y0` continua em `y1`; entidades 100% iguais |
| **G_final** | "o que ainda parece IA?" | nenhum achado `alta` aberto; nenhum clichê Tier 1 |

Qualquer portão reprova → **rollback do trecho**, não do texto inteiro. O
rollback preserva o que já estava bom.

## Por que não reescrever tudo

- Cada reescrita por IA deixa uma segunda assinatura estilométrica (entropia
  cai, densidade lexical sobe).
- Cadeia sequencial de revisões corrompe trechos corretos, ignora feedback e
  introduz erros novos; a quinta edição in-place supera a nona em loop
  multi-turno.
- Over-editing achata a prosa: o auditor pode votar `[manter]`, e isso é um
  resultado legítimo.

## Critérios de parada (numéricos)

| Critério | Valor |
| --- | --- |
| Turnos de planejamento | 1 |
| Passadas de redação | 1 (1 por seção no long) |
| Turnos por auditor | 2 |
| Achados por auditor | ≤12 |
| Condição para editar | ≥1 achado alta/média |
| Ciclos de edição | 1 (2 máximo) |
| Banda de palavras | ±10% |
| CV de frases | ≥0,48 (só com ≥8 frases; fora do short) |
| Burstiness | > −0,35 |
| Preservação de entidades | 100% |
| Portão final | 3 de 3; senão rollback |
