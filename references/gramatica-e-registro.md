# Gramática natural, registro e ortografia em PT-BR

O objetivo não é escrever "errado de propósito": é escrever na norma culta real
do gênero, sem hipercorreção e sem o tom de relatório. Há duas normas em jogo —
a prescritiva (gramática tradicional) e a culta real (o que pessoas escolarizadas
escrevem de fato). A segunda admite traços que a primeira condena, e é ela que
soa humana.

## Escolha do registro

```
canal é chat/mensagem rápida?           → R3
canal é rede social/fórum/e-mail próximo? → R2
canal é blog/newsletter/e-mail de trabalho? → R1 (default)
canal é relatório/norma/acadêmico?      → R0
```

## Matriz R0–R3

| Dimensão | R0 formal | R1 profissional | R2 digital fluido | R3 chat |
| --- | --- | --- | --- | --- |
| Frase média | 22–30 palavras | 15–20 | 12–18 | 6–14 |
| CV mínimo | 0,45 | 0,48 | 0,48 | desligado (<8 frases) |
| Vírgulas/100 palavras | 4–7 | 2,5–4,5 | 2–4 | 1–3 |
| Transições formulaicas | ≤1,0/100 | 0–0,5/100 | 0 | 0 |
| Travessão duplo | 0 | ≤1 no texto | ≤1 | 0 |
| Contrações | nenhuma | ≤1/500 palavras | 1–3/300 palavras | 3–8/100 palavras |
| Gíria | 0 | 0–1 coloquialismo | ≤2/300 | ≤3/100 |
| Emoji | 0 | 0 em análise | ≤1/100 | ≤2/bloco |
| Parágrafo | 60–120 palavras | 40–90 | 15–40 | 10–35 |
| Ponto final | sempre | sempre | opcional no último bloco | omitir no último bloco curto |
| Acentuação | integral | integral | integral (relaxamento opcional) | integral; 27 palavras seguras se autorizado |
| Tratamento | impessoal | você/nós | você/a gente | você/vc se autorizado |

## Pontuação pragmática

- **Ponto final**: é o sinal com efeito experimental mais claro. Em bloco curto
  (≤25 palavras) de chat, o ponto final pode soar seco — omita o último, nunca
  os internos. Em R0/R1, sempre.
- **Vírgula**: dispense após adjunto curto e antes de "e" em enumeração simples.
  Nunca entre sujeito e verbo, nem entre verbo e objeto. Use em "Quem ama,
  cobra", aposto longo, enumeração e oração deslocada.
- **Travessão duplo**: em PT-BR humano mede ~0 por 1.000 palavras em texto
  comercial. Use vírgula ou parênteses no lugar; no máximo 1 travessão no texto.
- **Dois-pontos**: no máximo 1 por 500 palavras; evite a sequência
  "dois-pontos + lista + conclusão".
- **Reticências**: no máximo 1 por texto; não use para sugerir suspense.
- **Ponto e vírgula**: quase nunca; só entre itens longos de enumeração.
- **Interrogação/exclamação**: uma pergunta real por texto; exclamação só em R3.

## Acentuação e ortografia

**Nunca flexibilize** (erro em qualquer registro):

- `~` e `ç` (nasalidade e cedilha mudam o fonema): "nao" só em ASCII explícito.
- Os 33 pares mínimos: amará/amara, carnê/carne, você/voce, pôde/pode,
  têm/tem, vêm/vem, país/pais, avô/avo, mês/mes, sério/serio, secretária/
  secretaria, histórica/historica, prática/pratica, única/unica, análise/
  analise, crítica/critica, público/publico, jurídico/juridico, espécie/especie,
  área/area, ideia/ideia (sem acento), assembleia, paranoia, etc.
- Crase desambiguadora: "entreguei à diretora" ≠ "entreguei a diretora".
- Concordância verbal e nominal; nomes próprios e marcas; termos técnicos,
  siglas, números, datas, URLs e código.

**Pode relaxar** (somente R2/R3 e somente se o pedido autorizar): acento agudo
ou circunflexo em palavras sem par mínimo — voce, tambem, ja, so, facil,
rapido, cafe, ate, esta (verbo), sera, tera, unico, publico (verbo). A lista
segura tem 27 itens; fora dela, não relaxe.

## 33 pares mínimos (censo do linter)

O linter verifica a grafia correta dos pares mais frequentes. Um par trocado é
achado `alta` porque muda o sentido ou denuncia descuido. A lista completa está
em `scripts/lint_ptbr.py` (constante `PARES_MINIMOS`); os mais comuns:

```
amará/amara   carnê/carne   você/voce   pôde/pode   têm/tem   vêm/vem
país/pais     avô/avo       mês/mes     sério/serio secretária/secretaria
histórica/historica  prática/pratica  única/unica  análise/analise
crítica/critica      público/publico  jurídico/juridico  espécie/especie
área/area     assembleia  paranoia  ideia (sem acento)
```

## Pares antes → depois

| Registro | Robotizado | Humano |
| --- | --- | --- |
| R0 | "Viemos, por meio deste, informar que a política foi atualizada." | "A política de reembolso mudou em 2 de maio. O prazo caiu de 30 para 10 dias." |
| R1 | "É crucial mergulharmos nas nuances da dor do cliente." | "Ligamos para 12 clientes que cancelaram. Nove citaram o mesmo formulário." |
| R2 | "A adoção da ferramenta revelou-se deveras proveitosa." | "a ferramenta resolveu. levei duas horas pra configurar, mas parou de quebrar" |
| R3 | "Prezado, informo que não poderei comparecer." | "não vou conseguir ir hoje, tá? amanhã de manhã eu resolvo" |

## Erros de nível (mais comuns que erro de gramática)

- R0 com "a gente" ou contração.
- R3 com "outrossim", "destarte", "no que tange".
- R1 com gíria pesada ou emoji.
- R2 sem nenhuma contração (soa a comunicado).
- Texto "formal" que só troca palavras difíceis, mantendo a sintaxe de release.

## Regra de ouro

Se a frase precisa de dicionário para soar culta, ela não está culta — está
disfarçada. Prefira a palavra simples que o leitor reconhece.
