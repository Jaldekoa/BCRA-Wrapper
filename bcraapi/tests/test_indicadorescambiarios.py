"""
Tests offline de la API Estadísticas del Sector Externo – Evolución del mercado de cambios v1.0.

Las respuestas son recortes de respuestas reales (septiembre de 2026). Al faltar conceptos, los montos de los hijos no suman el del padre.
"""
from datetime import date

import numpy as np
import pandas as pd
import pytest
import requests

from bcraapi import indicadorescambiarios as ic
from bcraapi.tests.simulacion import ApiSimulada

pytestmark = pytest.mark.offline

BASE = "https://api.bcra.gob.ar/indicadorescambiarios/v1"

SECTORES = [{"periodo": "202609", "Sectores": [
    {"sector": 0, "codigo": 1000, "descripción": "Cuenta Corriente", "monto": 1718674913.9652, "hijos": [
        {"sector": 0, "codigo": 1001, "descripción": "Bienes", "monto": 3317362804.1638, "hijos": [
            {"sector": 0, "codigo": 1003, "descripción": "Pagos de importaciones de bienes", "monto": -6216806161.5695, "hijos": []}]},
        {"sector": 0, "codigo": 1004, "descripción": "Servicios", "monto": -1060404387.2459, "hijos": []}]},
    {"sector": 10, "codigo": 1000, "descripción": "Cuenta Corriente", "monto": -34959479.2853, "hijos": [
        {"sector": 10, "codigo": 1001, "descripción": "Bienes", "monto": -24079612.8221, "hijos": []}]},
]}]

MERCADO = {"periodo": "202609", "rubros": [
    {"codigo": 5000, "descripción": "RESULTADO MERCADO DE CAMBIOS", "monto": 218.3467, "hijos": [
        {"codigo": 1000, "descripción": "Cuenta Corriente", "monto": 1718.6750, "hijos": [
            {"codigo": 1001, "descripción": "Bienes", "monto": 3317.3628, "hijos": [
                {"codigo": 1003, "descripción": "Pagos de importaciones de bienes", "monto": -6216.8062, "hijos": [
                    {"codigo": 6, "descripción": "Pagos anticipados de importaciones", "monto": -389.5642, "hijos": []}]}]},
            {"codigo": 1004, "descripción": "Servicios", "monto": -1060.4044, "hijos": []}]}]}]}

BALANCE = {"periodo": "202609", "rubros": [
    {"codigo": 1013, "descripción": "Cuenta Corriente cambiaria", "monto": 1520.8749, "hijos": [
        {"codigo": 1014, "descripción": "Bienes", "monto": 3317.3628, "hijos": [
            {"codigo": 1015, "descripción": "Cobros por exportaciones de bienes", "monto": 9534.1690, "hijos": []},
            {"codigo": 1016, "descripción": "Pagos por importaciones de bienes", "monto": 6216.8062, "hijos": []}]},
        {"codigo": 1017, "descripción": "Servicios", "monto": -1061.0044, "hijos": []}]}]}

CONCEPTOS = {"conceptos": [
    {"tipo": "Balance Cambiario", "items": [
        {"id": 69, "descripcion": "Pagos de intereses al Fondo Monetario Internacional"}]},
    {"tipo": "MC por Sector", "items": [
        {"id": 1, "descripcion": "Cobros de exportaciones"},
        {"id": 69, "descripcion": "Operaciones de canje por transferencias con el exterior"}]},
    {"tipo": "Mercado de Cambios", "items": [
        {"id": 1, "descripcion": "Cobros de exportaciones"}]},
]}

# Estructura documentada. Datos sintéticos: este endpoint devolvió 500 al preparar los tests
MAESTRO = [{"codigo": 1, "descripcion": "Sector ficticio A"}, {"codigo": 10, "descripcion": "Sector ficticio B"}]

FUNCIONES = {
    "sectores": lambda: ic.sectores("202609"),
    "maestro_sectores": ic.maestro_sectores,
    "mercado": lambda: ic.mercado("202609"),
    "balance": lambda: ic.balance("202609"),
    "conceptos": ic.conceptos,
}
todas = pytest.mark.parametrize("nombre", FUNCIONES)
con_periodo = pytest.mark.parametrize("funcion", [ic.sectores, ic.mercado, ic.balance])


@pytest.fixture
def api(monkeypatch):
    simulada = ApiSimulada()
    monkeypatch.setattr("bcraapi.client.requests.get", simulada.get)
    return simulada


