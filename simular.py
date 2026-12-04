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
estados = {k: [] for k in m.POSICIONES}        # estado del azar de cada realización, para repetirlas más abajo
for k, p in m.POSICIONES.items():
    pr, dr = [], []
    for _ in range(N_MC):
        estados[k].append(rng.bit_generator.state)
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
estados_mapa = {}
for i, x in enumerate(xs):
    for j, y in enumerate(ys):
        estados_mapa[i, j] = rng.bit_generator.state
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
p0 = float(np.mean(res_r["Pr_dBm"])); ax[0].set_ylim(p0 - 1.5, p0 + 1.5); ax[1].set_ylim(0, 1)   # ventana de 3 dB: muestra que casi no cambia
for a_ in ax:
    a_.grid(alpha=.3)
fig.suptitle("Efecto del polvo, posición 1 (N = 40)")
guarda("08_sensibilidad_polvo.png")

def repetir(estado):
    """Vuelve a crear las paredes de una realización y devuelve el estado con el que sigue el polvo."""
    g = np.random.default_rng()
    g.bit_generator.state = estado
    c, n_ = m.paredes(g)
    return c, n_, g.bit_generator.state


def azar(estado):
    g = np.random.default_rng()
    g.bit_generator.state = estado
    return g


# 7. Comparación con radiofrecuencia: radio a 2,45 GHz medida en una mina (Coulibaly et al., 2013)
lam = 3e8 / 2.4e9
rf_libre = {k: 20.0 - 20 * np.log10(4 * np.pi * dist[k] / lam) for k in dist}      # referencia anterior
salida["rf_espacio_libre_dBm"] = {str(k): float(v_) for k, v_ in rf_libre.items()}
rf = {k: float(m.radio_dbm(dist[k])) for k in dist}
drms_umbral = {}
for k, p in m.POSICIONES.items():
    d_ = []
    for e in estados[k]:
        c, n_, e2 = repetir(e)
        cir, _ = m.canal(p, m.N_TX_REAL, m.N_RX_REAL, c, n_, azar(e2))
        d_.append(m.retardo_rms(cir, umbral_db=10)[0] * 1e9)
    drms_umbral[k] = float(np.mean(d_))
vel = lambda ns: None if ns < 0.01 else 1000 / (10 * ns)      # cota del artículo: 1 / (10 DRMS), en Mb/s
salida["radio_mina"] = {
    "frecuencia_Hz": m.F_RF, "Pt_dBm": m.PT_RF_DBM, "n": m.RF_N, "sombra_dB": m.RF_SOMBRA_DB,
    "Pr_dBm": {str(k): rf[k] for k in rf}, "DRMS_ns_medido": m.RF_DRMS_NS, "DRMS_ns_max_medido": m.RF_DRMS_MAX_NS,
    "velocidad_Mbps_radio": vel(m.RF_DRMS_NS),
    "velocidad_Mbps_vlc": {str(k): vel(est[k]["DRMS_ns_media"]) for k in est},
    "DRMS_ns_vlc_umbral_10dB": {str(k): v_ for k, v_ in drms_umbral.items()}}
fig, ax = plt.subplots(1, 2, figsize=(9.2, 3.7))
r = np.array([rf[k] for k in ks])
ax[0].plot(ks, [est[k]["Pr_dBm_media"] for k in ks], "o-", label="VLC (10 W ópticos)")
ax[0].plot(ks, r, "s--", color="C1", label="Radio 2,45 GHz en mina (20 dBm)")
ax[0].fill_between(ks, r - m.RF_SOMBRA_DB, r + m.RF_SOMBRA_DB, color="C1", alpha=.18, label="± σ de sombra de la radio")
ax[0].plot(ks, [rf_libre[k] for k in ks], ":", color="gray", label="Radio en espacio libre")
ax[0].set_ylabel("Potencia recibida (dBm)"); ax[0].legend(fontsize=7, loc="lower left"); ax[0].set_ylim(-43, -15)
ax[1].bar([str(k) for k in ks], [est[k]["DRMS_ns_media"] for k in ks], label="VLC (media por posición)")
ax[1].axhline(m.RF_DRMS_NS, color="C1", ls="--", label="Radio en mina, media medida")
ax[1].axhline(m.RF_DRMS_MAX_NS, color="C1", ls=":", label="Radio en mina, máximo medido")
ax[1].set_ylabel("Retardo RMS del canal (ns)"); ax[1].legend(fontsize=7); ax[1].set_ylim(0, 11.5)
for a_ in ax:
    a_.set_xlabel("Posición del receptor"); a_.grid(alpha=.3)
