"""Modelo de canal VLC para un túnel de minería subterránea (Proyecto 2, CIT3434).

Implementa el modelo de Palacios Játiva et al., IEEE Access, vol. 8, 2020 (en material/):
línea de vista con inclinación y rotación (ecs. 5-9), primer rebote en paredes irregulares (ecs. 10-14),
sombra por maquinaria con proceso de Poisson (ecs. 15-21), dispersión por polvo con el modelo de disco
unificado (ecs. 22-28), respuesta al impulso (ec. 32) y retardo RMS (ecs. 35-36).
Parámetros: tablas 2 y 3 del artículo (ver «Parámetros del entorno de minería.md»).

No crear entornos virtuales ni dejar __pycache__ dentro de la bóveda (Syncthing los replicaría):
ejecutar siempre con  python3 -B.
Solo usa numpy.

Supuestos propios, donde el artículo es ambiguo (todos están también en «Resultados de la simulación.md»):
  S1. Las dos paredes laterales están en y = 0 e y = 3 y tienen 18 x 15 elementos cada una. En el caso
      irregular, la normal de cada elemento sale de las ecuaciones del artículo (beta y alpha uniformes en
      [0, 180] grados); en la pared de y = 3 se refleja el componente y para que mire hacia adentro, porque
      con alpha entre 0 y 180 grados la normal siempre miraría hacia afuera.
  S2. Área de cada elemento reflectante: ver AREA_ELEMENTO (la tabla 3 dice 1 cm²).
  S3. Sombra: obstáculos con ancho y alto uniformes en [0, 2] m, posición uniforme sobre el piso del túnel
      (el artículo dice U[0,25], que no cabe en un túnel de 6 x 3 m), intensidad 5 por minuto y ventana
      de T_SOMBRA_MIN minutos. Se usa la ponderación analítica P = exp(-eps * t * E[pv]) del artículo.
  S4. La función de fase de dispersión usa fsca = ptotal(mu) * sin(theta_s), con theta_s el ángulo de
      dispersión (el artículo escribe sin(mu), con mu = cos(theta_s), que parece un error de notación).
  S5. Los dispersores se reparten en un disco horizontal de radio 1 m a la altura del receptor.
  S6. Ancho de banda de ruido: 10 MHz (el artículo no lo da; su cota Rb <= 1/(10 DRMS) da unos 12 MHz).
  S7. El ancho de banda del LED no entra en la respuesta al impulso: se trata como un límite de velocidad
      aparte y el enlace queda con el menor entre ese límite y el del canal. No se modelan la menor
      responsividad en el azul, la atenuación ni el ruido que agrega el ecualizador.
"""
import numpy as np

C = 3.0e8

# --- Tabla 3 del artículo ---
PT = 10.0                          # potencia óptica transmitida, W
PHI_MEDIA = np.deg2rad(60.0)       # semiángulo del LED a media potencia
FOV = np.deg2rad(70.0)             # semicampo de visión del receptor
AP = 1.0e-4                        # área activa del fotodiodo, 1 cm² en m²
RESP = 0.53                        # responsividad, A/W
N_REF = 1.5                        # índice de refracción
G_CONC = 1.0                       # sin concentrador: la tabla 3 del artículo solo da un filtro con ganancia 1
M = -np.log(2.0) / np.log(np.cos(PHI_MEDIA))   # número de Lambert (= 1)
RHO_PARED = 0.6
RHO_DISP = 0.1
N_DISP = 40
RADIO_DISCO = 1.0
GAMMA, G_HG, F_HG = 0.017, 0.72, 0.5     # parámetros atmosféricos
KR_RANGO = (0.01, 0.1)             # coeficiente de Rayleigh, uniforme
KM_RANGO = (0.0, 10.0)             # coeficiente de Mie, uniforme
EPS_OBST = 5.0                     # obstáculos por minuto
T_SOMBRA_MIN = 1.0                 # S3
ANCHO_MAX_OBST = 2.0               # ancho del obstáculo ~ U[0, ANCHO_MAX_OBST] m (artículo: 2 m)
ALTO_MAX_OBST = 2.0                # alto del obstáculo ~ U[0, ALTO_MAX_OBST] m (artículo: 2 m)
AREA_ELEMENTO = (6.0 / 18) * (5.0 / 15)   # S2, m²: lo que cubre cada elemento de pared (6 x 5 m en 18 x 15).
#   La tabla 3 dice 1 cm², pero con ese valor el rebote en paredes es 1e-4 de la línea de vista y el retardo RMS
#   sale 0, contradiciendo la tabla 4 del artículo (media 2,09 ns). Se probó: ver «Resultados de la simulación.md».

