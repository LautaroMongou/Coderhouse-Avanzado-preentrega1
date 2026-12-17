# Checkpoint 1 · Agente base de consultas de clases de música

**Alumno:** Lautaro Mongou · diciembre 2026

Este es el primer agente de mi proyecto integrador. Responde las consultas que le llegan a una profesora particular de
piano, guitarra y violín (presencial y online). Usa su herramienta solo cuando le preguntan por horarios o cupos, y deja
un registro de cada ejecución en Slack.

**Entregable:** [`checkpoint1_lautaro_mongou.json`](checkpoint1_lautaro_mongou.json) (importar en n8n con *Import from File*).

## Cómo está armado

![Lienzo del flujo](capturas/01-lienzo.png)

| Pieza | Configuración |
|-------|---------------|
| Disparador | **Webhook** `POST /pe1-consultas`. Recibe `contacto` y `mensaje`. |
| Cerebro | **AI Agent** en modo Tools Agent, con **Google Gemini Chat Model** (temperatura 0.2). |
| Límite de iteraciones | **Max Iterations = 6**: el agente no puede entrar en un bucle de herramientas. |
| Herramienta | **Google Sheets Tool** `consultar_horarios_disponibles`, de solo lectura, sobre la planilla de horarios de la profe. |
| Observabilidad | **Slack** en el canal `#clases-log`: contacto, mensaje, herramientas usadas, si derivó a la profe y la respuesta. |
| System Prompt | Modular: ROL, ÁMBITO, OBJETIVO, REGLAS, QUÉ NO PODÉS HACER y ESCALAMIENTO ([`system-prompt.md`](system-prompt.md)). |

### Cuándo usa la herramienta

La descripción de la tool le dice que la use **solo** para días, horarios o cupos. Los precios, los instrumentos y la
frecuencia ya están en el System Prompt, así que para esas preguntas no gasta una llamada a la planilla. Un horario con
`cupos_libres = 0` no se ofrece.

## Prueba de punta a punta

Mensaje: *"Hola! qué horarios tenés libres para guitarra online?"*

![Ejecución exitosa](capturas/02-ejecucion.png)

El agente llamó a `consultar_horarios_disponibles`, filtró las franjas online con cupo y respondió:

> ¡Hola! Para guitarra online la profe tiene lugar los martes de 10:00 a 12:00 y los jueves de 15:00 a 17:00 hs. Las
> clases son de 2 horas semanales y cuestan $50.000 por mes. ¿Te sirve alguno de esos horarios para que te anote? 🎸

![Herramienta](capturas/03-herramienta.png)

### Log en Slack

![Log en Slack](capturas/05-log-slack.jpg)

## Configuración del agente

![AI Agent](capturas/04-agente.png)
