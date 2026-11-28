import uuid
import pytest
import requests
from pages.inscripcion_page import InscripcionPage

pytestmark = [pytest.mark.ui, pytest.mark.e2e]


def test_inscripcion_web_queda_registrada_en_api(driver, base_url, api_url, evidencia):
    correo = f"web_{uuid.uuid4().hex[:6]}@ceto.edu.co"

    # Acción por la interfaz
    InscripcionPage(driver, base_url).abrir().inscribir(
        "Sofia Mejia", correo, "Ingenieria Industrial", 7)
    evidencia("inscripcion_web")

    # Verificación por la API
    estudiantes = requests.get(api_url, timeout=10).json()
    registro = next((e for e in estudiantes if e["correo"] == correo), None)
    assert registro is not None, "La inscripción web no aparece en la API"
    assert registro["semestre"] == 7
