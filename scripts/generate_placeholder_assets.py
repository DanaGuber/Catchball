"""Genera imágenes provisorias en assets/images/ para poder correr el juego.

Uso:  python scripts/generate_placeholder_assets.py

Para usar tus propias imágenes, reemplazá los archivos de assets/images/
conservando los nombres.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "assets" / "images"
OUT.mkdir(parents=True, exist_ok=True)
S = 4  # supersampling para bordes suaves


def ball():
    n = 32 * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((S, S, n - S, n - S), fill=(205, 235, 40, 255), outline=(150, 175, 20, 255), width=S)
    d.arc((-n * 0.55, S * 3, n * 0.45, n - S * 3), -60, 60, fill=(255, 255, 255, 255), width=S)
    d.arc((n * 0.55, S * 3, n * 1.55, n - S * 3), 120, 240, fill=(255, 255, 255, 255), width=S)
    img.resize((32, 32), Image.LANCZOS).save(OUT / "ball_32.png")


def hand(closed, name):
    n = 128 * S
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    skin, edge = (240, 190, 150, 255), (170, 120, 90, 255)
    c = n // 2
    if closed:
        d.rounded_rectangle((c - 38 * S, c - 28 * S, c + 38 * S, c + 40 * S), 20 * S, skin, edge, 3 * S)
        for i in range(4):
            x = c - 30 * S + i * 20 * S
            d.rounded_rectangle((x, c - 34 * S, x + 16 * S, c - 6 * S), 8 * S, skin, edge, 2 * S)
        d.rounded_rectangle((c - 52 * S, c - 4 * S, c - 28 * S, c + 22 * S), 10 * S, skin, edge, 2 * S)
    else:
        d.rounded_rectangle((c - 34 * S, c - 8 * S, c + 34 * S, c + 52 * S), 18 * S, skin, edge, 3 * S)
        for i, h in enumerate((38, 50, 54, 46)):
            x = c - 34 * S + i * 18 * S
            d.rounded_rectangle((x, c - h * S, x + 14 * S, c + 4 * S), 7 * S, skin, edge, 2 * S)
        d.rounded_rectangle((c - 58 * S, c - 6 * S, c - 28 * S, c + 18 * S), 10 * S, skin, edge, 2 * S)
    img.resize((128, 128), Image.LANCZOS).save(OUT / name)


def background():
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (60, 130, 80))
    d = ImageDraw.Draw(img)
    for y in range(h):  # degradé vertical
        t = y / h
        d.line((0, y, w, y), fill=(int(50 + 30 * t), int(120 + 30 * t), int(70 + 20 * t)))
    line = (235, 235, 235)
    d.rectangle((140, 60, w - 140, h - 60), outline=line, width=5)
    d.line((w // 2, 60, w // 2, h - 60), fill=line, width=5)
    d.line((140, h // 2, w - 140, h // 2), fill=line, width=3)
    img.filter(ImageFilter.GaussianBlur(0.6)).save(OUT / "TennisBack.png")


if __name__ == "__main__":
    ball()
    hand(False, "openHand.png")
    hand(True, "closedHand.png")
    background()
    print(f"Imágenes generadas en {OUT}")
