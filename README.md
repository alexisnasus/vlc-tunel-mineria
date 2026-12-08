# VLC en un túnel de minería subterránea

Simulación del canal de comunicación por luz visible (VLC) en un túnel de 6 × 3 × 5 m, con un LED en el techo y un receptor en el casco de un minero. Sigue el modelo de Palacios Játiva et al., IEEE Access, vol. 8, 2020.

Incluye el modelo del canal, la simulación completa (figuras y tablas) y una demostración interactiva en el navegador.

## Instalación

Necesita Python 3.9 o superior. Los comandos van uno por línea.

Linux o macOS: `python3 -m venv venv`, `venv/bin/pip install -r requirements.txt`

Windows (PowerShell): `python -m venv venv`, `venv\Scripts\pip install -r requirements.txt`

## Demostración

Linux o macOS: `venv/bin/python -B servidor.py`

Windows: `venv\Scripts\python -B servidor.py`

Abrir `http://127.0.0.1:8050` en el navegador. Cerrar con Ctrl+C. Funciona sin internet, salvo las tipografías, que se descargan de Google Fonts si hay conexión.

Se puede mover la posición, altura, inclinación y rotación del casco, la inclinación y rotación del LED, y las condiciones del túnel (polvo, maquinaria, temperatura del LED, irregularidad de las paredes, escenario ideal). Los botones «Posición 1» a «Posición 5» llevan el receptor a las cinco posiciones del enunciado.

Para mostrarla:

1. Posición 1: unos −18,8 dBm, con línea de vista.
2. Posición 3: se pierde la línea de vista y la potencia baja a unos −27 dBm. Es el efecto de la orientación del casco.
3. Inclinación del casco en 0°: se recupera la línea de vista (unos −18 dBm).
4. Subir el polvo y la altura de la maquinaria: cambia menos de 1 dB. Después volver a dejarlos en 0,1 y 2 m.
5. Volver a la Posición 3 con la inclinación en 45° y activar «Tres luminarias»: vuelve la línea de vista (unos −24,7 dBm).
6. Dejar solo «Casco con cinco fotodiodos»: unos −25,2 dBm y el retardo baja de 1,75 a 0,2 ns.

7. Con las soluciones apagadas, subir la temperatura del LED a 85 °C: la potencia baja unos 0,5 dB y el retardo no cambia.

8. Volver a la Posición 1 y mirar la tarjeta «Con el LED real»: aunque el canal admita cientos de Mb/s, con un LED blanco quedan unos 3 Mb/s; con filtro azul unos 15 y con ecualizador unos 40, contando canal y LED juntos.

La tarjeta de radio muestra la potencia a la misma distancia según mediciones a 2,45 GHz en una mina, y el retardo RMS medido del canal (4,9 ns), sin contar los equipos.

Con las soluciones activadas el mapa tarda más (hasta unos 10 segundos) y se dibuja con una grilla más gruesa. Los valores de la demo son de una sola realización, así que difieren un poco de los promedios.

## Extras de la demostración

Son agregados propios de la demo: **no están en el artículo**. Parten apagados y no entran en las figuras, las tablas ni `resultados.json`.

- **10 W cada luminaria** (solo con «Tres luminarias»): cada una emite los 10 W completos, 30 W en total. La potencia recibida sube 4,8 dB respecto de repartir 10 W entre las tres; el retardo RMS no cambia.
- **Atenuación por polvo:** el aire con polvo apaga la luz por cada metro recorrido, hasta 1,3 dB por metro con el control al máximo. Es un valor supuesto, sin fuente. El polvo del artículo solo agrega luz dispersada.
- **Camión en el túnel:** un vehículo opaco de 2,5 por 1,5 m, con posición y alto ajustables, que tapa el rayo directo y los rebotes que lo cruzan. Con la posición inicial, la Posición 5 baja de −23,9 a −30,4 dBm y queda sin línea de vista.

En «Escenario ideal», la atenuación y el camión no se aplican.

## Soluciones simuladas

No son parte del artículo. Se comparan con la misma potencia total (10 W) y la misma área total de fotodiodo (1 cm²), con el casco a 45°.

