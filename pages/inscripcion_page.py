from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait


class InscripcionPage:
    NOMBRE = (By.ID, "nombre")
    CORREO = (By.ID, "correo")
    PROGRAMA = (By.ID, "programa")
    SEMESTRE = (By.ID, "semestre")
    BOTON = (By.ID, "btn-inscribir")
    EXITO = (By.ID, "mensaje-exito")
    ERRORES = (By.CSS_SELECTOR, ".error")

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.url = f"{base_url}/inscripcion"
        self.wait = WebDriverWait(driver, timeout)

    def abrir(self):
        self.driver.get(self.url)
        self.wait.until(EC.visibility_of_element_located(self.NOMBRE))
        return self

    def _escribir(self, localizador, valor):
        campo = self.driver.find_element(*localizador)
        campo.clear()
        campo.send_keys(str(valor))

    def inscribir(self, nombre, correo, programa, semestre):
        self._escribir(self.NOMBRE, nombre)
        self._escribir(self.CORREO, correo)
        if programa:
            Select(self.driver.find_element(*self.PROGRAMA)).select_by_visible_text(programa)
        self._escribir(self.SEMESTRE, semestre)
        boton = self.driver.find_element(*self.BOTON)
        boton.click()
        # Esperar a que la página se recargue (el botón viejo deja de existir).
        # Durante la recarga Chrome puede lanzar un error transitorio: se ignora y se reintenta.
        WebDriverWait(self.driver, 10, ignored_exceptions=(WebDriverException,)).until(
            EC.staleness_of(boton)
        )

    def mensaje_exito(self):
        return self.wait.until(EC.visibility_of_element_located(self.EXITO)).text

    def errores(self):
        return [e.text for e in self.driver.find_elements(*self.ERRORES)]

    def error_de(self, campo):
        return self.wait.until(EC.visibility_of_element_located((By.ID, f"error-{campo}"))).text

class ListadoPage:
    FILAS = (By.CSS_SELECTOR, "#tabla-estudiantes tbody tr.fila-estudiante")
    TOTAL = (By.ID, "total")

    def __init__(self, driver, base_url, timeout=10):
        self.driver = driver
        self.url = f"{base_url}/estudiantes"
        self.wait = WebDriverWait(driver, timeout)

    def abrir(self):
        self.driver.get(self.url)
        self.wait.until(EC.visibility_of_element_located(self.TOTAL))
        return self

    def correos(self):
        # Columnas: Codigo(0) | Nombre(1) | Correo(2) | Programa(3) | Semestre(4)
        return [f.find_elements(By.TAG_NAME, "td")[2].text
                for f in self.driver.find_elements(*self.FILAS)]
