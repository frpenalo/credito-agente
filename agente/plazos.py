"""Reglas de fechas y plazos. Cada funcion nombra la entrada de legal/ que la sostiene.

Criterio conservador: ante la duda se calcula la fecha mas tardia, para no acusar
un incumplimiento un dia antes de tiempo.
"""
from datetime import date, timedelta


def sumar_anios(fecha, anios):
    try:
        return fecha.replace(year=fecha.year + anios)
    except ValueError:  # 29 de febrero
        return fecha.replace(year=fecha.year + anios, day=28)


def _n_esimo(anio, mes, dia_semana, n):
    d = date(anio, mes, 1)
    d += timedelta(days=(dia_semana - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def _ultimo(anio, mes, dia_semana):
    d = date(anio + (mes == 12), mes % 12 + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - dia_semana) % 7)


def feriados_federales(anio):
    """Feriados federales de EE. UU. con su dia observado.

    La FCRA no define "business day" en las secciones leidas. Se excluyen fines de
    semana y feriados federales porque eso da la fecha mas tardia.
    """
    fijos = [date(anio, 1, 1), date(anio, 6, 19), date(anio, 7, 4), date(anio, 11, 11), date(anio, 12, 25)]
    observados = set()
    for f in fijos:
        if f.weekday() == 5:
            f -= timedelta(days=1)
        elif f.weekday() == 6:
            f += timedelta(days=1)
        observados.add(f)
    observados |= {
        _n_esimo(anio, 1, 0, 3), _n_esimo(anio, 2, 0, 3), _ultimo(anio, 5, 0),
        _n_esimo(anio, 9, 0, 1), _n_esimo(anio, 10, 0, 2), _n_esimo(anio, 11, 3, 4),
    }
    return observados


def es_dia_habil(fecha):
    return fecha.weekday() < 5 and fecha not in feriados_federales(fecha.year)


def sumar_dias_habiles(fecha, n):
    while n > 0:
        fecha += timedelta(days=1)
        if es_dia_habil(fecha):
            n -= 1
    return fecha


def recepcion_estimada(enviado, dias_correo=5):
    """Sin acuse de recibo, se supone que la carta llego 5 dias habiles despues.
    Es una estimacion: el plazo legal corre desde la recepcion real."""
    return sumar_dias_habiles(enviado, dias_correo)


def vencimiento_reinvestigacion(recibido, reporte_anual_gratuito=False, info_adicional=False):
    """Fecha limite del buro (y del acreedor en disputa directa).

    30 dias desde la recepcion [FCRA-1681i-a1A]; 45 si la disputa nace del reporte
    anual gratuito [FCRA-1681j-a3] o si se mando informacion adicional dentro de
    los 30 dias [FCRA-1681i-a1B]. Mismo plazo para el acreedor [FCRA-1681s-2-a8E],
    [FCRA-1681s-2-b], [REGV-1022.43-e].
    """
    dias = 45 if (reporte_anual_gratuito or info_adicional) else 30
    return recibido + timedelta(days=dias)


def vencimiento_descripcion_procedimiento(recibido):
    """15 dias desde que el buro recibe la solicitud [FCRA-1681i-a7]."""
    return recibido + timedelta(days=15)


def vencimiento_bloqueo_robo(recibido):
    """4 dias habiles desde que el buro recibe el paquete completo [FCRA-1681c-2-a]."""
    return sumar_dias_habiles(recibido, 4)


def limite_validacion(aviso_recibido):
    """Ultimo dia para que la disputa escrita obligue al cobrador a parar:
    30 dias desde que se recibe el aviso [FDCPA-1692g-b]. Si el aviso trae impresa
    la fecha de fin del periodo de validacion, manda esa fecha [REGF-1006.34-b5]."""
    return aviso_recibido + timedelta(days=30)


def plazos_error_facturacion(estado_enviado, aviso_recibido=None):
    """[FCBA-1666-a]: el aviso debe llegar al acreedor a 60 dias del envio del
    estado; acuse a 30 dias y resolucion a 90 dias como maximo desde que lo recibe."""
    r = {"limite_para_avisar": estado_enviado + timedelta(days=60)}
    if aviso_recibido:
        r["acuse"] = aviso_recibido + timedelta(days=30)
        r["resolucion_maxima"] = aviso_recibido + timedelta(days=90)
    return r


def fecha_obsolescencia(tipo, fecha):
    """Primer dia en que el dato ya no puede aparecer en un reporte comun.

    tipo 'coleccion' o 'charge_off': fecha = inicio de la morosidad; 7 anios mas
      180 dias [FCRA-1681c-a4], [FCRA-1681c-c1].
    tipo 'adverso': fecha = fecha del dato (por ejemplo el pago tardio); 7 anios
      [FCRA-1681c-a5].
    tipo 'bancarrota': fecha = orden de alivio o adjudicacion; 10 anios [FCRA-1681c-a1].
    No aplica a reportes para credito de $150,000 o mas, ni empleo de $75,000 o mas
    [FCRA-1681c-b].
    """
    if tipo in ("coleccion", "charge_off"):
        return sumar_anios(fecha + timedelta(days=180), 7) + timedelta(days=1)
    if tipo == "adverso":
        return sumar_anios(fecha, 7) + timedelta(days=1)
    if tipo == "bancarrota":
        return sumar_anios(fecha, 10) + timedelta(days=1)
    raise ValueError(f"tipo desconocido: {tipo}")


def es_obsoleto(tipo, fecha, hoy):
    return hoy >= fecha_obsolescencia(tipo, fecha)


PRESCRIPCION_NC = {
    "contrato": (3, "NC-1-52-1"),
    "venta_de_bienes": (4, "NC-25-2-725"),
    "sentencia": (10, "NC-1-47"),
    "instrumento_sellado": (10, "NC-1-47"),
}


def prescripcion_nc_estimada(tipo, fecha_incumplimiento):
    """Estimacion general de la prescripcion en Carolina del Norte.

    Es solo una guia: pagos, reconocimientos escritos [NC-1-26], el contrato y el
    estado aplicable pueden cambiar la fecha. Antes de actuar, abogado.
    """
    anios, entrada = PRESCRIPCION_NC[tipo]
    return sumar_anios(fecha_incumplimiento, anios), entrada


def limite_demanda_fcra(descubrimiento, violacion):
    """Lo que ocurra primero: 2 anios desde el descubrimiento o 5 desde la violacion [FCRA-1681p]."""
    return min(sumar_anios(descubrimiento, 2), sumar_anios(violacion, 5))


def limite_demanda_fdcpa(violacion):
    """1 anio desde la violacion [FDCPA-1692k]."""
    return sumar_anios(violacion, 1)
