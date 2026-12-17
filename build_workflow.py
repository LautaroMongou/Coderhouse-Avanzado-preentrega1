"""Builds the n8n workflow JSON for checkpoint 1 (base agent).

Webhook -> AI Agent (Tools Agent, Gemini, max 6 iterations, Google Sheets tool on the side)
-> Slack execution log -> webhook reply.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
SYSTEM_PROMPT = (HERE / "system-prompt.md").read_text(encoding="utf-8").strip()
SLACK_CRED_ID = sys.argv[1] if len(sys.argv) > 1 else "SLACK_CRED_ID"

GEMINI_CRED = {"googlePalmApi": {"id": "2GVlidAQSu0k0D6Z", "name": "Google Gemini (AI Studio)"}}
GOOGLE_CRED = {"googleApi": {"id": "Mcf2gbcXp5szqGnr", "name": "Google Sheets - cuenta de servicio n8n-sheets"}}
SLACK_CRED = {"slackApi": {"id": SLACK_CRED_ID, "name": "Slack - clases de música"}}
SHEET_ID = "1CBMpklraqr7U25LbBobRq5IabMv3WH7j8IBNlGN8jB8"

WEBHOOK = "Webhook - mensaje del interesado"
AGENT = "AI Agent - Asistente de consultas"
CHAT = "Google Gemini Chat Model"
TOOL = "consultar_horarios_disponibles"
SLACK = "Slack - log de ejecución"
RESPOND = "Responder al webhook"

TOOL_DESCRIPTION = (
    "Lee la planilla de horarios que la profe mantiene al día y devuelve una fila por horario "
    "con las columnas dia, horario, modalidad (presencial u online) y cupos_libres. "
    "Usala SOLO cuando la persona pregunte qué días u horarios hay, si quedan lugares o cupos, "
    "si puede empezar en un día o franja concreta, o cuando quiera saber en qué horarios se da "
    "una modalidad. Por ejemplo: '¿qué días tenés lugar para guitarra?', '¿hay algo a la "
    "tarde online?', '¿te queda cupo los lunes?'. "
    "NO la uses para precios, instrumentos, frecuencia ni saludos: esos datos ya están en tus "
    "instrucciones. Un horario con cupos_libres = 0 está lleno y no se ofrece. "
    "Es de solo lectura: no sirve para reservar ni anotar a nadie."
)


def node(id_, name, type_, version, position, parameters, credentials=None, **extra):
    n = {"parameters": parameters, "id": f"a1000000-0000-4000-8000-{id_:012d}", "name": name,
         "type": type_, "typeVersion": version, "position": position}
    if credentials:
        n["credentials"] = credentials
    n.update(extra)
    return n


LOG_TEXT = (
    "=*Log del agente de consultas* ({{ $now.setZone('America/Argentina/Buenos_Aires')"
    ".toFormat('yyyy-MM-dd HH:mm') }})\n"
    "*Contacto:* {{ $('" + WEBHOOK + "').item.json.body.contacto }}\n"
    "*Mensaje:* {{ $('" + WEBHOOK + "').item.json.body.mensaje }}\n"
    "*Herramientas usadas:* {{ ($json.intermediateSteps || []).length ? "
    "$json.intermediateSteps.map(s => s.action.tool).join(', ') : 'ninguna' }}\n"
    "*Derivado a la profe:* {{ $json.output.includes('Se lo paso a la profe') ? 'sí' : 'no' }}\n"
    "*Respuesta enviada:* {{ $json.output }}"
)

nodes = [
    node(1, "Nota", "n8n-nodes-base.stickyNote", 1, [-80, -220],
         {"content": "## Checkpoint 1 - Agente base\nEntrada por webhook, AI Agent en modo Tools Agent "
                     "(máx. 6 iteraciones) con Gemini y la planilla de horarios como Tool lateral. "
                     "Cada ejecución deja un log en Slack para supervisión humana.",
          "width": 980, "height": 160, "color": 7}),
    node(2, WEBHOOK, "n8n-nodes-base.webhook", 2.1, [0, 0],
         {"httpMethod": "POST", "path": "pe1-consultas", "responseMode": "responseNode", "options": {}},
         webhookId="a1000000-0000-4000-8000-0000000000aa"),
    node(3, AGENT, "@n8n/n8n-nodes-langchain.agent", 3, [240, 0],
         {"promptType": "define",
          "text": "=Contacto: {{ $json.body.contacto }}\nMensaje: {{ $json.body.mensaje }}",
          "options": {"systemMessage": SYSTEM_PROMPT, "maxIterations": 6,
                      "returnIntermediateSteps": True}}),
    node(4, CHAT, "@n8n/n8n-nodes-langchain.lmChatGoogleGemini", 1, [180, 220],
         {"modelName": "models/gemini-3.5-flash-lite", "options": {"temperature": 0.2}}, GEMINI_CRED),
    node(5, TOOL, "n8n-nodes-base.googleSheetsTool", 4.7, [400, 220],
         {"descriptionType": "manual", "toolDescription": TOOL_DESCRIPTION,
          "authentication": "serviceAccount",
          "documentId": {"__rl": True, "value": SHEET_ID, "mode": "id"},
          "sheetName": {"__rl": True, "value": 359396981, "mode": "list",
                        "cachedResultName": "Horarios_disponibles",
                        "cachedResultUrl": f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/edit#gid=359396981"},
          "options": {}},
         GOOGLE_CRED),
    node(6, SLACK, "n8n-nodes-base.slack", 2.3, [620, 0],
         {"select": "channel",
          "channelId": {"__rl": True, "value": "#clases-log", "mode": "name"},
          "text": LOG_TEXT, "otherOptions": {"includeLinkToWorkflow": False}},
         SLACK_CRED),
    node(7, RESPOND, "n8n-nodes-base.respondToWebhook", 1.5, [840, 0],
         {"respondWith": "json",
          "responseBody": ("={{ { \"to\": $('" + WEBHOOK + "').item.json.body.contacto, "
                           "\"respuesta\": $('" + AGENT + "').item.json.output } }}"),
          "options": {}}),
]

connections = {
    WEBHOOK: {"main": [[{"node": AGENT, "type": "main", "index": 0}]]},
    AGENT: {"main": [[{"node": SLACK, "type": "main", "index": 0}]]},
    CHAT: {"ai_languageModel": [[{"node": AGENT, "type": "ai_languageModel", "index": 0}]]},
    TOOL: {"ai_tool": [[{"node": AGENT, "type": "ai_tool", "index": 0}]]},
    SLACK: {"main": [[{"node": RESPOND, "type": "main", "index": 0}]]},
}

workflow = {"id": "AvzPE1AgenteBase", "name": "Checkpoint 1 - Agente base de consultas de clases",
            "nodes": nodes, "connections": connections, "settings": {"executionOrder": "v1"}}
(HERE / "checkpoint1_lautaro_mongou.json").write_text(json.dumps(workflow, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"written: {len(nodes)} nodes")
