from locust import HttpUser, task, between

class SeguridadAgroUser(HttpUser):
    """Pruebas básicas de seguridad para el proyecto Agro (accesos y entradas maliciosas)."""
    wait_time = between(1, 2)
    host = "http://127.0.0.1:5000"

    @task(2)
    def probar_rutas_protegidas(self):
        # Intento de acceso a dashboards que deberían requerir autenticación
        for ruta in ["/dashboard-trabajador", "/dashboard-agricultor", "/admin"]:
            with self.client.get(ruta, catch_response=True, name=f"PROTEGIDO {ruta}") as resp:
                # Acepta 401/403 (no autorizado) o 302 (redir a login). Marca fallo si 200 (expuesto) o 5xx.
                if resp.status_code in (401, 403, 302):
                    resp.success()
                elif 500 <= resp.status_code:
                    resp.failure(f"Error servidor en {ruta}: {resp.status_code}")
                elif resp.status_code == 200:
                    resp.failure(f"Ruta protegida accesible sin auth: {ruta}")
                else:
                    resp.success()

    @task(2)
    def intento_sql_injection(self):
        # Parámetros sospechosos en endpoints de búsqueda/listado
        payloads = [
            "/buscar?query=' OR '1'='1",
            "/api/get_jobs?search=%27+OR+%271%27%3D%271",
            "/buscar?query=<script>alert(1)</script>"
        ]
        for p in payloads:
            with self.client.get(p, catch_response=True, name="SQL/XSS "+p) as resp:
                # No debe producir 5xx; 200/400/401/403 son esperables
                if 500 <= resp.status_code:
                    resp.failure(f"Respuesta 5xx a payload malicioso {p}: {resp.status_code}")
                else:
                    resp.success()

    @task(1)
    def post_sin_auth_endpoints(self):
        # POST a endpoints que deberían requerir sesión/CSRF (sin credenciales)
        tests = [
            ("/api/crear_oferta", {"titulo": "Prueba", "salario": 1}),
            ("/api/duplicar_oferta/1", {}),
            ("/api/apply_job", {"job_id": 1})
        ]
        for ruta, data in tests:
            with self.client.post(ruta, json=data, catch_response=True, name=f"POST_NO_AUTH {ruta}") as resp:
                # No permitir 5xx; preferible 401/403/400/422
                if 500 <= resp.status_code:
                    resp.failure(f"Error servidor POST sin auth en {ruta}: {resp.status_code}")
                elif resp.status_code == 200:
                    # Si devuelve 200 podría ser aceptable en APIs públicas; logear como posible riesgo
                    resp.failure(f"POST sin auth devolvió 200 en {ruta}")
                else:
                    resp.success()

    @task(1)
    def probar_user_agents_y_headers(self):
        # Probar variación de User-Agent e headers extraños
        headers_list = [
            {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/115.0"},
            {"User-Agent": "curl/7.68.0"},
            {"User-Agent": "sqlmap/1.5"}
        ]
        for hdrs in headers_list:
            with self.client.get("/", headers=hdrs, catch_response=True, name="HEADERS /") as resp:
                if 500 <= resp.status_code:
                    resp.failure(f"5xx con header {hdrs}")
                else:
                    resp.success()