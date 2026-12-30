"""Constantes y rutas del juego."""
import os
from pathlib import Path

# --- Rutas (relativas al repositorio, funcionan en cualquier PC) -------------
ROOT_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = ROOT_DIR / "assets" / "images"

# Los datos de pacientes se guardan fuera del control de versiones.
# Se puede cambiar con la variable de entorno CATCH_BALL_DATA_DIR.
DATA_DIR = Path(os.environ.get("CATCH_BALL_DATA_DIR", ROOT_DIR / "data"))

# --- Pantalla y cámara -------------------------------------------------------
WIDTH, HEIGHT = 1280, 720
CAMERA_WIDTH, CAMERA_HEIGHT = 1280, 720

# --- Partida -----------------------------------------------------------------
# Límite máximo (solo es un tope de seguridad, no una presión)
TIME_LIMIT_S = 4 * 60

# Mano cerrada = índice, medio, anular y meñique plegados (landmarks de MediaPipe)
INDEXES_FOR_CLOSED_FINGERS = [8, 12, 16, 20]

# Gesto de agarre: la pelotita solo se atrapa si la mano pasa de ABIERTA a CERRADA.
# Dejar la mano cerrada permanentemente no atrapa nada.
MIN_OPEN_FRAMES = 3     # frames seguidos con la mano abierta antes de cerrar
GRASP_WINDOW_MS = 300   # tiempo tras cerrar durante el cual el agarre es válido

# --- Colores -----------------------------------------------------------------
COLOR_ROJO = (255, 0, 0)
COLOR_NARANJA = (255, 150, 0)
COLOR_VERDE = (0, 220, 0)
COLOR_BLANCO = (255, 255, 255)

FONDOS = ["Negro", "Imagen borrosa", "Imagen"]
