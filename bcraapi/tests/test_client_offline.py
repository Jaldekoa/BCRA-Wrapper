"""
Tests offline de las APIs que usan `get_from_bcra`: Estadísticas, Cheques, Estadísticas Cambiarias, Central de Deudores y Transparencia.

Las respuestas son recortes de respuestas reales, salvo las de Central de Deudores y las señaladas como sintéticas, que son ficticias.
"""
import pandas as pd
import pytest
import requests
from pandas.api.types import is_datetime64_any_dtype, is_numeric_dtype

from bcraapi import centraldeudores, cheques, estadisticas, estadisticascambiarias, get_from_bcra, transparencia
from bcraapi.tests.simulacion import ApiSimulada

pytestmark = pytest.mark.offline

BASE = "https://api.bcra.gob.ar"
CUIT_FICTICIO = 20000000001


@pytest.fixture
def api(monkeypatch):
    simulada = ApiSimulada()
    monkeypatch.setattr("bcraapi.client.requests.get", simulada.get)
    return simulada


def ok(results):
    return {"status": 200, "results": results}


def pierde_registros(motivo):
    # raises=AssertionError: cualquier otro error es un fallo del test, no el defecto conocido.
    # strict=True: al corregir el defecto el test falla hasta que se quite esta marca.
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=f"Defecto conocido en __flatten_dict: {motivo}")


# --- Petición ---

@pytest.mark.parametrize("llamada, ruta, query", [
    (lambda: estadisticas.monetarias(), "/estadisticas/v4.0/Monetarias", {}),
    (lambda: estadisticas.monetarias(id_variable=1, categoria="Principales Variables", periodicidad="D", moneda="ML", tipo_serie="Saldos",
                                     unidad_expresion="En millones de USD", offset=0, limit=10),
     "/estadisticas/v4.0/Monetarias",
     {"idVariable": "1", "categoria": "Principales Variables", "periodicidad": "D", "moneda": "ML", "tipoSerie": "Saldos",
      "unidadExpresion": "En millones de USD", "offset": "0", "limit": "10"}),
    (lambda: estadisticas.datos_monetarias(1), "/estadisticas/v4.0/Monetarias/1", {}),
    (lambda: estadisticas.datos_monetarias(1, desde="2024-02-01", hasta="2024-02-09", offset=5, limit=100),
     "/estadisticas/v4.0/Monetarias/1", {"desde": "2024-02-01", "hasta": "2024-02-09", "offset": "5", "limit": "100"}),
    (lambda: estadisticas.metodologia(), "/estadisticas/v4.0/metodologia", {}),
    (lambda: estadisticas.metodologia(1, offset=5, limit=100), "/estadisticas/v4.0/metodologia/1", {"offset": "5", "limit": "100"}),
    (lambda: cheques.entidades(), "/cheques/v1.0/entidades", {}),
    (lambda: cheques.denunciados(11, 20377516), "/cheques/v1.0/denunciados/11/20377516", {}),
    (lambda: estadisticascambiarias.maestros_divisas(), "/estadisticascambiarias/v1.0/Maestros/Divisas", {}),
    (lambda: estadisticascambiarias.cotizaciones(), "/estadisticascambiarias/v1.0/Cotizaciones", {}),
    (lambda: estadisticascambiarias.cotizaciones(fecha="2024-06-12"),
     "/estadisticascambiarias/v1.0/Cotizaciones", {"fecha": "2024-06-12"}),
    (lambda: estadisticascambiarias.cotizaciones_moneda("EUR", fecha_desde="2024-06-10", fecha_hasta="2024-06-14", limit=100, offset=5),
     "/estadisticascambiarias/v1.0/Cotizaciones/EUR",
     {"fechaDesde": "2024-06-10", "fechaHasta": "2024-06-14", "limit": "100", "offset": "5"}),
    (lambda: centraldeudores.deudas(CUIT_FICTICIO), f"/centraldedeudores/v1.0/Deudas/{CUIT_FICTICIO}", {}),
    (lambda: centraldeudores.deudas_historicas(CUIT_FICTICIO), f"/centraldedeudores/v1.0/Deudas/Historicas/{CUIT_FICTICIO}", {}),
    (lambda: centraldeudores.cheques_rechazados(CUIT_FICTICIO), f"/centraldedeudores/v1.0/Deudas/ChequesRechazados/{CUIT_FICTICIO}", {}),
])
def test_peticion(api, llamada, ruta, query):
    api.responde(ok([]))
    llamada()
    assert api.url_sin_query == BASE + ruta
    assert api.query == query
    assert api.peticion["timeout"] is not None


