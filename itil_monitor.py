import time
from datetime import datetime
import requests
from requests.auth import HTTPBasicAuth

# ==========================================
# 1. CONFIGURACIÓN DE JIRA Y DEL SERVICIO
# ==========================================
JIRA_URL = "https://tu-sitio.atlassian.net"     # Tu URL de Jira sin '/' al final
JIRA_EMAIL = "tu-correo@gmail.com"              # Tu correo de Atlassian
JIRA_TOKEN = "TU_TOKEN_DE_JIRA"                 # Tu token de API de Jira
PROJECT_KEY = "SCRUM"                           # Clave de tu proyecto en Jira
TIPO_TICKET = "Tarea"                           # Tipo de incidencia ("Tarea" o "Incidente")

# Servicio web a monitorear (puerto 8080)
URL_SERVICIO = "http://localhost:8080"
INTERVALO_SEGUNDOS = 5                          # Revisa cada 5 segundos

# Control para evitar tickets repetidos mientras siga caído
incidente_reportado = False


def crear_ticket_jira(motivo_falla, hora_falla):
    url_api = f"{JIRA_URL}/rest/api/3/issue"
    auth = HTTPBasicAuth(JIRA_EMAIL, JIRA_TOKEN)
    headers = {
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    payload = {
        "fields": {
            "project": {"key": PROJECT_KEY},
            "summary": f"Alerta ITIL: Servicio web caído ({URL_SERVICIO})",
            "description": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [
                            {
                                "type": "text",
                                "text": (
                                    f"Incidente detectado automáticamente por Python (ITIL 4).\n"
                                    f"Servicio afectado: {URL_SERVICIO}\n"
                                    f"Fecha y hora: {hora_falla}\n"
                                    f"Diagnóstico: {motivo_falla}"
                                )
                            }
                        ]
                    }
                ]
            },
            "issuetype": {"name": TIPO_TICKET}
        }
    }

    try:
        respuesta = requests.post(url_api, json=payload, headers=headers, auth=auth, timeout=10)
        if respuesta.status_code == 201:
            clave_ticket = respuesta.json().get("key", "CREADO")
            print(f"✅ [JIRA] Incidente registrado con éxito -> Ticket: {clave_ticket}")
            return True
        else:
            print(f"❌ [JIRA] Error ({respuesta.status_code}): {respuesta.text}")
            return False
    except Exception as error:
        print(f"❌ [JIRA] Fallo de conexión con Atlassian: {error}")
        return False


def iniciar_monitoreo():
    global incidente_reportado
    print("=" * 55)
    print("   MONITOREO AUTOMATIZADO DE SERVICIOS - ITIL 4")
    print(f"   Vigilando: {URL_SERVICIO} | Cada {INTERVALO_SEGUNDOS} seg.")
    print("=" * 55)

    while True:
        hora_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            inicio = time.time()
            respuesta = requests.get(URL_SERVICIO, timeout=3)
            latencia_ms = round((time.time() - inicio) * 1000, 2)

            if respuesta.status_code == 200:
                print(f"🟢 [{hora_actual}] SERVICIO OK (HTTP 200) | Latencia: {latencia_ms} ms")
                if incidente_reportado:
                    print(f"🔄 [{hora_actual}] Servicio restablecido. Alerta reiniciada.")
                    incidente_reportado = False
            else:
                motivo = f"Respuesta HTTP anormal: {respuesta.status_code}"
                print(f"🔴 [{hora_actual}] FALLA DETECTADA -> {motivo}")
                if not incidente_reportado:
                    if crear_ticket_jira(motivo, hora_actual):
                        incidente_reportado = True

        except requests.exceptions.RequestException:
            motivo = "El servidor no responde o el puerto 8080 está cerrado."
            print(f"🔴 [{hora_actual}] SERVIDOR CAÍDO -> {motivo}")
            if not incidente_reportado:
                print("⏳ Enviando reporte automático a Jira...")
                if crear_ticket_jira(motivo, hora_actual):
                    incidente_reportado = True

        time.sleep(INTERVALO_SEGUNDOS)


if __name__ == "__main__":
    try:
        iniciar_monitoreo()
    except KeyboardInterrupt:
        print("\n🛑 Monitoreo finalizado por el administrador.")