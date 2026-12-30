"""Bucle principal del juego."""
import random
import sys
from datetime import datetime

import cv2
import pygame
from cvzone.HandTrackingModule import HandDetector

from .config import (CAMERA_HEIGHT, CAMERA_WIDTH, COLOR_BLANCO, COLOR_NARANJA,
                     COLOR_ROJO, COLOR_VERDE, FONDOS, GRASP_WINDOW_MS, HEIGHT,
                     INDEXES_FOR_CLOSED_FINGERS, MIN_OPEN_FRAMES, TIME_LIMIT_S,
                     WIDTH)
from .storage import (HAND_LANDMARKS, HAND_POINTER_LANDMARK, guardar_partida)
from .ui import Display, load_image, pantalla_configuracion, preparar_fondo


def crear_pelotas(cantidad, velocidad, tamano):
    """Cada pelota tiene un id fijo (para que el CSV no cambie de id al capturar otras)."""
    pelotas = []
    for pid in range(cantidad):
        x = random.randint(0, WIDTH - tamano)
        y = random.randint(0, HEIGHT - tamano)
        pelotas.append({
            "id": pid,
            "x": float(x),
            "y": float(y),
            "vx": random.choice([-1, 1]) * float(velocidad),
            "vy": random.choice([-1, 1]) * float(velocidad) * 0.8,
            "rect": pygame.Rect(x, y, tamano, tamano),
        })
    return pelotas


def mover_pelota(p, tamano):
    """Avanza una pelota un frame y la hace rebotar contra los bordes."""
    p["x"] += p["vx"]
    p["y"] += p["vy"]

    if p["x"] <= 0:
        p["x"] = 0
        p["vx"] = abs(p["vx"])
    elif p["x"] + tamano >= WIDTH:
        p["x"] = WIDTH - tamano
        p["vx"] = -abs(p["vx"])
    if p["y"] <= 0:
        p["y"] = 0
        p["vy"] = abs(p["vy"])
    elif p["y"] + tamano >= HEIGHT:
        p["y"] = HEIGHT - tamano
        p["vy"] = -abs(p["vy"])

    p["rect"].topleft = (int(p["x"]), int(p["y"]))


