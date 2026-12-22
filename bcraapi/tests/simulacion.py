"""Simulación de la capa HTTP para los tests offline. No contiene tests."""
import json
from urllib.parse import parse_qsl, urlsplit

import requests


def respuesta(cuerpo, status=200, reason="OK", headers=None) -> requests.Response:
    """Crea una `requests.Response` real. Un `str` se envía tal cual; cualquier otro valor, como JSON."""
    res = requests.Response()
    res.status_code = status
    res.reason = reason
    res.encoding = "utf-8"
    res.headers.update(headers or {})
    texto = cuerpo if isinstance(cuerpo, str) else json.dumps(cuerpo, ensure_ascii=False)
    res._content = texto.encode("utf-8")
    return res


class ApiSimulada:
    """Sustituye a `requests.get`: guarda las peticiones y devuelve la respuesta (o lanza la excepción) preparada."""

    def __init__(self):
        self.peticiones = []
        self._resultado = None

    def responde(self, cuerpo, **kwargs):
        self._resultado = respuesta(cuerpo, **kwargs)

    def falla(self, excepcion):
        self._resultado = excepcion

    def get(self, url, params=None, **kwargs):
        # La URL se prepara igual que en requests, para comprobar lo que recibiría el servidor
        url_final = requests.Request("GET", url, params=params).prepare().url
        self.peticiones.append({"url": url_final, **kwargs})
        assert self._resultado is not None, f"Petición HTTP no esperada: {url_final}"
        if isinstance(self._resultado, Exception):
            raise self._resultado
        return self._resultado

    @property
    def peticion(self) -> dict:
        assert len(self.peticiones) == 1, f"Se esperaba una sola petición: {self.peticiones}"
        return self.peticiones[0]

    @property
    def url_sin_query(self) -> str:
        return self.peticion["url"].split("?")[0]

    @property
    def query(self) -> dict:
        pares = parse_qsl(urlsplit(self.peticion["url"]).query, keep_blank_values=True)
        assert len(pares) == len(dict(pares)), f"Parámetros repetidos: {pares}"
        return dict(pares)
