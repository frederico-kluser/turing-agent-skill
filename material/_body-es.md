> Skill para agentes que escribe, revisa y corrige textos en portugués e inglés y solo entrega después de seis auditorías independientes, verificación adversarial de cada hallazgo y una compuerta determinística. La raya está prohibida, sin excepción.

![Arquitectura de la skill: seis auditores, verificación adversarial y compuerta de entrega](/data/agent-skills/turing-agent-skill/imagens/01-arquitetura.png)

Todo el que usa un LLM para escribir conoce el resultado: apertura panorámica, frases uniformes, trío de adjetivos, cierre moral y, en medio, una raya que nadie pidió. Pedir "escribe como un humano" no resuelve, porque el problema es estructural. Esta skill cambia el pedido por un proceso: un borrador, seis lentes independientes, un verificador por hallazgo y una compuerta que rechaza la entrega cuando el formato falla.

## El problema que resuelve

El texto de IA se reconoce por la estructura, no por el vocabulario. Cambiar palabras crea una segunda firma; reescribir todo con IA empeora el rastro. Lo que funciona es separar a quien escribe de quien audita y de quien corrige, y medir el resultado con dos reglas: la percepción (juez) y lo que es verificable sin LLM (compuerta).

En la práctica, el caso que motivó la versión 2 fue un correo técnico en inglés que salió con cuatro rayas, cinco viñetas, cadena de etiquetas ("Confidence:", "Memory:") y respuesta en portugués. El juez le dio 97,5% de humanidad a él y a la versión corregida. El juez no distingue. La compuerta distingue.

## Las siete fases

- **F0 brief**: qué se preguntó, qué decide el lector, hechos ancla, idioma y rango de palabras.
- **F1 borrador y0**: una pasada, ya sin raya y sin cliché.
- **F2 linter determinístico**: cero tokens de LLM; mide rango, ritmo, clichés, puntuación y ortografía.
- **F3 seis auditores en paralelo**: un aspecto por subagente, cada uno con su contrato y el brief.
- **F4 verificación adversarial**: cada hallazgo de severidad alta o media pasa por un segundo subagente; los de severidad alta exigen dos, y la mayoría decide.
- **F5 corrección por aspecto**: un corrector por aspecto propone parches quirúrgicos y el editor aplica solo lo confirmado.
- **F6 reauditoría**: las seis lentes vuelven al texto corregido, como máximo dos rondas.
- **F7 compuerta**: el ledger `auditoria.json` tiene que estar completo, el texto tiene que tener cero rayas, idioma correcto, sin viñetas en un correo y sin cadena de etiquetas, dentro del rango y con las entidades preservadas.

## Seis aspectos, un subagente cada uno

- **A1 pedido y estructura**: cada pregunta respondida, orden, repetición, hueco, cierre.
- **A2 hechos y números**: consistencia, unidad, fecha, denominador, causalidad sin prueba.
- **A3 voz y relación**: quién habla, para quién, tono, posición asumida, reacción, cierre.
- **A4 estilo y tells**: cliché, raya, staging, paralelismo negativo, trío, lista, moraleja.
- **A5 lengua y gramática**: ortografía, acentuación, concordancia, régimen, puntuación.
- **A6 formato y tamaño**: género, saludo, firma, párrafos, rango de palabras.

Cada hallazgo tiene un fragmento literal, categoría, severidad y una sugerencia corta. El auditor puede votar "mantener": aplanar la prosa también es un error. El verificador recibe solo el hallazgo, el fragmento y el brief, e intenta tumbarlo. Si el fragmento no existe en el borrador, el hallazgo cae; si la sugerencia inventa un dato, cae.

## La compuerta que bloquea

El comando `validar_entrega.py` no es un aviso, es un bloqueo. Rechaza la entrega cuando:

- hay raya (`U+2014`) o guion medio (`U+2013`) en el texto;
- el idioma del texto difiere del pedido (inglés pedido, portugués entregado);
- un correo tiene viñetas que el pedido no autorizó;
- hay más de una etiqueta corta que inicia la respuesta ("Confidence:", "Memory:");
- el tamaño está fuera del rango del brief en más de 10%;
- un número, un nombre o un enlace del borrador desapareció;
- alguno de los seis aspectos no tiene auditor, veredicto o parche aplicado.

Sin `auditoria.json` completo, la entrega no pasa. Es la diferencia entre una skill que describe un proceso y una skill que exige el proceso.

## Prueba en dos correos reales

En el caso en inglés, el pipeline produjo 31 hallazgos, 10 verificadores, 3 desempates, 3 correctores y 13 parches. La compuerta bloqueó cuatro veces y liberó un texto de 277 palabras, cero rayas, sin viñetas y sin cadena de etiquetas.

En el caso en portugués, 22 hallazgos, 9 verificadores, 1 desempate y 3 correctores. El texto final tiene 153 palabras y resuelve lo que el borrador erraba: el plazo del 15 de marzo sigue solo si Carla aprueba el presupuesto hasta el viernes; sin eso, la migración queda para el 29 de marzo. La aprobación, que el borrador daba como un hecho, aparece como pendiente.

## Validación con el prompt-builder

El prompt se fue evolucionando en ciclos con escenarios fijos y juez JEV. El juez por sí solo no sirve para correo, así que la regla primaria de ese género es determinística. Se midieron cinco versiones del prompt de correo; solo la v15 pasó en los dos escenarios.

![Conformidad determinística del correo por versión del prompt](/data/agent-skills/turing-agent-skill/imagens/02-validacao.png)

En el texto general, la regla sigue siendo el juez, con los rangos de los escenarios recalibrados por la referencia humana. El resultado honesto es 51,25% de texto percibido como IA en el baseline y 26,25% en el campeón, una reducción de 25 puntos porcentuales (IC95% emparejado de 3,0 a 46,75). El número anterior, 61 a 12,75, estaba inflado por rangos que no coincidían con las referencias y fue retirado.

## Lo que no es

- No es un detector de IA ni promete pasar por uno. Produce las propiedades estructurales que producen los humanos.
- No sustituye la lectura humana en texto sensible.
- La compuerta la ejecuta el agente: un archivo de instrucciones no impide que alguien lo ignore. Lo que hace es volver caro y verificable el camino sin ledger, y el ejemplo listo muestra el proceso completo.

## Cómo usar

El repositorio trae la skill instalable en cualquier cliente que lea `SKILL.md` (Claude Code, Codex, Cursor, Gemini CLI, Copilot, OpenClaw):

```bash
python scripts/lint_ptbr.py y0.txt --mode medium --register R1 --pretty
python scripts/validar_entrega.py --ledger auditoria.json --text y1.txt --source y0.txt --brief brief.json
python scripts/validar_skill.py .
```

El `assets/prompt-core.md` es el prompt campeón general; el `assets/prompt-core-email.md` es el campeón de correo. Los dos ejemplos completos, con auditorías, veredictos, parches y texto corregido, están en `examples/email-mike/` y `examples/email-marina/`.

## Licencia y código

MIT. El código, los escenarios y el informe de evolución están en GitHub: https://github.com/frederico-kluser/turing-agent-skill
