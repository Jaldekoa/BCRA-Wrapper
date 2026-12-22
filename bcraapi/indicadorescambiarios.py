from typing import Iterator, List, Optional, Union
from numbers import Integral
import re
import pandas as pd
from bcraapi.client import get_json_from_bcra

_BASE = "/indicadorescambiarios/v1"
_COLS_RUBROS = ["codigo", "descripción", "monto"]
_COLS_SECTORES = ["sector"] + _COLS_RUBROS


def _validar_periodo(periodo: Union[str, int]) -> str:
    es_valido = isinstance(periodo, (str, Integral)) and not isinstance(periodo, bool)
    if not es_valido or not re.fullmatch(r"[0-9]{4}(0[1-9]|1[0-2])", str(periodo)):
        raise ValueError(f"periodo debe tener el formato YYYYMM con un mes entre 01 y 12. Valor recibido: {periodo!r}")
    return str(periodo)


def _validar_codigo(nombre: str, codigo: Optional[Union[int, str]]) -> Optional[str]:
    if codigo is None:
        return None
    es_valido = isinstance(codigo, (str, Integral)) and not isinstance(codigo, bool)
    if not es_valido or not re.fullmatch(r"-?[0-9]+", str(codigo)):
        raise ValueError(f"{nombre} debe ser un número entero. Valor recibido: {codigo!r}")
    return str(codigo)


def _comprobar_campos(objeto: object, campos: List[str]) -> None:
    if not isinstance(objeto, dict) or any(campo not in objeto for campo in campos):
        raise Exception(f"Respuesta inesperada del BCRA: se esperaba un objeto con los campos {campos}.")


def _comprobar_lista(valor: object) -> list:
    if not isinstance(valor, list):
        raise Exception(f"Respuesta inesperada del BCRA: se esperaba una lista y se recibió {type(valor).__name__}.")
    return valor


def _recorrer_arbol(nodos: object, campos: List[str], nivel: int = 1, padre: Optional[int] = None) -> Iterator[dict]:
    for nodo in _comprobar_lista(nodos):
        _comprobar_campos(nodo, campos + ["hijos"])
        fila = {k: v for k, v in nodo.items() if k != "hijos"}
        yield {**fila, "nivel": nivel, "codigoPadre": padre}
        # La especificación OpenAPI admite "hijos" nulo: equivale a un nodo sin hijos
        if nodo["hijos"] is not None:
            yield from _recorrer_arbol(nodo["hijos"], campos, nivel + 1, nodo["codigo"])


def _arboles_a_df(periodos: object, clave: str, campos: List[str]) -> pd.DataFrame:
    filas = []
    for item in _comprobar_lista(periodos):
        _comprobar_campos(item, ["periodo", clave])
        filas.extend({"periodo": item["periodo"], **fila} for fila in _recorrer_arbol(item[clave], campos))

    df = pd.DataFrame(filas) if filas else pd.DataFrame(columns=["periodo", *campos, "nivel", "codigoPadre"])
    return df.astype({"monto": "float64", "codigoPadre": "Int64"})


def sectores(periodo: Union[str, int], codigo_sector: Optional[int] = None, codigo_concepto: Optional[int] = None) -> pd.DataFrame:
    """
    Método para obtener el árbol de conceptos del mercado de cambios de cada sector para un mes. Hay datos desde enero de 2003 (200301).

    Los montos están expresados en **dólares estadounidenses** (no en millones). Los ingresos son positivos y las salidas negativas.

    El monto de cada concepto ya incluye el de sus hijos, por lo que sumar la columna `monto` completa duplica importes. Además, en los datos observados el sector 0 es el total de los demás sectores (no está documentado por el BCRA).

    Args:
        periodo (str | int): Mes a consultar en formato **YYYYMM**.
        codigo_sector (int): Opcional. Código del sector a consultar.
        codigo_concepto (int): Opcional. Código del concepto a partir del cual se devuelve el árbol, con todos sus descendientes.

    Returns:
        pd.DataFrame: DataFrame con una fila por sector y concepto: periodo, sector, codigo, descripción, monto, nivel (1 en las raíces de la respuesta) y codigoPadre (nulo en las raíces). Vacío si no hay datos.

    Raises:
        ValueError: Si el formato de algún parámetro no es válido.
    """
    data = get_json_from_bcra(
        f"{_BASE}/sectores",
        periodo=_validar_periodo(periodo),
        codigo_sector=_validar_codigo("codigo_sector", codigo_sector),
        codigo_concepto=_validar_codigo("codigo_concepto", codigo_concepto),
    )
    return _arboles_a_df(data, "Sectores", _COLS_SECTORES)