- Tres luminarias en x = 1, 3 y 5 m, a la misma altura y con la misma orientación, un tercio de la potencia cada una. Envían la misma señal, así que sus canales se suman.
- Casco con cinco fotodiodos de 0,2 cm²: uno en el eje del casco y cuatro abiertos 45°, cada 90°. Se usa el que más ganancia recibe.

| En el plano a 1,8 m | Actual | Tres luminarias | Cinco fotodiodos | Ambas |
|---|---|---|---|---|
| Potencia media (dBm) | −23,9 | −23,6 | −26,9 | −27,4 |
| Potencia mínima (dBm) | −37,8 | −38,1 | −33,8 | −30,4 |
| Retardo RMS medio (ns) | 1,14 | 1,31 | 0,41 | 1,04 |
| Posiciones con línea de vista | 61 % | 91 % | 100 % | 100 % |

| En la posición 3 | Actual | Tres luminarias | Cinco fotodiodos | Ambas |
|---|---|---|---|---|
| Potencia (dBm) | −26,2 | −24,3 | −25,2 | −26,7 |
| Retardo RMS (ns) | 1,60 | 1,49 | 0,23 | 0,88 |

Ninguna solución gana en todo: donde la configuración actual ya tenía buena línea de vista (posición 1, −18,8 dBm) las tres reciben menos potencia.

## Temperatura y comparación con radio

La temperatura reduce la luz del LED (cerca de 10 % entre 25 y 85 °C) y sube el ruido térmico: la potencia baja 0,46 dB a 85 °C y el retardo RMS no cambia. La radio de referencia es una medición a 2,45 GHz en una mina: su retardo RMS medio es de 4,88 ns, contra 0,50 a 1,60 ns de la luz en las cinco posiciones. Esa ventaja vale solo para el canal. Cifras, fuentes y límites en `anexos/Resultados de la simulación.md`.

## Ancho de banda del LED

El LED limita la velocidad mucho antes que el canal: unos 3 Mb/s con LED blanco (menos que los 20 Mb/s del canal de radio), 14 a 17 Mb/s con filtro azul en el receptor y 33 a 41 Mb/s con filtro azul y ecualizador, con canal y LED juntos. El filtro deja pasar solo el 10 % de la potencia (10 dB menos). Figura `figuras/15_ancho_de_banda_led.png`.

## Diferencias con el artículo

La potencia se calcula como en la ecuación del artículo: responsividad por potencia transmitida por ganancia del canal. El modelo no usa ganancia de concentrador (la tabla de parámetros del artículo solo da un filtro con ganancia 1) y el rebote en la pared lleva el factor 2π que escribe el artículo. Con eso la potencia máxima queda a pocos dB de la del artículo; el retardo RMS sigue siendo menor que el que reporta.

## Simulación completa

`venv/bin/python -B simular.py` (necesita matplotlib, ya incluido en `requirements.txt`). Tarda unos 4 minutos (la mayor parte son las soluciones), usa semilla fija y deja las figuras en `figuras/` y las cifras en `resultados/resultados.json`.

## Anexos

La carpeta `anexos/` tiene el material de apoyo para ampliar el trabajo:

- `Enunciado Proyecto 2-Simulación.pdf`: el enunciado del curso.
- `A_VLC_Channel_Model_for_Underground_Mining_Environments_With_Scattering_and_Shadowing.pdf`: el artículo en el que se basa el modelo.
- `Parámetros del entorno de minería.md`: los parámetros del artículo (tablas 2, 3 y 4) y qué modela cada componente.
- `Resultados de la simulación.md`: resultados de las cinco posiciones y del plano, supuestos propios y recomendaciones.
- `Contraste con el artículo.md`: diferencias entre el modelo y el artículo, con las variantes probadas.

## Archivos

- `modelo_minero.py`: modelo del canal (línea de vista, rebote en paredes, sombra, polvo, ruido).
- `simular.py`: corre todos los casos del proyecto.
- `servidor.py` y `static/`: demostración interactiva.
- `figuras/` y `resultados/`: salida de la simulación.
- `anexos/`: enunciado, artículo y notas de apoyo.