# --- Tabla 2 ---
LX, LY, LZ = 6.0, 3.0, 5.0
NX, NZ = 18, 15
DT = 0.25e-9                       # resolución temporal
N_BINS = 400                       # 100 ns de ventana
TX = np.array([3.0, 0.5, 4.5])
POSICIONES = {1: (3.0, 1.0, 1.8), 2: (3.0, 1.5, 1.8), 3: (4.0, 2.0, 1.8),
              4: (2.2, 2.5, 1.8), 5: (1.0, 2.5, 1.6)}

# Constantes del ruido (tabla 3)
K_B, Q_E, T_K = 1.38e-23, 1.6e-19, 295.0
I_BG, I2, I3 = 10e-9, 0.562, 0.0868
C_PD, GAM_FET, GM, G_LAZO = 112e-8, 1.5, 0.03, 10.0
BN = 10e6                          # S6

# --- Temperatura ---
T_LED_REF = 25.0                   # temperatura de unión del LED a la que se toman los 10 W, °C (supuesto)
ALFA_LED = 0.10 / 60.0             # luz que pierde el LED blanco por grado: ~10 % entre 25 y 85 °C (Kusuma et al., 2020)

# --- Radio de referencia medida en una mina (Coulibaly et al., PIER B, vol. 50, 2013; 2,45 GHz, una antena) ---
F_RF = 2.45e9
PT_RF_DBM = 20.0                   # supuesto, con antenas de 0 dBi
RF_N, RF_SOMBRA_DB = 1.5, 3.24     # exponente de pérdida y desviación de la sombra, con línea de vista, 1 a 26 m
RF_DRMS_NS, RF_DRMS_MAX_NS = 4.88, 8.54    # retardo RMS medido (media y máximo), umbral de 10 dB

# --- Ancho de banda del LED (S7) ---
# LED blanco medido por Le Minh et al., IEEE Photonics Technology Letters, vol. 21, n.º 15, 2009: la luz blanca
# responde hasta 2,5 MHz; solo su parte azul (10 % de la potencia emitida) hasta unos 14 MHz; con filtro azul y
# ecualizador en el receptor, 50 MHz. Cada variante: nombre, ancho de banda a 3 dB (Hz) y fracción de potencia.
LEDS = (("LED blanco", 2.5e6, 1.0),
        ("Con filtro azul", 14e6, 0.10),
        ("Con filtro azul y ecualizador", 50e6, 0.10))


def normal_tx(rot_deg, incl_deg):
    """Ecuación 5 del artículo: n = [sin b cos a, sin b sin a, -cos b] (apunta hacia abajo)."""
    a, b = np.deg2rad(rot_deg), np.deg2rad(incl_deg)
    return np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), -np.cos(b)])


def normal_rx(rot_deg, incl_deg):
    """Ecuación 7: n = [sin b cos a, sin b sin a, cos b] (apunta hacia arriba)."""
    a, b = np.deg2rad(rot_deg), np.deg2rad(incl_deg)
    return np.array([np.sin(b) * np.cos(a), np.sin(b) * np.sin(a), np.cos(b)])


N_TX_REAL, N_RX_REAL = normal_tx(45, 45), normal_rx(45, 45)
N_TX_REF, N_RX_REF = np.array([0.0, 0.0, -1.0]), np.array([0.0, 0.0, 1.0])   # «hacia abajo / arriba»


