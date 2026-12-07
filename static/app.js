"use strict";
const C = {fondo: "#08080c", linea: "rgba(255,255,255,.075)", texto: "#f4f4f6", suave: "#8b8b96",
  azul: "#8fa6ff", ambar: "#ffd27a", verde: "#5ee0a8", rosa: "#ff86b0", lila: "#c39bff", cian: "#6fe0ff"};
const FUENTE = {family: "Geist, system-ui, sans-serif", color: C.texto, size: 11};
const CONF = {displayModeBar: false, responsive: true};
const UNIDAD = {rx_x: " m", rx_y: " m", rx_z: " m", rx_inc: "°", rx_rot: "°", tx_inc: "°", tx_rot: "°",
  polvo: "", t_sombra: " min", alto_maq: " m", temp: " °C", semilla: "", aten_polvo: "", obs_x: " m", obs_y: " m", obs_alto: " m"};
const IDS = Object.keys(UNIDAD);
const POS = {1: [3, 1, 1.8], 2: [3, 1.5, 1.8], 3: [4, 2, 1.8], 4: [2.2, 2.5, 1.8], 5: [1, 2.5, 1.6]};

const $ = id => document.getElementById(id);
const el = Object.fromEntries(IDS.map(i => [i, $(i)]));

function pinta(i) {
  const e = el[i], p = (e.value - e.min) / (e.max - e.min) * 100;
  e.style.setProperty("--p", p + "%");
  $("o_" + i).textContent = (+e.value).toString().replace(".", ",") + UNIDAD[i];
}
function lee() {
  const p = Object.fromEntries(IDS.map(i => [i, +el[i].value]));
  p.ideal = $("ideal").checked;
  p.tres_led = $("tres_led").checked;
  p.multi_pd = $("multi_pd").checked;
  p.diez_w = $("diez_w").checked && p.tres_led;
  p.obs_on = $("obs_on").checked;
  return p;
}
async function pide(ruta, p) {
  const r = await fetch(ruta, {method: "POST", body: JSON.stringify(p)});
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j;
}
const fmt = (x, d = 1) => x.toFixed(d).replace(".", ",");
const fmtPt = w => w >= 9.995 ? String(+w.toFixed(1)).replace(".", ",") : fmt(w, 2);

const base = {paper_bgcolor: C.fondo, plot_bgcolor: C.fondo, font: FUENTE};
const eje = (t, extra = {}) => ({title: {text: t, font: {size: 11, color: C.suave}}, gridcolor: C.linea,
  zerolinecolor: C.linea, linecolor: C.linea, tickfont: {size: 10, color: C.suave}, ...extra});

function tarjetas(d) {
  const sinLos = !d.los, sinLuz = d.potencia_dbm <= -200, tapado = (d.tapa || []).some(Boolean);
  const [blanco, azul, ecualizado] = d.enlace_mbps.map(v => v === null ? "—" : fmt(v, 2));
  const frenado = d.velocidad_mbps === null ? "No llega señal, así que no hay velocidad."
    : `Aunque el canal admite ${fmt(d.velocidad_mbps, 1)} Mb/s, el LED blanco es lento y lo frena a ${blanco}. Con filtro azul: ${azul}. Con filtro azul y ecualizador: ${ecualizado} (el filtro quita ${fmt(-d.filtro_db, 0)} dB de potencia)`;
  const items = [
    ["Potencia recibida", sinLuz ? "—" : fmt(d.potencia_dbm, 2), "dBm", d.pds.length > 1 ? `el mejor de 5 fotodiodos, Pt = ${fmtPt(d.pt_w)} W` : `R por Pt por H, con Pt = ${fmtPt(d.pt_w)} W`, sinLos ? "alerta" : ""],
    ["Retardo RMS", fmt(d.retardo_ns, 3), "ns", "resolución de 0,25 ns", ""],
    ["Velocidad máxima del canal", d.velocidad_mbps === null ? "—" : fmt(d.velocidad_mbps, 1), "Mb/s", "1 dividido en 10 veces el retardo", "bien"],
    ["Con el LED real", blanco, "Mb/s", frenado, "alerta"],
    ["Línea de vista", d.los ? "Sí" : "No", "", d.los ? (d.leds.length > 1 ? `con ${d.los_leds.filter(Boolean).length} de ${d.leds.length} luminarias` : "el LED cae en el campo del casco") : (tapado ? "el camión tapa el rayo directo" : "casco girado: sin línea de vista"), sinLos ? "alerta" : "bien"],
    ["Distancia LED a casco", fmt(d.distancia, 3), "m", d.leds.length > 1 ? "a la luminaria más cercana que se ve" : "", ""],
    ["Radio 2,45 GHz", fmt(d.rf_dbm, 2), "dBm", `medida en una mina, 20 dBm; retardo del canal ${fmt(d.rf_retardo_ns, 2)} ns, sin contar los equipos`, ""],
  ];
  $("tarjetas").innerHTML = items.map(([t, v, u, n, c]) =>
    `<div class="tarjeta ${c}"><div class="t">${t}</div><div class="v">${v}<small>${u}</small></div><div class="n">${n}</div></div>`).join("");
}

