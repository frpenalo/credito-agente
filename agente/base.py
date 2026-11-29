"""Carga y comprueba la base legal de legal/*.md.

Cada entrada empieza con '### ID' y trae campos '- **Campo:** valor'.
Una entrada es valida solo si cada 'Texto fuente' aparece literal en su archivo de fuentes.
"""
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LEGAL = RAIZ / "legal"
NO_SON_ENTRADAS = {"README.md", "matriz.md", "no-verificado.md"}
OBLIGATORIOS = ("Cita", "Tema", "Qué dice", "Plazo", "Texto fuente", "Fuente", "Archivo", "Verificado")
DOMINIOS_OFICIALES = ("law.cornell.edu", "uscode.house.gov", "ecfr.gov", "consumerfinance.gov", "ftc.gov", "ncleg.gov")


def normalizar(texto):
    texto = texto.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", texto).strip()


def cargar_base(carpeta=LEGAL):
    """Devuelve {id: {campo: [valores]}} con todas las entradas."""
    base = {}
    for archivo in sorted(carpeta.glob("*.md")):
        if archivo.name in NO_SON_ENTRADAS:
            continue
        actual = None
        for linea in archivo.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^### (\S+)\s*$", linea)
            if m:
                actual = m.group(1)
                if actual in base:
                    raise ValueError(f"ID repetido: {actual}")
                base[actual] = {"_archivo_md": [archivo.name]}
                continue
            if linea.startswith("#"):
                actual = None
                continue
            m = re.match(r"^- \*\*(.+?):\*\* (.*)$", linea)
            if m and actual:
                base[actual].setdefault(m.group(1), []).append(m.group(2).strip())
    return base


def verificar_base(carpeta=LEGAL):
    """Devuelve la lista de problemas. Lista vacia = base valida."""
    base = cargar_base(carpeta)
    problemas = []
    for id_, e in base.items():
        for campo in OBLIGATORIOS:
            if not e.get(campo):
                problemas.append(f"{id_}: falta el campo '{campo}'")
        for fuente in e.get("Fuente", []):
            if not any(d in fuente for d in DOMINIOS_OFICIALES):
                problemas.append(f"{id_}: la fuente no es oficial: {fuente}")
        for fecha in e.get("Verificado", []):
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", fecha):
                problemas.append(f"{id_}: fecha de verificacion invalida: {fecha}")
        ruta = carpeta / e["Archivo"][0] if e.get("Archivo") else None
        if ruta is None or not ruta.exists():
            problemas.append(f"{id_}: no existe el archivo de fuente")
            continue
        fuente_txt = normalizar(ruta.read_text(encoding="utf-8"))
        for cita in e.get("Texto fuente", []):
            if not (cita.startswith('"') and cita.endswith('"')):
                problemas.append(f"{id_}: el texto fuente debe ir entre comillas")
                continue
            if normalizar(cita[1:-1]) not in fuente_txt:
                problemas.append(f"{id_}: el texto no aparece en {ruta.name}: {cita[:70]}...")
        for texto in e.get("Qué dice", []) + e.get("Plazo", []):
            for ref in re.findall(r"\[([A-Z]+-[^\]\s]+)\]", texto):
                if ref not in base:
                    problemas.append(f"{id_}: referencia a una entrada que no existe: [{ref}]")
    return problemas


def citables(base=None):
    """Entradas que una carta puede citar: las que no son limite interno ni guia."""
    base = base or cargar_base()
    return {i: e for i, e in base.items() if not e.get("Uso")}


if __name__ == "__main__":
    problemas = verificar_base()
    base = cargar_base()
    for p in problemas:
        print("PROBLEMA:", p)
    print(f"{len(base)} entradas, {len(citables(base))} citables, {len(problemas)} problemas")
    sys.exit(1 if problemas else 0)
