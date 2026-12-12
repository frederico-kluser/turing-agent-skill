import json
from pathlib import Path

p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-marina\auditoria.json")

def a(id_, trecho, cat, sev, sug):
    return {"id": id_, "trecho": trecho, "categoria": cat, "severidade": sev, "sugestao": sug}

prazo = "O prazo de 15 de março continua mantido para a migração, mas o cenário de banco lento falhou nos testes de homologação e precisa de mais duas semanas."
falha = "A falha nesse cenário específico exige o prazo adicional para garantir a estabilidade da operação."
orcamento = "O orçamento extra de 12 mil reais é aprovado pela diretora Carla."
decisao = "A minha decisão é focar na correção imediata do banco lento no ambiente de homologação com a equipe."
fecho = "Eu sigo monitorando os registros de erro até amanhã cedo para fechar o relatório técnico."
rollback = "O rollback mencionado por você ainda não foi testado em produção, pois os testes ocorreram apenas no ambiente de homologação."

led = {
    "schema": "auditoria-turing/1.0",
    "texto_id": "email-marina-2026-12-12",
    "lang": "pt-BR",
    "round": 1,
    "aspectos": {
        "A1": {"auditor": {"agente": "auditor-pedido", "modelo": "subagent:pt-a1"}, "achados": [
            a("P-A1-1", prazo, "decisao_ausente", "alta", "acrescentar a condição: 15 de março só segue se a Carla aprovar até sexta; sem isso, 29 de março"),
            a("P-A1-2", falha, "repeticao", "alta", "cortar: a falha e o prazo adicional já foram ditos no primeiro parágrafo"),
            a("P-A1-3", decisao, "decisao_ausente", "media", "trocar 'imediata' pela data em que o ajuste fica pronto"),
            a("P-A1-4", fecho, "fecho_vazio", "media", "fechar retomando prazo e aprovação pendente, não o relatório interno"),
        ], "veredictos": [], "patches": [], "status": "aberto"},
        "A2": {"auditor": {"agente": "auditor-fatos", "modelo": "subagent:pt-a2"}, "achados": [
            a("P-A2-1", prazo, "numero_inconsistente", "alta", "explicar a condição que concilia as duas afirmações"),
            a("P-A2-2", orcamento, "dado_inventado", "alta", "dizer que a aprovação está pendente com a Carla e o prazo de sexta"),
            a("P-A2-3", falha, "causalidade_sem_prova", "media", "atribuir a estimativa à equipe, não como garantia"),
            a("P-A2-4", "até amanhã cedo", "data_errada", "baixa", "dar a data absoluta correspondente"),
        ], "veredictos": [], "patches": [], "status": "aberto"},
        "A3": {"auditor": {"agente": "auditor-voz", "modelo": "subagent:pt-a3"}, "achados": [
            a("P-A3-1", prazo, "voz_ausente", "alta", "abrir em primeira pessoa com a resposta e a ressalva"),
            a("P-A3-2", orcamento, "tom_incompativel", "media", "trocar a passiva por 'Quem assina é a Carla, e isso precisa sair até sexta'"),
            a("P-A3-3", rollback, "registro_errado", "media", "assumir a correção: 'o que eu quis dizer'"),
            a("P-A3-4", decisao, "posicao_ausente", "media", "dizer o limite da decisão e o risco aceito"),
            a("P-A3-5", falha, "reacao_ausente", "media", "acrescentar meia frase sobre o que surpreendeu"),
            a("P-A3-6", fecho, "fecho_generico", "media", "fechar com a ação da Marina até sexta"),
        ], "veredictos": [], "patches": [], "status": "aberto"},
        "A4": {"auditor": {"agente": "slop-auditor", "modelo": "subagent:pt-a4"}, "achados": [
            a("P-A4-1", "O prazo de 15 de março continua mantido", "semantic_redundancy", "media", "cortar 'mantido'"),
            a("P-A4-2", "precisamos ajustar o cenário de banco lento antes de prosseguir", "semantic_redundancy", "media", "manter só o essencial"),
            a("P-A4-3", "para garantir a estabilidade da operação", "empty_exposition", "media", "cortar a justificativa abstrata"),
            a("P-A4-4", "A minha decisão é focar na correção imediata", "nominalization", "baixa", "virar ação"),
            a("P-A4-5", "Eu sigo monitorando", "decorative_gerund", "baixa", "usar 'monitoro'"),
            a("P-A4-6", "mencionado por você", "outro", "baixa", "afirmar o fato sem culpar"),
        ], "veredictos": [], "patches": [], "status": "aberto"},
        "A5": {"auditor": {"agente": "auditor-lingua", "modelo": "subagent:pt-a5"}, "achados": [], "veredictos": [], "patches": [], "status": "aberto"},
        "A6": {"auditor": {"agente": "calibrador-registro", "modelo": "subagent:pt-a6"}, "achados": [
            a("P-A6-1", prazo, "saudacao_ausente", "media", "abrir com 'Marina,' e responder na primeira linha"),
            a("P-A6-2", fecho, "assinatura_ausente", "baixa", "acrescentar 'Abraço, [nome]'"),
        ], "veredictos": [], "patches": [], "status": "aberto"},
    },
    "checks": {"travessoes": 0, "entidades_preservadas": True},
}

p.write_text(json.dumps(led, ensure_ascii=False, indent=2), encoding="utf-8")
print("ledger PT criado com", sum(len(v["achados"]) for v in led["aspectos"].values()), "achados")