def filas(df, columnas):
    """Filas como tuplas, con None en lugar de nulos."""
    return [tuple(None if pd.isna(v) else v for v in fila) for fila in df[columnas].itertuples(index=False, name=None)]


# --- Petición ---

@pytest.mark.parametrize("llamada, cuerpo, ruta, query", [
    (lambda: ic.sectores("202609"), [], "/sectores", {"periodo": "202609"}),
    (lambda: ic.sectores(202609, 10, 1001), [], "/sectores", {"periodo": "202609", "codigoSector": "10", "codigoConcepto": "1001"}),
    (lambda: ic.sectores("202609", codigo_sector=0), [], "/sectores", {"periodo": "202609", "codigoSector": "0"}),
    (lambda: ic.sectores("202609", codigo_concepto="1001"), [], "/sectores", {"periodo": "202609", "codigoConcepto": "1001"}),
    (lambda: ic.sectores(np.int64(202609), np.int64(10)), [], "/sectores", {"periodo": "202609", "codigoSector": "10"}),
    (ic.maestro_sectores, [], "/sectores/maestro", {}),
    (lambda: ic.mercado("202609"), MERCADO, "/mercado", {"periodo": "202609"}),
    (lambda: ic.mercado(202609, codigo_concepto=1001), MERCADO, "/mercado", {"periodo": "202609", "codigoConcepto": "1001"}),
    (lambda: ic.balance("202609"), BALANCE, "/balance", {"periodo": "202609"}),
    (lambda: ic.balance(202609, codigo_concepto=1014), BALANCE, "/balance", {"periodo": "202609", "codigoConcepto": "1014"}),
    (ic.conceptos, CONCEPTOS, "/concepto", {}),
])
def test_peticion(api, llamada, cuerpo, ruta, query):
    api.responde(cuerpo)
    llamada()
    assert api.url_sin_query == BASE + ruta
    assert api.query == query
    assert api.peticion["verify"] is True
    assert api.peticion["timeout"] is not None


# --- Contenido ---

def test_sectores_contenido(api):
    api.responde(SECTORES)
    df = ic.sectores("202609")
    assert list(df.columns) == ["periodo", "sector", "codigo", "descripción", "monto", "nivel", "codigoPadre"]
    assert filas(df, list(df.columns)) == [
        ("202609", 0, 1000, "Cuenta Corriente", 1718674913.9652, 1, None),
        ("202609", 0, 1001, "Bienes", 3317362804.1638, 2, 1000),
        ("202609", 0, 1003, "Pagos de importaciones de bienes", -6216806161.5695, 3, 1001),
        ("202609", 0, 1004, "Servicios", -1060404387.2459, 2, 1000),
        ("202609", 10, 1000, "Cuenta Corriente", -34959479.2853, 1, None),
        ("202609", 10, 1001, "Bienes", -24079612.8221, 2, 1000),
    ]


def test_mercado_contenido(api):
    api.responde(MERCADO)
    df = ic.mercado("202609")
    assert list(df.columns) == ["periodo", "codigo", "descripción", "monto", "nivel", "codigoPadre"]
    assert filas(df, list(df.columns)) == [
        ("202609", 5000, "RESULTADO MERCADO DE CAMBIOS", 218.3467, 1, None),
        ("202609", 1000, "Cuenta Corriente", 1718.6750, 2, 5000),
        ("202609", 1001, "Bienes", 3317.3628, 3, 1000),
        ("202609", 1003, "Pagos de importaciones de bienes", -6216.8062, 4, 1001),
        ("202609", 6, "Pagos anticipados de importaciones", -389.5642, 5, 1003),
        ("202609", 1004, "Servicios", -1060.4044, 3, 1000),
    ]


def test_balance_contenido(api):
    api.responde(BALANCE)
    df = ic.balance("202609")
    assert list(df.columns) == ["periodo", "codigo", "descripción", "monto", "nivel", "codigoPadre"]
    assert filas(df, list(df.columns)) == [
        ("202609", 1013, "Cuenta Corriente cambiaria", 1520.8749, 1, None),
        ("202609", 1014, "Bienes", 3317.3628, 2, 1013),
        ("202609", 1015, "Cobros por exportaciones de bienes", 9534.1690, 3, 1014),
        ("202609", 1016, "Pagos por importaciones de bienes", 6216.8062, 3, 1014),
        ("202609", 1017, "Servicios", -1061.0044, 2, 1013),
    ]


