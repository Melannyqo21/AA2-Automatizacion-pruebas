import uuid
import pytest
import requests

pytestmark = pytest.mark.api      # marca para ejecutar solo este grupo: pytest -m api
TIMEOUT = 10                      # nunca dejar una petición sin límite de tiempo


def correo_unico():
    """Un correo distinto en cada ejecución: las pruebas no dependen entre sí."""
    return f"est_{uuid.uuid4().hex[:8]}@ceto.edu.co"


@pytest.fixture
def estudiante_valido():
    return {"nombre": "Ana Ruiz", "correo": correo_unico(),
            "programa": "Ingenieria de Sistemas", "semestre": 4}

@pytest.fixture
def estudiante_creado(api_url, estudiante_valido):
    r = requests.post(api_url, json=estudiante_valido, timeout=TIMEOUT)   # setup
    assert r.status_code == 201
    creado = r.json()
    yield creado                                                          # la prueba se ejecuta aquí
    requests.delete(f"{api_url}/{creado['id']}", timeout=TIMEOUT)         # teardown: limpia

def test_crear_estudiante_devuelve_201_y_el_recurso(api_url, estudiante_valido):
    # Act
    r = requests.post(api_url, json=estudiante_valido, timeout=TIMEOUT)
    # Assert: código, tipo de contenido y cuerpo
    assert r.status_code == 201
    assert r.headers["Content-Type"].startswith("application/json")
    cuerpo = r.json()
    assert isinstance(cuerpo["id"], int)
    assert cuerpo["correo"] == estudiante_valido["correo"]


def test_consultar_estudiante_por_id(api_url, estudiante_creado):
    r = requests.get(f"{api_url}/{estudiante_creado['id']}", timeout=TIMEOUT)
    assert r.status_code == 200
    assert r.json() == estudiante_creado

@pytest.mark.parametrize("campo, valor, mensaje", [
    ("nombre", "", "El nombre es obligatorio (minimo 3 caracteres)"),
    ("correo", "correo-sin-arroba", "Correo invalido"),
    ("programa", "Medicina", "Programa no valido"),
    ("semestre", 0, "El semestre debe ser un numero entre 1 y 10"),
    ("semestre", 11, "El semestre debe ser un numero entre 1 y 10"),
], ids=["nombre_vacio", "correo_invalido", "programa_inexistente", "semestre_0", "semestre_11"])
def test_datos_invalidos_devuelven_422(api_url, estudiante_valido, campo, valor, mensaje):
    estudiante_valido[campo] = valor                     # se daña un solo campo
    r = requests.post(api_url, json=estudiante_valido, timeout=TIMEOUT)
    assert r.status_code == 422
    assert r.json()["errores"][campo] == mensaje


def test_no_permitir_correo_duplicado(api_url, estudiante_creado, estudiante_valido):
    respuesta = requests.post(
        api_url,
        json=estudiante_valido,
        timeout=TIMEOUT
    )

    assert respuesta.status_code == 409
    assert respuesta.json()["errores"]["correo"] == "El correo ya esta registrado"
