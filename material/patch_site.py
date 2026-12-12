import json
from pathlib import Path

SITE = Path(r"C:\Users\kluse\Projects\website")
BASE = SITE / "public" / "data" / "agent-skills"
META = BASE / "turing-agent-skill.json"
CONTENT = BASE / "turing-agent-skill" / "content.json"
MAT = Path(r"C:\Users\kluse\Agent-Skills\turing-agent-skill\material")

en_body = (MAT / "_body-en.md").read_text(encoding="utf-8").strip()
es_body = (MAT / "_body-es.md").read_text(encoding="utf-8").strip()

meta = json.loads(META.read_text(encoding="utf-8"))
meta["en"]["title"] = "Turing: human writing with multi-agent verification"
meta["en"]["shortDescription"] = (
    "A skill for agents that writes, reviews and fixes text in Portuguese and English, and only "
    "delivers after six independent audits, adversarial verification of every finding and a "
    "deterministic gate. Em dash is banned, no exceptions."
)
meta["es"]["title"] = "Turing: escritura humana con verificación multiagente"
meta["es"]["shortDescription"] = (
    "Una skill para agentes que escribe, revisa y corrige textos en portugués e inglés, y solo "
    "entrega después de seis auditorías independientes, verificación adversarial de cada hallazgo "
    "y una compuerta determinística. La raya está prohibida, sin excepciones."
)
META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

content = json.loads(CONTENT.read_text(encoding="utf-8"))
content["en"]["content"] = en_body
content["es"]["content"] = es_body
CONTENT.write_text(json.dumps(content, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("meta e content atualizados")
print("en body:", len(en_body), "chars · es body:", len(es_body), "chars")
