"""
Auto-actualización vía GitHub Releases.
Consulta la última release, si es más reciente la descarga y reemplaza el .exe.
"""
import json
import os
import subprocess
import sys
import urllib.request
import tkinter.messagebox as msgbox

GITHUB_REPO = "alex171215/Botica"
API_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"


def _obtener_version_actual():
    try:
        if getattr(sys, 'frozen', False):
            base = sys._MEIPASS
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(base, 'version.txt')
        with open(path, 'r') as f:
            return f.read().strip()
    except Exception:
        return "v0.0.0"


def _comparar_versiones(v_local, v_remota):
    def _parse(v):
        return tuple(int(x) for x in v.lstrip('v').split('.'))
    try:
        return _parse(v_remota) > _parse(v_local)
    except Exception:
        return False


def verificar_actualizacion():
    version_actual = _obtener_version_actual()

    try:
        req = urllib.request.Request(
            API_URL,
            headers={"User-Agent": "Botica/1.0", "Accept": "application/vnd.github.v3+json"}
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception:
        return

    tag_remoto = data.get("tag_name", "")
    if not tag_remoto or not _comparar_versiones(version_actual, tag_remoto):
        return

    assets = data.get("assets", [])
    if not assets:
        return

    url_descarga = assets[0].get("browser_download_url", "")
    nombre_asset = assets[0].get("name", "Botica.exe")
    if not url_descarga:
        return

    if not msgbox.askyesno(
        "Actualizacion disponible",
        f"Nueva version {tag_remoto} disponible.\n"
        f"¿Desea descargar e instalar la actualizacion?\n\n"
        f"La aplicacion se cerrara y reabrira automaticamente."
    ):
        return

    _descargar_y_aplicar(url_descarga, nombre_asset)


def _descargar_y_aplicar(url_descarga, nombre_asset):
    temp_dir = os.environ.get("TEMP", ".")
    pid = os.getpid()
    ruta_temp = os.path.join(temp_dir, f"botica_nuevo_{pid}.exe")

    try:
        msgbox.showinfo("Descargando...", f"Descargando {nombre_asset}...")
        urllib.request.urlretrieve(url_descarga, ruta_temp)
    except Exception as e:
        msgbox.showerror("Error de descarga", f"No se pudo descargar la actualizacion:\n{e}")
        if os.path.exists(ruta_temp):
            os.remove(ruta_temp)
        return

    if not getattr(sys, 'frozen', False):
        msgbox.showinfo("Actualizacion lista",
                        f"La version {nombre_asset} se descargo en:\n{ruta_temp}\n\n"
                        f"Ejecute en modo empaquetado (.exe) para auto-reemplazo")
        return

    ruta_actual = sys.executable

    script = (
        f'@echo off\r\n'
        f'ping 127.0.0.1 -n 3 > nul\r\n'
        f'copy /Y "{ruta_temp}" "{ruta_actual}"\r\n'
        f'del /F "{ruta_temp}"\r\n'
        f'start "" "{ruta_actual}"\r\n'
        f'del /F "%~f0"\r\n'
    )

    ruta_bat = os.path.join(temp_dir, f"botica_update_{pid}.bat")
    try:
        with open(ruta_bat, 'w') as f:
            f.write(script)
        subprocess.Popen(['cmd', '/c', 'start', '', ruta_bat], shell=True)
        sys.exit(0)
    except Exception as e:
        msgbox.showerror("Error", f"No se pudo aplicar la actualizacion:\n{e}")
        if os.path.exists(ruta_temp):
            os.remove(ruta_temp)
