import json
import threading
import time
import tkinter as tk
import requests

URL_LIVE = "https://site.api.espn.com/apis/site/v2/sports/soccer/all/scoreboard"

COLOR_BG = "#0B0C10"  
COLOR_CAJA = "#191B24"
COLOR_MAGENTA = "#EE005F"
COLOR_VIOLETA = "#6C00FF"
COLOR_CYAN = "#00F0FF"
COLOR_TEXTO = "#FFFFFF"

equipo_local = "WLD"
goles_local = "2"
equipo_vis = "CUP"
goles_vis = "6"
estado_reloj_texto = " BUSCANDO PARTIDOS..."

en_vivo = False
en_entretiempo = False
segundos_partido_sync = 0
ultimo_tiempo_sync_local = 0.0


URL_LIVE = "https://site.api.espn.com/apis/site/v2/sports/soccer/fifa.world/scoreboard"

def escuchar_api_en_tiempo_real():
    global equipo_local, goles_local, equipo_vis, goles_vis
    global en_vivo, en_entretiempo, estado_reloj_texto
    global segundos_partido_sync, ultimo_tiempo_sync_local

    headers = {"User-Agent": "Mozilla/5.0"}

    while True:
        try:
            respuesta = requests.get(URL_LIVE, headers=headers, timeout=3)
            if respuesta.status_code == 200:
                data = respuesta.json()
                eventos = data.get("events", [])
                
                partido_a_mostrar = None

                for evento in eventos:
                    status_obj = evento["competitions"][0]["status"]["type"]
                    estado_gen = status_obj["state"]
                    detalle = status_obj.get("shortDetail", "")
                    es_descanso = "HALFTIME" in status_obj.get("name", "") or (detalle == "HT")

                    if estado_gen == "in" or es_descanso:
                        partido_a_mostrar = evento
                        break
                
                if not partido_a_mostrar:
                    for evento in eventos:
                        if evento["competitions"][0]["status"]["type"]["state"] == "pre":
                            partido_a_mostrar = evento
                            break

                if partido_a_mostrar:
                    status_obj = partido_a_mostrar["competitions"][0]["status"]["type"]
                    estado_gen = status_obj["state"]
                    detalle = status_obj.get("shortDetail", "")
                    es_descanso = "HALFTIME" in status_obj.get("name", "") or (detalle == "HT")
                    
                    competidores = partido_a_mostrar["competitions"][0]["competitors"]

                    t_local = competidores[0]["team"]
                    t_vis = competidores[1]["team"]

                    equipo_local = t_local.get("abbreviation", t_local.get("name", "---")[:3]).upper()
                    equipo_vis = t_vis.get("abbreviation", t_vis.get("name", "---")[:3]).upper()

                    if estado_gen == "in" or es_descanso:
                        goles_local = str(competidores[0]["score"])
                        goles_vis = str(competidores[1]["score"])
                        
                        if es_descanso:
                            en_vivo = False
                            en_entretiempo = True
                            estado_reloj_texto = " MT"
                        else:
                            en_vivo = True
                            en_entretiempo = False
                            reloj = partido_a_mostrar["competitions"][0]["status"]["displayClock"]

                            if ":" in reloj:
                                m, s = reloj.split(":")
                                segundos_partido_sync = int(m) * 60 + int(s)
                                ultimo_tiempo_sync_local = time.time()
                            else:
                                estado_reloj_texto = f" {reloj}'"
                    
                    elif estado_gen == "pre":
                        en_vivo = False
                        en_entretiempo = False
                        goles_local = "-"
                        goles_vis = "-"
                        
                        fecha_str = partido_a_mostrar["date"]
                        import datetime
                        try:
                            fecha_utc = datetime.datetime.strptime(fecha_str, "%Y-%m-%dT%H:%MZ")
                            fecha_local = fecha_utc + datetime.timedelta(hours=-6) 
                            estado_reloj_texto = fecha_local.strftime("%H:%M")
                        except:
                            estado_reloj_texto = "PRÓXIMO"

                else:
                    en_vivo = False
                    en_entretiempo = False
                    equipo_local, goles_local = "WLD", "2"
                    equipo_vis, goles_vis = "CUP", "6"
                    estado_reloj_texto = " SIN PARTIDOS HOY"

        except Exception:
            pass

        time.sleep(4)

ventana = tk.Tk()
ventana.title("Mundial 2026 Widget")
ventana.geometry("270x85")
ventana.configure(bg=COLOR_BG)
ventana.overrideredirect(True)
ventana.attributes("-topmost", True)

barra_top = tk.Canvas(ventana, height=4, bg=COLOR_BG, highlightthickness=0)
barra_top.pack(fill="x", side="top")
barra_top.create_rectangle(0, 0, 90, 4, fill=COLOR_MAGENTA, width=0)
barra_top.create_rectangle(90, 0, 180, 4, fill=COLOR_VIOLETA, width=0)
barra_top.create_rectangle(180, 0, 270, 4, fill=COLOR_CYAN, width=0)

