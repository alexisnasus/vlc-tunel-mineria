"""Servidor de la demostración: sirve la página de static/ y calcula el canal con el modelo.

    python3 -B servidor.py        y abrir  http://127.0.0.1:8050

Solo necesita numpy. Endpoints:
    POST /api/canal   potencia, retardo, respuesta al impulso, componentes y geometría
    POST /api/mapa    mapa de potencia del plano a la altura del receptor
"""
import itertools
import json
import mimetypes
import os
import threading
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np

import modelo_minero as m

AQUI = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(AQUI, "static")
PUERTO = 8050
BLOQUEO = threading.Lock()   # el modelo guarda parámetros globales: un cálculo a la vez
_PETICIONES = itertools.count(1)
ULTIMA = [0]                  # número de la última petición recibida: si llega otra, el mapa que está calculando ya no sirve
OBS_LARGO, OBS_ANCHO = 2.5, 1.5        # vehículo de la demo (extra propio): largo a lo largo del túnel y ancho, en m
ATEN_MAX_DB_M = 1.3                    # atenuación por polvo con el control al máximo (extra propio, supuesto)
T_RESP = np.arange(0, 600e-9, m.DT)   # ventana de la respuesta del LED, como en simular.py


@lru_cache(maxsize=64)
def paredes_cache(semilla, irregulares):
    return m.paredes(np.random.default_rng(semilla), irregulares=irregulares)


def prepara(p):
    ideal = bool(p.get("ideal", False))
    m.RHO_DISP = float(p["polvo"])
    m.T_SOMBRA_MIN = max(float(p["t_sombra"]), 1e-9)
    m.ALTO_MAX_OBST = float(p["alto_maq"])
    realista = not ideal
    m.ATEN_DB_M = ATEN_MAX_DB_M * float(p.get("aten_polvo", 0)) if realista else 0.0
    if realista and p.get("obs_on"):
        ox, oy, oa = float(p["obs_x"]), float(p["obs_y"]), float(p["obs_alto"])
        m.OBSTACULO = (ox - OBS_LARGO / 2, ox + OBS_LARGO / 2, oy - OBS_ANCHO / 2, oy + OBS_ANCHO / 2, oa)
    else:
        m.OBSTACULO = None
    semilla = int(p["semilla"])
    cen, nor = paredes_cache(semilla, realista)
    if ideal:
        n_tx, n_rx = m.N_TX_REF, m.N_RX_REF
    else:
        n_tx = m.normal_tx(float(p["tx_rot"]), float(p["tx_inc"]))
        n_rx = m.normal_rx(float(p["rx_rot"]), float(p["rx_inc"]))
    sombra = realista and float(p["t_sombra"]) > 0
    return realista, semilla, cen, nor, n_tx, n_rx, sombra


def soluciones(p, realista, n_rx):
    """Orientaciones de los fotodiodos y luminarias según las soluciones activadas."""
    if p.get("multi_pd"):
        ang = (float(p["rx_rot"]), float(p["rx_inc"])) if realista else (0.0, 0.0)
        normales = m.normales_casco(*ang)
    else:
        normales = [n_rx]
    luminarias = m.LUMINARIAS if p.get("tres_led") else [m.TX]
    return normales, luminarias


def escala_potencia(p, luminarias):
    """Con «10 W cada una» cada luminaria emite los 10 W completos (el modelo reparte 10 W entre todas): potencia total x n."""
    return float(len(luminarias)) if p.get("diez_w") and len(luminarias) > 1 else 1.0


def calentamiento(p):
    """Grados sobre la temperatura de referencia del LED."""
    return float(p.get("temp", m.T_LED_REF)) - m.T_LED_REF


def canal(p, rx):
    realista, semilla, cen, nor, n_tx, n_rx, sombra = prepara(p)
    normales, luminarias = soluciones(p, realista, n_rx)
    cir, comp, j, los_led = m.sistema(rx, n_tx, normales, cen, nor, lambda: np.random.default_rng(semilla + 1000),
                                      luminarias=luminarias, sombra=sombra, polvo=realista)
    k = escala_potencia(p, luminarias)
    if k != 1.0:
        cir = cir * k
        comp = {c: v * k for c, v in comp.items()}
    return cir, comp, cen, n_tx, normales, j, luminarias, los_led, nor, sombra


