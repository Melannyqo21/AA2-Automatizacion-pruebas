import csv
import uuid
from pathlib import Path

import pytest

from pages.inscripcion_page import InscripcionPage, ListadoPage

pytestmark = pytest.mark.ui
DATOS = Path(__file__).resolve().parent.parent / "data" / "casos_formulario.csv"


def cargar_casos_invalidos():
    with open(DATOS, encoding="utf-8", newline="") as f:     # utf-8: evita problemas con tildes en Windows
        return [pytest.param(fila, id=fila["caso"]) for fila in csv.DictReader(f)]


def test_inscripcion_exitosa_aparece_en_listado(driver, base_url, evidencia):
    correo = f"carlos_{uuid.uuid4().hex[:6]}@ceto.edu.co"
    pagina = InscripcionPage(driver, base_url).abrir()
    evidencia("01_formulario_vacio")                         # captura automática para el PDF

    pagina.inscribir("Carlos Gomez", correo, "Ingenieria de Sistemas", 5)
    evidencia("02_resultado")

    assert pagina.mensaje_exito().startswith("Inscripcion exitosa. Codigo: EST-")

    listado = ListadoPage(driver, base_url).abrir()
    evidencia("03_listado")
    assert correo in listado.correos()


@pytest.mark.parametrize("caso", cargar_casos_invalidos())
def test_formulario_muestra_error_por_campo(driver, base_url, caso):
    pagina = InscripcionPage(driver, base_url).abrir()
    pagina.inscribir(caso["nombre"], caso["correo"], caso["programa"], caso["semestre"])

    assert pagina.error_de(caso["campo_error"]) == caso["mensaje_esperado"]
    assert len(pagina.errores()) == 1                        # solo falla el campo esperado
