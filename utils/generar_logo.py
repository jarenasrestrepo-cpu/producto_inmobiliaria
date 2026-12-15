"""Generador del logotipo institucional en assets/logo_empresa.png."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from config import ASSETS_DIR, LOGO_PATH


def asegurar_logo(ruta: Path = LOGO_PATH) -> Path:
    """Crea el logotipo PNG de Propiedades Ideales S.A. si aún no existe."""
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    if ruta.exists():
        return ruta

    size = 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Fondo redondeado azul marino
    navy = (27, 54, 93, 255)
    accent = (46, 134, 171, 255)
    gold = (212, 175, 55, 255)
    white = (255, 255, 255, 255)

    draw.rounded_rectangle([8, 8, size - 8, size - 8], radius=36, fill=navy)
    draw.rounded_rectangle(
        [16, 16, size - 16, size - 16], radius=30, outline=gold, width=4
    )

    # Silueta de edificio / casa estilizada
    # Techo principal
    draw.polygon([(48, 122), (128, 52), (208, 122)], fill=accent)
    draw.polygon([(64, 122), (128, 66), (192, 122)], fill=white)

    # Cuerpo de casa y torre trasera
    draw.rectangle([144, 72, 184, 186], fill=accent)
    draw.rectangle([72, 120, 164, 186], fill=white)

    # Ventanas y puerta
    draw.rectangle([86, 134, 108, 156], fill=accent)
    draw.rectangle([124, 136, 148, 186], fill=navy)
    draw.ellipse([140, 158, 146, 164], fill=gold)

    # Línea base dorada
    draw.rectangle([52, 186, 204, 194], fill=gold)

    # Iniciales PI
    try:
        font = ImageFont.truetype("arialbd.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    draw.text((88, 202), "IDEALES", fill=white, font=font)

    img.save(ruta, format="PNG")
    return ruta


if __name__ == "__main__":
    print(asegurar_logo())
