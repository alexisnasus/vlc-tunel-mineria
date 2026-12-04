# Contraste del modelo con el artículo de Palacios Játiva

Fecha: 28-11-2026. Se leyó el texto del artículo (`A_VLC_Channel_Model_for_Underground_Mining_Environments_With_Scattering_and_Shadowing.pdf`, en esta carpeta), extraído con `pdftotext`, desde la parte del modelo hasta los resultados de potencia y retardo. No se leyeron las imágenes de las tablas ni de las figuras, y las fórmulas salen algo desordenadas en la extracción: lo que sigue hay que confirmarlo mirando la página del PDF antes de cambiar el modelo.

## Lo que coincide

- Línea de vista, con inclinación y rotación del LED y del casco: coincide.
- Sombra con proceso de Poisson y condiciones de bloqueo del enlace: coincide en la forma. Dos diferencias ya conocidas: el artículo pone los obstáculos en un área de 25 m (no cabe en el túnel) y el modelo usa el piso del túnel; además el modelo exige que el pie de la perpendicular caiga dentro del tramo del enlace, cosa que el artículo no escribe.
- Dispersión por polvo: distribución uniforme en el disco, función de fase de Rayleigh más Henyey-Greenstein, distancia total igual a la del artículo. Coincide.
- Retardo RMS: mismas ecuaciones.

## Diferencia 1: el rebote en la pared lleva 2π en el artículo y 2π² en el modelo

En la ecuación del rebote, el artículo escribe el factor 1 dividido en 2π. El modelo usa 2π², que es la forma estándar de una pared lambertiana (el π extra viene de la reflexión difusa). Si el artículo no tiene una errata, el rebote del artículo es π veces más fuerte. Efecto medido con una copia temporal del modelo, sin tocar el código:

| Posición | Potencia con 2π² (modelo) | Potencia con 2π (artículo) | Retardo RMS con 2π² | Retardo RMS con 2π |
|---|---|---|---|---|
| 1 | −12,6 dBm | −12,0 dBm | 0,14 ns | 0,44 ns |
| 2 | −13,6 dBm | −12,8 dBm | 0,18 ns | 0,55 ns |
| 3 | −25,3 dBm | −20,3 dBm | 1,75 ns | 1,75 ns |
| 4 | −16,5 dBm | −15,1 dBm | 0,21 ns | 0,63 ns |
| 5 | −18,3 dBm | −17,0 dBm | 0,21 ns | 0,65 ns |

En el repositorio se siguió al artículo (2π).

## Diferencia 2: la potencia absoluta del modelo es mucho más alta que la del artículo

El artículo da, para todo el túnel a 1,8 m de altura con Pt = 10 W: máximo −20,43, mínimo −45,10, media −31,87 y percentil 90 de −25,58 (los escribe «dB»; se supone dBm). El modelo da en el mismo plano un máximo de −12,3 dBm y un mínimo de −32,8 dBm, con 2π². Con 2π sube a −11,7 y −27,9. El modelo queda unos 8 dB por encima del artículo en el máximo y unos 12 dB en el mínimo, y el cambio de 2π no lo explica, porque el rebote casi no pesa donde hay línea de vista.

Qué mostraron las tablas del PDF (páginas 12, 13 y 17, leídas como imagen):

- Los parámetros del sistema (potencia 10 W, responsividad 0,53, área del fotodiodo 1 cm², campo de visión de 70°, índice de refracción 1,5, reflectancia de pared 0,6, 40 dispersores, radio del disco 1 m) coinciden con los del modelo. No hay un parámetro distinto que explique los 8 dB.
- La ecuación de potencia recibida del artículo es Pr = R · Pt · h, es decir, incluye la responsividad de 0,53. El modelo calcula Pt · h sin ese factor. Eso explica unos 2,8 dB de los 8. Es una explicación parcial, no comprobada: faltarían unos 5 dB en el máximo.
- El área de cada elemento de pared es 1 cm² en la tabla, pero el modelo usa 0,111 m² (lo que cubre cada celda de 0,33 por 0,33 m). Es la suposición ya anotada. Con 1 cm² el rebote desaparecería (30 dB menos), y el retardo del artículo no se podría explicar, así que el artículo probablemente no usó 1 cm² en la práctica.
- Retardo RMS (tabla de estadísticas): media 2,09 ns, desviación 1,77 ns, percentil 90 de 4,58 ns y máximo de 8,28 ns. El modelo da en el mismo plano media de 0,7 a 0,8 ns, desviación de 0,9 ns, percentil 90 de 1,85 ns y máximo de 4,4 a 4,9 ns. El retardo del artículo es unas 2,5 veces mayor, lo que apunta a un rebote en las paredes mucho más fuerte que el del modelo. Con la forma 2π la media del modelo sube solo a 0,96 ns, así que tampoco alcanza.