def main():
    display = Display()
    screen, font = display.screen, display.font

    cfg = pantalla_configuracion(display)
    nombre = cfg["nombre"]
    numero_pelotas = cfg["cantidad"]
    velocidad = cfg["velocidad"]
    tamano = cfg["tamano"]

    background = preparar_fondo(cfg["fondo"])

    # Imágenes de la mano y de las pelotitas
    open_hand_img = pygame.transform.scale(load_image("openHand.png"), (128, 128))
    closed_hand_img = pygame.transform.scale(load_image("closedHand.png"), (128, 128))
    ball_img = pygame.transform.smoothscale(load_image("ball_32.png"), (tamano, tamano))

    pelotas = crear_pelotas(numero_pelotas, velocidad, tamano)
    # Estado inicial exacto (posiciones y velocidades son aleatorias)
    estado_inicial = [
        {"id": p["id"], "x": round(p["x"], 2), "y": round(p["y"], 2),
         "vx": p["vx"], "vy": p["vy"]}
        for p in pelotas
    ]

    # Cámara y detector
    cap = cv2.VideoCapture(0)
    cap.set(3, WIDTH)
    cap.set(4, HEIGHT)
    detector = HandDetector(maxHands=1, detectionCon=0.8)

    fecha_inicio = datetime.now()

    # Registros: una fila por cuadro con TODO (pelotas + mano + configuración)
    partida_rows = []
    capturada_s = {}           # id de pelota -> instante en que desapareció
    frame_idx = 0
    config_cols = {
        "paciente": nombre,
        "fecha_inicio": fecha_inicio.strftime("%Y-%m-%d %H:%M:%S"),
        "fondo": FONDOS[cfg["fondo"]],
        "cantidad_pelotas": numero_pelotas,
        "velocidad": velocidad,
        "tamano_px": tamano,
        "limite_tiempo_s": TIME_LIMIT_S,
    }

    score_value = 0
    hand_is_closed = False
    open_frames = 0            # frames consecutivos con la mano abierta
    grasp_until_ms = -1        # hasta cuándo vale el agarre actual
    last_x, last_y = WIDTH // 2, HEIGHT // 2

    def terminar(razon, duracion_s, mensaje=None, color=COLOR_BLANCO):
        # Guardamos primero, así no se pierde nada aunque algo falle después
        guardar_partida(nombre, cfg, fecha_inicio, razon, duracion_s, score_value,
                        partida_rows, estado_inicial)
        if mensaje:
            texto = display.font_gameover.render(mensaje, True, color)
            screen.blit(texto, texto.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
            pygame.display.flip()
            pygame.time.delay(3000)
        cap.release()
        pygame.quit()
        sys.exit()

    # El tiempo arranca recién ahora, cuando todo está cargado
    start_time = pygame.time.get_ticks()

    while True:
        screen.blit(background, (0, 0))
        current_ms = pygame.time.get_ticks() - start_time
        elapsed_s = current_ms / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT or (
                    event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                terminar("cerrado_manualmente", elapsed_s)

        success, frame = cap.read()
        if not success:
            display.clock.tick(60)
            continue
        frame = cv2.flip(frame, 1)
        hands, frame = detector.findHands(frame)

        timestamp = elapsed_s

        cam_x = cam_y = None
        lm_list = None
        if hands:
            lm_list = hands[0]["lmList"]
            # middle_finger_mcp = base del dedo medio (aprox. centro de la palma).
            # Es el punto que el juego usa para mover la mano virtual.
            cam_x, cam_y = (lm_list[HAND_POINTER_LANDMARK][0],
                            lm_list[HAND_POINTER_LANDMARK][1])

            hand_is_closed = all(lm_list[i][1] > lm_list[i - 2][1]
                                 for i in INDEXES_FOR_CLOSED_FINGERS)

            last_x = int(cam_x * WIDTH / CAMERA_WIDTH)
            last_y = int(cam_y * HEIGHT / CAMERA_HEIGHT)
        else:
            hand_is_closed = False

        # --- Gesto de agarre: solo cuenta el paso de abierta a cerrada ---
        if hands and not hand_is_closed:
            open_frames += 1
            grasp_until_ms = -1          # al abrir, se cancela cualquier agarre
        elif hands and hand_is_closed:
            if open_frames >= MIN_OPEN_FRAMES:
                # Acaba de cerrar después de estar abierta -> agarre nuevo
                grasp_until_ms = current_ms + GRASP_WINDOW_MS
            open_frames = 0
        else:
            # Sin mano detectada: hay que volver a abrir para poder agarrar
            open_frames = 0
            grasp_until_ms = -1

        grasp_active = hand_is_closed and current_ms <= grasp_until_ms

        # Recuadro de colisión (64x64) centrado en la mano
        hand_rect = pygame.Rect(0, 0, 64, 64)
        hand_rect.center = (last_x, last_y)

        # Mostrar mano: verde = agarre válido, naranja = cerrada sin agarre
        # (hay que abrir y volver a cerrar), rojo = abierta
        if hand_is_closed:
            screen.blit(closed_hand_img, (last_x - 64, last_y - 64))
            color_caja = COLOR_VERDE if grasp_active else COLOR_NARANJA
            pygame.draw.rect(screen, color_caja, hand_rect, 3)
        else:
            screen.blit(open_hand_img, (last_x - 64, last_y - 64))
            pygame.draw.rect(screen, COLOR_ROJO, hand_rect, 2)

        # Pelotitas (de atrás hacia adelante para poder borrar mientras se recorre)
        for i in range(len(pelotas) - 1, -1, -1):
            p = pelotas[i]
            mover_pelota(p, tamano)

            if grasp_active and p["rect"].colliderect(hand_rect):
                score_value += 1
                capturada_s[p["id"]] = timestamp
                del pelotas[i]
            else:
                screen.blit(ball_img, p["rect"])

        # --- Fila de registro de este cuadro (todo junto) ---
        vivas = {p["id"]: p for p in pelotas}
        fila = {
            "timestamp": round(timestamp, 4),
            "frame": frame_idx,
            "puntaje": score_value,
            "pelotas_vivas": len(pelotas),
            "mano_detectada": 1 if hands else 0,
            # Posición usada para la mano virtual (coordenadas de pantalla)
            "mano_x": last_x,
            "mano_y": last_y,
            # Mismo punto (landmark 9) en coordenadas de la cámara
            "mano_cam_x": cam_x,
            "mano_cam_y": cam_y,
            "mano_cerrada": int(hand_is_closed),
            "agarre_activo": int(grasp_active),
        }
        for idx, landmark in enumerate(HAND_LANDMARKS):
            if lm_list is not None:
                fila[f"{landmark}_x"] = lm_list[idx][0]
                fila[f"{landmark}_y"] = lm_list[idx][1]
            else:
                fila[f"{landmark}_x"] = None
                fila[f"{landmark}_y"] = None
        for pid in range(numero_pelotas):
            p = vivas.get(pid)
            if p is not None:
                fila[f"pelota{pid}_x"] = round(p["x"], 2)
                fila[f"pelota{pid}_y"] = round(p["y"], 2)
                fila[f"pelota{pid}_viva"] = 1
            else:
                fila[f"pelota{pid}_x"] = None
                fila[f"pelota{pid}_y"] = None
                fila[f"pelota{pid}_viva"] = 0
            fila[f"pelota{pid}_capturada_s"] = capturada_s.get(pid)
        fila.update(config_cols)
        partida_rows.append(fila)
        frame_idx += 1

        # Puntaje
        score = font.render("Score : " + str(score_value), True, COLOR_BLANCO)
        screen.blit(score, (10, 10))

        # Tiempo transcurrido (sin cuenta regresiva, para no generar presión)
        mm, ss = divmod(int(elapsed_s), 60)
        restante = TIME_LIMIT_S - elapsed_s
        color_t = COLOR_ROJO if restante <= 30 else COLOR_BLANCO
        timer = font.render(f"Tiempo: {mm:02d}:{ss:02d}", True, color_t)
        screen.blit(timer, timer.get_rect(topright=(WIDTH - 10, 10)))

        # Fin del juego
        if len(pelotas) == 0:
            terminar("completo", elapsed_s, "You Win!", COLOR_VERDE)
        if elapsed_s >= TIME_LIMIT_S:
            terminar("tiempo_limite", TIME_LIMIT_S, "Fin del tiempo", COLOR_ROJO)

        pygame.display.update()
        display.clock.tick(60)


if __name__ == "__main__":
    main()