ax[0].set_xticks(ks); ax[0].set_xticklabels([str(k) for k in ks])
fig.suptitle("VLC simulado frente a radio medida en una mina (solo el canal, sin los equipos)")
guarda("09_comparacion_rf.png")

# 8. Ruido y relación señal a ruido (ecuaciones 37-39), solo como dato adicional
sig = {}
for k in ks:
    s = 10 ** (est[k]["Pr_dBm_media"] / 10) * 1e-3          # Pr ya incluye la responsividad (ec. 37)
    sig[k] = {"corriente_senal_A": s, "sigma_ruido_A": m.ruido_sigma(s / m.RESP)}
salida["ruido"] = {"BN_Hz": m.BN, **{str(k): v_ for k, v_ in sig.items()}}

# 9. Posición 3: inclinación del casco (rotación fija en 45°), con las mismas N_MC realizaciones de la sección 3
reales3 = [repetir(e) for e in estados[3]]
incl = np.arange(0, 91, 1.0)
pr_m, pr_s, dr_m = [], [], []
for b in incl:
    pr, dr = [], []
    for c, n_, e in reales3:
        _, _, h, d = medir(m.POSICIONES[3], m.N_TX_REAL, m.normal_rx(45, b), c, n_, azar(e))
        pr.append(float(m.potencia_dbm(h))); dr.append(d)
    pr_m.append(float(np.mean(pr))); pr_s.append(float(np.std(pr))); dr_m.append(float(np.mean(dr)))
v3 = np.array(m.POSICIONES[3]) - m.TX
v3 = v3 / np.linalg.norm(v3)
finas = np.arange(0, 90, 0.01)
con_los = [b for b in finas if -v3 @ m.normal_rx(45, b) >= np.cos(m.FOV)]
limite = float(max(con_los))
salida["inclinacion_posicion3"] = {"inclinacion_deg": incl.tolist(), "Pr_dBm_media": pr_m, "Pr_dBm_sigma": pr_s,
                                   "DRMS_ns_media": dr_m, "limite_linea_de_vista_deg": limite}
fig, ax = plt.subplots(2, 1, figsize=(7, 5.4), sharex=True)
ax[0].plot(incl, pr_m)
ax[0].fill_between(incl, np.array(pr_m) - pr_s, np.array(pr_m) + pr_s, alpha=.25)
ax[0].set_ylabel("Potencia recibida (dBm)")
ax[1].plot(incl, dr_m)
ax[1].set_ylabel("Retardo RMS (ns)"); ax[1].set_xlabel("Inclinación del casco (grados)")
for a_ in ax:
    a_.axvline(limite, ls="--", c="red", lw=1)
    a_.axvline(45, ls=":", c="gray", lw=1)
    a_.grid(alpha=.3)
ax[0].text(limite - 1, ax[0].get_ylim()[0] + 1, f"se pierde la línea de vista ({limite:.1f}°)", rotation=90,
           ha="right", va="bottom", fontsize=8, color="red")
ax[0].text(46, ax[0].get_ylim()[0] + 1, "caso del artículo (45°)", rotation=90, ha="left", va="bottom",
           fontsize=8, color="gray")
ax[0].set_title(f"Posición 3 según la inclinación del casco ({N_MC} realizaciones)")
guarda("10_inclinacion_casco_posicion3.png")

# 10. Soluciones: tres luminarias y casco con cinco fotodiodos, con las mismas realizaciones de las secciones 3 y 4
CONFIGS = [("actual", "1 LED, 1 fotodiodo (actual)", False, False),
           ("tres_luminarias", "3 luminarias, 1 fotodiodo", True, False),
           ("cinco_fotodiodos", "1 LED, 5 fotodiodos", False, True),
           ("ambas", "3 luminarias y 5 fotodiodos", True, True)]