def test_varios_periodos_en_sectores(api):
    # Sintético: la especificación define una lista de períodos, aunque la API real solo devuelve el pedido
    nodo = {"sector": 1, "codigo": 70, "descripción": "x", "monto": 1, "hijos": []}
    api.responde([{"periodo": "202608", "Sectores": [nodo]}, {"periodo": "202609", "Sectores": [nodo]}])
    assert ic.sectores("202609")["periodo"].tolist() == ["202608", "202609"]


def test_hijos_nulo_es_un_nodo_sin_hijos(api):
    # Sintético: la especificación OpenAPI declara "hijos" como nullable
    api.responde({"periodo": "202609", "rubros": [{"codigo": 6000, "descripción": "x", "monto": 0, "hijos": None}]})
    df = ic.mercado("202609")
    assert filas(df, ["codigo", "nivel", "codigoPadre"]) == [(6000, 1, None)]


def test_tipos_iguales_con_y_sin_datos(api):
    api.responde(MERCADO)
    con_datos = ic.mercado("202609")
    api.responde({"periodo": "202609", "rubros": []})
    vacio = ic.mercado("202609")
    for df in (con_datos, vacio):
        assert df["monto"].dtype == "float64"
        assert df["codigoPadre"].dtype == "Int64"


def test_maestro_sectores_contenido(api):
    api.responde(MAESTRO)
    df = ic.maestro_sectores()
    assert list(df.columns) == ["codigo", "descripcion"]
    assert filas(df, ["codigo", "descripcion"]) == [(1, "Sector ficticio A"), (10, "Sector ficticio B")]


def test_conceptos_conserva_el_tipo_con_ids_repetidos(api):
    api.responde(CONCEPTOS)
    df = ic.conceptos()
    assert list(df.columns) == ["tipo", "id", "descripcion"]
    assert filas(df, list(df.columns)) == [
        ("Balance Cambiario", 69, "Pagos de intereses al Fondo Monetario Internacional"),
        ("MC por Sector", 1, "Cobros de exportaciones"),
        ("MC por Sector", 69, "Operaciones de canje por transferencias con el exterior"),
        ("Mercado de Cambios", 1, "Cobros de exportaciones"),
    ]


ARBOL = ["periodo", "codigo", "descripción", "monto", "nivel", "codigoPadre"]


@pytest.mark.parametrize("nombre, cuerpo, columnas", [
    ("sectores", [], ["periodo", "sector"] + ARBOL[1:]),
    ("sectores", [{"periodo": "202609", "Sectores": []}], ["periodo", "sector"] + ARBOL[1:]),
    ("mercado", {"periodo": "202609", "rubros": []}, ARBOL),
    ("balance", {"periodo": "202609", "rubros": []}, ARBOL),
    ("maestro_sectores", [], ["codigo", "descripcion"]),
    ("conceptos", {"conceptos": []}, ["tipo", "id", "descripcion"]),
])
def test_respuesta_vacia_valida(api, nombre, cuerpo, columnas):
    api.responde(cuerpo)
    df = FUNCIONES[nombre]()
    assert df.empty
    assert list(df.columns) == columnas


# --- Errores ---

@todas
@pytest.mark.parametrize("respuesta, mensaje", [
    (dict(cuerpo={"Codigo": "ERR001", "Mensaje": "Parámetros de consulta inválidos."}, status=400, reason="Bad Request"),
     r"400.*ERR001.*Parámetros de consulta inválidos"),
    (dict(cuerpo={"Codigo": "ERR002", "Mensaje": "No fue posible procesar la consulta."}, status=500, reason="Internal Server Error"),
     r"500.*ERR002.*No fue posible procesar la consulta"),
    (dict(cuerpo={"codigo": "SERVICIO_EN_MANTENIMIENTO", "mensaje": "Fuera de servicio."}, status=503, reason="Service Unavailable",
          headers={"Retry-After": "3600"}),
     r"503.*SERVICIO_EN_MANTENIMIENTO.*Fuera de servicio.*3600"),
    (dict(cuerpo="<html>Not Found</html>", status=404, reason="Not Found"), r"404.*Not Found"),
    (dict(cuerpo="<html>Too Many Requests</html>", status=429, reason="Too Many Requests", headers={"Retry-After": "60"}), r"429.*60"),
    (dict(cuerpo="<html>Bad Gateway</html>", status=502, reason="Bad Gateway"), r"502.*Bad Gateway"),
    (dict(cuerpo={"Codigo": None, "Mensaje": None}, status=500, reason="Internal Server Error"), r"500.*Internal Server Error"),
    (dict(cuerpo=["inesperado"], status=500, reason="Internal Server Error"), r"500.*Internal Server Error"),
], ids=["400", "500", "503", "404-html", "429-html", "502-html", "500-nulos", "500-lista"])
def test_error_http(api, nombre, respuesta, mensaje):
    api.responde(**respuesta)
    with pytest.raises(Exception, match=mensaje):
        FUNCIONES[nombre]()