## Variantes probadas en copias temporales (el modelo no se tocó)

Se calculó el plano completo a 1,8 m (cuadrícula de 18 por 18 posiciones, semilla fija) y se comparó con las cifras del artículo. Todas las potencias incluyen ya la responsividad de 0,53.

| Variante | Potencia máxima | Potencia mínima | Potencia media | Retardo RMS medio | Retardo RMS máximo |
|---|---|---|---|---|---|
| Artículo | −20,4 dBm | −45,1 dBm | −31,9 dBm | 2,09 ns | 8,28 ns |
| Modelo anterior (2π², ganancia de concentrador 2,55) | −15,0 dBm | −35,6 dBm | −22,9 dBm | 0,67 ns | 4,37 ns |
| Rebote 2π | −14,4 dBm | −30,6 dBm | −20,3 dBm | 0,96 ns | 4,37 ns |
| Sin ganancia de concentrador (igual a 1), rebote 2π² | −19,1 dBm | −39,6 dBm | −26,9 dBm | 0,67 ns | 4,37 ns |
| Sin ganancia de concentrador, rebote 2π | −18,5 dBm | −34,7 dBm | −24,4 dBm | 0,96 ns | 4,37 ns |

Lo que se descartó: subir el tiempo de exposición a la sombra de 1 a 10 minutos casi no cambia nada (menos de 0,2 dB). Cambiar el sentido de giro del LED y del casco (45°, 135°, 225° y 315°, las 16 combinaciones) tampoco acerca la potencia máxima: queda entre −14 y −15 dBm con la ganancia actual.

Lo que sí acerca: quitar la ganancia del concentrador. La tabla del artículo solo lista una ganancia del filtro óptico igual a 1 y ningún concentrador, así que el artículo probablemente no la aplicó. Con eso y la responsividad, el máximo queda a unos 1,3 a 1,9 dB del artículo. La potencia media sigue más alta (5,0 dB con 2π² y 7,5 dB con 2π, la forma que se aplicó) y el retardo RMS sigue unas 2 a 3 veces menor, así que el rebote del artículo es más fuerte que el del modelo y eso todavía no se explica.

## Convención de los ángulos (pendiente de antes)

En la tabla de escenarios el escenario de referencia dice inclinación de 90° para el LED «hacia abajo» y el casco «hacia arriba», mientras la ecuación del artículo da hacia abajo con 0°. Eso sugiere que el artículo mide la inclinación desde la horizontal en la tabla. Para las posiciones con inclinación de 45° (todas las del escenario propuesto) no cambia nada, porque el seno y el coseno de 45° son iguales. Lo que sigue sin confirmarse es el sentido de giro de la rotación de 45°.

## Estado actual del modelo del repositorio

Se siguió al artículo en tres puntos: sin ganancia del concentrador, rebote con 2π y potencia con responsividad. Con eso la Posición 1 da −18,8 dBm y la Posición 3 da −27 dBm. Siguen sin explicarse el retardo RMS menor que el del artículo (1,14 ns contra 2,09 ns de media) y la potencia media unos 8 dB más alta. Ideas por probar: cómo se reparten los elementos de pared (el artículo habla de 18 divisiones también a lo ancho) y si el artículo incluye también el techo y el piso.

El repositorio de Georlette et al. (GitHub, BSD-3) no sirve para este contraste: simula humo y niebla en paradas de bus, solo con línea de vista.
