"""Guardado de los datos de cada partida (un CSV consolidado + resumen JSON).

El CSV principal tiene **una fila por cuadro** y contiene, para ese instante:
- configuración inicial de la partida (repetida en cada fila para que el archivo
  sea autocontenido),
- posición y estado de cada pelotita (viva / capturada y cuándo desapareció),
- los 21 landmarks de la mano detectados por MediaPipe,
- la posición usada para mover la mano virtual (landmark 9, base del dedo medio,
  aproxima el centro de la palma) y su equivalente en coordenadas de pantalla,
- si la mano está abierta o cerrada y si el agarre está activo.
"""
import json
import re

import pandas as pd

from .config import (CAMERA_HEIGHT, CAMERA_WIDTH, DATA_DIR, FONDOS,
                     GRASP_WINDOW_MS, HEIGHT, MIN_OPEN_FRAMES, TIME_LIMIT_S,
                     WIDTH)

# Nombres oficiales de MediaPipe para los 21 landmarks de la mano, en orden.
# Se usan en inglés porque así aparecen en la documentación de MediaPipe.
HAND_LANDMARKS = [
    "wrist",
    "thumb_cmc", "thumb_mcp", "thumb_ip", "thumb_tip",
    "index_finger_mcp", "index_finger_pip", "index_finger_dip", "index_finger_tip",
    "middle_finger_mcp", "middle_finger_pip", "middle_finger_dip", "middle_finger_tip",
    "ring_finger_mcp", "ring_finger_pip", "ring_finger_dip", "ring_finger_tip",
    "pinky_mcp", "pinky_pip", "pinky_dip", "pinky_tip",
]

# Landmark que el juego usa como "centro de la mano" para el cursor.
HAND_POINTER_LANDMARK = HAND_LANDMARKS.index("middle_finger_mcp")


def _columnas(numero_pelotas):
    """Devuelve el orden estable de columnas del CSV consolidado."""
    cols = [
        "timestamp", "frame", "puntaje", "pelotas_vivas",
        "mano_detectada", "mano_x", "mano_y",
        "mano_cam_x", "mano_cam_y",
        "mano_cerrada", "agarre_activo",
    ]
    for nombre in HAND_LANDMARKS:
        cols += [f"{nombre}_x", f"{nombre}_y"]
    for pid in range(numero_pelotas):
        cols += [
            f"pelota{pid}_x",
            f"pelota{pid}_y",
            f"pelota{pid}_viva",
            f"pelota{pid}_capturada_s",
        ]
    cols += [
        "paciente", "fecha_inicio", "fondo", "cantidad_pelotas",
        "velocidad", "tamano_px", "limite_tiempo_s",
    ]
    return cols


def guardar_partida(nombre, cfg, fecha_inicio, razon, duracion_s, score,
                    partida_rows, estado_inicial=None):
    """Guarda el CSV consolidado y el resumen JSON. Devuelve la carpeta creada."""
    numero_pelotas = cfg["cantidad"]
    columnas = _columnas(numero_pelotas)

    nombre_seguro = re.sub(r"[^\w\-]+", "_", nombre, flags=re.UNICODE).strip("_") or "sujeto"
    carpeta = DATA_DIR / nombre_seguro / fecha_inicio.strftime("%Y%m%d_%H%M%S")
    carpeta.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame(partida_rows, columns=columnas)
    archivo_csv = carpeta / f"{nombre_seguro}_partida.csv"
    df.to_csv(archivo_csv, index=False)

    resumen = {
        "paciente": nombre,
        "fecha_inicio": fecha_inicio.strftime("%Y-%m-%d %H:%M:%S"),
        "motivo_fin": razon,
        "duracion_s": round(duracion_s, 2),
        "pelotitas_atrapadas": score,
        "archivo_partida": archivo_csv.name,
        "filas": int(len(df)),
        "columnas": columnas,
        "configuracion": {
            "fondo": FONDOS[cfg["fondo"]],
            "cantidad_pelotitas": numero_pelotas,
            "velocidad": cfg["velocidad"],
            "tamano_pelotitas_px": cfg["tamano"],
            "limite_tiempo_s": TIME_LIMIT_S,
            "pantalla_resolucion": [WIDTH, HEIGHT],
            "camara_resolucion": [CAMERA_WIDTH, CAMERA_HEIGHT],
            "mano_landmark_cursor": HAND_LANDMARKS[HAND_POINTER_LANDMARK],
            "mano_landmark_cursor_indice": HAND_POINTER_LANDMARK,
            "landmarks": {nombre: i for i, nombre in enumerate(HAND_LANDMARKS)},
            "min_frames_mano_abierta": MIN_OPEN_FRAMES,
            "ventana_agarre_ms": GRASP_WINDOW_MS,
            # Posición y velocidad inicial de cada pelota (aleatorias por partida)
            "pelotas_iniciales": estado_inicial or [],
        },
    }
    with open(carpeta / f"{nombre_seguro}_resumen.json", "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=2)

    print(f"Partida guardada en {carpeta}")
    return carpeta