@todas
@pytest.mark.parametrize("excepcion", [requests.exceptions.ConnectTimeout, requests.exceptions.ConnectionError, requests.exceptions.SSLError])
def test_error_de_red_no_se_oculta(api, nombre, excepcion):
    api.falla(excepcion("fallo simulado"))
    with pytest.raises(excepcion):
        FUNCIONES[nombre]()


def _sin(clave):
    nodo = {"sector": 1, "codigo": 70, "descripción": "x", "monto": 1.0, "hijos": []}
    del nodo[clave]
    return nodo


@pytest.mark.parametrize("nombre, cuerpo", [
    *[(nombre, cuerpo) for nombre in FUNCIONES for cuerpo in ("<html>Mantenimiento</html>", "", "null", '"texto"')],
    ("sectores", {}),
    ("sectores", [{"periodo": "202609"}]),
    ("sectores", [{"Sectores": []}]),
    ("sectores", [{"periodo": "202609", "Sectores": {}}]),
    *[("sectores", [{"periodo": "202609", "Sectores": [_sin(clave)]}]) for clave in ("sector", "codigo", "descripción", "monto", "hijos")],
    *[(nombre, cuerpo) for nombre in ("mercado", "balance") for cuerpo in (
        [], {}, {"periodo": "202609"}, {"rubros": []}, {"periodo": "202609", "rubros": {}}, {"periodo": "202609", "rubros": ["x"]},
        *[{"periodo": "202609", "rubros": [_sin(clave)]} for clave in ("codigo", "descripción", "monto", "hijos")],
        {"periodo": "202609", "rubros": [{**_sin("sector"), "hijos": [_sin("monto")]}]})],
    ("maestro_sectores", {}),
    ("maestro_sectores", [{"codigo": 1}]),
    ("conceptos", {}),
    ("conceptos", {"conceptos": {}}),
    ("conceptos", {"conceptos": [{"tipo": "x"}]}),
    ("conceptos", {"conceptos": [{"tipo": "x", "items": [{"id": 1}]}]}),
])
def test_respuesta_200_malformada(api, nombre, cuerpo):
    api.responde(cuerpo)
    with pytest.raises(Exception, match="Respuesta inesperada del BCRA"):
        FUNCIONES[nombre]()


# --- Validación de los parámetros: no se debe llegar a hacer la petición ---

@con_periodo
@pytest.mark.parametrize("periodo", ["", "2026", "202600", "202613", "2026-09", "2026091", " 202609", "202609\n", "٢٠٢٦٠٩", "abcdef",
                                     202613, -202609, 202609.0, True, None, date(2026, 9, 1)])
def test_periodo_invalido(api, funcion, periodo):
    with pytest.raises(ValueError, match="periodo"):
        funcion(periodo)
    assert api.peticiones == []


@pytest.mark.parametrize("funcion, parametro", [
    (ic.sectores, "codigo_sector"), (ic.sectores, "codigo_concepto"), (ic.mercado, "codigo_concepto"), (ic.balance, "codigo_concepto")])
@pytest.mark.parametrize("codigo", ["", "abc", "1.5", "10 ", "10\n", 10.0, True, [10]])
def test_codigo_invalido(api, funcion, parametro, codigo):
    with pytest.raises(ValueError, match=parametro):
        funcion("202609", **{parametro: codigo})
    assert api.peticiones == []


@pytest.mark.parametrize("llamada", [
    lambda: ic.sectores(),
    lambda: ic.sectores("202609", codigo_secto=1),
    lambda: ic.mercado("202609", concepto=1),
    lambda: ic.mercado("202609", codigo_sector=1),
    lambda: ic.balance("202609", concepto=1),
    lambda: ic.conceptos(periodo="202609"),
    lambda: ic.maestro_sectores(periodo="202609"),
])
def test_parametro_ausente_o_desconocido(api, llamada):
    with pytest.raises(TypeError):
        llamada()
    assert api.peticiones == []
