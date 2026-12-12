import json
from pathlib import Path

p = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\examples\email-mike\auditoria.json")
led = json.loads(p.read_text(encoding="utf-8"))

V = lambda aid, veredito, verificador, evid, conf: {
    "achado_id": aid, "veredito": veredito, "verificador": verificador,
    "evidencia": evid, "confianca": conf,
}

veredictos = {
    "A1": [
        V("A1-1", "confirma", "ver-a1-2", "o texto devolve a pergunta em vez de declarar o formato", 0.70),
        V("A1-1", "refuta", "ver-a1-1", "perguntar o formato é a proposta de medição do brief", 0.72),
        V("A1-2", "refuta", "ver-a1-2", "o brief só pede registrar limits no #5", 0.62),
        V("A1-2", "refuta", "ver-a1-1", "fechar o condicional exigiria dado que o brief não tem", 0.80),
        V("A1-3", "refuta", "ver-a1-2", "reconhecimento de uma linha, não contexto longo", 0.72),
        V("A1-3", "confirma", "ver-a1-1", "a primeira linha não responde nenhuma pergunta", 0.88),
        V("A1-4", "refuta", "ver-a1-2", "o próximo passo já está declarado", 0.70),
        V("A1-4", "refuta", "ver-a1-1", "o prazo pedido não está no brief", 0.66),
        V("A1-5", "refuta", "ver-a1-2", "as duas menções ao #5 têm funções distintas", 0.60),
        V("A1-5", "refuta", "ver-a1-1", "o fecho recapitula o issue, não repete conteúdo", 0.62),
        V("A1-6", "refuta", "ver-a1-2", "registra a condição de execução da medição", 0.68),
        V("A1-6", "refuta", "ver-a1-1", "é nota metodológica ligada aos números", 0.65),
    ],
    "A2": [
        V("A2-1", "refuta", "ver-a2-1", "as duas execuções estão identificadas", 0.92),
        V("A2-1", "refuta", "ver-a2-2", "o texto nomeia Brave e as duas execuções", 0.92),
        V("A2-2", "refuta", "ver-a2-1", "os números têm MB e o brief não traz método", 0.78),
        V("A2-2", "refuta", "ver-a2-2", "pedir método exigiria informação nova", 0.86),
        V("A2-3", "refuta", "ver-a2-1", "Δp é adimensional e a frase fixa corpus/oracle", 0.88),
        V("A2-3", "refuta", "ver-a2-2", "nomear mais seria inventar dado", 0.85),
        V("A2-4", "confirma", "ver-a2-1", "198/757 sem ms nem rótulo p50/p95", 0.74),
        V("A2-4", "refuta", "ver-a2-2", "herda ms e o par da frase anterior", 0.72),
        V("A2-5", "confirma", "ver-a2-1", "causalidade não sustentada pelo brief", 0.72),
        V("A2-5", "confirma", "ver-a2-2", "o 'because' afirma causa que o brief não tem", 0.78),
        V("A2-6", "refuta", "ver-a2-1", "tema de estilo, não de fato", 0.62),
        V("A2-6", "confirma", "ver-a2-2", "absoluto 'anyone' sem fonte", 0.70),
        V("A2-6", "confirma", "ver-a2-6-tie", "absoluto não sustentado; sugestão preserva números", 0.78),
        V("A2-7", "confirma", "ver-a2-1", "897/205 = 4,38x, '4x' sem 'cerca de'", 0.64),
        V("A2-7", "confirma", "ver-a2-2", "arredondamento sem aviso", 0.65),
    ],
    "A3": [
        V("A3-1", "refuta", "ver-a3-1", "reação humana de colega, tom compatível", 0.62),
        V("A3-2", "refuta", "ver-a3-1", "correção amortecida por 'I think'", 0.66),
        V("A3-3", "refuta", "ver-a3-1", "registro compatível com R1", 0.70),
        V("A3-4", "refuta", "ver-a3-1", "nota de método coerente com o domínio", 0.60),
    ],
    "A4": [
        V("A4-1", "confirma", "ver-a4-1", "U+2014 literal proibido", 0.99),
        V("A4-1", "confirma", "ver-a4-2", "travessão proibido sem exceção", 0.97),
        V("A4-2", "confirma", "ver-a4-1", "U+2014 antes da pergunta", 0.98),
        V("A4-2", "confirma", "ver-a4-2", "travessão no meio da pergunta", 0.96),
        V("A4-3", "confirma", "ver-a4-1", "U+2013 nos intervalos", 0.95),
        V("A4-3", "confirma", "ver-a4-2", "meia-risca proibida", 0.98),
        V("A4-4", "refuta", "ver-a4-1", "enumeração funcional, não suspense", 0.70),
        V("A4-4", "refuta", "ver-a4-2", "o anúncio entrega os três itens", 0.85),
        V("A4-5", "refuta", "ver-a4-1", "hedge epistêmico legítimo", 0.80),
        V("A4-5", "refuta", "ver-a4-2", "'My bet' enuncia a hipótese", 0.80),
        V("A4-6", "refuta", "ver-a4-1", "consequência do fato, não inflação", 0.62),
        V("A4-6", "refuta", "ver-a4-2", "inferência do dado anterior", 0.55),
    ],
    "A5": [
        V("A5-1", "confirma", "ver-a5-1", "U+2014 proibido", 0.99),
        V("A5-1", "confirma", "ver-a5-2", "travessão em qualquer ocorrência", 0.97),
        V("A5-2", "confirma", "ver-a5-1", "U+2013 proibido", 0.99),
        V("A5-2", "confirma", "ver-a5-2", "en dash proibido", 0.95),
        V("A5-3", "confirma", "ver-a5-1", "U+2014 antes da pergunta", 0.98),
        V("A5-3", "confirma", "ver-a5-2", "travessão emendando a pergunta", 0.94),
        V("A5-4", "refuta", "ver-a5-1", "'It' retoma o gap da frase anterior", 0.66),
        V("A5-4", "refuta", "ver-a5-2", "referência inequívoca", 0.80),
        V("A5-5", "confirma", "ver-a5-1", "página não pratica 'authors'", 0.63),
        V("A5-5", "refuta", "ver-a5-2", "elipse corrente em prosa técnica", 0.70),
        V("A5-6", "refuta", "ver-a5-1", "'off it' aceitável", 0.60),
        V("A5-6", "refuta", "ver-a5-2", "troca acrescenta especificidade", 0.72),
        V("A5-7", "refuta", "ver-a5-1", "'on #5' idiomático", 0.68),
        V("A5-7", "refuta", "ver-a5-2", "preferência editorial", 0.65),
        V("A5-8", "refuta", "ver-a5-1", "3/3 é notação de contagem", 0.70),
        V("A5-8", "refuta", "ver-a5-2", "abreviação métrica deliberada", 0.82),
    ],
    "A6": [
        V("A6-1", "refuta", "ver-a6-1", "parágrafo de 17 palavras, não 109", 0.87),
        V("A6-2", "refuta", "ver-a6-1", "prazo não é categoria de A6; sugestão inventa data", 0.82),
    ],
}

