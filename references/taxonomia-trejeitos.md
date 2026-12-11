# Taxonomia dos trejeitos de IA em PT-BR

Catálogo operacional em seis dimensões. Cada item traz o sinal, um par
antes/depois e a camada que o combate: **[P]** prompt, **[L]** linter,
**[P+L]** os dois. Os limiares vêm do corpus de pesquisa descrito em
`avaliacao.md`; recalibre por gênero e registro antes de tratar como absoluto.

## D1. Léxico

| Sinal | Antes (IA) | Depois (humano) |
| --- | --- | --- |
| Abstração decorativa | "mergulhar na tapeçaria do cenário" | "ler os 40 laudos" |
| Adjetivo de folheto | "solução robusta e imprescindível" | "funciona em 3 das 12 máquinas" |
| Cluster Tier 2 | "alavancar, potencializar e fomentar" | "aumentar a taxa de conversão em 4 pp" |
| Falsa autoridade | "especialistas apontam" | "o time de risco, em nota de 12/03" |
| Elegância vazia | "o papel crucial da jornada" | "quem decide é o gerente da loja" |

Regras: [/L] zero Tier 1 (mergulhar, tapeçaria, crucial, meticuloso,
imprescindível, multifacetado, cenário em constante evolução); no máximo 1
Tier 2 por parágrafo (alavancar, potencializar, fomentar, holístico, paradigma);
adjetivo só se for falseável; mesmo termo para o mesmo referente. [/P] trocar
abstração por verbo + objeto concreto; cortar o que pode sair sem perda.

## D2. Sintaxe e morfologia

| Sinal | Antes | Depois |
| --- | --- | --- |
| Gerúndio decorativo | "destacando oportunidades, garantindo resultados" | "o time fechou 3 contratos e perdeu 1" |
| Nominalização pesada | "realização da análise dos dados" | "analisamos os dados" |
| SVO mecânico | três frases seguidas sujeito-verbo-objeto | "Na terça, o Diego abriu o chamado" |
| Passiva sem agente | "o processo foi aberto" | "o Rafael abriu o processo" |
| Cópula evitada | "atua como", "destaca-se como" | "é", "está", "tem" |
| Trio forçado | "rápido, seguro e eficiente" | "leva 2 s e não cai" |

Regras: [/L] máximo 1 gerúndio por parágrafo; ≥1 complemento oracional a cada 3
transitivas; ≤2 nominalizações por 100 palavras; nenhuma frase com mais de 45
palavras; não começar 3 frases seguidas do mesmo jeito. [/P] variar a ordem;
nomear quem age.

## D3. Retórica e encenação

Os sinais com maior peso de julgamento:

- **Staging**: anunciar o que vai dizer em vez de dizer ("Vou explicar três
  pontos", "Neste artigo veremos"). [P]
- **Paralelismo negativo**: "não é só X, é Y", "não se trata apenas de".
  [L] uma ocorrência já justifica edição.
- **Espectro falso**: "de startups locais a gigantes globais" sem escala. [P]
- **Conclusão genérica**: "no fim, o que importa é..." ou "o futuro é
  promissor". [P+L]
- **Pergunta retórica respondida**: "E o resultado? Foi positivo." [L]
- **Fecho dramático de uma linha**: "E isso muda tudo." [L]
- **Tese soletrada**: repetir em abertura e fecho o que a cena já mostra. [P]
- **Adversário imaginário**: "Não estou dizendo que X, mas...". [L]

## D4. Formatação e pontuação

| Sinal | Limiar prático |
| --- | --- |
| Travessão duplo (—) | ≤1 no texto; 0 em PT-BR comercial/casual |
| Dois-pontos | ≤1 por 500 palavras |
| Negrito no início de cada bullet | zero |
| Title Case em título PT-BR | zero (caixa de frase) |
| Emoji em texto analítico | zero |
| Parágrafos simétricos | variar 40–180 palavras |
| Lista onde cabia prosa | lista só com 4+ itens paralelos |
| Fragmentos empilhados | nunca três seguidos ("Sem fila. Sem burocracia.") |

## D5. Translationese

- "endereçar um problema" → resolver.
- "no final do dia" → no fim das contas.
- "isso é sobre X" → isso tem a ver com X.
- "fazer sentido" em série → no máximo 1 por 500 palavras.
- Hipercorreção: "possuir" por ter, "encontrar-se" por estar, "o qual" por que.
- R2/R3 sem nenhuma contração soa a robô; R0 com contração é erro de registro.

## D6. Estilometria e ritmo

| Métrica | Alvo humano | Sinal de IA |
| --- | --- | --- |
| CV do comprimento de frase | ≥0,32 (ideal 0,37) | <0,32 |
| Burstiness de Goh-Barabási | > −0,35 | ≈ −0,61 |
| Palavras por parágrafo | ≥85 (média 115) | 71 |
| Vírgulas por 100 palavras | 3,5–5,2 | >5,5 |
| Expressões numéricas por 100 palavras | ≥1,2 | 0,88 |
| Frases na banda 15–22 palavras | <40% | >40% |
| Travessões por 1.000 palavras | 0–1 | 10,6 (varia por fornecedor) |

Cuidado: métrica em texto com menos de 200 palavras é ruído (falsos positivos
de 15–40% em detectores). Em `short`, desligue o CV e use contraste mínimo: uma
frase de até 8 palavras e uma de 20+.

## Regras transversais

1. **Não peça ao modelo para se autoavaliar**: a precisão de autoidentificação
   de slop é baixa (0,16) e o recall menor ainda (0,03). Use inspetor separado
   e linter externo.
2. **Não "humanize" reescrevendo com IA**: a edição por IA cria uma segunda
   assinatura estilométrica (entropia cai, densidade lexical sobe). Edite
   cirurgicamente.
3. **Listas de palavras envelhecem**: recalibre a cada versão de modelo.
4. **Travessão não é tell universal**: mede 0 em PT-BR humano e 0 em alguns
   modelos; use como sinal de gênero, não como prova.
5. **CV e burstiness são escalas diferentes** com nomes parecidos: reporte as
   duas, nunca uma no lugar da outra.

## Antes/depois por registro

**R1 (LinkedIn)** — IA: "É fundamental mergulhar nas nuances da governança de
dados para alavancar resultados sustentáveis." Humano: "A gente passou seis
meses preso no comitê porque ninguém sabia quem era o dono da tabela de
clientes."

**R3 (WhatsApp)** — IA: "Prezados, informamos que o deploy sofrerá um atraso em
razão de instabilidades técnicas." Humano: "galera, o deploy atrasou. o build
quebrou na migração e o diego tá olhando. aviso quando subir"

**R0 (comunicado)** — IA: "Viemos por meio deste comunicar a implementação de
novas diretrizes." Humano: "A partir de 1º de abril, a escala de plantão passa a
ser quinzenal. O calendário está no Notion."

**R2 (fórum)** — IA: "A adoção de Kubernetes mostra-se desaconselhável para
projetos de pequeno porte." Humano: "pra três serviços e um banco, não. você
não tem problema de escala, tem problema de deploy manual."

## O que não usar como regra

- Travessão como prova isolada de IA.
- Lista de palavras congelada de 2023.
- Densidade lexical como alvo (MATTR e Zipf são sintoma, não meta).
- Métrica em texto curto (<200 palavras).
- Feedback de detector como verdade.
- Passiva como tell universal (o efeito varia por modelo e gênero).
