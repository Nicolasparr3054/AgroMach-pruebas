from locust import HttpUser, task, between

class CompatibilidadAgroUser(HttpUser):
    """Pruebas de compatibilidad: simula distintos User-Agent y dispositivos."""
    wait_time = between(1, 2)
    host = "http://127.0.0.1:5000"

    @task(2)
    def test_chrome(self):
        self.client.get("/", headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36"
        }, name="GET / (Chrome)")

        # recurso estático típico
        self.client.get("/js/index-trabajador.js", name="/js/index-trabajador.js (Chrome)")

    @task(2)
    def test_firefox(self):
        self.client.get("/", headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:115.0) Gecko/20100101 Firefox/115.0"
        }, name="GET / (Firefox)")

        # vista de registro para comprobar responsividad/recursos
        self.client.get("/vista/registro-trabajador.html", name="/vista/registro-trabajador.html (Firefox)")

    @task(2)
    def test_android(self):
        self.client.get("/", headers={
            "User-Agent": "Mozilla/5.0 (Linux; Android 13; Pixel 6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Mobile Safari/537.36"
        }, name="GET / (Android)")

        # comprobar versión móvil de alguna vista si existe
        self.client.get("/vista/inicio-sesion.html", name="/vista/inicio-sesion.html (Android)")

    @task(1)
    def test_curl_and_headless(self):
        # Simular curl / bots / headless
        for ua, label in [
            ("curl/7.68.0", "curl"),
            ("HeadlessChrome/88.0", "headless")
        ]:
            self.client.get("/", headers={"User-Agent": ua}, name=f"GET / ({label})")