TRANSPARENCIA = [
    (transparencia.cajas_ahorros, "CajasAhorros"),
    (transparencia.paquetes_productos, "PaquetesProductos"),
    (transparencia.plazos_fijos, "PlazosFijos"),
    (transparencia.prestamos_prendarios, "Prestamos/Prendarios"),
    (transparencia.prestamos_hipotecarios, "Prestamos/Hipotecarios"),
    (transparencia.prestamos_personales, "Prestamos/Personales"),
    (transparencia.tarjetas_credito, "TarjetasCredito"),
]


@pytest.mark.parametrize("funcion, recurso", TRANSPARENCIA)
@pytest.mark.parametrize("filtro, query", [({}, {}), ({"codigo_entidad": 7}, {"codigoEntidad": "7"}), ({"codigo_entidad": None}, {})])
def test_peticion_transparencia(api, funcion, recurso, filtro, query):
    api.responde(ok([]))
    assert funcion(**filtro).empty
    assert api.url_sin_query == f"{BASE}/transparencia/v1.0/{recurso}"
    assert api.query == query


# --- Contenido y tipos de las respuestas planas ---

def comprobar(df, esperado, numericas=(), fechas=()):
    """`esperado` son las filas completas de la respuesta: no puede faltar ni sobrar ninguna fila ni columna."""
    assert set(df.columns) == set(esperado[0])
    obtenido = [{k: None if pd.isna(v) else v for k, v in fila.items()} for fila in df.to_dict("records")]
    assert obtenido == [{k: pd.Timestamp(v) if k in fechas and v else v for k, v in fila.items()} for fila in esperado]
    for col in numericas:
        assert is_numeric_dtype(df[col]), col
    for col in fechas:
        assert is_datetime64_any_dtype(df[col]), col


def test_monetarias(api):
    filas = [
        {"idVariable": 1, "descripcion": "Reservas internacionales", "categoria": "Principales Variables", "tipoSerie": "Saldos",
         "periodicidad": "D", "unidadExpresion": "En millones de USD", "moneda": "ME", "primerFechaInformada": "1996-01-03",
         "ultFechaInformada": "2026-12-17", "ultValorInformado": 51577.0},
        {"idVariable": 4, "descripcion": "Tipo de cambio minorista (promedio vendedor)", "categoria": "Principales Variables",
         "tipoSerie": "Tipo de cambio", "periodicidad": "D", "unidadExpresion": "Pesos argentinos por dólar estadounidense", "moneda": "ML",
         "primerFechaInformada": "2010-06-01", "ultFechaInformada": "2026-12-21", "ultValorInformado": 1652.6},
    ]
    api.responde(ok(filas))
    comprobar(estadisticas.monetarias(), filas, ["idVariable", "ultValorInformado"], ["primerFechaInformada", "ultFechaInformada"])


def test_metodologia(api):
    filas = [{"id": 1, "detalle": "Información diaria del saldo de reservas internacionales."}]
    api.responde(ok(filas))
    comprobar(estadisticas.metodologia(1), filas, ["id"])


def test_entidades(api):
    filas = [{"codigoEntidad": 297, "denominacion": "BANCO BANEX S.A."}, {"codigoEntidad": 11, "denominacion": "BANCO DE LA NACION ARGENTINA"}]
    api.responde(ok(filas))
    comprobar(cheques.entidades(), filas, ["codigoEntidad"])


def test_maestros_divisas(api):
    filas = [{"codigo": "ARS", "denominacion": "PESO"}, {"codigo": "EUR", "denominacion": "EURO"}]
    api.responde(ok(filas))
    comprobar(estadisticascambiarias.maestros_divisas(), filas)


