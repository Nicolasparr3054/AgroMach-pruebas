from locust import HttpUser, task, between
import uuid
import time

class FuncionalidadAgroUser(HttpUser):
    """Pruebas funcionales básicas para tu proyecto Agro (Flask)."""
    wait_time = between(1, 3)
    host = "http://127.0.0.1:5000"

    @task(2)
    def home_and_login_pages(self):
        # Página principal
        self.client.get("/")
        # Interfaz de inicio de sesión (vista)
        self.client.get("/vista/inicio-sesion.html")
        # Página de login específico (trabajador/agricultor si existe)
        self.client.get("/vista/login-trabajador.html", name="/vista/login-trabajador.html")
        self.client.get("/vista/login-agricultor.html", name="/vista/login-agricultor.html")

    @task(2)
    def listado_ofertas_y_recursos(self):
        # Endpoint que lista ofertas (ajusta si tu endpoint es otro)
        self.client.get("/api/get_jobs", name="/api/get_jobs")
        # Recursos estáticos (ej. js/css) para comprobar sirven
        self.client.get("/js/index-trabajador.js", name="/js/index-trabajador.js")
        self.client.get("/assent/css/registro-agricultor.css", name="/assent/css/registro-agricultor.css")

    @task(1)
    def ver_registros_y_terminos(self):
        # Páginas de registro
        self.client.get("/vista/registro-trabajador.html", name="/vista/registro-trabajador.html")
        self.client.get("/vista/registro-agricultor.html", name="/vista/registro-agricultor.html")
        # Página de términos (si la creaste)
        self.client.get("/vista/terminos-condiciones.html", name="/vista/terminos-condiciones.html")

    @task(1)
    def registrar_trabajador_simulado(self):
        """Enviar POST de registro trabajando con datos aleatorios (form-urlencoded)."""
        email = f"locust+{uuid.uuid4().hex[:8]}@example.com"
        payload = {
            "nombre": "PruebaLocust",
            "apellido": "Usuario",
            "correo": email,
            "password": "TestPass123!",
            "confirm_password": "TestPass123!",
            "rol": "Trabajador",
            "terminos": "on"
        }
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        self.client.post("/registro.py", data=payload, headers=headers, allow_redirects=True, name="/registro.py")

    @task(1)
    def intentar_login(self):
        """Intento de login con datos (puede fallar si no existe el usuario) — valida endpoint /login.py"""
        # usa un email conocido o uno que genere el test de registro arriba
        email = "locust+test@example.com"
        payload = {"correo": email, "password": "TestPass123!"}
        headers = {"Content-Type": "application/x-www-form-urlencoded"}
        self.client.post("/login.py", data=payload, headers=headers, allow_redirects=True, name="/login.py")

    @task(1)
    def acceder_dashboard_protegido(self):
        # Intento de acceso a página que debería requerir sesión
        self.client.get("/dashboard-trabajador", name="/dashboard-trabajador")
        self.client.get("/dashboard-agricultor", name="/dashboard-agricultor")

    @task(1)
    def buscar_e_interactuar(self):
        # Endpoint de búsqueda simple (ajusta si tu app tiene otro)
        self.client.get("/buscar?query=tomate", name="/buscar")
        # Simular creación de recurso si existe /items (opcional)
        payload = {"nombre": f"Item-{int(time.time())}", "precio": 1}
        self.client.post("/items", json=payload, name="/items")