def solucion(rx, incl_rx, cen, nor, estado, tres, multi):
    normales = m.normales_casco(45, incl_rx) if multi else [m.normal_rx(45, incl_rx)]
    cir, comp, _, los = m.sistema(rx, m.N_TX_REAL, normales, cen, nor, lambda: azar(estado),
                                  luminarias=m.LUMINARIAS if tres else None)
    return float(m.potencia_dbm(sum(comp.values()))), m.retardo_rms(cir)[0] * 1e9, any(los)


reales = {k: [repetir(e) for e in estados[k]] for k in m.POSICIONES}
sol = {}
incl_s = np.arange(0, 91, 2.0)
for clave, nombre, tres, multi in CONFIGS:
    posiciones = {}
    for k, p in m.POSICIONES.items():
        r = np.array([solucion(p, 45, c, n_, e, tres, multi) for c, n_, e in reales[k]])
        posiciones[k] = {"Pr_dBm_media": float(r[:, 0].mean()), "Pr_dBm_sigma": float(r[:, 0].std()),
                         "DRMS_ns_media": float(r[:, 1].mean()), "DRMS_ns_sigma": float(r[:, 1].std()),
                         "linea_de_vista": bool(r[0, 2])}
    curva = np.array([np.mean([solucion(m.POSICIONES[3], b, c, n_, e, tres, multi)[:2] for c, n_, e in reales[3]],
                              axis=0) for b in incl_s])
    plano = np.array([[solucion((x, y, 1.8), 45, cmap_w, cmap_n, estados_mapa[i, j], tres, multi)
                       for j, y in enumerate(ys)] for i, x in enumerate(xs)])
    pp, dd = plano[..., 0].ravel(), plano[..., 1].ravel()
    sol[clave] = {"nombre": nombre, "posiciones": posiciones,
                  "inclinacion_posicion3": {"inclinacion_deg": incl_s.tolist(), "Pr_dBm": curva[:, 0].tolist(),
                                            "DRMS_ns": curva[:, 1].tolist()},
                  "plano": {"Pr_dBm_media": float(pp.mean()), "Pr_dBm_min": float(pp.min()), "Pr_dBm_max": float(pp.max()),
                            "DRMS_ns_media": float(dd.mean()), "DRMS_ns_p90": float(np.percentile(dd, 90)),
                            "DRMS_ns_max": float(dd.max()),
                            "fraccion_con_linea_de_vista": float(plano[..., 2].mean())},
                  "_mapa": plano[..., 0]}
mapas = {c: sol[c].pop("_mapa") for c in sol}
salida["soluciones"] = sol

fig, ax = plt.subplots(2, 1, figsize=(7, 5.8), sharex=True)
for clave, nombre, *_ in CONFIGS:
    pos = sol[clave]["posiciones"]
    ax[0].plot(list(pos), [pos[k]["Pr_dBm_media"] for k in pos], "o-", label=nombre)
    ax[1].plot(list(pos), [pos[k]["DRMS_ns_media"] for k in pos], "o-", label=nombre)
ax[0].set_ylabel("Potencia recibida (dBm)"); ax[1].set_ylabel("Retardo RMS (ns)")
ax[1].set_xlabel("Posición del receptor"); ax[1].set_xticks(list(m.POSICIONES))
ax[0].legend(fontsize=8); ax[0].set_title("Antes y después en las cinco posiciones")
for a_ in ax:
    a_.grid(alpha=.3)
guarda("11_soluciones_cinco_posiciones.png")

fig, ax = plt.subplots(2, 1, figsize=(7, 5.8), sharex=True)
for clave, nombre, *_ in CONFIGS:
    c_ = sol[clave]["inclinacion_posicion3"]
    ax[0].plot(incl_s, c_["Pr_dBm"], label=nombre)
    ax[1].plot(incl_s, c_["DRMS_ns"], label=nombre)
ax[0].set_ylabel("Potencia recibida (dBm)"); ax[1].set_ylabel("Retardo RMS (ns)")
ax[1].set_xlabel("Inclinación del casco (grados)")
ax[0].legend(fontsize=8); ax[0].set_title("Posición 3 según la inclinación del casco")
for a_ in ax:
    a_.axvline(45, ls=":", c="gray", lw=1); a_.grid(alpha=.3)
guarda("12_soluciones_inclinacion.png")