def test_cotizaciones_moneda(api):
    detalles = [("2024-06-14", 1.0698, 966.5643), ("2024-06-13", 1.0742, 968.9284)]
    api.responde(ok([{"fecha": fecha, "detalle": [{"codigoMoneda": "EUR", "descripcion": "EURO", "tipoPase": pase, "tipoCotizacion": cotizacion}]}
                     for fecha, pase, cotizacion in detalles]))
    esperado = [{"fecha": fecha, "codigoMoneda": "EUR", "descripcion": "EURO", "tipoPase": pase, "tipoCotizacion": cotizacion}
                for fecha, pase, cotizacion in detalles]
    comprobar(estadisticascambiarias.cotizaciones_moneda("EUR"), esperado, ["tipoPase", "tipoCotizacion"], ["fecha"])


def test_denunciados_con_un_solo_detalle(api):
    # Número de cuenta ficticio
    cheque = {"numeroCheque": 20377516, "denunciado": True, "fechaProcesamiento": "2026-12-21",
              "denominacionEntidad": "BANCO DE LA NACION ARGENTINA"}
    detalle = {"sucursal": 524, "numeroCuenta": 1111111111, "causal": "Denunciado por tercero"}
    api.responde(ok({**cheque, "detalles": [detalle]}))
    comprobar(cheques.denunciados(11, 20377516), [{**cheque, **detalle}],
              ["numeroCheque", "sucursal", "numeroCuenta"], ["fechaProcesamiento"])


ENTIDAD = {"codigoEntidad": 7, "descripcionEntidad": "BANCO DE GALICIA Y BUENOS AIRES S.A.", "fechaInformacion": "2026-09-03"}
PRODUCTO = {**ENTIDAD, "nombreCompleto": "PRODUCTO", "nombreCorto": "PROD", "territorioValidez": "0", "masInformacion": None}
CLIENTE = {"ingresoMinimoMensual": 310000, "antiguedadLaboralMinimaMeses": 12, "edadMaximaSolicitada": 55}
PRESTAMO = {**PRODUCTO, **CLIENTE, "denominacion": "UVA", "montoMaximoOtorgable": 316000000, "plazoMaximoOtorgable": 240,
            "relacionCuotaIngreso": 25.0, "beneficiario": "Clientes que acrediten sueldos en la entidad",
            "cargoMaximoCancelacionAnticipada": 4.0, "tasaEfectivaAnualMaxima": 7.76, "tipoTasa": "Fija",
            "costoFinancieroEfectivoTotalMaximo": 10.0, "cuotaInicial": 8235.0}


@pytest.mark.parametrize("funcion, fila", [
    (transparencia.cajas_ahorros, {**ENTIDAD, "procesoSimplificadoDebidaDiligencia": "SI"}),
    (transparencia.paquetes_productos, {**PRODUCTO, **CLIENTE, "comisionMaximaMantenimiento": 50800.0, "segmento": "Premium gold",
                                        "beneficiarios": "Personas humanas", "productosIntegrantes": "CAJA DE AHORRO DOLARES"}),
    (transparencia.plazos_fijos, {**PRODUCTO, "denominacion": None, "montoMinimoInvertir": 100, "plazoMinimoInvertirDias": 4,
                                  "canalConstitucion": "Home banking", "tasaEfectivaAnualMinima": 22.12}),
    (transparencia.prestamos_prendarios, {**PRESTAMO, "relacionMontoTasacion": 80.0, "montoMinimoOtorgable": 1000000,
                                          "destinoFondos": "Adquisición automotores 0 km"}),
    (transparencia.prestamos_hipotecarios, {**PRESTAMO, "relacionMontoTasacion": 70.0, "destinoFondos": "Vivienda propia"}),
    (transparencia.prestamos_personales, {**PRESTAMO, "montoMinimoOtorgable": 1000}),
    (transparencia.tarjetas_credito, {**PRODUCTO, **CLIENTE, "comisionMaximaAdministracionMantenimiento": 32000.0,
                                      "comisionMaximaRenovacion": 582300.0, "tasaEfectivaAnualMaximaFinanciacion": 105.81,
                                      "tasaEfectivaAnualMaximaAdelantoEfectivo": 105.81, "segmento": "Premium"}),
])
def test_transparencia(api, funcion, fila):
    filas = [fila, {**fila, "codigoEntidad": 11, "fechaInformacion": "2017-03-27"}]
    api.responde(ok(filas))
    numericas = [k for k, v in fila.items() if isinstance(v, (int, float))]
    comprobar(funcion(), filas, numericas, ["fechaInformacion"])


