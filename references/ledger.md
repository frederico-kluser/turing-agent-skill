# Ledger de auditoria (`auditoria.json`)

O portão `scripts/validar_entrega.py` só libera a entrega com este arquivo
completo. Sem ele, o texto não sai.

## Schema `auditoria-turing/1.0`

```json
{
  "schema": "auditoria-turing/1.0",
  "texto_id": "email-mike-2026-12-11",
  "lang": "en",
  "round": 1,
  "aspectos": {
    "A1": {
      "auditor": {"agente": "auditor-pedido", "modelo": "subagent:1"},
      "achados": [
        {"id": "A1-1", "trecho": "Good — that answers both.", "categoria": "contexto_antes_da_resposta",
         "severidade": "media", "sugestao": "entrar direto na resposta"}
      ],
      "veredictos": [
        {"achado_id": "A1-1", "veredito": "confirma", "verificador": "verificador-1",
         "evidencia": "a primeira linha não responde nenhuma das perguntas"}
      ],
      "patches": [
        {"achado_id": "A1-1", "aplicado": true, "trecho_novo": "Both answers, quickly."}
      ],
      "status": "fechado"
    },
    "A2": {"...": "..."},
    "A3": {"...": "..."},
    "A4": {"...": "..."},
    "A5": {"...": "..."},
    "A6": {"...": "..."}
  },
  "checks": {
    "travessoes": 0,
    "entidades_preservadas": true
  }
}
```

## Regras que o portão aplica

| Regra | Detalhe |
| --- | --- |
| Seis aspectos | A1 pedido, A2 fatos, A3 voz, A4 estilo, A5 língua, A6 formato |
| Auditor | todo aspecto precisa de `auditor.agente` |
| Verificação | `alta` exige 2 veredictos; `media` exige 1; maioria decide |
| Resolução | achado confirmado precisa de patch `aplicado` ou recusa com motivo |
| Alta recusado | só passa com `aceito_pelo_autor: true` |
| Rodadas | no máximo 2 |
| Travessão | zero `—` e `–` no texto final |
| Tamanho | dentro da faixa do brief, ±10% |
| Entidades | números, nomes e links do brief presentes no texto |

## Exemplo mínimo de preenchimento

1. Rode os seis auditores e cole cada retorno em `aspectos.Ax.achados`.
2. Rode os verificadores e cole em `veredictos`.
3. Rode os corretores, aplique os patches e marque `aplicado: true`.
4. Rode o portão. Se bloquear, o motivo diz qual aspecto/achado falta.
