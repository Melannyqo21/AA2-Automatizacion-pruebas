import uuid
import pytest
import requests
from pages.inscripcion_page import InscripcionPage, ListadoPage
from selenium.webdriver.support.ui import WebDriverWait

pytestmark = [pytest.mark.ui, pytest.mark.e2e]

TIMEOUT = 10

def correo_unico():
    return f"e2e_{uuid.uuid4().hex[:8]}@ceto.edu.co"

def test_inscripcion_web_queda_registrada_en_api(
    driver, base_url, api_url, evidencia
):

    correo = correo_unico()

    nombre = "Sofia Mejia"
    programa = "Ingenieria Industrial"
    semestre = 7

    # Arrange y Act: registrar desde la interfaz web
    InscripcionPage(driver, base_url).abrir().inscribir(
        nombre, correo, programa, semestre
    )

    evidencia("inscripcion_web")

    # Assert: consultar mediante la API
    respuesta = requests.get(api_url, timeout=TIMEOUT)

    assert respuesta.status_code == 200

    estudiantes = respuesta.json()

    registro = next(
        (e for e in estudiantes if e["correo"] == correo),
        None
    )

    assert registro is not None, (
        "La inscripción realizada desde la web no aparece en la API"
    )

    assert registro["nombre"] == nombre
    assert registro["correo"] == correo
    assert registro["programa"] == programa
    assert registro["semestre"] == semestre

def test_crear_por_api_aparece_en_listado_web(
    driver, base_url, api_url, evidencia
):
    """E2E-02: crear mediante API y verificar en el listado web."""

    estudiante = {
        "nombre": "Carlos Ramirez",
        "correo": correo_unico(),
        "programa": "Ingenieria de Sistemas",
        "semestre": 5
    }

    # Act: crear el estudiante mediante API
    respuesta = requests.post(
        api_url,
        json=estudiante,
        timeout=TIMEOUT
    )

    assert respuesta.status_code == 201

    creado = respuesta.json()

    assert isinstance(creado["id"], int)
    assert creado["correo"] == estudiante["correo"]

    # Assert: consultar el listado desde la interfaz web
    listado = ListadoPage(driver, base_url).abrir()

    WebDriverWait(driver, TIMEOUT).until(
        lambda _: estudiante["correo"] in listado.correos()
    )

    evidencia("02_registro_api_en_listado_web")

    assert estudiante["correo"] in listado.correos()


def test_registrar_web_eliminar_api_y_verificar_no_existencia(
    driver, base_url, api_url, evidencia
):
    """E2E-03: registrar por web, eliminar por API y verificar eliminación."""

    correo = correo_unico()
    nombre = "Laura Gomez"
    programa = "Ingenieria de Sistemas"
    semestre = 6

    # Paso 1: registrar desde el formulario web
    InscripcionPage(driver, base_url).abrir().inscribir(
        nombre, correo, programa, semestre
    )

    evidencia("03_registro_web")

    # Paso 2: localizar el registro mediante la API
    respuesta = requests.get(api_url, timeout=TIMEOUT)

    assert respuesta.status_code == 200

    estudiantes = respuesta.json()

    registro = next(
        (e for e in estudiantes if e["correo"] == correo),
        None
    )

    assert registro is not None, (
        "No se encontró mediante API el estudiante registrado desde la web"
    )

    estudiante_id = registro["id"]

    # Paso 3: eliminar el registro mediante la API
    eliminacion = requests.delete(
        f"{api_url}/{estudiante_id}",
        timeout=TIMEOUT
    )

    assert eliminacion.status_code == 204

    # Paso 4: comprobar que ya no existe mediante consulta individual
    consulta = requests.get(
        f"{api_url}/{estudiante_id}",
        timeout=TIMEOUT
    )

    assert consulta.status_code == 404

    # Paso 5: comprobar que tampoco aparece en el listado web
    listado = ListadoPage(driver, base_url).abrir()

    WebDriverWait(driver, TIMEOUT).until(
        lambda _: correo not in listado.correos()
    )

    evidencia("03_registro_eliminado_listado")

    assert correo not in listado.correos()