def test_convierte_numeros_recibidos_como_texto(api):
    # Sintético: la API real envía números, pero la conversión no debe depender de ello
    api.responde(ok([{"idVariable": "1", "ultValorInformado": "51577.5"}]))
    comprobar(estadisticas.monetarias(), [{"idVariable": 1, "ultValorInformado": 51577.5}], ["idVariable", "ultValorInformado"])


# --- Errores ---

def test_404_devuelve_vacio(api):
    api.responde({"status": 404, "errorMessages": ["No se encontró datos para la identificación ingresada."]}, status=404, reason="Not Found")
    assert centraldeudores.deudas(CUIT_FICTICIO).empty


@pytest.mark.parametrize("cuerpo, status, mensaje", [
    ({"status": 400, "errorMessages": ["Parámetro erróneo: Validar formato fecha hasta."]}, 400, "400.*Validar formato fecha hasta"),
    ({"status": 500, "errorMessages": ["Se produjo un error al ejecutar la acción."]}, 500, "500.*Se produjo un error"),
    ("<html>Too Many Requests</html>", 429, "429"),
    ("<html>Service Unavailable</html>", 503, "503"),
])
def test_error_http(api, cuerpo, status, mensaje):
    api.responde(cuerpo, status=status, reason="Error")
    with pytest.raises(Exception, match=mensaje):
        estadisticas.datos_monetarias(1)


def test_200_que_no_es_json(api):
    api.responde("<html>Mantenimiento</html>")
    with pytest.raises(ValueError):
        estadisticas.monetarias()


@pytest.mark.parametrize("excepcion", [requests.exceptions.ConnectTimeout, requests.exceptions.ConnectionError])
def test_error_de_red_no_se_oculta(api, excepcion):
    api.falla(excepcion("fallo simulado"))
    with pytest.raises(excepcion):
        get_from_bcra("/estadisticas/v4.0/Monetarias")


@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="Defecto conocido en __connect_to_api: con errorMessages null se lanza un TypeError que oculta el error HTTP")
def test_error_con_errormessages_nulo(api):
    # Sintético: las especificaciones OpenAPI declaran errorMessages como nullable
    api.responde({"status": 500, "errorMessages": None}, status=500, reason="Internal Server Error")
    with pytest.raises(Exception) as error:
        estadisticas.monetarias()
    assert "500" in str(error.value)


# --- Respuestas anidadas: cada registro de la respuesta debe tener su fila ---

def registros(df, columnas):
    """Registros sin orden, para no imponer uno a la futura corrección."""
    return sorted(df[columnas].astype(str).itertuples(index=False, name=None))


@pierde_registros("deudas() solo conserva la última entidad")
def test_deudas_no_pierde_registros(api):
    def entidad(nombre, monto):
        return {"entidad": nombre, "situacion": 1, "fechaSit1": "2020-01-31", "monto": monto, "diasAtrasoPago": 0, "refinanciaciones": False,
                "recategorizacionOblig": False, "situacionJuridica": False, "irrecDisposicionTecnica": False, "enRevision": False, "procesoJud": False}
    api.responde(ok({"identificacion": CUIT_FICTICIO, "denominacion": "PERSONA FICTICIA", "periodos": [
        {"periodo": "202610", "entidades": [entidad("BANCO FICTICIO A", 10.5), entidad("BANCO FICTICIO B", 20.5)]}]}))
    df = centraldeudores.deudas(CUIT_FICTICIO)
    assert registros(df, ["periodo", "entidad", "monto"]) == [("202610", "BANCO FICTICIO A", "10.5"), ("202610", "BANCO FICTICIO B", "20.5")]


