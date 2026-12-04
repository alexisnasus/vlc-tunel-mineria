"use strict";
const C = {fondo: "#08080c", linea: "rgba(255,255,255,.075)", texto: "#f4f4f6", suave: "#8b8b96",
  azul: "#8fa6ff", ambar: "#ffd27a", verde: "#5ee0a8", rosa: "#ff86b0", lila: "#c39bff", cian: "#6fe0ff"};
const FUENTE = {family: "Geist, system-ui, sans-serif", color: C.texto, size: 11};
const CONF = {displayModeBar: false, responsive: true};
const UNIDAD = {rx_x: " m", rx_y: " m", rx_z: " m", rx_inc: "°", rx_rot: "°", tx_inc: "°", tx_rot: "°",
  polvo: "", t_sombra: " min", alto_maq: " m", temp: " °C", semilla: ""};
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
  return p;
}
async function pide(ruta, p) {
  const r = await fetch(ruta, {method: "POST", body: JSON.stringify(p)});
  const j = await r.json();
  if (j.error) throw new Error(j.error);
  return j;
}
const fmt = (x, d = 1) => x.toFixed(d).replace(".", ",");
const fmtPt = w => w > 9.995 ? "10" : fmt(w, 2);

const base = {paper_bgcolor: C.fondo, plot_bgcolor: C.fondo, font: FUENTE};
const eje = (t, extra = {}) => ({title: {text: t, font: {size: 11, color: C.suave}}, gridcolor: C.linea,
  zerolinecolor: C.linea, linecolor: C.linea, tickfont: {size: 10, color: C.suave}, ...extra});

function tarjetas(d) {
  const sinLos = !d.los;
  const enlace = d.led_mbps.map(v => d.velocidad_mbps === null ? v : Math.min(v, d.velocidad_mbps));
  const items = [
    ["Potencia recibida", fmt(d.potencia_dbm), "dBm", d.pds.length > 1 ? `el mejor de 5 fotodiodos, Pt = ${fmtPt(d.pt_w)} W` : `R por Pt por H, con Pt = ${fmtPt(d.pt_w)} W`, sinLos ? "alerta" : ""],
    ["Retardo RMS", fmt(d.retardo_ns, 2), "ns", "resolución de 0,25 ns", ""],
    ["Velocidad máxima del canal", d.velocidad_mbps === null ? "—" : fmt(d.velocidad_mbps, 0), "Mb/s", "1 dividido en 10 veces el retardo", "bien"],
    ["Con el LED real", fmt(enlace[0], 0), "Mb/s", `LED blanco; con filtro azul hasta ${fmt(enlace[1], 0)} y con ecualizador hasta ${fmt(enlace[2], 0)} (el filtro quita ${fmt(-d.filtro_db, 0)} dB)`, "alerta"],
    ["Línea de vista", d.los ? "Sí" : "No", "", d.los ? (d.leds.length > 1 ? `con ${d.los_leds.filter(Boolean).length} de ${d.leds.length} luminarias` : "el LED cae en el campo del casco") : "casco girado: sin línea de vista", sinLos ? "alerta" : "bien"],
    ["Distancia LED a casco", fmt(d.distancia, 2), "m", d.leds.length > 1 ? "a la luminaria más cercana que se ve" : "", ""],
    ["Radio 2,45 GHz", fmt(d.rf_dbm), "dBm", `medida en una mina, 20 dBm; retardo del canal ${fmt(d.rf_retardo_ns, 1)} ns, sin contar los equipos`, ""],
  ];
  $("tarjetas").innerHTML = items.map(([t, v, u, n, c]) =>
    `<div class="tarjeta ${c}"><div class="t">${t}</div><div class="v">${v}<small>${u}</small></div><div class="n">${n}</div></div>`).join("");
}

function titular(d) {
  const t = $("titular"), p = `<span class="num">${fmt(d.potencia_dbm)} dBm</span>`;
  const v = d.velocidad_mbps === null ? "" : ` y el canal admite hasta <span class="num">${fmt(d.velocidad_mbps, 0)} Mb/s</span>`;
  const html = d.los ? `El casco recibe ${p}${v}.` : `Sin línea de vista: al casco solo llegan ${p}${v}.`;
  if (t.innerHTML === html) return;
  t.innerHTML = html; t.className = "titular " + (d.los ? "con" : "sin");
  void t.offsetWidth; t.classList.add("cambia");
}