vmin = min(v_.min() for v_ in mapas.values())
vmax = max(v_.max() for v_ in mapas.values())
fig, ax = plt.subplots(2, 2, figsize=(10, 5.4), sharex=True, sharey=True, layout="constrained")
for a_, (clave, nombre, tres, _) in zip(ax.ravel(), CONFIGS):
    im = a_.pcolormesh(xs, ys, mapas[clave].T, shading="nearest", vmin=vmin, vmax=vmax)
    for t in (m.LUMINARIAS if tres else [m.TX]):
        a_.scatter(t[0], t[1], marker="*", s=110, c="red")
    a_.annotate("3", m.POSICIONES[3][:2], color="white", fontsize=10, ha="center")
    a_.set_title(nombre, fontsize=10)
for a_ in ax[1]:
    a_.set_xlabel("Largo X (m)")
for a_ in ax[:, 0]:
    a_.set_ylabel("Ancho Y (m)")
fig.colorbar(im, ax=ax, label="Potencia recibida (dBm)")
fig.suptitle("Potencia en el plano a 1,8 m (casco a 45°)")
plt.savefig(os.path.join(FIG, "13_soluciones_mapa.png"), dpi=140)
plt.close()

# 11. Temperatura: el LED blanco entrega menos luz al calentarse y el receptor genera más ruido térmico.
#     El retardo RMS no cambia, porque no depende de cuánta potencia sale.
t_led = np.arange(25.0, 86.0, 5.0)
calor = t_led - m.T_LED_REF
delta = [float(10 * np.log10(m.factor_led(c_))) for c_ in calor]
pr_t = {k: [est[k]["Pr_dBm_media"] + d_ for d_ in delta] for k in est}
snr_t = {}
for k in est:
    snr_t[k] = []
    for c_, p_ in zip(calor, pr_t[k]):
        s = 10 ** (p_ / 10) * 1e-3
        snr_t[k].append(float(20 * np.log10(s / m.ruido_sigma(s / m.RESP, c_))))
salida["temperatura"] = {"temp_led_C": t_led.tolist(), "delta_Pr_dB": delta,
                         "Pr_dBm_por_posicion": {str(k): v_ for k, v_ in pr_t.items()},
                         "SNR_dB_por_posicion": {str(k): v_ for k, v_ in snr_t.items()}}
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
for k in est:
    ax[0].plot(t_led, pr_t[k], "o-", ms=3, label=f"Posición {k}")
    ax[1].plot(t_led, snr_t[k], "o-", ms=3, label=f"Posición {k}")
ax[0].set_ylabel("Potencia recibida (dBm)"); ax[1].set_ylabel("Relación señal a ruido (dB)")
for a_ in ax:
    a_.set_xlabel("Temperatura de unión del LED (°C)"); a_.grid(alpha=.3)
ax[0].legend(fontsize=7, ncol=2); ax[0].set_ylim(-29, -16)
fig.suptitle("Efecto de la temperatura (el receptor sube los mismos grados que el LED)")
guarda("14_temperatura.png")

# 12. Ancho de banda del LED: límite de velocidad aparte del canal, que no cambia (S7). El enlace queda con el menor
#     de los dos. Como control se calcula también cada respuesta al impulso pasada por el LED (convolución).
t_resp = np.arange(0, 600e-9, m.DT)
canal_mbps = {k: vel(est[k]["DRMS_ns_media"]) for k in est}
radio_mbps = vel(m.RF_DRMS_NS)
irs = {}
for k, p in m.POSICIONES.items():
    irs[k] = []
    for e in estados[k]:
        c, n_, e2 = repetir(e)
        irs[k].append(m.canal(p, m.N_TX_REAL, m.N_RX_REAL, c, n_, azar(e2))[0])
