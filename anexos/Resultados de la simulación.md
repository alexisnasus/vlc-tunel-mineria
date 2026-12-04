# Resultados de la simulación (VLC en túnel de minería)

Resultados del 28-11-2026, ampliados el 04-12-2026 con temperatura, inclinación, soluciones y radio medida. El modelo es `modelo_minero.py` y `simular.py` genera todo (en la raíz del repositorio), las figuras están en `figuras/` y los números crudos en `resultados/resultados.json`. Se regenera con `python3 -B simular.py` (unos 4 minutos, solo numpy y matplotlib, semilla fija; la curva de inclinación y las soluciones están descritas en el README). Modelo: artículo de Palacios Játiva et al., IEEE Access 2020 (en esta carpeta). Parámetros: `Parámetros del entorno de minería.md`. Enunciado: `Enunciado Proyecto 2-Simulación.pdf`.

## Qué se simuló

Un túnel de 6 × 3 × 5 m con un emisor LED de 10 W (inclinado 45° y rotado 45°, a 4,5 m de altura) y un receptor en el casco de un minero (45° y 45°, a 1,8 m). El canal suma tres componentes: línea de vista con sombra, primer rebote en paredes irregulares (18 × 15 elementos por pared, con inclinación aleatoria) y dispersión por 40 partículas de polvo. Métricas, las del artículo: **potencia recibida** y **retardo RMS** (dispersión temporal). Para cada posición se repitió 30 veces con paredes y polvo distintos.

La potencia se calcula como en la ecuación del artículo: responsividad por potencia transmitida por ganancia del canal. El modelo no usa ganancia de concentrador y el rebote en la pared lleva el factor 2π del artículo (ver más abajo).

## Resultados en las cinco posiciones

| Posición | Distancia (m) | Potencia recibida (dBm), media ± σ | Retardo RMS (ns), media ± σ |
|---|---|---|---|
| 1 | 2,75 | −18,78 ± 0,11 | 0,50 ± 0,06 |
| 2 | 2,88 | −19,59 ± 0,15 | 0,64 ± 0,09 |
| 3 | 3,25 | −26,18 ± 0,95 | 1,60 ± 0,31 |
| 4 | 3,45 | −21,83 ± 0,43 | 0,78 ± 0,15 |
| 5 | 4,05 | −23,58 ± 0,28 | 0,73 ± 0,08 |

La potencia baja con la distancia salvo en la posición 3, que es la peor aunque esté más cerca que la 4 y la 5. El motivo, en nuestro modelo, no es la sombra: con el receptor inclinado 45° y rotado 45°, la luz llega a 78° de su eje, fuera del campo de visión de 70°, así que no hay línea de vista y solo llega luz reflejada en las paredes. Es la misma conclusión cualitativa del artículo (la posición 3 es la más afectada), pero la causa que encontramos es la orientación del receptor.

## Resultados en todo el plano a 1,8 m de altura

| | Potencia (dBm) | Retardo RMS (ns) |
|---|---|---|
| Media | −23,9 | 1,14 |
| Desviación | 3,9 | 0,75 |
| Percentil 90 | −19,3 | 1,90 |
| Máximo | −18,5 | 4,92 |
| Mínimo | −37,8 | 0,34 |

Figuras: `04_mapa_potencia.png`, `05_mapa_retardo_rms.png`, `06_cdf_potencia.png`. En el mapa se ve la zona sin línea de vista como una franja oscura del lado de la pared y hacia el fondo del túnel.

## Comparación con el artículo

| Dato | Artículo | Nuestra simulación |
|---|---|---|
| Potencia media en el plano | −31,87 dBm | −23,9 dBm |
| Máxima / mínima | −20,43 / −45,10 dBm | −18,5 / −37,8 dBm |
| Desviación | 4,91 dB | 3,9 dB |
| Retardo RMS medio | 2,09 ns | 1,14 ns |
| Retardo RMS máximo | 8,28 ns | 4,92 ns |

