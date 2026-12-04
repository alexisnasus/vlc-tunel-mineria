"""Corre toda la simulación del Proyecto 2 y deja figuras y tablas.

Uso (desde esta carpeta):  python3 -B simular.py
Salida: figuras/*.png y resultados/resultados.json
Solo numpy y matplotlib. Semilla fija: los resultados se repiten.
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import modelo_minero as m

AQUI = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.normpath(os.path.join(AQUI, "figuras"))
RES = os.path.normpath(os.path.join(AQUI, "resultados"))
os.makedirs(FIG, exist_ok=True)
os.makedirs(RES, exist_ok=True)
N_MC = 30
T_NS = np.arange(m.N_BINS) * m.DT * 1e9
salida = {}


def guarda(nombre):
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, nombre), dpi=140)
    plt.close()


def medir(rx, n_tx, n_rx, cen, nor, rng, **kw):
    cir, comp = m.canal(rx, n_tx, n_rx, cen, nor, rng, **kw)
    h = sum(comp.values())
    return cir, comp, h, m.retardo_rms(cir)[0] * 1e9


# 1. Referencia contra realista, posición 1 (figura 12 del artículo)
rng = np.random.default_rng(2026)
cen0, nor0 = m.paredes(irregulares=False)
cen1, nor1 = m.paredes(rng)
cir_ref, comp_ref, h_ref, d_ref = medir(m.POSICIONES[1], m.N_TX_REF, m.N_RX_REF, cen0, nor0, rng,
                                        sombra=False, polvo=False)
cir_real, comp_real, h_real, d_real = medir(m.POSICIONES[1], m.N_TX_REAL, m.N_RX_REAL, cen1, nor1, rng)
salida["posicion1"] = {"referencia": {"H": h_ref, "DRMS_ns": d_ref, **comp_ref},
                       "realista": {"H": h_real, "DRMS_ns": d_real, **comp_real}}
plt.figure(figsize=(7, 3.6))
plt.plot(T_NS, cir_ref, label="Referencia (ideal)")
plt.plot(T_NS, cir_real, label="Realista (túnel, sombra, polvo)")
plt.xlim(5, 40)
plt.xlabel("Tiempo (ns)"); plt.ylabel("Respuesta al impulso h(t)")
plt.title("Posición 1 del receptor"); plt.legend(); plt.grid(alpha=.3)
guarda("01_cir_referencia_vs_realista.png")

# 2. CIR en las cinco posiciones (figura 8 del artículo), una realización
fig, ax = plt.subplots(figsize=(7.5, 4))
dist = {}
for k, p in m.POSICIONES.items():
    cir, comp, h, d = medir(p, m.N_TX_REAL, m.N_RX_REAL, cen1, nor1, rng)
    dist[k] = float(np.linalg.norm(np.array(p) - m.TX))
    ax.plot(T_NS, cir, label=f"Posición {k} ({dist[k]:.2f} m)")
ax.set_xlim(5, 45); ax.set_yscale("symlog", linthresh=1e-9); ax.set_ylim(0, 6e-6)
ax.set_xlabel("Tiempo (ns)"); ax.set_ylabel("h(t)"); ax.legend(fontsize=8); ax.grid(alpha=.3)
ax.set_title("Respuesta al impulso en las cinco posiciones")
guarda("02_cir_cinco_posiciones.png")

# 3. Estadística de las cinco posiciones con N_MC realizaciones de paredes y polvo
est = {}
for k, p in m.POSICIONES.items():
    pr, dr = [], []
    for _ in range(N_MC):
        c, n_ = m.paredes(rng)
        _, comp, h, d = medir(p, m.N_TX_REAL, m.N_RX_REAL, c, n_, rng)
        pr.append(float(m.potencia_dbm(h)))
        dr.append(d)
    est[k] = {"distancia_m": dist[k], "Pr_dBm_media": float(np.mean(pr)), "Pr_dBm_sigma": float(np.std(pr)),
              "DRMS_ns_media": float(np.mean(dr)), "DRMS_ns_sigma": float(np.std(dr))}
salida["cinco_posiciones"] = est
plt.figure(figsize=(6.4, 3.6))
ks = list(est)
plt.errorbar(ks, [est[k]["Pr_dBm_media"] for k in ks], [est[k]["Pr_dBm_sigma"] for k in ks], fmt="o-", capsize=3)
plt.xlabel("Posición del receptor"); plt.ylabel("Potencia recibida (dBm)")
plt.title(f"Potencia recibida, media ± σ ({N_MC} realizaciones)"); plt.grid(alpha=.3)
guarda("03_potencia_cinco_posiciones.png")

# 4. Mapa del plano a 1,8 m (figuras 14 y 15 del artículo)
xs = np.linspace(0.25, 5.75, 24)
ys = np.linspace(0.125, 2.875, 12)
P = np.zeros((len(xs), len(ys)))
D = np.zeros_like(P)
cmap_w, cmap_n = m.paredes(rng)
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        _, comp, h, d = medir((x, y, 1.8), m.N_TX_REAL, m.N_RX_REAL, cmap_w, cmap_n, rng)
        P[i, j] = m.potencia_dbm(h)
        D[i, j] = d
v = P.ravel()
salida["mapa_potencia_dBm"] = {"media": float(v.mean()), "sigma": float(v.std()), "p90": float(np.percentile(v, 90)),
                               "max": float(v.max()), "min": float(v.min())}
vd = D.ravel()
salida["mapa_DRMS_ns"] = {"media": float(vd.mean()), "sigma": float(vd.std()), "p90": float(np.percentile(vd, 90)),
                          "max": float(vd.max()), "min": float(vd.min())}
for dato, nombre, etiqueta, archivo in ((P, "Potencia recibida (dBm)", "dBm", "04_mapa_potencia.png"),
                                        (D, "Retardo RMS (ns)", "ns", "05_mapa_retardo_rms.png")):
    plt.figure(figsize=(7.5, 3.4))
    plt.pcolormesh(xs, ys, dato.T, shading="nearest")
    plt.colorbar(label=etiqueta)
    plt.scatter(*m.TX[:2], marker="*", s=160, c="red", label="Emisor")
    for k, p in m.POSICIONES.items():
        plt.annotate(str(k), p[:2], color="white", fontsize=9, ha="center")
    plt.xlabel("Largo del túnel X (m)"); plt.ylabel("Ancho Y (m)"); plt.title(nombre + " a 1,8 m de altura")
    plt.legend(loc="upper right", fontsize=8)
    guarda(archivo)
plt.figure(figsize=(6, 3.6))
vs = np.sort(v)
plt.plot(vs, np.arange(1, len(vs) + 1) / len(vs))
plt.xlabel("Potencia recibida (dBm)"); plt.ylabel("CDF empírica"); plt.grid(alpha=.3)
plt.title("Distribución de la potencia en el plano a 1,8 m")
guarda("06_cdf_potencia.png")

# 5. Sensibilidad a la sombra: con la altura máxima de los obstáculos del artículo (2 m) la sombra casi no actúa
#    sobre un receptor a 1,8 m en un casco; se barre la altura máxima de la maquinaria (1 min de exposición).
barrido_h = [2.0, 3.0, 4.0, 4.5]
res_h = {}
m.T_SOMBRA_MIN = 1.0
for k, p in m.POSICIONES.items():
    res_h[k] = []
    for hmax in barrido_h:
        m.ALTO_MAX_OBST = hmax
        rr = []
        for _ in range(10):
            c, n_ = m.paredes(rng)
            _, comp, h, d = medir(p, m.N_TX_REAL, m.N_RX_REAL, c, n_, rng)
            rr.append(float(m.potencia_dbm(h)))
        res_h[k].append(float(np.mean(rr)))
m.ALTO_MAX_OBST = 2.0
salida["sensibilidad_sombra"] = {"alto_max_obstaculo_m": barrido_h, "Pr_dBm_por_posicion": res_h}
plt.figure(figsize=(6.4, 3.8))
for k in res_h:
    plt.plot(barrido_h, res_h[k], "o-", label=f"Posición {k}")
plt.xlabel("Altura máxima de la maquinaria (m)"); plt.ylabel("Potencia recibida (dBm)")
plt.legend(fontsize=8, loc="lower left"); plt.grid(alpha=.3); plt.title("Efecto de la maquinaria (sombra), 5 obstáculos/min, 1 min")
guarda("07_sensibilidad_sombra.png")

# 6. Sensibilidad al polvo: coeficiente de reflexión de las partículas (con N fijo en 40)
barrido_r = [0.0, 0.1, 0.3, 0.6, 1.0]
res_r = {"DRMS_ns": [], "Pr_dBm": [], "sca_sobre_los": []}
for rho in barrido_r:
    m.RHO_DISP = rho
    dr, pr, rel = [], [], []
    for _ in range(20):
        c, n_ = m.paredes(rng)
        _, comp, h, d = medir(m.POSICIONES[1], m.N_TX_REAL, m.N_RX_REAL, c, n_, rng)
        dr.append(d); pr.append(float(m.potencia_dbm(h))); rel.append(comp["sca"] / comp["los"])
    res_r["DRMS_ns"].append(float(np.mean(dr))); res_r["Pr_dBm"].append(float(np.mean(pr)))
    res_r["sca_sobre_los"].append(float(np.mean(rel)))
m.RHO_DISP = 0.1
salida["sensibilidad_polvo"] = {"rho_particulas": barrido_r, **res_r}
fig, ax = plt.subplots(1, 2, figsize=(8.5, 3.4))
ax[0].plot(barrido_r, res_r["Pr_dBm"], "o-"); ax[0].set_xlabel("Reflectancia de las partículas"); ax[0].set_ylabel("Potencia (dBm)")
ax[1].plot(barrido_r, res_r["DRMS_ns"], "o-"); ax[1].set_xlabel("Reflectancia de las partículas"); ax[1].set_ylabel("Retardo RMS (ns)")
ax[0].set_ylim(-14, -11); ax[1].set_ylim(0, 1)   # mismos rangos que otras figuras: muestra que casi no cambia
for a_ in ax:
    a_.grid(alpha=.3)
fig.suptitle("Efecto del polvo, posición 1 (N = 40)")
guarda("08_sensibilidad_polvo.png")

# 7. Comparación con radiofrecuencia (modelo de espacio libre; ver resultados.md para los límites)
F_RF, PT_RF_DBM = 2.4e9, 20.0
lam = 3e8 / F_RF
rf = {k: PT_RF_DBM - 20 * np.log10(4 * np.pi * dist[k] / lam) for k in dist}
salida["rf_espacio_libre_dBm"] = {str(k): float(v_) for k, v_ in rf.items()}
plt.figure(figsize=(6.4, 3.6))
plt.plot(ks, [est[k]["Pr_dBm_media"] for k in ks], "o-", label="VLC realista (Pt = 10 W óptica)")
plt.plot(ks, [rf[k] for k in ks], "s--", label="RF 2,4 GHz, espacio libre (Pt = 20 dBm)")
plt.xlabel("Posición del receptor"); plt.ylabel("Potencia recibida (dBm)"); plt.legend(fontsize=8); plt.grid(alpha=.3)
plt.title("Comparación de potencia recibida")
guarda("09_comparacion_rf.png")

# 8. Ruido y relación señal a ruido (ecuaciones 37-39), solo como dato adicional
sig = {}
for k in ks:
    s = 10 ** (est[k]["Pr_dBm_media"] / 10) * 1e-3          # Pr ya incluye la responsividad (ec. 37)
    sig[k] = {"corriente_senal_A": s, "sigma_ruido_A": m.ruido_sigma(s / m.RESP)}
salida["ruido"] = {"BN_Hz": m.BN, **{str(k): v_ for k, v_ in sig.items()}}

with open(os.path.join(RES, "resultados.json"), "w") as f:
    json.dump(salida, f, indent=1, ensure_ascii=False)
print(json.dumps({k: salida[k] for k in ("posicion1", "cinco_posiciones", "mapa_potencia_dBm", "mapa_DRMS_ns")},
                 indent=1, ensure_ascii=False))
