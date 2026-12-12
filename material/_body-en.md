> A skill for agents that writes, reviews and fixes texts in Portuguese and English and only delivers after six independent audits, adversarial verification of every finding and a deterministic gate. The em dash is forbidden, with no exception.

![Skill architecture: six auditors, adversarial verification and delivery gate](/data/agent-skills/turing-agent-skill/imagens/01-arquitetura.png)

Everyone who uses an LLM to write knows the result: panoramic opening, uniform sentences, a trio of adjectives, a moral closing and, in the middle, an em dash that nobody asked for. Asking it to "write like a human" does not solve anything, because the problem is structural. This skill replaces the request with a process: one draft, six independent lenses, one verifier per finding and a gate that fails the delivery when the format breaks.

## The problem it solves

AI text is recognizable by its structure, not by its vocabulary. Swapping words creates a second signature; rewriting everything with AI makes the trace worse. What works is separating who writes from who audits and who fixes, and measuring the result with two rulers: perception (judge) and what is verifiable without an LLM (gate).

In practice, the case that motivated version 2 was a technical email in English that came out with four em dashes, five bullets, a label chain ("Confidence:", "Memory:") and an answer in Portuguese. The judge gave 97,5% humanity to it and to the corrected version. The judge does not tell them apart. The gate does.

## The seven phases

- **F0 brief**: what was asked, what the reader decides, anchor facts, language and word range.
- **F1 draft y0**: one pass, already with no em dash and no cliché.
- **F2 deterministic linter**: zero LLM tokens; it measures range, rhythm, clichés, punctuation and spelling.
- **F3 six auditors in parallel**: one aspect per subagent, each with its own contract and the brief.
- **F4 adversarial verification**: every high or medium finding goes through a second subagent; high requires two, and the majority decides.
- **F5 correction by aspect**: one fixer per aspect proposes surgical patches and the editor applies only what was confirmed.
- **F6 re-audit**: the six lenses return to the corrected text, at most two rounds.
- **F7 gate**: the `auditoria.json` ledger must be complete, the text must have zero em dashes, the correct language, no bullets in an email and no label chain, within the range and with the entities preserved.

## Six aspects, one subagent each

- **A1 request and structure**: each question answered, order, repetition, gap, closing.
- **A2 facts and numbers**: consistency, unit, date, denominator, causation without proof.
- **A3 voice and relationship**: who speaks, to whom, tone, position taken, reaction, closing.
- **A4 style and tells**: cliché, em dash, staging, negative parallelism, trio, list, moral.
- **A5 language and grammar**: spelling, accent marks, agreement, preposition use, punctuation.
- **A6 format and size**: genre, greeting, signature, paragraphs, word range.

Every finding has a literal excerpt, category, severity and a short suggestion. The auditor can vote "keep": flattening the prose is also an error. The verifier receives only the finding, the excerpt and the brief, and tries to take it down. If the excerpt does not exist in the draft, the finding falls; if the suggestion invents data, it falls.

## The gate that blocks

The `validar_entrega.py` command is not a warning, it is a block. It fails the delivery when:

- there is an em dash (`—` or `–`) in the text;
- the language of the text differs from the request (English asked, Portuguese delivered);
- an email has bullets that the request did not authorize;
- there is more than one short label starting an answer ("Confidence:", "Memory:");
- the size is outside the brief range by more than 10%;
- a number, name or link from the draft disappeared;
- any of the six aspects has no auditor, verdict or applied patch.

Without a complete `auditoria.json`, the delivery does not pass. That is the difference between a skill that describes a process and a skill that requires the process.

## Proof in two real emails

In the English case, the pipeline produced 31 findings, 10 verifiers, 3 tiebreaks, 3 fixers and 13 patches. The gate blocked four times and released a text of 277 words, zero em dashes, no bullets and no label chain.

In the Portuguese case, 22 findings, 9 verifiers, 1 tiebreak and 3 fixers. The final text has 153 words and solves what the draft got wrong: the March 15 deadline continues only if Carla approves the budget by Friday; without that, the migration moves to March 29. The approval, which the draft gave as fact, appears as pending.

## Validation with the prompt-builder

The prompt was evolved in cycles with fixed scenarios and a JEV judge. The judge alone does not work for email, so the primary ruler for that genre is deterministic. Five versions of the email prompt were measured; only v15 passed in both scenarios.

![Deterministic email compliance by prompt version](/data/agent-skills/turing-agent-skill/imagens/02-validacao.png)

In general text, the ruler remains the judge, with the scenario ranges recalibrated by the human reference. The honest result is 51,25% of text perceived as AI in the baseline and 26,25% in the champion, a reduction of 25 percentage points (paired 95% CI 3,0 to 46,75). The previous number, 61 to 12,75, was inflated by ranges that did not match the references and was withdrawn.

## What it is not

- It is not an AI detector and does not promise to pass as one. It produces the structural properties that humans produce.
- It does not replace human reading on sensitive text.
- The gate is executed by the agent: an instruction file does not prevent anyone from ignoring it. What it does is make the path without a ledger expensive and verifiable, and the ready example shows the whole process.

## How to use

The repository ships the skill installable in any client that reads `SKILL.md` (Claude Code, Codex, Cursor, Gemini CLI, Copilot, OpenClaw):

```bash
python scripts/lint_ptbr.py y0.txt --mode medium --register R1 --pretty
python scripts/validar_entrega.py --ledger auditoria.json --text y1.txt --source y0.txt --brief brief.json
python scripts/validar_skill.py .
```

The `assets/prompt-core.md` is the general champion prompt; the `assets/prompt-core-email.md` is the email champion. The two complete examples, with audits, verdicts, patches and corrected text, are in `examples/email-mike/` and `examples/email-marina/`.

## License and code

MIT. The code, the scenarios and the evolution report are on GitHub: https://github.com/frederico-kluser/turing-agent-skill
