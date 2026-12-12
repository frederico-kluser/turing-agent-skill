from pathlib import Path
p = Path("SKILL.md")
t = p.read_text(encoding="utf-8")
t = t.replace("- `assets/prompt-core.md`, prompt campeão para uso single-shot (sem ledger; é\n fallback, não substitui o protocolo quando há subagentes).",
              "- `assets/prompt-core.md`, prompt campeão geral (v9) para uso single-shot.\n- `assets/prompt-core-email.md`, prompt campeão de e-mail (v15), com idioma, faixa e prosa sem rótulos.\n\n O prompt único é fallback: não substitui o protocolo multiagente quando há subagentes.")
p.write_text(t, encoding="utf-8")
p2 = Path("benchmark/RELATORIO.md")
t2 = p2.read_text(encoding="utf-8")
t2 += """

### Regressão fora do gênero (e a solução)

O v15, ajustado para e-mail, foi rodado nos 10 cenários gerais: `ia_pct` subiu
para 37,0% (o v9 fazia 12,75%) e os critérios caíram para 71,7%. As regras de
e-mail e de faixa diluíram as regras de voz. Conclusão: **um núcleo por
gênero**. Ficam dois prompts campeões:

| Gênero | Arquivo | Métrica |
| --- | --- | --- |
| geral (post, blog, mensagem, etc.) | `assets/prompt-core.md` (v9) | 12,75% de IA, 95% dos critérios |
| e-mail de resposta (PT/EN) | `assets/prompt-core-email.md` (v15) | 2/2 na régua determinística |
"""
p2.write_text(t2, encoding="utf-8")
print("cores por gênero configurados")
