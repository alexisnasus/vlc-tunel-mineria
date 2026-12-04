# Resultados de la simulación (VLC en túnel de minería)

Resultados del 28-11-2026. El modelo es `modelo_minero.py` y `simular.py` genera todo (en la raíz del repositorio), las figuras están en `figuras/` y los números crudos en `resultados/resultados.json`. Se regenera con `python3 -B simular.py` (unos 4 minutos, solo numpy y matplotlib, semilla fija; la curva de inclinación y las soluciones están descritas en el README). Modelo: artículo de Palacios Játiva et al., IEEE Access 2020 (en esta carpeta). Parámetros: `Parámetros del entorno de minería.md`. Enunciado: `Enunciado Proyecto 2-Simulación.pdf`.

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

## Comparación con radiofrecuencia

Figura `09_comparacion_rf.png` y lo siguiente. Es la parte más débil y hay que presentarla como orden de magnitud:

- **Potencia:** radiofrecuencia a 2,4 GHz con 20 dBm y antenas de 0 dBi, en espacio libre, daría entre −28,8 dBm (posición 1) y −32,2 dBm (posición 5). Nuestro VLC recibe entre −18,8 y −26,2 dBm. **No son comparables directamente**: uno es la potencia calculada como en el artículo (responsividad por potencia óptica recibida) con un LED de iluminación de 10 W y el otro es potencia de radio, y la radio en un túnel real suele perder menos que en espacio libre. Sirve solo como referencia.
- **Retardo y velocidad máxima:** con la regla del artículo (velocidad máxima ≤ 1 / (10 × retardo RMS)), nuestro canal VLC permite del orden de 60 Mb/s en la posición 3 y de 130 a 200 Mb/s en las demás. Para radio a 2,4 GHz en minas, una búsqueda web dio que el retardo RMS es menor de 60 ns en la mayoría de los puntos (Nerguizian et al., mina de veta angosta; **solo se vio el resumen de la búsqueda, no el paper**), lo que daría al menos 1,7 Mb/s. Esto es solo del canal: el límite real de VLC lo suele poner el ancho de banda del LED, que no se calculó.

Fuentes de la búsqueda: [Javaid et al., Sensors 2021, canales de minas de carbón a 2,4 y 5 GHz](https://pmc.ncbi.nlm.nih.gov/articles/PMC8433738), [Coulibaly et al., canal MIMO en una mina a 2,45 GHz](https://jpier.org/issues/PIERB.html?vol=50).

## Recomendaciones que salen de los resultados

1. **La orientación del receptor pesa más que la sombra y que el polvo.** En la posición 3 se pierden unos 7 dB sin que haya obstáculo alguno. Conviene un receptor con campo de visión más ancho o varios fotodiodos orientados distinto en el casco.
2. **Más de un emisor.** Con un solo LED hay zonas del túnel sin línea de vista (franja oscura del mapa). Una fila de luminarias a lo largo del túnel, como se usa en minas, las cubre.
3. **Diseñar con las paredes como apoyo.** Donde no hay línea de vista, el enlace depende de las reflexiones en la roca (−26 dBm en la posición 3). Esa señal llega con más retardo (1,6 ns contra 0,5 a 0,8 ns), así que conviene una modulación tolerante a la interferencia entre símbolos.
4. **Tratar el polvo y la maquinaria como margen de enlace, no como el problema principal,** salvo que la maquinaria sea más alta que el casco y pase entre el emisor y el receptor.

## Notas y supuestos

- **Supuestos propios** (están también en el encabezado de `modelo_minero.py`): paredes en y = 0 e y = 3 con normales hacia adentro; área de cada elemento de pared 0,11 m² (la tabla dice 1 cm²); sombra con obstáculos distribuidos por el piso y exposición de 1 minuto; fórmula de dispersión con sen(θ) en lugar de sen(μ); disco de polvo horizontal a la altura del receptor; ancho de banda de ruido de 10 MHz.
- **Convención de ángulos:** se usa la del artículo (ecs. 5 a 7). Con inclinación de 45° no importa si la inclinación se mide desde la vertical o la horizontal; el sentido de giro de la rotación sigue sin confirmarse.
- **Resolución del retardo:** los retardos menores de unos 0,1 ns están por debajo de la resolución del modelo (0,25 ns); sirven para comparar, no como valores exactos.
- **Ruido (ecs. 37 a 39):** calculado en `resultados.json` (sigma de 10 a 12 nA con 10 MHz) pero no entra en las métricas pedidas. La corriente de señal va de 13,2 µA en la posición 1 a 2,4 µA en la 3, o sea una relación señal a ruido de unos 61 y 47 dB. En el primer término térmico de la ecuación 39 se usa la capacitancia por unidad de área (el artículo escribe η, la letra que antes usa para el índice de refracción).
