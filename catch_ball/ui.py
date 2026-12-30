"""Inicialización de Pygame, imágenes y pantalla de configuración."""
import sys

import pygame

from .config import COLOR_BLANCO, FONDOS, HEIGHT, IMAGES_DIR, WIDTH


class Display:
    """Agrupa la ventana, el reloj y las fuentes para compartirlos entre módulos."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Catch Ball")
        self.clock = pygame.time.Clock()

        self.font = pygame.font.Font("freesansbold.ttf", 32)
        self.font_small = pygame.font.Font("freesansbold.ttf", 24)
        self.font_title = pygame.font.Font("freesansbold.ttf", 54)
        self.font_gameover = pygame.font.Font("freesansbold.ttf", 100)

        self.icon = self._load_icon()
        pygame.display.set_icon(self.icon)

    @staticmethod
    def _load_icon():
        try:
            return load_image("ball_32.png")
        except (pygame.error, FileNotFoundError):
            icon = pygame.Surface((32, 32), pygame.SRCALPHA)
            pygame.draw.circle(icon, COLOR_BLANCO, (16, 16), 16)
            return icon


def load_image(nombre, alpha=True):
    """Carga una imagen desde assets/images."""
    img = pygame.image.load(str(IMAGES_DIR / nombre))
    return img.convert_alpha() if alpha else img.convert()


def draw_button(display, rect, text, selected=False, enabled=True):
    if not enabled:
        color = (70, 70, 70)
    elif selected:
        color = (40, 140, 220)
    else:
        color = (90, 90, 90)
    pygame.draw.rect(display.screen, color, rect, border_radius=8)
    pygame.draw.rect(display.screen, COLOR_BLANCO, rect, 2, border_radius=8)
    label = display.font_small.render(text, True, COLOR_BLANCO)
    display.screen.blit(label, label.get_rect(center=rect.center))


def pantalla_configuracion(display):
    """Muestra el menú inicial y devuelve un diccionario con la configuración elegida."""
    screen, font, font_small = display.screen, display.font, display.font_small

    cfg = {
        "nombre": "",
        "fondo": 2,       # 0 negro, 1 imagen borrosa, 2 imagen
        "cantidad": 10,
        "velocidad": 3,   # 1 (muy lenta) a 10 (rápida), en px por frame
        "tamano": 48,     # px
    }
    # (y, mínimo, máximo, paso)
    steppers = {
        "cantidad": (340, 1, 30, 1),
        "velocidad": (420, 1, 10, 1),
        "tamano": (500, 16, 128, 8),
    }
    etiquetas = {
        "cantidad": "Cantidad de pelotitas",
        "velocidad": "Velocidad (1 = muy lenta)",
        "tamano": "Tamaño de pelotitas (px)",
    }

    name_rect = pygame.Rect(480, 170, 500, 50)
    fondo_rects = [pygame.Rect(480 + i * 175, 255, 165, 50) for i in range(3)]
    minus_rects = {k: pygame.Rect(480, v[0], 50, 50) for k, v in steppers.items()}
    plus_rects = {k: pygame.Rect(680, v[0], 50, 50) for k, v in steppers.items()}
    start_rect = pygame.Rect(WIDTH // 2 - 150, 610, 300, 60)

    try:
        ball_preview_src = load_image("ball_32.png")
    except (pygame.error, FileNotFoundError):
        ball_preview_src = display.icon

    while True:
        nombre_ok = len(cfg["nombre"].strip()) > 0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.key == pygame.K_RETURN:
                    if nombre_ok:
                        cfg["nombre"] = cfg["nombre"].strip()
                        return cfg
                elif event.key == pygame.K_BACKSPACE:
                    cfg["nombre"] = cfg["nombre"][:-1]
                elif event.unicode and event.unicode.isprintable() and len(cfg["nombre"]) < 30:
                    cfg["nombre"] += event.unicode
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                for i, r in enumerate(fondo_rects):
                    if r.collidepoint(pos):
                        cfg["fondo"] = i
                for k, (_, vmin, vmax, paso) in steppers.items():
                    if minus_rects[k].collidepoint(pos):
                        cfg[k] = max(vmin, cfg[k] - paso)
                    elif plus_rects[k].collidepoint(pos):
                        cfg[k] = min(vmax, cfg[k] + paso)
                if start_rect.collidepoint(pos) and nombre_ok:
                    cfg["nombre"] = cfg["nombre"].strip()
                    return cfg

        # --- Dibujo ---
        screen.fill((25, 25, 35))
        title = display.font_title.render("Catch Ball - Configuración", True, COLOR_BLANCO)
        screen.blit(title, title.get_rect(center=(WIDTH // 2, 80)))

        # Nombre
        screen.blit(font.render("Nombre del paciente", True, COLOR_BLANCO), (80, 178))
        pygame.draw.rect(screen, (235, 235, 235), name_rect, border_radius=6)
        pygame.draw.rect(screen, (40, 140, 220), name_rect, 3, border_radius=6)
        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        txt = font.render(cfg["nombre"] + cursor, True, (0, 0, 0))
        screen.blit(txt, (name_rect.x + 12, name_rect.y + 10))

        # Fondo
        screen.blit(font.render("Fondo", True, COLOR_BLANCO), (80, 263))
        for i, r in enumerate(fondo_rects):
            draw_button(display, r, FONDOS[i], selected=(cfg["fondo"] == i))

        # Steppers
        for k, (y, _, _, _) in steppers.items():
            screen.blit(font.render(etiquetas[k], True, COLOR_BLANCO), (80, y + 8))
            draw_button(display, minus_rects[k], "-")
            draw_button(display, plus_rects[k], "+")
            val = font.render(str(cfg[k]), True, COLOR_BLANCO)
            screen.blit(val, val.get_rect(center=(605, y + 25)))

        # Vista previa del tamaño de la pelotita
        t = cfg["tamano"]
        prev = pygame.transform.smoothscale(ball_preview_src, (t, t))
        screen.blit(prev, prev.get_rect(center=(900, 525)))

        # Inicio
        draw_button(display, start_rect, "Comenzar", selected=nombre_ok, enabled=nombre_ok)
        ayuda = font_small.render("Enter o clic en Comenzar (Esc para salir)", True, (170, 170, 170))
        screen.blit(ayuda, ayuda.get_rect(center=(WIDTH // 2, 695)))

        pygame.display.flip()
        display.clock.tick(30)


def preparar_fondo(modo):
    """0 = negro, 1 = imagen borrosa, 2 = imagen."""
    fondo = pygame.Surface((WIDTH, HEIGHT))
    fondo.fill((0, 0, 0))
    if modo == 0:
        return fondo
    try:
        img = load_image("TennisBack.png", alpha=False)
        img = pygame.transform.smoothscale(img, (WIDTH, HEIGHT))
        if modo == 1:
            chica = pygame.transform.smoothscale(img, (WIDTH // 24, HEIGHT // 24))
            img = pygame.transform.smoothscale(chica, (WIDTH, HEIGHT))
        return img
    except (pygame.error, FileNotFoundError) as e:
        print(f"No se pudo cargar la imagen de fondo ({e}). Se usa fondo negro.")
        return fondo