frame_marcador = tk.Frame(ventana, bg=COLOR_BG)
frame_marcador.pack(expand=True, fill="both", padx=12, pady=(8, 0))

for i in range(5):
    frame_marcador.columnconfigure(i, weight=1)

lbl_local = tk.Label(
    frame_marcador,
    text="WLD",
    font=("Segoe UI", 16, "bold"),
    bg=COLOR_BG,
    fg=COLOR_TEXTO,
)
lbl_vis = tk.Label(
    frame_marcador,
    text="CUP",
    font=("Segoe UI", 16, "bold"),
    bg=COLOR_BG,
    fg=COLOR_TEXTO,
)

lbl_goles_local = tk.Label(
    frame_marcador,
    text="2",
    font=("Segoe UI Black", 15),
    bg=COLOR_CAJA,
    fg=COLOR_CYAN,
    width=2,
)
lbl_goles_vis = tk.Label(
    frame_marcador,
    text="6",
    font=("Segoe UI Black", 15),
    bg=COLOR_CAJA,
    fg=COLOR_CYAN,
    width=2,
)

lbl_vs = tk.Label(
    frame_marcador,
    text="-",
    font=("Segoe UI", 11, "bold"),
    bg=COLOR_BG,
    fg="#4A5265",
)

lbl_local.grid(row=0, column=0, sticky="e", padx=(0, 6))
lbl_goles_local.grid(row=0, column=1, ipady=1)
lbl_vs.grid(row=0, column=2)
lbl_goles_vis.grid(row=0, column=3, ipady=1)
lbl_vis.grid(row=0, column=4, sticky="w", padx=(6, 0))

lbl_tiempo = tk.Label(
    ventana, text="", font=("Segoe UI", 9, "bold"), bg=COLOR_BG, fg=COLOR_TEXTO
)
lbl_tiempo.pack(side="bottom", pady=(0, 6))


def calcular_tiempo_fluido():
    global estado_reloj_texto
    if en_vivo and not en_entretiempo and ultimo_tiempo_sync_local > 0:
        diff = time.time() - ultimo_tiempo_sync_local
        segundos_totales = segundos_partido_sync + diff
        m = int(segundos_totales // 60)
        s = int(segundos_totales % 60)
        estado_reloj_texto = f" {m:02d}:{s:02d}"


def refrescar_pantalla():
    calcular_tiempo_fluido()

    lbl_local.config(text=equipo_local)
    lbl_goles_local.config(text=goles_local)
    lbl_goles_vis.config(text=goles_vis)
    lbl_vis.config(text=equipo_vis)
    lbl_tiempo.config(text=estado_reloj_texto)

    if en_entretiempo:
        lbl_goles_local.config(fg="#FFB800", bg="#261C0D")
        lbl_goles_vis.config(fg="#FFB800", bg="#261C0D")
        lbl_tiempo.config(fg="#FFB800")
    elif en_vivo:
        lbl_goles_local.config(fg=COLOR_CYAN, bg=COLOR_CAJA)
        lbl_goles_vis.config(fg=COLOR_CYAN, bg=COLOR_CAJA)
        lbl_tiempo.config(fg=COLOR_MAGENTA)
    else:
        lbl_goles_local.config(fg="#5C6370", bg=COLOR_CAJA)
        lbl_goles_vis.config(fg="#5C6370", bg=COLOR_CAJA)
        lbl_tiempo.config(fg="#5C6370")

    ventana.after(16, refrescar_pantalla)


def iniciar_movimiento(event):
    ventana.x = event.x
    ventana.y = event.y


def detener_movimiento(event):
    ventana.x = None


def en_movimiento(event):
    if ventana.x is not None:
        x = ventana.winfo_pointerx() - ventana.x
        y = ventana.winfo_pointery() - ventana.y
        ventana.geometry(f"+{x}+{y}")


def cerrar_widget(event):
    ventana.destroy()


for elemento in [
    ventana,
    frame_marcador,
    lbl_local,
    lbl_vis,
    lbl_vs,
    lbl_tiempo,
]:
    elemento.bind("<Button-1>", iniciar_movimiento)
    elemento.bind("<ButtonRelease-1>", detener_movimiento)
    elemento.bind("<B1-Motion>", en_movimiento)

ventana.bind("<Button-3>", cerrar_widget)

ancho_p = ventana.winfo_screenwidth()
ventana.geometry(f"+{ancho_p - 290}+40")

hilo = threading.Thread(target=escuchar_api_en_tiempo_real, daemon=True)
hilo.start()

refrescar_pantalla()
ventana.mainloop()