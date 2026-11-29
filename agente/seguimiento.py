"""Registro de envios y vencimientos de un caso, en casos/<caso>/seguimiento.json.

Uso:
  python -m agente.seguimiento registrar <caso> <carta> <tipo> <enviado AAAA-MM-DD>
         [--recibido AAAA-MM-DD] [--reporte-anual] [--info-adicional] [--guia NUMERO]
  python -m agente.seguimiento recibido <caso> <carta> <AAAA-MM-DD>
  python -m agente.seguimiento respuesta <caso> <carta> <AAAA-MM-DD> <resultado>
  python -m agente.seguimiento pendientes [AAAA-MM-DD]
"""
import json
import sys
from datetime import date
from pathlib import Path

from agente import plazos

CASOS = Path(__file__).resolve().parent.parent / "casos"

# tipo de carta -> (funcion de vencimiento, entrada legal del plazo). None = sin plazo legal.
PLAZO_POR_TIPO = {
    "disputa_buro": "FCRA-1681i-a1A",
    "disputa_directa_acreedor": "REGV-1022.43-e",
    "descripcion_procedimiento": "FCRA-1681i-a7",
    "bloqueo_robo_identidad": "FCRA-1681c-2-a",
    "validacion_deuda": None,
    "buena_voluntad": None,
}


def calcular(envio):
    """Agrega 'recibido_para_calculo', 'vence' y 'fundamento_plazo' a un envio."""
    enviado = date.fromisoformat(envio["enviado"])
    real = envio.get("recibido")
    recibido = date.fromisoformat(real) if real else plazos.recepcion_estimada(enviado)
    tipo = envio["tipo"]
    if tipo in ("disputa_buro", "disputa_directa_acreedor"):
        vence = plazos.vencimiento_reinvestigacion(recibido, envio.get("reporte_anual", False), envio.get("info_adicional", False))
        fundamento = "FCRA-1681j-a3" if envio.get("reporte_anual") and tipo == "disputa_buro" else PLAZO_POR_TIPO[tipo]
    elif tipo == "descripcion_procedimiento":
        vence, fundamento = plazos.vencimiento_descripcion_procedimiento(recibido), PLAZO_POR_TIPO[tipo]
    elif tipo == "bloqueo_robo_identidad":
        vence, fundamento = plazos.vencimiento_bloqueo_robo(recibido), PLAZO_POR_TIPO[tipo]
    elif tipo in PLAZO_POR_TIPO:
        vence, fundamento = None, None
    else:
        raise ValueError(f"tipo de carta desconocido: {tipo}")
    envio["recibido_para_calculo"] = recibido.isoformat()
    envio["recepcion_es_estimada"] = not real
    envio["vence"] = vence.isoformat() if vence else None
    envio["fundamento_plazo"] = fundamento
    return envio


def _ruta(caso):
    return CASOS / caso / "seguimiento.json"


def leer(caso):
    r = _ruta(caso)
    return json.loads(r.read_text(encoding="utf-8")) if r.exists() else []


def guardar(caso, envios):
    r = _ruta(caso)
    r.parent.mkdir(parents=True, exist_ok=True)
    r.write_text(json.dumps(envios, indent=2, ensure_ascii=False), encoding="utf-8")


def pendientes(hoy, envios):
    """Envios sin respuesta, con los dias que faltan (negativo = vencido)."""
    salida = []
    for e in envios:
        if e.get("respuesta") or not e.get("vence"):
            continue
        salida.append({**e, "dias_restantes": (date.fromisoformat(e["vence"]) - hoy).days})
    return sorted(salida, key=lambda e: e["vence"])


def main(args):
    if not args:
        print(__doc__)
        return 1
    orden = args[0]
    if orden == "registrar":
        caso, carta, tipo, enviado = args[1:5]
        envio = {"carta": carta, "tipo": tipo, "enviado": enviado, "reporte_anual": "--reporte-anual" in args,
                 "info_adicional": "--info-adicional" in args}
        for bandera, campo in (("--recibido", "recibido"), ("--guia", "guia")):
            if bandera in args:
                envio[campo] = args[args.index(bandera) + 1]
        envios = [e for e in leer(caso) if e["carta"] != carta] + [calcular(envio)]
        guardar(caso, envios)
        print(json.dumps(envios[-1], indent=2, ensure_ascii=False))
    elif orden in ("recibido", "respuesta"):
        caso, carta, fecha = args[1:4]
        envios = leer(caso)
        for e in envios:
            if e["carta"] == carta:
                if orden == "recibido":
                    e["recibido"] = fecha
                    calcular(e)
                else:
                    e["respuesta"] = {"fecha": fecha, "resultado": " ".join(args[4:])}
                print(json.dumps(e, indent=2, ensure_ascii=False))
        guardar(caso, envios)
    elif orden == "pendientes":
        hoy = date.fromisoformat(args[1]) if len(args) > 1 else date.today()
        for carpeta in sorted(CASOS.glob("*/seguimiento.json")):
            for e in pendientes(hoy, leer(carpeta.parent.name)):
                estado = "VENCIDO" if e["dias_restantes"] < 0 else f"faltan {e['dias_restantes']} dias"
                aviso = " (recepcion estimada, confirmar con el acuse)" if e["recepcion_es_estimada"] else ""
                print(f"{carpeta.parent.name} | {e['carta']} | vence {e['vence']} | {estado}{aviso}")
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
