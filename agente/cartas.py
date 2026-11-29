"""Valida una carta antes de que Francisco la revise.

Regla dura: toda cita legal de la carta debe ser, letra por letra, la 'Cita' de una
entrada citable de legal/. Uso: python -m agente.cartas ruta/carta.md [tipo]
"""
import re
import sys
from pathlib import Path

from agente.base import cargar_base, citables, normalizar

_SUB = r"(?:\([0-9A-Za-z]+\))*"
PATRON_CITA = re.compile(
    r"\d+ U\.S\.C\. § \d+[a-z]?(?:-\d+)?" + _SUB
    + r"|\d+ C\.F\.R\. § \d+\.\d+" + _SUB
    + r"|N\.C\. Gen\. Stat\. § [0-9A-Z]+(?:[-.][0-9A-Z]+)*" + _SUB
)
# Cualquier rastro de cita legal que no tenga el formato exacto de la base.
PATRON_SUELTO = re.compile(
    r"§|U\.?S\.?C\b|C\.?F\.?R\b|Gen\. Stat|G\.S\.|\b(?:FCRA|FDCPA|FCBA|CROA)\s+(?:Section|Sec\.)|\bSection \d", re.I
)
PROHIBIDO = {
    r"\bguarantee": "promete un resultado",
    r"(?:raise|increase|boost)\w* (?:my|your|the) (?:credit )?score": "promete subir el puntaje",
    r"\bCPN\b|credit privacy number|credit profile number": "menciona CPN",
    r"\b(?:sue|lawsuit|litigation|legal action)\b": "amenaza con demandar",
    r"I (?:owe|acknowledge) (?:this|the) debt|I (?:will|promise to) pay": "reconoce la deuda o promete pagar",
}
TIPOS_ROBO = {"bloqueo_robo_identidad"}
MARCADOR = re.compile(r"\{\{[^}]+\}\}")


def extraer_citas(texto):
    return [normalizar(c) for c in PATRON_CITA.findall(texto)]


def validar_carta(texto, tipo="disputa_buro", base=None, permitir_marcadores=False):
    """Devuelve la lista de problemas. Lista vacia = la carta puede pasar a revision."""
    permitidas = {normalizar(e["Cita"][0]) for e in citables(base or cargar_base()).values()}
    problemas = []
    for cita in extraer_citas(texto):
        if cita not in permitidas:
            problemas.append(f"cita que no esta en la base verificada: {cita}")
    resto = PATRON_CITA.sub(" ", texto)
    for m in PATRON_SUELTO.finditer(resto):
        problemas.append(f"referencia legal con formato no reconocido cerca de: '{resto[max(0, m.start() - 25):m.end() + 25].strip()}'")
    for patron, motivo in PROHIBIDO.items():
        if re.search(patron, texto, re.I):
            problemas.append(f"frase prohibida: {motivo}")
    if tipo not in TIPOS_ROBO and re.search(r"identity theft|fraudulent account|not my account due to fraud", texto, re.I):
        problemas.append("habla de robo de identidad en una carta que no es de ese tipo")
    if tipo == "buena_voluntad" and extraer_citas(texto):
        problemas.append("la carta de buena voluntad no cita ley")
    if not permitir_marcadores and MARCADOR.search(texto):
        problemas.append("quedan campos sin llenar: " + ", ".join(sorted(set(MARCADOR.findall(texto)))))
    return problemas


if __name__ == "__main__":
    ruta = Path(sys.argv[1])
    tipo = sys.argv[2] if len(sys.argv) > 2 else ruta.stem.split("__")[0]
    problemas = validar_carta(ruta.read_text(encoding="utf-8"), tipo)
    for p in problemas:
        print("PROBLEMA:", p)
    print("OK: todas las citas estan en la base" if not problemas else f"{len(problemas)} problemas. La carta NO se envia.")
    sys.exit(1 if problemas else 0)