function tunel(d) {
  const [lx, ly, lz] = d.dim, aristas = [];
  const cub = [[0,0,0],[lx,0,0],[lx,ly,0],[0,ly,0],[0,0,lz],[lx,0,lz],[lx,ly,lz],[0,ly,lz]];
  const par = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
  const ex = [], ey = [], ez = [];
  par.forEach(([a, b]) => { ex.push(cub[a][0], cub[b][0], null); ey.push(cub[a][1], cub[b][1], null); ez.push(cub[a][2], cub[b][2], null); });
  const linea = (a, b, color, w, dash, name) => ({type: "scatter3d", mode: "lines", x: [a[0], b[0]], y: [a[1], b[1]], z: [a[2], b[2]],
    line: {color, width: w, dash}, name, hoverinfo: "name"});
  const sum = (p, n) => [p[0] + n[0], p[1] + n[1], p[2] + n[2]];
  const datos = [
    {type: "scatter3d", mode: "lines", x: ex, y: ey, z: ez, line: {color: "rgba(255,255,255,.28)", width: 2}, hoverinfo: "skip", showlegend: false},
    {type: "scatter3d", mode: "markers", x: d.pared.map(p => p[0]), y: d.pared.map(p => p[1]), z: d.pared.map(p => p[2]),
      marker: {size: 1.6, color: "rgba(143,166,255,.35)"}, hoverinfo: "skip", name: "Pared"},
    ...d.leds.map((t, i) => linea(t, d.rx, d.los_leds[i] ? C.verde : C.rosa, 6, d.los_leds[i] ? "solid" : "dash", d.los_leds[i] ? "Línea de vista" : "Sin línea de vista")),
    ...d.leds.map(t => linea(t, sum(t, d.n_tx), C.ambar, 5, "solid", "Eje del LED")),
    ...d.pds.filter((_, i) => i !== d.pd_elegido).map(n => linea(d.rx, sum(d.rx, n.map(v => 0.7 * v)), "rgba(111,224,255,.35)", 3, "solid", "Otro fotodiodo")),
    linea(d.rx, sum(d.rx, d.n_rx), C.cian, 5, "solid", d.pds.length > 1 ? "Fotodiodo elegido" : "Eje del casco"),
    {type: "scatter3d", mode: "markers+text", x: d.leds.map(t => t[0]), y: d.leds.map(t => t[1]), z: d.leds.map(t => t[2]), text: d.leds.map(() => "LED"), textposition: "top center",
      marker: {size: 7, color: C.ambar}, textfont: {color: C.ambar}, name: "Emisor", hoverinfo: "name"},
    {type: "scatter3d", mode: "markers+text", x: [d.rx[0]], y: [d.rx[1]], z: [d.rx[2]], text: ["Casco"], textposition: "top center",
      marker: {size: 7, color: C.cian}, textfont: {color: C.cian}, name: "Receptor", hoverinfo: "name"},
  ];
  const ax = t => ({title: {text: t, font: {size: 10, color: C.suave}}, gridcolor: C.linea, zerolinecolor: C.linea,
    backgroundcolor: "rgba(0,0,0,0)", showbackground: false, tickfont: {size: 9, color: C.suave}});
  const camara = $("g_tunel").layout ? $("g_tunel").layout.scene.camera : {eye: {x: 0.75, y: -0.95, z: 0.45}, center: {x: 0, y: 0, z: -0.05}};
  Plotly.react("g_tunel", datos, {...base, margin: {l: 0, r: 0, t: 0, b: 0}, showlegend: false, autosize: true,
    scene: {aspectmode: "data", xaxis: ax("X (m)"), yaxis: ax("Y (m)"), zaxis: ax("Z (m)"), camera: camara, bgcolor: C.fondo}}, CONF);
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

function mapa(d, rx) {
  Plotly.react("g_mapa", [
    {type: "heatmap", x: d.x, y: d.y, z: d.z, colorscale: "Viridis", colorbar: {title: {text: "dBm", font: {size: 10}}, thickness: 10, tickfont: {size: 10}},
      hovertemplate: "X %{x:.1f} m · Y %{y:.1f} m<br>%{z:.1f} dBm<extra></extra>"},
    {type: "scatter", mode: "markers", x: d.leds.map(t => t[0]), y: d.leds.map(t => t[1]), marker: {symbol: "star", size: 14, color: C.ambar, line: {color: "#000", width: 1}}, hoverinfo: "skip"},
    {type: "scatter", mode: "markers", x: [rx[0]], y: [rx[1]], marker: {symbol: "x", size: 11, color: "#fff", line: {width: 2}}, hoverinfo: "skip"},
  ], {...base, showlegend: false, margin: {l: 52, r: 10, t: 6, b: 38}, xaxis: eje("Largo X (m)"), yaxis: eje("Ancho Y (m)")}, CONF);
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
    mapa(dm, d.rx);
  } catch (e) {
    $("estado").className = "estado err"; $("estado").textContent = "error: " + e.message;
  }
}
function programa() { clearTimeout(espera); espera = setTimeout(actualiza, 180); }

IDS.forEach(i => { pinta(i); el[i].addEventListener("input", () => { pinta(i); marcaPreset(); }); el[i].addEventListener("change", programa); });
["ideal", "tres_led", "multi_pd"].forEach(i => $(i).addEventListener("change", programa));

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
