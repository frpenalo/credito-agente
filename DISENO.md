# Diseño · agente de crédito, modo personal

Un solo agente de Claude Code que audita los reportes de crédito de Francisco y redacta cartas. Sin RAG, base vectorial, multiagente ni multiusuario: la base legal son 105 reglas en archivos, y las fechas se calculan en código con pruebas.

## Piezas

| Pieza | Dónde | Qué hace |
|---|---|---|
| Base legal | `legal/*.md` + `legal/fuentes/` | Reglas con cita, texto literal y fuente oficial |
| Matriz | `legal/matriz.md` | Qué es disputable, ante quién, con qué evidencia |
| Skill | `skill/SKILL.md` | Las instrucciones del agente |
| Plantillas | `plantillas/*.md` | 6 cartas en inglés con sus citas ya puestas |
| Código | `agente/` | Comprobación de la base, fechas, validador de cartas, seguimiento |
| Pruebas | `pruebas/` | `python -m unittest discover -s pruebas -t .` |
| Casos | `casos/` | Reportes, expedientes y cartas. Fuera de git. |

## Flujo

1. Francisco pone los PDF en `casos/<AAAA-MM-nombre>/reportes/` y dice de dónde salió cada uno (annualcreditreport.com, sitio del buró, IdentityIQ) y en qué fecha.
2. El agente lee los PDF directamente y extrae, por buró: datos personales, cuentas (acreedor, últimos 4, tipo, estado, saldo, límite, fechas de apertura, último pago, primera morosidad, historial de pagos), colecciones, registros públicos y consultas. Cada dato lleva archivo y página.
3. Compara entre burós. Una diferencia es una pista, no un hallazgo, hasta saber cuál versión es la correcta.
4. Clasifica cada posible problema con la matriz y pregunta a Francisco lo que el reporte no puede decir (¿la cuenta es tuya?, ¿pagaste a tiempo?, ¿solicitaste ese crédito?). No supone la respuesta favorable.
5. Escribe `expediente.md` con los hallazgos.
6. Redacta las cartas desde las plantillas en `cartas/` y pasa cada una por `python -m agente.cartas`. Si el validador encuentra un problema, la carta no se entrega.
7. Francisco revisa, firma y envía. El agente nunca envía nada.
8. Francisco avisa la fecha de envío; el agente la registra con `python -m agente.seguimiento registrar` y queda calculado el vencimiento.
9. Al llegar la respuesta o vencer el plazo, el agente propone el siguiente paso según la matriz.

## Expediente por caso

```
casos/2026-12-revision/
  reportes/          PDF tal como se bajaron
  evidencia/         estados de cuenta, comprobantes, avisos de cobradores
  expediente.md      resumen, tabla de cuentas por buró, hallazgos
  cartas/            <tipo>__<destinatario>__<fecha>.md
  seguimiento.json   envíos, recepción, vencimiento, respuesta
```

Cada hallazgo en `expediente.md`:

| Campo | Contenido |
|---|---|
| Descripción | Qué está mal, en una oración |
| Evidencia | Archivo y página del reporte, y documento que lo prueba |
| Fundamento | IDs de la base legal, por ejemplo [FCRA-1681i-a5A] |
| Fuerza | Alta, media o baja, según la matriz |
| Riesgo | Qué puede salir mal al disputar |
| Acción | Carta a quién, o esperar, o buena voluntad, o abogado |

Los datos negativos correctos también se listan, con la fecha en que salen del reporte, para que no se disputen por error.

## Cartas

| Plantilla | Cuándo | Destinatario |
|---|---|---|
| `disputa_buro` | Dato inexacto, incompleto o no verificable | Buró |
| `disputa_directa_acreedor` | Después del buró, sobre la cuenta misma | Acreedor, a la dirección del reporte |
| `validacion_deuda` | Aviso de un cobrador, dentro de sus 30 días | Cobrador |
| `descripcion_procedimiento` | El buró respondió "verificado" | Buró |
| `bloqueo_robo_identidad` | Fraude real y confirmado, con Identity Theft Report | Buró |
| `buena_voluntad` | Dato negativo correcto | Acreedor, sin citas legales |

Las cartas van en inglés. Las direcciones de envío se toman del propio reporte o del sitio oficial del buró el día del envío.

## Calendario de plazos

Todo sale de `agente/plazos.py`; el agente no calcula fechas a mano.

| Plazo | Regla | Fundamento |
|---|---|---|
| Respuesta del buró | 30 días desde que recibe | [FCRA-1681i-a1A] |
| Respuesta del buró, reporte anual gratuito | 45 días | [FCRA-1681j-a3] |
| Respuesta del buró, con información adicional | hasta 45 días | [FCRA-1681i-a1B] |
| Respuesta del acreedor a disputa directa | el mismo del buró | [REGV-1022.43-e] |
| Descripción del procedimiento | 15 días | [FCRA-1681i-a7] |
| Bloqueo por robo de identidad | 4 días hábiles | [FCRA-1681c-2-a] |
| Disputar ante un cobrador | 30 días desde recibir su aviso | [FDCPA-1692g-b] |
| Error de facturación | 60 días desde el estado de cuenta | [FCBA-1666-a] |
| Salida de una colección o charge-off | 7 años + 180 días desde el inicio de la mora | [FCRA-1681c-c1] |
| Salida de otro dato adverso | 7 años | [FCRA-1681c-a5] |

Los plazos corren desde la recepción. Si no hay acuse de recibo, se estiman 5 días hábiles de correo y el seguimiento lo marca como estimado. Ante la duda se toma la fecha más tardía.

## Cómo se evita citar ley inventada

1. Cada regla trae su texto literal y `python -m agente.base` comprueba que ese texto está en la fuente guardada.
2. Las plantillas ya traen las citas; el agente llena datos, no inventa fundamentos.
3. `python -m agente.cartas` rechaza cualquier cita que no sea, letra por letra, la de una entrada citable, y cualquier referencia legal suelta ("FCRA Section 611", "§ 609").
4. El mismo validador rechaza promesas de resultado, amenazas de demanda, reconocimiento de deuda, CPN y robo de identidad fuera de su carta.
5. Lo que no se pudo verificar está en `legal/no-verificado.md` y no se usa.
6. Las pruebas comprueban que todo ID nombrado en la matriz, este documento, la skill y el código existe en la base.

## Lo que el agente no hace

- Disputar datos correctos, ni en masa ni uno por uno.
- Alegar robo de identidad sin confirmación de Francisco.
- CPN, identidades sintéticas o cambios de datos personales para esconder historial.
- Prometer que algo se borra o que el puntaje sube.
- Enviar cartas, llamar o usar portales.
- Dar asesoría legal. Es información; la matriz dice cuándo buscar abogado de consumidor.

## Pendiente

- Probarlo con un reporte real de Francisco. No hay ningún PDF en `casos/` todavía.
- Rutina semanal que corra `python -m agente.seguimiento pendientes`. Tiene sentido activarla cuando salga la primera carta.
- Carta de error de facturación (FCBA): la regla está en la base, falta la plantilla.
