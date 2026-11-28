"""Banner de portada de PULSO a la IA (diseño "Corporativo moderno").

Genera un PNG de 2000x640 px (≈16.6 x 5.3 cm a 300 dpi) con:
  - Fondo azul EMPRENDEDORES.LTD (#003366) y franjas diagonales celestes + línea dorada
  - Título, bajada, marca y fecha a la izquierda
  - "EDICIÓN" + número grande a la derecha y, debajo, el tema de la semana

Uso desde el publisher:  make_banner(edition, date_str, tema, out_path)
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 2000, 640
SS = 2  # supersampling para bordes suaves

SUBTITULO = ("Inteligencia Artificial para ejecutivos de todos "
             "los sectores de la economía en Latinoamérica")

NAVY = (0x00, 0x33, 0x66)
GOLD = (0xF2, 0xB7, 0x05)
WHITE = (255, 255, 255)
SUB_COLOR = (0xCC, 0xE5, 0xFF)

_FONT_CANDIDATES = [
    ("/System/Library/Fonts/Avenir Next.ttc", {"heavy": 8, "bold": 0, "demi": 2, "medium": 5}),
    ("/System/Library/Fonts/HelveticaNeue.ttc", {"heavy": 1, "bold": 1, "demi": 1, "medium": 0}),
]


def _font(weight, size):
    for path, idx in _FONT_CANDIDATES:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size * SS, index=idx[weight])
            except OSError:
                continue
    return ImageFont.load_default(size * SS)


def _wrap(draw, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _fit_tema(draw, tema, maxw, maxh, max_lines=3):
    """Tamaño de letra más grande con el que el tema cabe en el recuadro (maxw x maxh)."""
    for size in (76, 72, 68, 64, 60, 56, 52, 48, 44, 40):
        f = _font("heavy", size)
        lines = _wrap(draw, tema, f, maxw)
        if len(lines) <= max_lines and len(lines) * size * 1.1 * SS <= maxh:
            return f, size, lines
    f = _font("heavy", 40)
    lines = _wrap(draw, tema, f, maxw)[:max_lines]
    lines[-1] = lines[-1].rstrip(".,;: ") + "…"
    return f, 40, lines


# Colores del bloque del tema (mitad inferior del panel derecho)
TEMA_ESTILOS = {
    "dorado":  {"fondo": (0xF2, 0xB7, 0x05), "texto": NAVY},
    "naranja": {"fondo": (0xFF, 0x7A, 0x00), "texto": NAVY},
}
TEMA_ESTILO = "naranja"


def make_banner(edition, date_str, tema, out_path, estilo=None):
    w, h = W * SS, H * SS
    s = lambda v: int(v * SS)  # noqa: E731
    img = Image.new("RGB", (w, h), NAVY)
    d = ImageDraw.Draw(img)
    est = TEMA_ESTILOS[estilo or TEMA_ESTILO]
    tema = (tema or "").strip()

    # Diagonal: arriba en x=TOP, abajo en x=BOT (más a la izquierda = panel derecho más ancho)
    TOP, BOT = 1150, 960
    x_at = lambda y, off=0: s(BOT + off + (TOP - BOT) * (1 - y / H))  # noqa: E731
    d.polygon([(s(BOT), h), (s(TOP), 0), (s(TOP + 20), 0), (s(BOT + 20), h)], fill=GOLD)
    for i, col in enumerate([(0x00, 0x70, 0xC0), (0x00, 0xA3, 0xE0), (0x33, 0xC1, 0xF0)]):
        off = 20 + i * 45
        d.polygon([(s(BOT + off), h), (s(TOP + off), 0), (w + s(400), 0), (w + s(150), h)], fill=col)

    # Mitad inferior del panel derecho: bloque de color para el tema
    SPLIT = 309  # mitad del alto útil (640 - franja dorada 22) / 2
    if tema:
        d.polygon([(x_at(SPLIT, 20), s(SPLIT)), (w, s(SPLIT)), (w, h), (x_at(H, 20), h)], fill=est["fondo"])
    d.rectangle((0, h - s(22), w, h), fill=GOLD)

    # Bloque izquierdo
    x0 = s(90)
    d.text((x0, s(60)), "PULSO a la IA", font=_font("heavy", 118), fill=WHITE)
    fsub = _font("medium", 30)
    for i, ln in enumerate(_wrap(d, SUBTITULO, fsub, s(880))):
        d.text((x0 + s(4), s(230 + i * 42)), ln, font=fsub, fill=SUB_COLOR)
    d.text((x0 + s(4), s(380)), "EMPRENDEDORES.LTD", font=_font("bold", 30), fill=GOLD)
    d.text((x0 + s(4), s(425)), date_str, font=_font("medium", 28), fill=WHITE)

    if tema:
        # Mitad superior: EDICIÓN + número grande
        cx = s(1600)
        flab, fnum = _font("bold", 40), _font("heavy", 230)
        lab, num = "EDICIÓN ", str(edition)
        tw = d.textlength(lab, font=flab) + d.textlength(num, font=fnum)
        xl = cx - tw / 2
        base = s(268)
        d.text((xl, base), lab, font=flab, fill=NAVY, anchor="ls")
        d.text((xl + d.textlength(lab, font=flab), base), num, font=fnum, fill=NAVY, anchor="ls")
        # Mitad inferior: tema
        top, bottom = s(SPLIT + 22), s(618 - 22)
        left = x_at(SPLIT, 20) + s(40)
        right = w - s(50)
        tcx = (left + right) // 2
        ftema, size, lines = _fit_tema(d, tema, right - left, bottom - top)
        lh = s(size * 1.1)
        y = top + ((bottom - top) - lh * len(lines)) // 2
        for ln in lines:
            d.text((tcx, y), ln, font=ftema, fill=est["texto"], anchor="ma")
            y += lh
    else:
        cx = s(1640)
        d.text((cx, s(95)), "EDICIÓN", font=_font("bold", 34), fill=NAVY, anchor="mm")
        d.text((cx, s(300)), str(edition), font=_font("heavy", 300), fill=NAVY, anchor="mm")

    img = img.resize((W, H), Image.LANCZOS)
    img.save(out_path, dpi=(300, 300))
    return out_path


if __name__ == "__main__":
    import sys
    make_banner(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "", sys.argv[4] if len(sys.argv) > 4 else "banner.png")