def velocidad_enlace(cir, f3db):
    """Mb/s con canal y LED juntos: la respuesta al impulso pasada por el LED. None si no llega señal."""
    drms = m.retardo_rms(np.convolve(cir, np.exp(-2 * np.pi * f3db * T_RESP)))[0]
    return None if drms <= 0 else float(1e-6 / (10 * drms))


def rebotes(led, rx, n_tx, n_rx, cen, nor, sombra, k=4, separacion=1.2):
    """Los trozos de pared que más luz le mandan al casco en el primer rebote (misma cuenta que modelo_minero.canales),
    elegidos de a uno y separados al menos `separacion` m para que las flechas no queden todas juntas."""
    v1, v2 = cen - led, rx - cen
    d1, d2 = np.linalg.norm(v1, axis=1), np.linalg.norm(v2, axis=1)
    c_phi_iw = (v1 @ n_tx) / d1
    c_th_iw = -(v1 * nor).sum(1) / d1
    c_phi_wj = (v2 * nor).sum(1) / d2
    c_th_wj = -(v2 @ n_rx) / d2
    ok = (c_phi_iw > 0) & (c_th_iw > 0) & (c_phi_wj > 0) & (c_th_wj > np.cos(m.FOV))
    if not ok.any():
        return []
    h = np.zeros(len(cen))
    h[ok] = ((m.M + 1) * m.AP * m.AREA_ELEMENTO * m.RHO_PARED / (2 * np.pi * d1[ok] ** 2 * d2[ok] ** 2)
             * c_phi_iw[ok] ** m.M * c_th_iw[ok] * c_phi_wj[ok] * c_th_wj[ok] * m.G_CONC)
    if sombra:
        h[ok] *= m.prob_libre(led, cen[ok]) * m.prob_libre(cen[ok], rx)
    if m.OBSTACULO is not None:
        h[ok] *= ~(m.bloqueado(led, cen[ok]) | m.bloqueado(cen[ok], rx))
    h[ok] *= m.aten(d1[ok] + d2[ok])
    total = h.sum()
    if total <= 0:
        return []
    elegidos = []
    for i in np.argsort(-h):
        if h[i] <= 0 or len(elegidos) >= k:
            break
        if all(np.linalg.norm(cen[i] - cen[j]) >= separacion for j in elegidos):
            elegidos.append(int(i))
    return [{"p": cen[i].tolist(), "parte": float(h[i] / total)} for i in elegidos]


def api_canal(p):
    rx = np.array([float(p["rx_x"]), float(p["rx_y"]), float(p["rx_z"])])
    cir, comp, cen, n_tx, normales, j, luminarias, los_led, nor, sombra = canal(p, rx)
    h = sum(comp.values())
    calor = calentamiento(p)
    p_dbm = float(m.potencia_dbm(h, calor))
    drms = float(m.retardo_rms(cir)[0] * 1e9)
    con_los = [t for t, v in zip(luminarias, los_led) if v] or luminarias
    dist = float(min(np.linalg.norm(rx - t) for t in con_los))
    rf = m.radio_dbm(np.linalg.norm(rx - m.TX))
    t_ns = np.arange(m.N_BINS) * m.DT * 1e9
    nz = np.nonzero(cir)[0]
    lo, hi = (float(t_ns[nz[0]]) - 1, float(t_ns[nz[-1]]) + 2) if len(nz) else (0.0, 40.0)
    sel = (t_ns >= lo) & (t_ns <= hi)
    return {
        "potencia_dbm": p_dbm,
        "retardo_ns": drms,
        "velocidad_mbps": None if drms < 0.01 else 1000 / (10 * drms),
        "enlace_mbps": [velocidad_enlace(cir, f) for _, f, _ in m.LEDS],
        "filtro_db": float(10 * np.log10(m.LEDS[1][2])),
        "distancia": dist,
        "rf_dbm": float(rf),
        "rf_retardo_ns": m.RF_DRMS_NS,
        "pt_w": float(m.PT * m.factor_led(calor) * escala_potencia(p, luminarias)),
        "los": bool(comp["los"] > 0),
        "comp": {k: float(comp[k]) for k in ("los", "nlos", "sca")},
        "cir": {"t": t_ns[sel].tolist(), "h": cir[sel].tolist()},
        "leds": [t.tolist() for t in luminarias], "los_leds": [bool(v) for v in los_led], "rx": rx.tolist(),
        "n_tx": np.asarray(n_tx).tolist(), "n_rx": np.asarray(normales[j]).tolist(),
        "pds": [np.asarray(n).tolist() for n in normales], "pd_elegido": j,
        "pared": cen[::7].tolist(),
        "dim": [m.LX, m.LY, m.LZ],
        "rebotes": [rebotes(t, rx, n_tx, normales[j], cen, nor, sombra) for t in luminarias],
        "obstaculo": None if m.OBSTACULO is None else [float(v) for v in m.OBSTACULO],
        "tapa": [bool(m.bloqueado(t, rx)[0]) for t in luminarias],
        "aten_db_m": float(m.ATEN_DB_M),
        "fov_deg": float(np.degrees(m.FOV)),
        "led_semiangulo_deg": float(np.degrees(m.PHI_MEDIA)),
    }