La forma coincide (misma tendencia con la distancia, la posición 3 como la peor, desviación parecida). La potencia máxima queda cerca (unos 2 dB sobre el artículo), pero la media queda unos 8 dB más alta y el retardo es menor. Después de una primera comparación se adoptaron tres criterios del artículo: sin ganancia de concentrador, factor 2π en el rebote y potencia con responsividad. Se probó además cambiar la sombra y el sentido de giro de los ángulos, y ninguno de los dos explica la diferencia. El detalle, con la tabla de variantes, está en `Contraste con el artículo.md`.

## Efecto de la maquinaria y del polvo

- **Sombra:** con obstáculos de hasta 2 m (lo que dice el artículo) y 5 por minuto, la potencia casi no cambia (menos de 0,1 dB). Subiendo la altura máxima de la maquinaria a 4,5 m, baja entre 0,4 y 1,6 dB según la posición (`07_sensibilidad_sombra.png`). El artículo dice que la sombra reduce «significativamente» la línea de vista; nuestra lectura de su modelo no lo reproduce. Las dos razones son que el casco está a 1,8 m y la luz viene de arriba, y que el artículo dice que la posición de los obstáculos es U[0,25] m, que no cabe en el túnel de 6 × 3 m, así que los obstáculos se reparten por el piso del túnel (supuesto propio).
- **Polvo:** la luz dispersada es menos del 0,25 % de la línea de vista incluso con partículas de reflectancia 1 (`08_sensibilidad_polvo.png`), y el retardo RMS casi no cambia. El artículo también dice que el polvo aporta poco a la ganancia, pero en su figura 13 la dispersión llega a 0,75 % de la línea de vista, unas 30 veces más que la nuestra con ρ = 0,1 y unas 3 veces más que con ρ = 1.

## Efecto de la temperatura

Figura `14_temperatura.png`. El LED blanco entrega cerca de 10 % menos de luz cuando su unión pasa de 25 a 85 °C ([Kusuma, Pattison y Bugbee, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7105460/)); se supone que la pérdida es lineal y que el receptor sube los mismos grados sobre los 295 K del artículo, lo que es un peor caso.

| Temperatura de unión del LED | 25 °C | 60 °C | 85 °C |
|---|---|---|---|
| Potencia en la posición 1 (dBm) | −18,8 | −19,0 | −19,2 |
| Potencia en la posición 3 (dBm) | −26,2 | −26,4 | −26,6 |
| Relación señal a ruido en la posición 1 (dB) | 60,9 | 60,1 | 59,5 |
| Relación señal a ruido en la posición 3 (dB) | 47,3 | 46,4 | 45,7 |

La potencia baja 0,46 dB en todas las posiciones a 85 °C y el retardo RMS no cambia, porque no depende de cuánta potencia sale. La relación señal a ruido (dato adicional) baja entre 1,4 y 1,6 dB. Comparada con la orientación del casco (unos 7 dB en la posición 3), la temperatura pesa poco. No se modela que el ancho de banda del LED cambie con la temperatura; la corriente oscura se analiza más abajo.

## Inclinación del casco en la posición 3

Figura `10_inclinacion_casco_posicion3.png`. Con la rotación fija en 45°, la línea de vista se pierde sobre los 36,7° de inclinación: a 36° llegan −21,1 dBm con un retardo de 0,75 ns y a 37°, −26,3 dBm con 1,58 ns.

## Soluciones simuladas

No son parte del artículo. Misma potencia total (10 W) y misma área total de fotodiodo (1 cm²), casco a 45°. Tres luminarias en x = 1, 3 y 5 m que envían la misma señal; casco con cinco fotodiodos (uno en el eje y cuatro a 45°) del que se usa el que más recibe. Figuras `11` a `13`.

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

## Comparación con radiofrecuencia