function titular(d) {
  const t = $("titular"), p = `<span class="num">${fmt(d.potencia_dbm, 2)} dBm</span>`;
  const v = d.velocidad_mbps === null ? "" : ` y el canal admite hasta <span class="num">${fmt(d.velocidad_mbps, 1)} Mb/s</span>`;
  const tapado = (d.tapa || []).some(Boolean);
  const html = d.potencia_dbm <= -200 ? "No llega luz al casco: el camión lo tapa todo."
    : d.los ? `El casco recibe ${p}${v}.` : `${tapado ? "El camión tapa el rayo directo" : "Sin línea de vista"}: al casco solo llegan ${p}${v}.`;
  if (t.innerHTML === html) return;
  t.innerHTML = html; t.className = "titular " + (d.los ? "con" : "sin");
  void t.offsetWidth; t.classList.add("cambia");
}

// ---- Vista 3D: túnel con paredes como superficies, conos de luz y de visión, y los ángulos marcados ----
const V = {
  res: (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]],
  esc: (a, k) => [a[0] * k, a[1] * k, a[2] * k],
  dot: (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2],
  cruz: (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
  norm: a => Math.hypot(a[0], a[1], a[2]),
  uni: a => { const n = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / n, a[1] / n, a[2] / n]; },
  mas: (a, b, k = 1) => [a[0] + k * b[0], a[1] + k * b[1], a[2] + k * b[2]],
};
const rgba = (hex, a) => { const n = parseInt(hex.slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
const grados = r => r * 180 / Math.PI;

// Cono con vértice en `apice`, abierto `semi` grados a cada lado de `eje`; `largo` es la generatriz (distancia del vértice al borde).
function cono(apice, eje, semi, largo, color, nombre) {
  const a = semi * Math.PI / 180, N = 48;
  const ref = Math.abs(eje[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0];
  const u = V.uni(V.cruz(eje, ref)), v = V.cruz(eje, u), anillo = [];
  for (let k = 0; k <= N; k++) {
    const t = 2 * Math.PI * k / N, c = Math.cos(t), s = Math.sin(t);
    anillo.push([0, 1, 2].map(i => apice[i] + largo * (Math.cos(a) * eje[i] + Math.sin(a) * (c * u[i] + s * v[i]))));
  }
  const vert = [apice, ...anillo], I = [], J = [], K = [];
  for (let k = 0; k < N; k++) { I.push(0); J.push(k + 1); K.push(k + 2); }
  return [
    {type: "mesh3d", x: vert.map(p => p[0]), y: vert.map(p => p[1]), z: vert.map(p => p[2]), i: I, j: J, k: K,
      color, opacity: 0.12, flatshading: true, lighting: {ambient: 1, diffuse: 0, specular: 0}, hoverinfo: "skip", showscale: false, name: nombre},
    {type: "scatter3d", mode: "lines", x: anillo.map(p => p[0]), y: anillo.map(p => p[1]), z: anillo.map(p => p[2]),
      line: {color: rgba(color, 0.55), width: 2}, hoverinfo: "skip"},
  ];
}

// Arco de radio `r` alrededor de `c`, entre las direcciones unitarias `a` y `b`, con su rótulo.
function arco(c, a, b, r, color, texto) {
  const th = Math.acos(Math.max(-1, Math.min(1, V.dot(a, b))));
  if (th < 0.02 || th > 3.1) return [];
  const N = 24, pts = [];
  for (let k = 0; k <= N; k++) {
    const s = k / N, w1 = Math.sin((1 - s) * th) / Math.sin(th), w2 = Math.sin(s * th) / Math.sin(th);
    pts.push([0, 1, 2].map(i => c[i] + r * (w1 * a[i] + w2 * b[i])));
  }
  const m = V.mas(c, V.uni(V.mas(a, b)), r + 0.3);
  return [
    {type: "scatter3d", mode: "lines", x: pts.map(p => p[0]), y: pts.map(p => p[1]), z: pts.map(p => p[2]),
      line: {color, width: 5}, hoverinfo: "skip"},
    {type: "scatter3d", mode: "text", x: [m[0]], y: [m[1]], z: [m[2]], text: [texto], textfont: {color, size: 18},
      textposition: "middle center", hoverinfo: "skip"},
  ];
}

// Flechas de los rebotes en la pared: LED -> trozo de pared -> casco, con el grosor según cuánto aporta cada uno.
// Las puntas son cuatro rayitas finas (no un cono sólido) para que se noten poco.
function rebotes3d(d, ref) {
  const lista = (d.rebotes && d.rebotes[ref]) || [], led = d.leds[ref], trazas = [], barbas = {x: [], y: [], z: []};
  const punta = (p, u) => {
    const r = Math.abs(u[2]) < 0.9 ? [0, 0, 1] : [1, 0, 0], a = V.uni(V.cruz(u, r)), b = V.cruz(u, a), L = 0.13, A = 0.045;
    [[a, 1], [a, -1], [b, 1], [b, -1]].forEach(([w, s]) => {
      const q = [0, 1, 2].map(i => p[i] - L * u[i] + s * A * w[i]);
      barbas.x.push(p[0], q[0], null); barbas.y.push(p[1], q[1], null); barbas.z.push(p[2], q[2], null);
    });
  };
  lista.forEach(r => {
    const nombre = `Rebote en la pared (aporta ${Math.round(100 * r.parte)} % del rebote total)`;
    trazas.push({type: "scatter3d", mode: "lines", x: [led[0], r.p[0], d.rx[0]], y: [led[1], r.p[1], d.rx[1]], z: [led[2], r.p[2], d.rx[2]],
      line: {color: rgba(C.lila, 0.6), width: 1.5 + Math.min(2.5, 10 * r.parte)}, name: nombre, hoverinfo: "name"});
    const u1 = V.uni(V.res(r.p, led)), u2 = V.uni(V.res(d.rx, r.p));
    punta(r.p, u1); punta(V.mas(d.rx, u2, -0.45), u2);   // la segunda punta queda antes del casco para que no se amontonen
  });
  if (lista.length) {
    trazas.push({type: "scatter3d", mode: "markers", x: lista.map(r => r.p[0]), y: lista.map(r => r.p[1]), z: lista.map(r => r.p[2]),
      marker: {size: 3, color: rgba(C.lila, 0.8)}, hoverinfo: "skip"});
    trazas.push({type: "scatter3d", mode: "lines", ...barbas, line: {color: rgba(C.lila, 0.8), width: 1.5}, hoverinfo: "skip"});
  }
  return trazas;
}

function tunel(d) {
  const [lx, ly, lz] = d.dim, FOV = d.fov_deg ?? 70, PHI = d.led_semiangulo_deg ?? 60;
  const cub = [[0,0,0],[lx,0,0],[lx,ly,0],[0,ly,0],[0,0,lz],[lx,0,lz],[lx,ly,lz],[0,ly,lz]];
  const par = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
  const ex = [], ey = [], ez = [];
  par.forEach(([a, b]) => { ex.push(cub[a][0], cub[b][0], null); ey.push(cub[a][1], cub[b][1], null); ez.push(cub[a][2], cub[b][2], null); });
  const linea = (a, b, color, w, dash, name) => ({type: "scatter3d", mode: "lines", x: [a[0], b[0]], y: [a[1], b[1]], z: [a[2], b[2]],
    line: {color, width: w, dash}, name, hoverinfo: "name"});
  const pared = y => ({type: "mesh3d", x: [0, lx, lx, 0], y: [y, y, y, y], z: [0, 0, lz, lz], i: [0, 0], j: [1, 2], k: [2, 3],
    color: C.azul, opacity: 0.1, flatshading: true, lighting: {ambient: 1, diffuse: 0, specular: 0}, hoverinfo: "skip", showscale: false});
  const piso = {type: "mesh3d", x: [0, lx, lx, 0], y: [0, 0, ly, ly], z: [0, 0, 0, 0], i: [0, 0], j: [1, 2], k: [2, 3],
    color: "#ffffff", opacity: 0.04, hoverinfo: "skip", showscale: false};

  const [bx0, bx1, by0, by1, bh] = d.obstaculo || [], caja = d.obstaculo ? {type: "mesh3d",
    x: [bx0, bx1, bx1, bx0, bx0, bx1, bx1, bx0], y: [by0, by0, by1, by1, by0, by0, by1, by1], z: [0, 0, 0, 0, bh, bh, bh, bh],
    i: [0, 0, 4, 4, 0, 0, 3, 3, 0, 0, 1, 1], j: [1, 2, 5, 6, 1, 5, 2, 6, 3, 7, 2, 6], k: [2, 3, 6, 7, 5, 4, 6, 7, 7, 4, 6, 5],
    color: "#c9c9d3", opacity: 0.5, flatshading: true, lighting: {ambient: 0.9, diffuse: 0.3, specular: 0}, name: "Camión", hoverinfo: "name", showscale: false} : null;

  // LED de referencia: el más cercano que se ve (o el más cercano si ninguno se ve), igual que la tarjeta de distancia
  const dist = d.leds.map(t => V.norm(V.res(d.rx, t)));
  const vistos = d.leds.map((_, i) => i).filter(i => d.los_leds[i]);
  const cand = vistos.length ? vistos : d.leds.map((_, i) => i);
  const ref = cand.reduce((a, b) => dist[b] < dist[a] ? b : a);
  const led = d.leds[ref], nTx = V.uni(d.n_tx), nRx = V.uni(d.n_rx);
  const haciaLed = V.uni(V.res(led, d.rx)), haciaCasco = V.uni(V.res(d.rx, led));
  const psi = grados(Math.acos(Math.max(-1, Math.min(1, V.dot(nRx, haciaLed)))));
  const phi = grados(Math.acos(Math.max(-1, Math.min(1, V.dot(nTx, haciaCasco)))));
  const veLed = d.los_leds[ref];

  $("angulos").innerHTML =
    `<span class="ang ${psi <= FOV ? "ok" : "mal"}"><b>ψ</b> llega al casco con ${Math.round(psi)}°${psi > FOV ? ` (pasa los ${FOV}°: no lo ve)` : ` (dentro de los ${FOV}°)`}</span>` +
    `<span class="ang luz"><b>φ</b> sale del LED a ${Math.round(phi)}° de su eje</span>`;
  const datos = [
    piso, pared(0), pared(ly), ...(caja ? [caja] : []),
    {type: "scatter3d", mode: "lines", x: ex, y: ey, z: ez, line: {color: "rgba(255,255,255,.28)", width: 2}, hoverinfo: "skip", showlegend: false},
    ...cono(led, nTx, PHI, 2.2, C.ambar, "Luz del LED"),
    ...cono(d.rx, nRx, FOV, 0.9, C.cian, "Campo de visión del casco"),
    ...d.leds.map((t, i) => linea(t, d.rx, d.los_leds[i] ? C.verde : C.rosa, 6, d.los_leds[i] ? "solid" : "dash", d.los_leds[i] ? "Línea de vista" : "Sin línea de vista")),
    ...rebotes3d(d, ref),
    ...d.leds.map(t => linea(t, V.mas(t, d.n_tx), C.ambar, 5, "solid", "Eje del LED: hacia dónde apunta")),
    ...d.pds.filter((_, i) => i !== d.pd_elegido).map(n => linea(d.rx, V.mas(d.rx, n, 0.7), "rgba(111,224,255,.35)", 3, "solid", "Otro fotodiodo")),
    linea(d.rx, V.mas(d.rx, d.n_rx), C.cian, 5, "solid", d.pds.length > 1 ? "Fotodiodo elegido" : "Eje del casco: hacia dónde mira"),
    ...arco(d.rx, nRx, haciaLed, 0.6, psi <= FOV ? C.verde : C.rosa, "ψ"),
    ...arco(led, nTx, haciaCasco, 0.6, C.ambar, "φ"),
    {type: "scatter3d", mode: "markers+text", x: d.leds.map(t => t[0]), y: d.leds.map(t => t[1]), z: d.leds.map(t => t[2]), text: d.leds.map(() => "LED"), textposition: "top center",
      marker: {size: 7, color: C.ambar}, textfont: {color: C.ambar, size: 13}, name: "Emisor", hoverinfo: "name"},
    {type: "scatter3d", mode: "markers+text", x: [d.rx[0]], y: [d.rx[1]], z: [d.rx[2]], text: ["Casco"], textposition: "top center",
      marker: {size: 7, color: C.cian}, textfont: {color: C.cian, size: 13}, name: "Receptor", hoverinfo: "name"},
  ];
  const ax = (t, rango) => ({title: {text: t, font: {size: 10, color: C.suave}}, gridcolor: C.linea, zerolinecolor: C.linea, range: rango,
    backgroundcolor: "rgba(0,0,0,0)", showbackground: false, tickfont: {size: 9, color: C.suave}});
  const camara = $("g_tunel").layout ? $("g_tunel").layout.scene.camera : {eye: {x: 0.95, y: -1.2, z: 0.55}, center: {x: 0, y: 0, z: -0.05}};
  Plotly.react("g_tunel", datos, {...base, margin: {l: 0, r: 0, t: 0, b: 0}, showlegend: false, autosize: true,
    scene: {aspectmode: "manual", aspectratio: {x: lx / lz, y: ly / lz, z: 1},
      xaxis: ax("X (m)", [0, lx]), yaxis: ax("Y (m)", [0, ly]), zaxis: ax("Z (m)", [0, lz]), camera: camara, bgcolor: C.fondo}}, CONF);
}

function cir(d) {
  const mx = Math.max(...d.cir.h);
  const lg = mx > 0;
  Plotly.react("g_cir", [{type: "bar", x: d.cir.t, y: d.cir.h, marker: {color: C.ambar}, width: 0.22, hovertemplate: "%{x:.2f} ns<extra></extra>"}],
    {...base, margin: {l: 52, r: 10, t: 6, b: 38}, xaxis: eje("Tiempo (ns)"),
     yaxis: eje("h(t)", lg ? {type: "log", range: [-10, Math.log10(mx) + 0.2]} : {}), bargap: 0}, CONF);
}

function comp(d) {
  const v = [d.comp.los, d.comp.nlos, d.comp.sca].map(x => Math.max(x, 1e-14));
  const tot = v.reduce((a, b) => a + b, 0);
  Plotly.react("g_comp", [{type: "bar", x: ["Línea de vista", "Rebote en paredes", "Polvo"], y: v,
    marker: {color: [C.verde, C.lila, C.rosa]}, customdata: v.map(x => 100 * x / tot),
    hovertemplate: "%{customdata:.2f} % de la ganancia<extra></extra>"}],
    {...base, margin: {l: 56, r: 10, t: 6, b: 38}, xaxis: eje(""), yaxis: eje("ganancia DC (H)", {type: "log", exponentformat: "power"})}, CONF);
}

function mapa(d, rx, obs) {
  Plotly.react("g_mapa", [
    {type: "heatmap", x: d.x, y: d.y, z: d.z, colorscale: "Viridis", colorbar: {title: {text: "dBm", font: {size: 10}}, thickness: 10, tickfont: {size: 10}},
      hovertemplate: "X %{x:.1f} m · Y %{y:.1f} m<br>%{z:.1f} dBm<extra></extra>"},
    {type: "scatter", mode: "markers", x: d.leds.map(t => t[0]), y: d.leds.map(t => t[1]), marker: {symbol: "star", size: 14, color: C.ambar, line: {color: "#000", width: 1}}, hoverinfo: "skip"},
    {type: "scatter", mode: "markers", x: [rx[0]], y: [rx[1]], marker: {symbol: "x", size: 11, color: "#fff", line: {width: 2}}, hoverinfo: "skip"},
  ], {...base, showlegend: false, margin: {l: 52, r: 10, t: 6, b: 38}, xaxis: eje("Largo X (m)"), yaxis: eje("Ancho Y (m)"),
    shapes: obs ? [{type: "rect", x0: obs[0], x1: obs[1], y0: obs[2], y1: obs[3], line: {color: "#c9c9d3", width: 2}, fillcolor: "rgba(201,201,211,0.35)"}] : []}, CONF);
}

let lleva = 0, espera = null, ultimo = "";
async function actualiza() {
  const p = lee(), clave = JSON.stringify(p), n = ++lleva;
  $("estado").className = "estado"; $("estado").textContent = "calculando…";
  try {
    const d = await pide("/api/canal", p);
    if (n !== lleva) return;
    tarjetas(d); titular(d); tunel(d); cir(d); comp(d);
    $("estado").className = "estado ok"; $("estado").textContent = "listo";
    const dm = await pide("/api/mapa", p);
    if (n !== lleva) return;
    mapa(dm, d.rx, d.obstaculo);
  } catch (e) {
    $("estado").className = "estado err"; $("estado").textContent = "error: " + e.message;
  }
}
function programa() { clearTimeout(espera); espera = setTimeout(actualiza, 180); }

IDS.forEach(i => { pinta(i); el[i].addEventListener("input", () => { pinta(i); marcaPreset(); }); el[i].addEventListener("change", programa); });
function potTotal() {
  const tres = $("tres_led").checked;
  $("diez_w").disabled = !tres;
  if (!tres) $("diez_w").checked = false;
  $("pot_total").textContent = $("diez_w").checked ? "30 W en total, 1 cm²" : "mismos 10 W y 1 cm²";
}
["ideal", "tres_led", "multi_pd", "diez_w", "obs_on"].forEach(i => $(i).addEventListener("change", () => { potTotal(); programa(); }));

const pre = $("presets");
Object.entries(POS).forEach(([k, [x, y, z]]) => {
  const b = document.createElement("button"); b.textContent = "Posición " + k; b.dataset.k = k;
  b.onclick = () => { el.rx_x.value = x; el.rx_y.value = y; el.rx_z.value = z; ["rx_x", "rx_y", "rx_z"].forEach(pinta); marcaPreset(); programa(); };
  pre.appendChild(b);
});
function marcaPreset() {
  const v = [+el.rx_x.value, +el.rx_y.value, +el.rx_z.value];
  pre.querySelectorAll("button").forEach(b => b.classList.toggle("on", POS[b.dataset.k].every((q, i) => Math.abs(q - v[i]) < 1e-9)));
}
marcaPreset();
actualiza();
window.addEventListener('resize',()=>['g_tunel','g_cir','g_comp','g_mapa'].forEach(i=>{try{Plotly.Plots.resize(i)}catch(e){}}));
