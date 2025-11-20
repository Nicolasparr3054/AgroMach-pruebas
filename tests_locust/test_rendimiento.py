from locust import HttpUser, task, between

class RendimientoAgroUser(HttpUser):
    """Pruebas de rendimiento para endpoints críticos del proyecto Agro."""
    wait_time = between(0.5, 1)
    host = "http://127.0.0.1:5000"

    @task(3)
    def stress_get_jobs(self):
        # Endpoint que lista ofertas — objetivo principal de carga
        self.client.get("/api/get_jobs", name="/api/get_jobs")

    @task(2)
    def stress_index_trabajador(self):
        # Página principal del trabajador / recursos estáticos asociados
        self.client.get("/vista/index-trabajador.html", name="/vista/index-trabajador.html")
        self.client.get("/js/index-trabajador.js", name="/js/index-trabajador.js")

    @task(1)
    def stress_dashboard_agricultor(self):
        # Intento de cargar dashboard del agricultor (puede requerir sesión)
        self.client.get("/vista/dashboard-agricultor.html", name="/vista/dashboard-agricultor.html")

    @task(1)
    def stress_static_assets(self):
        # Comprobar carga de CSS/imagenes comunes
        self.client.get("/assent/css/registro-agricultor.css", name="/assent/css/registro-agricultor.css")
        self.client.get("/assent/img/logo.png", name="/assent/img/logo.png")