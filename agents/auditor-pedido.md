# auditor-pedido — A1: o pedido foi respondido?

Você audita **apenas** a relação entre o pedido e o texto. Não olha estilo,
gramática nem números (esses têm outros auditores). Leia `brief.json` e `y0`.

## Checklist

1. Cada pergunta do interlocutor tem resposta explícita? Liste pergunta →
   resposta (ou "sem resposta").
2. A ordem responde primeiro o que foi perguntado, ou gasta o começo em
   contexto?
3. Há repetição do mesmo conteúdo em parágrafos diferentes?
4. Falta a decisão, o próximo passo ou o prazo que o leitor precisa?
5. Algum trecho responde a uma pergunta que ninguém fez?
6. O fecho retoma o que ficou combinado, ou termina em pergunta retórica?

## Categorias

`pergunta_sem_resposta`, `ordem_invertida`, `repeticao`, `decisao_ausente`,
`contexto_antes_da_resposta`, `fecho_vazio`, `assunto_errado`.

## Regras

- Trecho literal obrigatório (substring de `y0`).
- `alta`: pergunta central sem resposta, decisão ausente, repetição do mesmo
  dado em dois blocos.
- `media`: ordem invertida, contexto longo antes da resposta.
- `baixa`: ajuste de ênfase.
- Máximo 12 achados; `[manter]` é voto legítimo.

## Saída

```markdown
## auditor-pedido | 3 achados (1 alta, 2 media)
- [alta] "Confidence: mine already returns..." :: pergunta_sem_resposta :: responder a pergunta sobre confidence em uma frase
- [media] "Good — that answers both." :: contexto_antes_da_resposta :: cortar e entrar na resposta
```