variantes = []
for nombre, f3db, frac in m.LEDS:
    resp_led = np.exp(-2 * np.pi * f3db * t_resp)
    lim = m.velocidad_led_mbps(f3db)
    d_pr = float(10 * np.log10(frac))
    fila = {"nombre": nombre, "f3dB_Hz": f3db, "fraccion_potencia": frac, "DRMS_ns_led": m.retardo_led(f3db) * 1e9,
            "velocidad_Mbps_led": lim, "delta_Pr_dB": d_pr, "Pr_dBm": {}, "SNR_dB": {},
            "velocidad_Mbps_enlace": {}, "velocidad_Mbps_convolucionada": {}}
    for k in est:
        pr = est[k]["Pr_dBm_media"] + d_pr
        s = 10 ** (pr / 10) * 1e-3
        conv = float(np.mean([m.retardo_rms(np.convolve(h_, resp_led))[0] * 1e9 for h_ in irs[k]]))
        fila["Pr_dBm"][str(k)] = pr
        fila["SNR_dB"][str(k)] = float(20 * np.log10(s / m.ruido_sigma(s / m.RESP)))
        fila["velocidad_Mbps_enlace"][str(k)] = min(lim, canal_mbps[k])
        fila["velocidad_Mbps_convolucionada"][str(k)] = vel(conv)
    variantes.append(fila)
salida["ancho_de_banda_led"] = {"velocidad_Mbps_canal": {str(k): v_ for k, v_ in canal_mbps.items()},
                                "velocidad_Mbps_radio": radio_mbps, "variantes": variantes}

AZUL, NARANJA, TINTA = "#2a78d6", "#eb6834", "#1f1f1e"
with plt.rc_context({"font.size": 9, "text.color": TINTA, "axes.labelcolor": TINTA, "xtick.color": TINTA,
                     "ytick.color": TINTA, "axes.spines.top": False, "axes.spines.right": False}):
    fig, ax = plt.subplots(2, 1, figsize=(7.4, 6.2), gridspec_kw={"height_ratios": [1.15, 1]})
    mejor, peor = max(canal_mbps, key=canal_mbps.get), min(canal_mbps, key=canal_mbps.get)
    filas = [(v_["nombre"], v_["velocidad_Mbps_led"], AZUL) for v_ in variantes]
    filas += [(f"Canal VLC, posición {peor}", canal_mbps[peor], AZUL),
              (f"Canal VLC, posición {mejor}", canal_mbps[mejor], AZUL),
              ("Canal de radio en mina", radio_mbps, NARANJA)]
    filas.sort(key=lambda f: f[1], reverse=True)
    y = np.arange(len(filas))
    ax[0].barh(y, [f[1] for f in filas], height=.62, color=[f[2] for f in filas])
    for i, f in enumerate(filas):
        ax[0].text(f[1] + 3, i, f"{f[1]:.0f}", va="center", fontsize=9)
    ax[0].set_yticks(y); ax[0].set_yticklabels([f[0] for f in filas])
    ax[0].set_xlim(0, 225); ax[0].set_xlabel("Velocidad máxima (Mb/s)"); ax[0].grid(axis="x", alpha=.25)
    ax[0].set_axisbelow(True)
    ax[0].set_title("Límites por separado (juntos rinden menos)", loc="left")
    x = np.array(ks, dtype=float)
    ax[1].plot(x - .12, [variantes[0]["Pr_dBm"][str(k)] for k in ks], "o", ms=8, color=AZUL, label="VLC sin filtro")
    ax[1].plot(x, [variantes[1]["Pr_dBm"][str(k)] for k in ks], "o", ms=8, mfc="white", mew=2, color=AZUL,
               label="VLC con filtro azul")
    ax[1].plot(x + .12, [rf[k] for k in ks], "s", ms=7, color=NARANJA, label="Radio en mina (20 dBm)")
    ax[1].set_xticks(ks); ax[1].set_xlabel("Posición del receptor"); ax[1].set_ylabel("Potencia recibida (dBm)")
    ax[1].set_ylim(-40, -15); ax[1].grid(axis="y", alpha=.25)
    ax[1].set_title("El precio del filtro azul: llega 10 dB menos", loc="left")
    ax[1].legend(loc="upper center", bbox_to_anchor=(.5, -.24), ncol=3, frameon=False)
    guarda("15_ancho_de_banda_led.png")

with open(os.path.join(RES, "resultados.json"), "w") as f:
    json.dump(salida, f, indent=1, ensure_ascii=False)
print(json.dumps({k: salida[k] for k in ("posicion1", "cinco_posiciones", "mapa_potencia_dBm", "mapa_DRMS_ns")},
                 indent=1, ensure_ascii=False))