patches = {
    "A4": [
        {"achado_id": "A4-1", "aplicado": True, "trecho_novo": "Good: that answers both."},
        {"achado_id": "A4-2", "aplicado": True, "trecho_novo": "One question before they land. Is there a shape you want independent measurements in?"},
        {"achado_id": "A4-3", "aplicado": True, "trecho_novo": "choice 2-26, score 2-11"},
    ],
    "A5": [
        {"achado_id": "A5-1", "aplicado": True, "trecho_novo": "Good: that answers both.", "nota": "duplicado de A4-1"},
        {"achado_id": "A5-2", "aplicado": True, "trecho_novo": "choice 2-26, score 2-11", "nota": "duplicado de A4-3"},
        {"achado_id": "A5-3", "aplicado": True, "trecho_novo": "One question before they land. Is there a shape you want independent measurements in?", "nota": "duplicado de A4-2"},
    ],
    "A2": [
        {"achado_id": "A2-5", "aplicado": True, "trecho_novo": "because longer queues seem to hang WebKit"},
        {"achado_id": "A2-7", "aplicado": True, "trecho_novo": "The roughly 4× gap"},
    ],
}

for aid, vs in veredictos.items():
    led["aspectos"][aid]["veredictos"] = vs
for aid, ps in patches.items():
    led["aspectos"][aid]["patches"] = ps

for aid in ["A1", "A3", "A6"]:
    led["aspectos"][aid]["status"] = "fechado"
led["aspectos"]["A4"]["status"] = "fechado"
led["aspectos"]["A5"]["status"] = "fechado"
led["aspectos"]["A2"]["status"] = "aberto"

p.write_text(json.dumps(led, ensure_ascii=False, indent=2), encoding="utf-8")
print("ledger atualizado")
