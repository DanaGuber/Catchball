# Catch Ball

Juego de atrapar pelotitas con la mano, controlado por la cámara web. El
detector de manos (MediaPipe vía `cvzone`) sigue la mano del jugador y el juego
registra la trayectoria de la mano y de cada pelotita para su posterior análisis.

## Cómo se juega

1. Escribir el nombre del paciente y ajustar fondo, cantidad, velocidad y
   tamaño de las pelotitas.
2. Mover la mano frente a la cámara: el cursor sigue la palma.
3. Para atrapar una pelotita hay que **pasar de mano abierta a mano cerrada**
   sobre ella. Mantener la mano cerrada todo el tiempo no atrapa nada.

| Recuadro de la mano | Significado |
|---------------------|-------------|
| Rojo                | Mano abierta |
| Verde               | Agarre válido (se puede atrapar) |
| Naranja             | Mano cerrada sin agarre (abrir y volver a cerrar) |

La partida termina al atrapar todas las pelotitas, al llegar al límite de
tiempo (4 min) o con `Esc`.

## Instalación

Requiere Python 3.9–3.11 y una cámara web.

```bash
git clone https://github.com/<usuario>/catch-ball.git
cd catch-ball

python -m venv .venv
# Windows:  .venv\Scripts\activate
# Linux/Mac: source .venv/bin/activate

pip install -r requirements.txt
```

## Uso

```bash
python run.py
```

(equivalente a `python -m catch_ball`). Ejecutalo siempre desde la carpeta raíz
del proyecto; no corras `catch_ball/game.py` directamente.

Las imágenes que trae el repo son provisorias. Para usar las tuyas, reemplazá los
archivos de `assets/images/` conservando los nombres (`ball_32.png`,
`openHand.png`, `closedHand.png`, `TennisBack.png`). Para regenerar las
provisorias: `python scripts/generate_placeholder_assets.py`.

## Datos que se guardan

Cada partida crea una carpeta `data/<nombre>/<AAAAMMDD_HHMMSS>/` con:

| Archivo | Contenido |
|---------|-----------|
| `<nombre>_partida.csv` | Una fila por cuadro con **todo**: configuración, posición de cada pelotita (y cuándo fue atrapada), los 21 landmarks de la mano, el punto usado para el cursor y si la mano está abierta o cerrada |
| `<nombre>_resumen.json` | Configuración, estado inicial de las pelotas, duración, pelotitas atrapadas y motivo de fin |

### Columnas del CSV

- **Partida:** `timestamp` (segundos desde el inicio), `frame`, `puntaje`, `pelotas_vivas`.
- **Mano:** `mano_detectada`, `mano_x`/`mano_y` (posición del cursor en pantalla), `mano_cam_x`/`mano_cam_y` (mismo punto en coordenadas de la cámara), `mano_cerrada` (1 = cerrada), `agarre_activo` (1 = el gesto de agarre está vigente).
- **Landmarks (trackeo de la mano):** cada punto tiene dos columnas, `<nombre>_x` y `<nombre>_y`, en coordenadas de la cámara. Se usan los nombres oficiales de MediaPipe:

| # | Nombre de columna | Zona de la mano |
|---|-------------------|-----------------|
| 0 | `wrist` | Muñeca |
| 1 | `thumb_cmc` | Pulgar, base |
| 2 | `thumb_mcp` | Pulgar, nudillo |
| 3 | `thumb_ip` | Pulgar, articulación media |
| 4 | `thumb_tip` | Punta del pulgar |
| 5 | `index_finger_mcp` | Índice, nudillo |
| 6 | `index_finger_pip` | Índice, articulación media |
| 7 | `index_finger_dip` | Índice, articulación distal |
| 8 | `index_finger_tip` | Punta del índice |
| 9 | `middle_finger_mcp` | Medio, nudillo (**cursor**) |
| 10 | `middle_finger_pip` | Medio, articulación media |
| 11 | `middle_finger_dip` | Medio, articulación distal |
| 12 | `middle_finger_tip` | Punta del medio |
| 13 | `ring_finger_mcp` | Anular, nudillo |
| 14 | `ring_finger_pip` | Anular, articulación media |
| 15 | `ring_finger_dip` | Anular, articulación distal |
| 16 | `ring_finger_tip` | Punta del anular |
| 17 | `pinky_mcp` | Meñique, nudillo |
| 18 | `pinky_pip` | Meñique, articulación media |
| 19 | `pinky_dip` | Meñique, articulación distal |
| 20 | `pinky_tip` | Punta del meñique |

  El cursor de la mano virtual usa `middle_finger_mcp` (índice 9), que aproxima el centro de la palma; por eso sus coordenadas también quedan en `mano_cam_x`/`mano_cam_y`.
- **Pelotas:** por cada pelota `pelotaN_x`, `pelotaN_y`, `pelotaN_viva` (1 = sigue en pantalla) y `pelotaN_capturada_s` (instante en que desapareció).
- **Configuración:** `paciente`, `fecha_inicio`, `fondo`, `cantidad_pelotas`, `velocidad`, `tamano_px`, `limite_tiempo_s` (repetida en cada fila para que el archivo sea autocontenido).

> **Privacidad:** `data/` está en el `.gitignore` para que los datos de pacientes
> no se suban al repositorio. Para guardarlos en otra ubicación, definí la variable
> de entorno `CATCH_BALL_DATA_DIR`.

## Estructura

```
catch-ball/
├── run.py              # punto de entrada (python run.py)
├── catch_ball/
│   ├── __main__.py     # alternativa: python -m catch_ball
│   ├── config.py       # constantes y rutas
│   ├── game.py         # bucle principal y lógica de pelotitas
│   ├── ui.py           # menú de configuración, fondo, imágenes
│   └── storage.py      # guardado de CSV y resumen
├── assets/images/      # imágenes del juego
├── scripts/            # utilidades
├── data/               # datos de partidas (ignorado por git)
└── requirements.txt
```

## Parámetros ajustables

En `catch_ball/config.py`: resolución, límite de tiempo, sensibilidad del gesto
de agarre (`MIN_OPEN_FRAMES`, `GRASP_WINDOW_MS`) y colores.

## Licencia

MIT, ver [LICENSE](LICENSE).