def api_mapa(p, vigente=lambda: True):
    realista, semilla, cen, nor, n_tx, n_rx, sombra = prepara(p)
    normales, luminarias = soluciones(p, realista, n_rx)
    pesado = len(normales) > 1 or len(luminarias) > 1       # con soluciones se usa una grilla más gruesa
    xs = np.linspace(0.25, 5.75, 16 if pesado else 24)
    ys = np.linspace(0.19, 2.81, 8) if pesado else np.linspace(0.125, 2.875, 12)
    z = float(p["rx_z"])
    Z = np.zeros((len(ys), len(xs)))
    for i, x in enumerate(xs):
        if not vigente():
            return None          # llegó otra petición: se corta para que las tarjetas no esperen al mapa
        for j, y in enumerate(ys):
            _, comp, _, _ = m.sistema(np.array([x, y, z]), n_tx, normales, cen, nor,
                                      lambda: np.random.default_rng(semilla + 1000),
                                      luminarias=luminarias, sombra=sombra, polvo=realista)
            Z[j, i] = m.potencia_dbm(sum(comp.values()) * escala_potencia(p, luminarias), calentamiento(p))
    z = [[None if v <= -200 else float(v) for v in fila] for fila in Z]      # sin luz: hueco en el mapa, no -270 dBm
    return {"x": xs.tolist(), "y": ys.tolist(), "z": z, "leds": [t.tolist() for t in luminarias]}


RUTAS = {"/api/canal": api_canal, "/api/mapa": api_mapa}


class Manejador(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def enviar(self, codigo, cuerpo, tipo):
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(cuerpo)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        ruta = self.path.split("?")[0]
        if ruta == "/":
            ruta = "/index.html"
        archivo = os.path.normpath(os.path.join(STATIC, ruta.lstrip("/")))
        if not archivo.startswith(STATIC + os.sep) or not os.path.isfile(archivo):
            return self.enviar(404, b"no encontrado", "text/plain")
        tipo = mimetypes.guess_type(archivo)[0] or "application/octet-stream"
        with open(archivo, "rb") as f:
            self.enviar(200, f.read(), tipo + ("; charset=utf-8" if tipo.startswith("text") or "javascript" in tipo else ""))

    def do_POST(self):
        fn = RUTAS.get(self.path)
        if fn is None:
            return self.enviar(404, b"no encontrado", "text/plain")
        try:
            n = int(self.headers.get("Content-Length", 0))
            p = json.loads(self.rfile.read(n))
            ticket = next(_PETICIONES)
            ULTIMA[0] = ticket
            with BLOQUEO:
                if ULTIMA[0] != ticket:
                    salida = {"cancelado": True}      # mientras esperaba llegó otra petición
                elif fn is api_mapa:
                    salida = fn(p, lambda: ULTIMA[0] == ticket) or {"cancelado": True}
                else:
                    salida = fn(p)
            self.enviar(200, json.dumps(salida).encode(), "application/json")
        except Exception as e:  # noqa: BLE001
            self.enviar(400, json.dumps({"error": str(e)}).encode(), "application/json")


if __name__ == "__main__":
    print(f"Demostración en http://127.0.0.1:{PUERTO}  (Ctrl+C para cerrar)")
    ThreadingHTTPServer(("127.0.0.1", PUERTO), Manejador).serve_forever()
