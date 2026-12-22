import pytest
import time


def pytest_configure(config):
    config.addinivalue_line("markers", "offline: test sin red (peticiones HTTP simuladas); no necesita la pausa entre peticiones")


@pytest.fixture(autouse=True)
def delay_between_tests(request):
    """
    Agrega un pequeño retraso (sleep) después de cada test para evitar 
    que el servidor del BCRA cierre la conexión por exceso de peticiones.

    Los tests marcados como `offline` no hacen peticiones, por lo que no esperan.
    """
    yield
    if request.node.get_closest_marker("offline") is None:
        time.sleep(1.5)