Figura `09_comparacion_rf.png`. La referencia es radio a 2,45 GHz medida en una mina experimental ([Coulibaly y otros, 2013](https://www.academia.edu/175816487/Experimental_Characterization_of_a_Mimo_Underground_Mine_Channel_at_2_45_GHZ)), con línea de vista, 20 dBm y antenas de 0 dBi. Los parámetros y supuestos están en `Parámetros del entorno de minería.md`.

| Posición | Potencia VLC (dBm) | Potencia de radio (dBm) | Retardo RMS de VLC (ns) | Velocidad máxima del canal VLC (Mb/s) |
|---|---|---|---|---|
| 1 | −18,8 | −26,8 | 0,50 | 200 |
| 2 | −19,6 | −27,1 | 0,64 | 155 |
| 3 | −26,2 | −27,9 | 1,60 | 63 |
| 4 | −21,8 | −28,3 | 0,78 | 128 |
| 5 | −23,6 | −29,3 | 0,73 | 137 |

Para la radio, el retardo RMS medido es de 4,88 ns de media y 8,54 ns de máximo, o sea unos 20 Mb/s con el valor medio (regla del artículo: velocidad máxima ≤ 1 / (10 × retardo RMS)).

- **Retardo, que es la comparación principal:** en las cinco posiciones el de la luz es entre 3 y 10 veces menor que la media medida en radio. En el plano completo, el peor punto de la luz (4,92 ns) queda al nivel de la radio media. Esto vale solo para el canal: con el LED incluido cambia (ver «Ancho de banda del LED»), y los equipos de radio tampoco se cuentan.
- **El umbral no favorece a la luz:** la medición de radio descarta los trayectos que quedan 10 dB bajo el mayor y nuestras cifras usan todos. Con el mismo umbral, nuestro retardo baja a menos de la resolución del modelo en las posiciones 1, 2 y 5, a 0,06 ns en la 4 y a 1,20 ns en la 3.
- **Potencia, solo como orden de magnitud:** una es potencia calculada como en el artículo con un LED de 10 W y la otra es potencia de radio de 20 dBm. La radio pierde poco con la distancia (2,5 dB entre la posición 1 y la 5, contra 4,8 dB de la luz) y no le afecta girar el casco; su sombra varía ±3,2 dB.
- **Límites:** es otra mina (galería de 4 a 5 m de ancho), una medición frente a una simulación, la pérdida a 1 m es supuesta y se comparan canales, sin contar los equipos de radio ni el LED, que se analiza aparte.

Como referencia adicional, un estudio en minas de carbón ([Javaid y otros, 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8433738/)) reporta retardos RMS de radio de 2,4 a 10 ns con línea de vista, en distancias de 10 a 500 m.

## Ancho de banda del LED

Figura `15_ancho_de_banda_led.png`. El LED no se puede prender y apagar tan rápido como se quiera. Un LED blanco medido responde hasta 2,5 MHz; si el receptor deja pasar solo la parte azul, que es el 10 % de la potencia emitida, responde hasta unos 14 MHz; con filtro azul y ecualizador, hasta 50 MHz ([Le Minh y otros, 2009](https://www.academia.edu/9100145/100Mb_s_NRZ_Visible_Light_Communications_Using_a_Postequalized_White_LED), IEEE Photonics Technology Letters, vol. 21, n.º 15; es un LED comercial distinto del de 10 W simulado). Se trata como un límite aparte: el retardo RMS del canal no cambia y el LED, tomado como paso bajo de primer orden, tiene su propio retardo y su propia velocidad máxima con la misma regla del artículo.

| Variante | Retardo RMS del LED (ns) | Límite del LED solo (Mb/s) | Canal y LED juntos, en las cinco posiciones (Mb/s) | Potencia perdida (dB) |
|---|---|---|---|---|
| LED blanco | 31,8 | 3,1 | 3,1 | 0 |
| Con filtro azul | 5,7 | 17,6 | 14 a 17 | 10 |
| Con filtro azul y ecualizador | 1,6 | 63 | 33 a 41 | 10 |

El canal solo permite de 63 a 200 Mb/s según la posición, y el canal de radio medido unos 20 Mb/s. «Juntos» se calcula pasando cada respuesta al impulso por la del LED. Quedarse con el menor de los dos límites es optimista cuando se parecen, como pasa con el ecualizador.

- **Con LED blanco** manda el LED: unos 3 Mb/s en cualquier posición, menos que el canal de radio.
- **Con filtro azul** se llega a 14 a 17 Mb/s, todavía algo bajo la radio, y la potencia en la posición 3 baja de −26,2 a −36,2 dBm. La relación señal a ruido en esa posición cae de 47,3 a 27,6 dB.
- **Con filtro azul y ecualizador** se llega a 33 a 41 Mb/s, cerca del doble del canal de radio.
- **Lo que no se modela:** la menor responsividad del fotodiodo en el azul, la atenuación y el ruido que agrega el ecualizador, y que el ruido se sigue calculando con 10 MHz. Todo eso hace optimistas las dos variantes con filtro. Además, un fotodiodo de 1 cm² corta cerca de 40 MHz ([Hamamatsu S3590-08](https://www.hamamatsu.com/jp/en/product/optical-sensors/photodiodes/si-photodiodes/S3590-08.html)), así que con LED blanco o filtro no estorba, pero con el ecualizador ya queda al límite.

## Corriente oscura del fotodiodo

No se agregó al modelo, porque casi no cambia nada. El artículo ya la agrupa con la corriente de fondo en la ecuación 38. Un fotodiodo de silicio de 10 × 10 mm tiene como máximo 6 nA a 25 °C ([Hamamatsu S3590-08](https://www.hamamatsu.com/jp/en/product/optical-sensors/photodiodes/si-photodiodes/S3590-08.html)), y con eso la relación señal a ruido baja menos de 0,001 dB. La corriente oscura se duplica cada 7 a 10 °C ([revisión sobre corriente oscura](https://pmc.ncbi.nlm.nih.gov/articles/PMC13117859/); [nota de aplicación](https://web.eng.fiu.edu/arellano/4010/Resources/APP_PhotodiodeCharacteristics.pdf)): con el receptor 60 °C más caliente llegaría a entre 0,4 y 2,3 µA y la relación señal a ruido bajaría entre 0,02 y 0,14 dB.

## Recomendaciones que salen de los resultados

1. **La orientación del receptor pesa más que la sombra, el polvo y la temperatura.** En la posición 3 se pierden unos 7 dB sin que haya obstáculo alguno.
2. **Casco con varios fotodiodos si importa la velocidad y tolerar la inclinación:** baja el retardo en la posición 3 de 1,60 a 0,23 ns y da línea de vista en todas las posiciones del plano, a cambio de potencia media.
3. **Más de un emisor para cubrir zonas sin línea de vista:** tres luminarias suben la línea de vista de 61 a 91 % de las posiciones y la potencia en la posición 3 en 1,9 dB, pero reparten la potencia y restan donde ya había buena señal.
4. **Diseñar con las paredes como apoyo.** Donde no hay línea de vista el enlace depende de las reflexiones, que llegan con más retardo, así que conviene una modulación tolerante a la interferencia entre símbolos.
5. **Tratar polvo, maquinaria y temperatura como margen de enlace,** salvo que la maquinaria sea más alta que el casco y pase entre el emisor y el receptor.
6. **Si se necesitan más de 3 Mb/s, actuar sobre el LED:** filtrar el azul en el receptor (14 a 17 Mb/s) o filtrar y ecualizar (33 a 41 Mb/s), reservando 10 dB de margen de potencia.

## Notas y supuestos

- **Supuestos propios** (están también en el encabezado de `modelo_minero.py`): paredes en y = 0 e y = 3 con normales hacia adentro; área de cada elemento de pared 0,11 m² (la tabla dice 1 cm²); sombra con obstáculos distribuidos por el piso y exposición de 1 minuto; fórmula de dispersión con sen(θ) en lugar de sen(μ); disco de polvo horizontal a la altura del receptor; ancho de banda de ruido de 10 MHz; ancho de banda del LED como límite aparte, fuera de la respuesta al impulso.
- **Convención de ángulos:** se usa la del artículo (ecs. 5 a 7). Con inclinación de 45° no importa si la inclinación se mide desde la vertical o la horizontal; el sentido de giro de la rotación sigue sin confirmarse.
- **Resolución del retardo:** los retardos menores de unos 0,1 ns están por debajo de la resolución del modelo (0,25 ns); sirven para comparar, no como valores exactos.
- **Ruido (ecs. 37 a 39):** calculado en `resultados.json` (sigma de 10 a 12 nA con 10 MHz) pero no entra en las métricas pedidas. La corriente de señal va de 13,2 µA en la posición 1 a 2,4 µA en la 3, o sea una relación señal a ruido de unos 61 y 47 dB. En el primer término térmico de la ecuación 39 se usa la capacitancia por unidad de área (el artículo escribe η, la letra que antes usa para el índice de refracción).