def maestro_sectores() -> pd.DataFrame:
    """
    Método para obtener el listado de todos los sectores con su respectivo código.

    Returns:
        pd.DataFrame: DataFrame con el codigo y la descripcion de cada sector.
    """
    campos = ["codigo", "descripcion"]
    data = _comprobar_lista(get_json_from_bcra(f"{_BASE}/sectores/maestro"))
    for item in data:
        _comprobar_campos(item, campos)
    return pd.DataFrame(data) if data else pd.DataFrame(columns=campos)


def mercado(periodo: Union[str, int], codigo_concepto: Optional[int] = None) -> pd.DataFrame:
    """
    Método para obtener el árbol de conceptos del Mercado de Cambios para un mes. Hay datos desde enero de 2003 (200301).

    Los montos están expresados en **millones de dólares estadounidenses**. Los ingresos son positivos y las salidas negativas.

    El monto de cada concepto ya incluye el de sus hijos, por lo que sumar la columna `monto` completa duplica importes. En un período sin datos publicados la API puede devolver los conceptos con monto 0 en lugar de una respuesta vacía.

    Args:
        periodo (str | int): Mes a consultar en formato **YYYYMM**.
        codigo_concepto (int): Opcional. Código del concepto a partir del cual se devuelve el árbol, con todos sus descendientes.

    Returns:
        pd.DataFrame: DataFrame con una fila por concepto: periodo, codigo, descripción, monto, nivel (1 en las raíces de la respuesta) y codigoPadre (nulo en las raíces). Vacío si el concepto no existe.

    Raises:
        ValueError: Si el formato de algún parámetro no es válido.
    """
    data = get_json_from_bcra(
        f"{_BASE}/mercado",
        periodo=_validar_periodo(periodo),
        codigo_concepto=_validar_codigo("codigo_concepto", codigo_concepto),
    )
    return _arboles_a_df([data], "rubros", _COLS_RUBROS)


def balance(periodo: Union[str, int], codigo_concepto: Optional[int] = None) -> pd.DataFrame:
    """
    Método para obtener el árbol de conceptos del Balance Cambiario para un mes. Hay datos desde enero de 2003 (200301).

    Los montos están expresados en **millones de dólares estadounidenses**. A diferencia de `mercado()`, los egresos brutos son positivos.

    El monto de los conceptos con ingresos y egresos es neto (ingresos menos egresos), por lo que no se debe sumar la columna `monto`. En un período sin datos publicados la API puede devolver los conceptos con monto 0 en lugar de una respuesta vacía.

    Args:
        periodo (str | int): Mes a consultar en formato **YYYYMM**.
        codigo_concepto (int): Opcional. Código del concepto a partir del cual se devuelve el árbol, con todos sus descendientes.

    Returns:
        pd.DataFrame: DataFrame con una fila por concepto: periodo, codigo, descripción, monto, nivel (1 en las raíces de la respuesta) y codigoPadre (nulo en las raíces). Vacío si el concepto no existe.

    Raises:
        ValueError: Si el formato de algún parámetro no es válido.
    """
    data = get_json_from_bcra(
        f"{_BASE}/balance",
        periodo=_validar_periodo(periodo),
        codigo_concepto=_validar_codigo("codigo_concepto", codigo_concepto),
    )
    return _arboles_a_df([data], "rubros", _COLS_RUBROS)


def conceptos() -> pd.DataFrame:
    """
    Método para obtener el listado de todos los conceptos agrupados por tipo (Balance Cambiario, MC por Sector y Mercado de Cambios).

    El id se repite entre tipos: solo identifica a un concepto junto con el tipo.

    Returns:
        pd.DataFrame: DataFrame con una fila por concepto: tipo, id y descripcion.
    """
    data = get_json_from_bcra(f"{_BASE}/concepto")
    _comprobar_campos(data, ["conceptos"])
    filas = []
    for grupo in _comprobar_lista(data["conceptos"]):
        _comprobar_campos(grupo, ["tipo", "items"])
        for item in _comprobar_lista(grupo["items"]):
            _comprobar_campos(item, ["id", "descripcion"])
            filas.append({"tipo": grupo["tipo"], **item})
    return pd.DataFrame(filas) if filas else pd.DataFrame(columns=["tipo", "id", "descripcion"])
