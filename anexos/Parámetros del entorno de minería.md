# Parámetros del entorno de minería subterránea

Nota del 28-11-2026. Entorno escogido: minería subterránea, con Python.

Fuentes (material del curso): el artículo `A_VLC_Channel_Model_for_Underground_Mining_Environments_With_Scattering_and_Shadowing.pdf` (en esta carpeta) (Palacios Játiva et al., IEEE Access, vol. 8, 2020, pp. 185445-185464) y la presentación `VLC_ind_int_canal_UM_VLC.pdf` (Pablo Palacios, 27-10-2022, 29 láminas). Los valores de las tablas están leídos de la imagen de las páginas 12, 13 y 17 del artículo, así que conviene revisar cualquier número antes de usarlo en el código.

## Qué modela el artículo

El canal es la suma de tres componentes (ecuación 31 del artículo, lámina 19 de la presentación): línea de vista con sombra, primer rebote en las paredes y dispersión por polvo. Cada una cuenta lo que el enunciado pide como condiciones hostiles.

- **Emisor y receptor con rotación e inclinación arbitrarias.** En el ejemplo, ambos a 45° de rotación y 45° de inclinación.
- **Paredes irregulares.** Cada elemento de pared tiene ángulo de rotación e inclinación aleatorios, uniformes entre 0° y 180°, con reflectancia 0,6. Solo se cuenta el primer rebote, porque el artículo dice que es el que domina la potencia y la dispersión temporal.
- **Sombra por maquinaria.** Los objetos entran al túnel como un proceso de Poisson con intensidad de 5 por minuto. Ancho y alto del objeto y su posición salen de distribuciones uniformes (ancho entre 0 y 2 m, alto entre 0 y 2 m; posición entre 0 y 25 m, según la tabla 3).
- **Dispersión por polvo.** Las partículas se reparten en un disco alrededor del receptor (modelo de disco unificado), con 40 dispersores y radio de 1 m. La función de fase mezcla Rayleigh y Mie con probabilidades proporcionales a sus coeficientes.

## Parámetros del escenario realista

| Parámetro | Valor |
|---|---|
| Túnel (largo, ancho, alto) | 6 m, 3 m, 5 m |
| Reflectancia de las paredes | 0,6 |
| Reflectancia de los dispersores | 0,1 |
| Número de dispersores | 40 |
| Posición del emisor (x, y, z) | (3; 0,5; 4,5) m |
| Rotación e inclinación del emisor | 45° y 45° |
| Posiciones del receptor | 1: (3; 1; 1,8), 2: (3; 1,5; 1,8), 3: (4; 2; 1,8), 4: (2,2; 2,5; 1,8), 5: (1; 2,5; 1,6) m |
| Rotación e inclinación del receptor | 45° y 45° |
| Resolución temporal | 0,25 ns |
| Elementos de área | 18 en X, 18 en Y y 15 en Z |

El escenario de referencia (ideal) usa las mismas dimensiones, paredes planas a 90°, emisor hacia abajo y receptor hacia arriba en un solo punto (3; 1; 1,8), sin sombra ni dispersión.

## Parámetros del sistema (tabla 3)

| Parámetro | Valor |
|---|---|
| Potencia óptica transmitida | 10 W (para el cálculo de la CIR se usa 1 W) |
| Semiángulo a media potencia del LED | 60° (número de Lambert m = 1 según la tabla) |
| Campo de visión del receptor (mitad) | 70° |
| Área activa del fotodiodo | 1 cm² |
| Responsividad | 0,53 A/W |
| Índice de refracción del concentrador | 1,5 |
| Ganancia de la ventana óptica y filtro | 1 |
| Temperatura | 295 K |
| Corriente oscura de fondo | 10 nA |
| Capacitancia del fotodiodo | 112×10⁻⁸ F |
| Factor de ruido del canal FET | 1,5 |
| Transconductancia del FET | 0,03 S |
| Ganancia de lazo abierto | 10 |
| Factores de ancho de banda de ruido | 0,562 y 0,0868 |
| Coeficiente de Rayleigh y de Mie | entre 0,01 y 0,1 y entre 0 y 10 (uniformes) |
| Parámetros atmosféricos γ, g, f | 0,017; 0,72; 0,5 |

El artículo no da un ancho de banda de ruido numérico en esas tablas: el modelo usa 10 MHz, un supuesto propio.