def paredes(rng=None, irregulares=True):
    """Centros y normales de los elementos de las dos paredes laterales (S1)."""
    xs = (np.arange(NX) + 0.5) * LX / NX
    zs = (np.arange(NZ) + 0.5) * LZ / NZ
    gx, gz = np.meshgrid(xs, zs, indexing="ij")
    cen, nor = [], []
    for y0, signo in ((0.0, 1.0), (LY, -1.0)):
        c = np.stack([gx.ravel(), np.full(gx.size, y0), gz.ravel()], axis=1)
        if irregulares:
            b = np.deg2rad(rng.uniform(0, 180, gx.size))
            a = np.deg2rad(rng.uniform(0, 180, gx.size))
            n = np.stack([np.sin(b) * np.cos(a), signo * np.sin(b) * np.sin(a), np.cos(b)], axis=1)
        else:
            n = np.tile([0.0, signo, 0.0], (gx.size, 1))
        cen.append(c)
        nor.append(n)
    return np.concatenate(cen), np.concatenate(nor)


# --- Sombra (sección V) ---
_gx = (np.arange(36) + 0.5) * LX / 36
_gy = (np.arange(18) + 0.5) * LY / 18
GRID = np.stack(np.meshgrid(_gx, _gy, indexing="ij"), axis=-1).reshape(-1, 2)


def prob_libre(a, b, t_min=None):
    """Ponderación P = exp(-eps t E[pv]) para segmentos a->b (arrays de forma (K,3) o (3,)).
    E[pv] es la probabilidad de que un obstáculo uniforme sobre el piso bloquee el segmento (ecs. 15-19)."""
    t = T_SOMBRA_MIN if t_min is None else t_min
    a = np.atleast_2d(np.asarray(a, float))
    b = np.atleast_2d(np.asarray(b, float))
    a, b = np.broadcast_arrays(a, b)
    cd = b[:, :2] - a[:, :2]                               # (K,2) proyección del segmento
    L2 = np.maximum((cd ** 2).sum(1), 1e-12)
    rel = GRID[None, :, :] - a[:, None, :2]                # (K,G,2)
    u = (rel * cd[:, None, :]).sum(2) / L2[:, None]        # posición del pie de la perpendicular
    perp = rel - u[..., None] * cd[:, None, :]
    d = np.sqrt((perp ** 2).sum(2))
    s = a[:, None, 2] + (b[:, None, 2] - a[:, None, 2]) * np.clip(u, 0, 1)   # altura del enlace sobre el pie
    en_tramo = (u >= 0) & (u <= 1)
    pb = (np.clip(1 - 2 * d / ANCHO_MAX_OBST, 0, 1) * np.clip((ALTO_MAX_OBST - s) / ALTO_MAX_OBST, 0, 1)
          * en_tramo)                                      # w ~ U[0,W], h ~ U[0,H]
    e_pv = pb.mean(1)
    return np.exp(-EPS_OBST * t * e_pv)


# --- Dispersión (sección VI) ---
def fase_total(mu, kr, km):
    ks = kr + km
    p_ray = 3.0 * (1 + 3 * GAMMA + (1 - GAMMA) * mu ** 2) / (16 * np.pi * (1 + 2 * GAMMA))
    g, f = G_HG, F_HG
    p_mie = (1 - g ** 2) / (4 * np.pi) * (1 / (1 + g ** 2 - 2 * g * mu) ** 1.5
                                           + f * (3 * mu ** 2 - 1) / (2 * (1 + g ** 2) ** 1.5))
    return (kr * p_ray + km * p_mie) / ks


# --- Extras propios de la demostración (no están en el artículo). Con los valores por defecto no cambian nada. ---
ATEN_DB_M = 0.0     # el aire con polvo apaga la luz: dB perdidos por metro de recorrido (0 = como el artículo)
OBSTACULO = None    # un vehículo opaco, como caja desde el piso: (x0, x1, y0, y1, alto) en m; None = sin vehículo


