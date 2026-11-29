# credito-agente

Agente de Claude Code que audita los reportes de crédito de Francisco y redacta cartas de disputa con base legal verificada. Solo modo personal. Es información, no asesoría legal.

- Cómo funciona: [DISENO.md](DISENO.md)
- Instrucciones del agente: [skill/SKILL.md](skill/SKILL.md)
- Base legal y matriz: [legal/README.md](legal/README.md), [legal/matriz.md](legal/matriz.md)
- Por qué no hay modo profesional: [MODO_PROFESIONAL.md](MODO_PROFESIONAL.md)

## Uso

1. Poner los PDF en `casos/<AAAA-MM-nombre>/reportes/`.
2. En Claude Code, dentro de esta carpeta: "revisa mis reportes de crédito del caso <nombre>".
3. Revisar el expediente y las cartas, firmar y enviar por correo certificado.
4. Avisar la fecha de envío para que quede el vencimiento.

## Comprobaciones

```
python -m agente.base                          # cada texto literal está en su fuente
python -m unittest discover -s pruebas -t .    # fechas, validador y plantillas
python -m agente.seguimiento pendientes        # plazos abiertos
```

Requiere Python 3.10 o más. Sin dependencias.

## Privacidad

`casos/` y todo `*.pdf` están en `.gitignore`. Ahí viven los reportes, expedientes y cartas con datos personales. No subir este repositorio a ningún servicio sin revisar antes `git status`.
