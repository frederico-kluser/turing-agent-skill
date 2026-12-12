> Skill para agentes que escreve, revisa e corrige textos em português e inglês e só entrega depois de seis auditorias independentes, verificação adversarial de cada achado e um portão determinístico. Travessão é proibido, sem exceção.

![Arquitetura da skill: seis auditores, verificação adversarial e portão de entrega](/data/agent-skills/turing-agent-skill/imagens/01-arquitetura.png)

Todo mundo que usa um LLM para escrever conhece o resultado: abertura panorâmica, frases uniformes, trio de adjetivos, fecho moral e, no meio, um travessão que ninguém pediu. Pedir "escreva como humano" não resolve, porque o problema é estrutural. Esta skill troca o pedido por um processo: um rascunho, seis lentes independentes, um verificador por achado e um portão que reprova a entrega quando o formato falha.

## O problema que ela resolve

O texto de IA é reconhecível pela estrutura, não pelo vocabulário. Trocar palavras cria uma segunda assinatura; reescrever tudo com IA piora o rastro. O que funciona é separar quem escreve de quem audita e de quem corrige, e medir o resultado com duas réguas: a percepção (juiz) e o que é verificável sem LLM (portão).

Na prática, o caso que motivou a versão 2 foi um e-mail técnico em inglês que saiu com quatro travessões, cinco bullets, cadeia de rótulos ("Confidence:", "Memory:") e resposta em português. O juiz deu 97,5% de humanidade para ele e para a versão corrigida. O juiz não distingue. O portão distingue.

## As sete fases

- **F0 brief**: o que foi perguntado, o que o leitor decide, fatos âncora, idioma e faixa de palavras.
- **F1 rascunho y0**: uma passada, já sem travessão e sem clichê.
- **F2 linter determinístico**: zero token de LLM; mede faixa, ritmo, clichês, pontuação e ortografia.
- **F3 seis auditores em paralelo**: um aspecto por subagente, cada um com o seu contrato e o brief.
- **F4 verificação adversarial**: cada achado alta ou média passa por um segundo subagente; alta exige dois, e a maioria decide.
- **F5 correção por aspecto**: um corretor por aspecto propõe patches cirúrgicos e o editor aplica só o que foi confirmado.
- **F6 reauditoria**: as seis lentes voltam ao texto corrigido, no máximo duas rodadas.
- **F7 portão**: o ledger `auditoria.json` precisa estar completo, o texto precisa ter zero travessão, idioma correto, sem bullets em e-mail e sem cadeia de rótulos, dentro da faixa e com as entidades preservadas.

## Seis aspectos, um subagente cada

- **A1 pedido e estrutura**: cada pergunta respondida, ordem, repetição, buraco, fecho.
- **A2 fatos e números**: consistência, unidade, data, denominador, causalidade sem prova.
- **A3 voz e relação**: quem fala, para quem, tom, posição assumida, reação, fecho.
- **A4 estilo e tells**: clichê, travessão, staging, paralelismo negativo, trio, lista, moral.
- **A5 língua e gramática**: ortografia, acentuação, concordância, regência, pontuação.
- **A6 formato e tamanho**: gênero, saudação, assinatura, parágrafos, faixa de palavras.

Cada achado tem trecho literal, categoria, severidade e sugestão curta. O auditor pode votar "manter": achatar a prosa também é um erro. O verificador recebe só o achado, o trecho e o brief, e tenta derrubá-lo. Se o trecho não existe no rascunho, o achado cai; se a sugestão inventa dado, cai.

## O portão que bloqueia

O comando `validar_entrega.py` não é um aviso, é um bloqueio. Ele reprova a entrega quando:

- existe travessão (`—` ou `–`) no texto;
- o idioma do texto difere do pedido (inglês pedido, português entregue);
- um e-mail tem bullets que o pedido não autorizou;
- há mais de um rótulo curto iniciando resposta ("Confidence:", "Memory:");
- o tamanho está fora da faixa do brief em mais de 10%;
- um número, nome ou link do rascunho desapareceu;
- algum dos seis aspectos não tem auditor, veredito ou patch aplicado.

Sem `auditoria.json` completo, a entrega não passa. É a diferença entre uma skill que descreve um processo e uma skill que exige o processo.

## Prova em dois e-mails reais

No caso em inglês, o pipeline produziu 31 achados, 10 verificadores, 3 desempates, 3 corretores e 13 patches. O portão bloqueou quatro vezes e liberou um texto de 277 palavras, zero travessão, sem bullets e sem cadeia de rótulos.

No caso em português, 22 achados, 9 verificadores, 1 desempate e 3 corretores. O texto final tem 153 palavras e resolve o que o rascunho errava: o prazo de 15 de março continua apenas se a Carla aprovar o orçamento até sexta; sem isso, a migração fica para 29 de março. A aprovação, que o rascunho dava como fato, aparece como pendente.

## Validação com o prompt-builder

O prompt foi evoluído em ciclos com cenários fixos e juiz JEV. O juiz sozinho não serve para e-mail, então a régua primária desse gênero é determinística. Cinco versões do prompt de e-mail foram medidas; só a v15 passou nos dois cenários.

![Conformidade determinística do e-mail por versão do prompt](/data/agent-skills/turing-agent-skill/imagens/02-validacao.png)

No texto geral, a régua continua sendo o juiz, com as faixas dos cenários recalibradas pela referência humana. O resultado honesto é 51,25% de texto percebido como IA no baseline e 26,25% no campeão, uma redução de 25 pontos percentuais (IC95% pareado de 3,0 a 46,75). O número anterior, 61 para 12,75, estava inflado por faixas que não batiam com as referências e foi retirado.

## O que ela não é

- Não é um detector de IA nem promete passar por um. Ela produz as propriedades estruturais que humanos produzem.
- Não substitui leitura humana em texto sensível.
- O portão é executado pelo agente: um arquivo de instruções não impede que alguém o ignore. O que ele faz é tornar o caminho sem ledger caro e verificável, e o exemplo pronto mostra o processo inteiro.

## Como usar

O repositório traz a skill instalável em qualquer cliente que leia `SKILL.md` (Claude Code, Codex, Cursor, Gemini CLI, Copilot, OpenClaw):

```bash
python scripts/lint_ptbr.py y0.txt --mode medium --register R1 --pretty
python scripts/validar_entrega.py --ledger auditoria.json --text y1.txt --source y0.txt --brief brief.json
python scripts/validar_skill.py .
```

O `assets/prompt-core.md` é o prompt campeão geral; o `assets/prompt-core-email.md` é o campeão de e-mail. Os dois exemplos completos, com auditorias, vereditos, patches e texto corrigido, estão em `examples/email-mike/` e `examples/email-marina/`.

## Licença e código

MIT. O código, os cenários e o relatório de evolução estão no GitHub: https://github.com/frederico-kluser/turing-agent-skill