def aten(dist):
    """Factor (lineal) por el que el polvo apaga un recorrido de `dist` m (Beer-Lambert expresado en dB por metro)."""
    return 10.0 ** (-ATEN_DB_M * np.asarray(dist, float) / 10.0) if ATEN_DB_M else 1.0


def bloqueado(a, b):
    """Para cada segmento a->b (formas (3,) o (K,3)): True si cruza la caja OBSTACULO (método de las losas)."""
    a, b = np.broadcast_arrays(np.atleast_2d(np.asarray(a, float)), np.atleast_2d(np.asarray(b, float)))
    if OBSTACULO is None:
        return np.zeros(len(a), bool)
    x0, x1, y0, y1, alto = OBSTACULO
    lo, hi = np.array([x0, y0, 0.0]), np.array([x1, y1, alto])
    paso = b - a
    t0, t1, vivo = np.zeros(len(a)), np.ones(len(a)), np.ones(len(a), bool)
    for k in range(3):
        par = np.abs(paso[:, k]) < 1e-12
        with np.errstate(divide="ignore", invalid="ignore"):
            ta, tb = (lo[k] - a[:, k]) / paso[:, k], (hi[k] - a[:, k]) / paso[:, k]
        t0 = np.maximum(t0, np.where(par, -np.inf, np.minimum(ta, tb)))
        t1 = np.minimum(t1, np.where(par, np.inf, np.maximum(ta, tb)))
        vivo &= ~(par & ((a[:, k] < lo[k]) | (a[:, k] > hi[k])))
    return vivo & (t0 <= t1)


def canales(rx, n_tx, normales, cen, nor, rng, sombra=True, polvo=True, n_disp=N_DISP, tx=None):
    """Canal desde un LED en tx hasta un receptor en rx, para varias orientaciones del fotodiodo a la vez.
    Devuelve una lista con (CIR, ganancias DC por componente), una por cada normal."""
    tx = TX if tx is None else np.asarray(tx, float)
    rx = np.asarray(rx, float)
    cirs = [np.zeros(N_BINS) for _ in normales]
    comps = [{"los": 0.0, "nlos": 0.0, "sca": 0.0} for _ in normales]

    def agrega(j, h, dist, clave):
        k = np.clip(np.round(dist / C / DT).astype(int), 0, N_BINS - 1)
        np.add.at(cirs[j], k, h)
        comps[j][clave] += float(np.sum(h))

    # Línea de vista (ec. 9, con sombra ec. 20)
    v = rx - tx
    d = np.linalg.norm(v)
    u = v / d
    cphi = float(u @ n_tx)
    libre = float(prob_libre(tx, rx)[0]) if sombra else 1.0
    if OBSTACULO is not None and bloqueado(tx, rx)[0]:
        libre = 0.0
    for j, n_rx in enumerate(normales):
        cpsi = float(-u @ n_rx)
        if cphi > 0 and 0 < cpsi and np.arccos(min(cpsi, 1.0)) <= FOV:
            h = (M + 1) * AP * cphi ** M * cpsi * G_CONC / (2 * np.pi * d ** 2)
            agrega(j, np.array([h * libre * aten(d)]), np.array([d]), "los")

    # Primer rebote en las paredes (ec. 14, con sombra ec. 21)
    v1 = cen - tx
    d1 = np.linalg.norm(v1, axis=1)
    v2 = rx - cen
    d2 = np.linalg.norm(v2, axis=1)
    c_phi_iw = (v1 @ n_tx) / d1
    c_th_iw = -(v1 * nor).sum(1) / d1
    c_phi_wj = (v2 * nor).sum(1) / d2
    base = (c_phi_iw > 0) & (c_th_iw > 0) & (c_phi_wj > 0)
    c_th_wj = [-(v2 @ n_rx) / d2 for n_rx in normales]
    oks = [base & (c > np.cos(FOV)) for c in c_th_wj]
    alguno = np.logical_or.reduce(oks)
    p_pared = np.ones(len(cen))
    if sombra and alguno.any():                       # la sombra no depende de hacia dónde mira el fotodiodo
        p_pared[alguno] = prob_libre(tx, cen[alguno]) * prob_libre(cen[alguno], rx)
    if OBSTACULO is not None and alguno.any():
        p_pared[alguno] *= ~(bloqueado(tx, cen[alguno]) | bloqueado(cen[alguno], rx))
    for j, ok in enumerate(oks):
        h = np.zeros(len(cen))
        h[ok] = ((M + 1) * AP * AREA_ELEMENTO * RHO_PARED / (2 * np.pi * d1[ok] ** 2 * d2[ok] ** 2)
                 * c_phi_iw[ok] ** M * c_th_iw[ok] * c_phi_wj[ok] * c_th_wj[j][ok] * G_CONC)
        h[ok] *= p_pared[ok] * aten((d1 + d2)[ok])
        agrega(j, h[ok], (d1 + d2)[ok], "nlos")

    # Dispersión por polvo (ec. 28)
    if polvo:
        r = RADIO_DISCO * np.sqrt(rng.uniform(size=n_disp))       # a = 1: uniforme en el disco
        ang = rng.uniform(-np.pi, np.pi, n_disp)
        s = rx + np.stack([r * np.cos(ang), r * np.sin(ang), np.zeros(n_disp)], axis=1)
        w1 = s - tx
        e1 = np.linalg.norm(w1, axis=1)
        w2 = rx - s
        e2 = np.linalg.norm(w2, axis=1)
        c_phi = (w1 @ n_tx) / e1
        mu = (w1 * w2).sum(1) / (e1 * e2)
        kr = rng.uniform(*KR_RANGO, n_disp)
        km = rng.uniform(*KM_RANGO, n_disp)
        gn = RHO_DISP * fase_total(mu, kr, km) * np.sqrt(np.clip(1 - mu ** 2, 0, 1)) / n_disp   # S4
        dtot = e1 + e2
        for j, n_rx in enumerate(normales):
            c_th = -(w2 @ n_rx) / e2
            ok = (c_phi > 0) & (c_th > np.cos(FOV))
            hs = np.where(ok, AP * (M + 1) * gn / (2 * np.pi * dtot ** 2) * np.clip(c_phi, 0, 1) ** M
                          * np.clip(c_th, 0, 1), 0.0)
            hs = hs * aten(dtot)
            if OBSTACULO is not None:
                hs = np.where(bloqueado(tx, s) | bloqueado(s, rx), 0.0, hs)
            agrega(j, hs, dtot, "sca")
    return list(zip(cirs, comps))