Además, la tabla de parámetros da un área de 1 cm² por elemento de pared. El modelo usa 0,11 m² (lo que cubre cada celda de 0,33 por 0,33 m), porque con 1 cm² el rebote desaparece y el retardo RMS no cuadra con la tabla de resultados del artículo.

## Temperatura (agregado propio, no es del artículo)

| Parámetro | Valor | Origen |
|---|---|---|
| Luz que pierde el LED blanco | cerca de 10 % al pasar la unión de 25 a 85 °C | [Kusuma, Pattison y Bugbee, 2020](https://pmc.ncbi.nlm.nih.gov/articles/PMC7105460/) |
| Forma de la pérdida | lineal, cerca de 0,17 % por grado | supuesto propio |
| Temperatura a la que valen los 10 W | 25 °C en la unión del LED | supuesto propio |
| Temperatura del receptor | 295 K más los mismos grados que sube el LED (peor caso: 82 °C) | supuesto propio |

## Ancho de banda del LED (agregado propio, no es del artículo)

| Parámetro | Valor | Origen |
|---|---|---|
| Ancho de banda del LED blanco | 2,5 MHz | medido en [Le Minh y otros, 2009](https://www.academia.edu/9100145/100Mb_s_NRZ_Visible_Light_Communications_Using_a_Postequalized_White_LED) |
| Solo la parte azul, con filtro en el receptor | unos 14 MHz y 10 % de la potencia emitida | misma fuente |
| Con filtro azul y ecualizador | 50 MHz | misma fuente |
| Forma de la respuesta | paso bajo de primer orden, como límite aparte del canal | supuesto propio |
| Frecuencia de corte de un fotodiodo de 1 cm² | cerca de 40 MHz a 70 V | [Hamamatsu S3590-08](https://www.hamamatsu.com/jp/en/product/optical-sensors/photodiodes/si-photodiodes/S3590-08.html) |

La corriente oscura (máximo 6 nA a 25 °C en ese mismo fotodiodo) no se agrega al modelo: el artículo la agrupa con la corriente de fondo y su efecto es de 0,14 dB de relación señal a ruido en el peor caso. No se modela que el ancho de banda del LED cambie con la temperatura.

## Radio de comparación (agregado propio, no es del artículo)

Mediciones a 2,45 GHz en la mina experimental CANMET (Val d'Or, Canadá), a 40 m de profundidad, en una galería de 4 a 5 m de ancho: [Coulibaly y otros, Progress In Electromagnetics Research B, vol. 50, pp. 219-234, 2013](https://www.academia.edu/175816487/Experimental_Characterization_of_a_Mimo_Underground_Mine_Channel_at_2_45_GHZ). Se usan los valores de una sola antena (SISO) con línea de vista, medidos entre 1 y 26 m.

| Parámetro | Valor | Origen |
|---|---|---|
| Exponente de pérdida n | 1,5 | medido |
| Desviación de la sombra σ | 3,24 dB | medido |
| Retardo RMS medio y máximo (umbral de 10 dB) | 4,88 y 8,54 ns | medido |
| Pérdida a 1 m | la del espacio libre, 40,2 dB | supuesto propio (el estudio no publica el valor) |
| Potencia transmitida y antenas | 20 dBm, 0 dBi | supuesto propio |

La pérdida es $PL(d) = PL(1\,\mathrm{m}) + 10\,n\,\log_{10}(d)$. La radio se considera con línea de vista en las cinco posiciones, porque girar el casco no tapa una antena omnidireccional.

## Resultados del artículo que sirven de punto de comparación

Potencia recibida con receptor a 1,8 m de altura: máxima −20,43 dB, mínima −45,10 dB, media −31,87 dB, desviación 4,91 dB y percentil 90 en −25,58 dB (sección VII-D). Retardo RMS en todo el túnel (tabla 4): media 2,09 ns, desviación 1,77 ns, percentil 90 de 4,58 ns y máximo de 8,28 ns. Conclusiones del autor: la sombra baja mucho la componente en línea de vista, y el polvo aporta poco a la ganancia pero genera mucha dispersión temporal. Si nuestra simulación reproduce estas tendencias, sirve como validación.

## Notas

- La presentación de la clase repite las ecuaciones del artículo sin parámetros nuevos (sus dos últimas láminas hablan de una cámara atmosférica de trabajo futuro, sin datos).
- Las dos métricas que usa la simulación, potencia recibida y retardo RMS, son las del artículo. La comparación con radiofrecuencia es un agregado, no viene del artículo.
- Comparación detallada con el artículo en `Contraste con el artículo.md`.