@pierde_registros("deudas_historicas() solo conserva la última entidad del último período")
def test_deudas_historicas_no_pierde_registros(api):
    def periodo(nombre, *entidades):
        return {"periodo": nombre, "entidades": [{"entidad": e, "situacion": 1, "monto": m, "enRevision": False, "procesoJud": False}
                                                 for e, m in entidades]}
    api.responde(ok({"identificacion": CUIT_FICTICIO, "denominacion": "PERSONA FICTICIA", "periodos": [
        periodo("202610", ("BANCO FICTICIO A", 10.5), ("BANCO FICTICIO B", 20.5)), periodo("202609", ("BANCO FICTICIO A", 30.5))]}))
    df = centraldeudores.deudas_historicas(CUIT_FICTICIO)
    assert registros(df, ["periodo", "entidad", "monto"]) == [
        ("202609", "BANCO FICTICIO A", "30.5"), ("202610", "BANCO FICTICIO A", "10.5"), ("202610", "BANCO FICTICIO B", "20.5")]


@pierde_registros("cheques_rechazados() solo conserva el último cheque de la última causal")
def test_cheques_rechazados_no_pierde_registros(api):
    # Estructura del manual del BCRA
    def cheque(numero):
        return {"nroCheque": numero, "fechaRechazo": "2024-04-08", "monto": 1000.0, "fechaPago": None, "fechaPagoMulta": None,
                "estadoMulta": "IMPAGA", "ctaPersonal": False, "denomJuridica": None, "enRevision": False, "procesoJud": False}
    api.responde(ok({"identificacion": CUIT_FICTICIO, "denominacion": "PERSONA FICTICIA", "causales": [
        {"causal": "SIN FONDOS", "entidades": [{"entidad": 1, "detalle": [cheque(101), cheque(102)]}, {"entidad": 2, "detalle": [cheque(201)]}]},
        {"causal": "DEFECTOS FORMALES", "entidades": [{"entidad": 1, "detalle": [cheque(301)]}]}]}))
    df = centraldeudores.cheques_rechazados(CUIT_FICTICIO)
    assert registros(df, ["causal", "entidad", "nroCheque"]) == [
        ("DEFECTOS FORMALES", "1", "301"), ("SIN FONDOS", "1", "101"), ("SIN FONDOS", "1", "102"), ("SIN FONDOS", "2", "201")]


@pierde_registros("datos_monetarias() solo conserva la última fecha")
def test_datos_monetarias_no_pierde_registros(api):
    api.responde(ok([{"idVariable": 1, "detalle": [{"fecha": "2024-02-09", "valor": 26502.5}, {"fecha": "2024-02-08", "valor": 26377.5}]}]))
    df = estadisticas.datos_monetarias(1)
    assert registros(df, ["idVariable", "fecha", "valor"]) == [("1", "2024-02-08", "26377.5"), ("1", "2024-02-09", "26502.5")]


@pierde_registros("cotizaciones() solo conserva la última moneda")
def test_cotizaciones_no_pierde_registros(api):
    api.responde(ok({"fecha": "2024-06-12", "detalle": [
        {"codigoMoneda": "AUD", "descripcion": "DOLAR AUSTRALIA", "tipoPase": 0.6686, "tipoCotizacion": 602.7429},
        {"codigoMoneda": "BRL", "descripcion": "REAL", "tipoPase": 0.185915, "tipoCotizacion": 167.602439}]}))
    df = estadisticascambiarias.cotizaciones(fecha="2024-06-12")
    assert registros(df, ["fecha", "codigoMoneda", "tipoCotizacion"]) == [
        ("2024-06-12", "AUD", "602.7429"), ("2024-06-12", "BRL", "167.602439")]


@pierde_registros("denunciados() solo conserva el último detalle")
def test_denunciados_no_pierde_registros(api):
    # Números de cuenta ficticios
    api.responde(ok({"numeroCheque": 507, "denunciado": True, "fechaProcesamiento": "2026-12-21",
                     "denominacionEntidad": "BANCO DE LA NACION ARGENTINA", "detalles": [
                         {"sucursal": 17, "numeroCuenta": 1111111111, "causal": "Denunciado por titular"},
                         {"sucursal": 23, "numeroCuenta": 2222222222, "causal": "Denunciado por tercero"}]}))
    df = cheques.denunciados(11, 507)
    assert registros(df, ["numeroCheque", "sucursal", "numeroCuenta"]) == [("507", "17", "1111111111"), ("507", "23", "2222222222")]