def canal(rx, n_tx, n_rx, cen, nor, rng, sombra=True, polvo=True, n_disp=N_DISP, tx=None):
    """Devuelve la CIR (vector de N_BINS) y las ganancias DC de cada componente para un receptor."""
    return canales(rx, n_tx, [n_rx], cen, nor, rng, sombra=sombra, polvo=polvo, n_disp=n_disp, tx=tx)[0]


# --- Soluciones (propias, no son del artículo) ---
LUMINARIAS = [np.array([x, TX[1], TX[2]]) for x in (1.0, 3.0, 5.0)]    # tres a lo largo del túnel
INCL_PD = 45.0                                                          # fotodiodos laterales del casco


def normales_casco(rot_deg, incl_deg, lateral=INCL_PD):
    """Casco con cinco fotodiodos: uno en el eje del casco y cuatro abiertos «lateral» grados, cada 90 grados."""
    a, b, t = np.deg2rad(rot_deg), np.deg2rad(incl_deg), np.deg2rad(lateral)
    rz = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    ry = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]])
    locales = [np.array([0.0, 0.0, 1.0])]
    locales += [np.array([np.sin(t) * np.cos(f), np.sin(t) * np.sin(f), np.cos(t)])
                for f in np.deg2rad([0, 90, 180, 270])]
    return [rz @ ry @ v for v in locales]


