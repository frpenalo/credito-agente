# Base legal verificada

Reglas que el agente puede usar. Cada una se leyó en su fuente oficial; nada viene de memoria.

| Archivo | Contenido |
|---|---|
| [fcra.md](fcra.md) | Fair Credit Reporting Act, 15 U.S.C. § 1681 y siguientes |
| [fdcpa.md](fdcpa.md) | Fair Debt Collection Practices Act, 15 U.S.C. § 1692 y siguientes |
| [fcba.md](fcba.md) | Fair Credit Billing Act, 15 U.S.C. § 1666 y 1666a, y 12 CFR 1026.13 |
| [croa.md](croa.md) | 15 U.S.C. § 1679b(a): límites que aplican a cualquier persona |
| [reg-v.md](reg-v.md) | Regulation V, 12 CFR 1022 |
| [reg-f.md](reg-f.md) | Regulation F, 12 CFR 1006 |
| [nc.md](nc.md) | Carolina del Norte: prescripción, cobranza, congelamiento, robo de identidad |
| [guias.md](guias.md) | Guías del CFPB (no son ley, no se citan) |
| [matriz.md](matriz.md) | Qué es disputable, ante quién y con qué fundamento |
| [no-verificado.md](no-verificado.md) | Lo que NO se pudo verificar o resultó falso. No se usa. |
| `fuentes/` | Texto de cada sección tal como se bajó de la fuente oficial |

## Formato de una entrada

```
### ID
- **Cita:** la cita exacta que puede ir en una carta
- **Tema:** de qué trata
- **Qué dice:** resumen en español
- **Plazo:** el plazo, o "No aplica"
- **Uso:** (opcional) si existe, la entrada NO se cita en cartas
- **Texto fuente:** "cita literal en inglés" (puede haber varias)
- **Fuente:** URL oficial
- **Archivo:** fuentes/archivo.txt
- **Verificado:** fecha en que se leyó
```

## Reglas

1. Una carta solo cita entradas de esta base que no tengan el campo "Uso". Si la regla no está aquí, no se cita.
2. Cada "Texto fuente" debe aparecer literal en su archivo de `fuentes/`. Se comprueba con `python -m agente.base`, que debe terminar en 0 problemas.
3. Para agregar una regla: bajar la sección de la fuente oficial a `fuentes/`, escribir la entrada con su texto literal y correr la comprobación.
4. Las leyes cambian. Antes de usar la base con más de 6 meses desde la fecha "Verificado", volver a bajar las fuentes y comparar.
5. Jurisprudencia queda fuera. Donde el alcance de una regla depende de tribunales, la entrada lo dice y el agente recomienda abogado.

Fuentes aceptadas: law.cornell.edu o uscode.house.gov, ecfr.gov, consumerfinance.gov, ftc.gov, ncleg.gov.
