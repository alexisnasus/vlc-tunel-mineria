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

Se puede mover la posición, altura, inclinación y rotación del casco, la inclinación y rotación del LED, y las condiciones del túnel (polvo, maquinaria, irregularidad de las paredes, escenario ideal). Los botones «Posición 1» a «Posición 5» llevan el receptor a las cinco posiciones del enunciado.

Para mostrarla:

1. Posición 1: unos −12,6 dBm, con línea de vista.
2. Posición 3: se pierde la línea de vista y la potencia baja a unos −25 dBm. Es el efecto de la orientación del casco.
3. Inclinación del casco en 0°: se recupera la línea de vista.
4. Subir el polvo y la altura de la maquinaria: casi no cambia el resultado.

## Simulación completa

`venv/bin/python -B simular.py` (necesita matplotlib, ya incluido en `requirements.txt`). Tarda unos 10 segundos, usa semilla fija y deja las figuras en `figuras/` y las cifras en `resultados/resultados.json`.

## Archivos

- `modelo_minero.py`: modelo del canal (línea de vista, rebote en paredes, sombra, polvo, ruido).
- `simular.py`: corre todos los casos del proyecto.
- `servidor.py` y `static/`: demostración interactiva.
- `figuras/` y `resultados/`: salida de la simulación.