def sistema(rx, n_tx, normales, cen, nor, azar, luminarias=None, sombra=True, polvo=True):
    """Enlace con una o varias luminarias y uno o varios fotodiodos, con la misma potencia y el mismo área en total.
    Las luminarias reparten la potencia en partes iguales y envían la misma señal, así que sus canales se suman.
    Los fotodiodos se reparten el área y se usa el que más ganancia recibe.
    «azar» es una función sin argumentos que entrega siempre el mismo generador, para que el polvo no cambie
    de una luminaria a otra. Devuelve CIR, componentes, índice del fotodiodo elegido y línea de vista por luminaria."""
    luminarias = [TX] if luminarias is None else luminarias
    por_led = [canales(rx, n_tx, normales, cen, nor, azar(), sombra=sombra, polvo=polvo, tx=t) for t in luminarias]
    reparto = len(luminarias) * len(normales)
    sumas = []
    for j in range(len(normales)):
        cir = sum(r[j][0] for r in por_led) / reparto
        comp = {k: sum(r[j][1][k] for r in por_led) / reparto for k in ("los", "nlos", "sca")}
        sumas.append((cir, comp))
    j = int(np.argmax([sum(c.values()) for _, c in sumas]))
    return sumas[j][0], sumas[j][1], j, [r[j][1]["los"] > 0 for r in por_led]


def retardo_rms(cir, umbral_db=None):
    """Ecuaciones 35 y 36: media y desviación del retardo ponderadas por h².
    Con umbral_db se descartan los trayectos que quedan esa cantidad de dB bajo el mayor (como en las mediciones de radio)."""
    p = np.arange(len(cir)) * DT
    w = cir ** 2
    if umbral_db is not None:
        w = np.where(w >= w.max() * 10 ** (-umbral_db / 10), w, 0.0)
    s = w.sum()
    if s <= 0:
        return 0.0, 0.0
    mu = (p * w).sum() / s
    return float(np.sqrt((((p - mu) ** 2) * w).sum() / s)), float(mu)


def factor_led(calor=0.0):
    """Fracción de la potencia óptica que entrega el LED con `calor` grados sobre la referencia (lineal)."""
    return 1.0 - ALFA_LED * calor


def potencia_dbm(h, calor=0.0):
    """Potencia recibida como en la ecuación 37 del artículo: responsividad por Pt por h, en dBm."""
    return a_dbm(RESP * PT * factor_led(calor) * h)


def retardo_led(f3db):
    """Retardo RMS (s) del LED solo, tomado como paso bajo de primer orden, con el peso h² de las ecs. 35 y 36."""
    return 1.0 / (4 * np.pi * f3db)


def velocidad_led_mbps(f3db):
    """La misma cota del artículo, Rb <= 1/(10 DRMS), aplicada al LED, en Mb/s."""
    return 1e-6 / (10 * retardo_led(f3db))


def radio_dbm(d):
    """Potencia de radio a d metros: PL(d) = PL(1 m) + 10 n log10(d).
    PL(1 m) se toma igual al espacio libre (supuesto: el estudio no publica ese valor)."""
    pl_1m = 20 * np.log10(4 * np.pi / (C / F_RF))
    return PT_RF_DBM - pl_1m - 10 * RF_N * np.log10(d)


def a_dbm(w):
    return 10 * np.log10(np.maximum(w, 1e-30) / 1e-3)


def ruido_sigma(p_opt, calor=0.0):
    """Desviación del ruido de disparo y térmico (ecs. 38 y 39), con corriente de señal = RESP * p_opt.
    En el primer término térmico el artículo escribe eta (la letra que usa antes para el índice de refracción);
    va la capacitancia por unidad de área, la misma del segundo término.
    Con `calor` el receptor sube la misma cantidad de grados sobre los 295 K del artículo."""
    t = T_K + calor
    sh = 2 * Q_E * RESP * p_opt * BN + 2 * Q_E * I_BG * I2 * BN
    th = (8 * np.pi * K_B * t / G_LAZO * C_PD * AP * I2 * BN ** 2
          + 16 * np.pi ** 2 * K_B * t * GAM_FET / GM * C_PD ** 2 * AP ** 2 * I3 * BN ** 3)
    return float(np.sqrt(sh + th))
