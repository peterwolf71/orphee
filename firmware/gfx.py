# Petites primitives de dessin sur le framebuffer de l'écran (noir = 0).
import framebuf
import math
import icons

BLACK = 0
WHITE = 1

_ACCENTS = {
    "é": "e", "è": "e", "ê": "e", "ë": "e", "à": "a", "â": "a", "ä": "a",
    "î": "i", "ï": "i", "ô": "o", "ö": "o", "ù": "u", "û": "u", "ü": "u",
    "ç": "c", "É": "E", "È": "E", "Ê": "E", "À": "A", "Ç": "C", "Ô": "O",
    "Î": "I", "Û": "U", "œ": "oe", "Œ": "OE",
}

_cb = bytearray(8)
_cf = framebuf.FrameBuffer(_cb, 8, 8, framebuf.MONO_HLSB)


def ascii_fr(s):
    """La police intégrée est en ASCII : on retire les accents."""
    return "".join(_ACCENTS.get(ch, ch) for ch in s)


def text(fb, s, x, y, scale=1, c=BLACK):
    s = ascii_fr(s)
    if scale == 1:
        fb.text(s, x, y, c)
        return
    for ch in s:
        _cf.fill(0)
        _cf.text(ch, 0, 0, 1)
        for j in range(8):
            for i in range(8):
                if _cf.pixel(i, j):
                    fb.fill_rect(x + i * scale, y + j * scale, scale, scale, c)
        x += 8 * scale


def text_width(s, scale=1):
    return len(ascii_fr(s)) * 8 * scale


def ctext(fb, s, y, scale=1, c=BLACK, width=128):
    """Texte centré horizontalement (rétrécit si trop large)."""
    while scale > 1 and text_width(s, scale) > width:
        scale -= 1
    s = ascii_fr(s)
    if text_width(s, scale) > width:
        s = s[: width // (8 * scale)]
    text(fb, s, (width - text_width(s, scale)) // 2, y, scale, c)


def icon(fb, name, x, y, scale=1, c=BLACK):
    ic = icons.get(name)
    if ic is None:
        return
    _, _, rows = ic
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "#":
                fb.fill_rect(x + i * scale, y + j * scale, scale, scale, c)


def icon_size(name, scale=1):
    ic = icons.get(name)
    if ic is None:
        return 0, 0
    return ic[0] * scale, ic[1] * scale


def fill_circle(fb, cx, cy, r, c=BLACK):
    for dy in range(-r, r + 1):
        w = int(math.sqrt(r * r - dy * dy) + 0.5)
        fb.hline(cx - w, cy + dy, 2 * w + 1, c)


def circle(fb, cx, cy, r, c=BLACK):
    x, y, err = r, 0, 1 - r
    while x >= y:
        for px, py in ((x, y), (y, x), (-y, x), (-x, y),
                       (-x, -y), (-y, -x), (y, -x), (x, -y)):
            fb.pixel(cx + px, cy + py, c)
        y += 1
        if err < 0:
            err += 2 * y + 1
        else:
            x -= 1
            err += 2 * (y - x) + 1


def thick_line(fb, x0, y0, x1, y1, t, c=BLACK):
    """Trait d'épaisseur ~ 2t+1."""
    for ox in range(-t, t + 1):
        for oy in range(-t, t + 1):
            if ox * ox + oy * oy <= t * t:
                fb.line(x0 + ox, y0 + oy, x1 + ox, y1 + oy, c)


def star(fb, x, y, size=2, c=BLACK):
    fb.hline(x - size, y, 2 * size + 1, c)
    fb.vline(x, y - size, 2 * size + 1, c)
    if size > 1:
        fb.pixel(x - 1, y - 1, c)
        fb.pixel(x + 1, y - 1, c)
        fb.pixel(x - 1, y + 1, c)
        fb.pixel(x + 1, y + 1, c)


def progress(fb, x, y, w, h, frac):
    frac = max(0.0, min(1.0, frac))
    fb.rect(x, y, w, h, BLACK)
    fb.fill_rect(x + 2, y + 2, int((w - 4) * frac), h - 4, BLACK)


def moon(fb, cx, cy, r, phase, south=False):
    """Lune dessinée selon la phase (0 = nouvelle, 0.5 = pleine)."""
    k = math.cos(2 * math.pi * phase)
    for dy in range(-r, r + 1):
        w = math.sqrt(r * r - dy * dy)
        if phase <= 0.5:
            x0, x1 = w * k, w  # croissante : éclairée à droite (hémisphère nord)
        else:
            x0, x1 = -w, -w * k
        if south:
            x0, x1 = -x1, -x0
        # contour (symétrique en x et en y pour un trait continu)
        wi = int(w + 0.5)
        fb.pixel(cx - wi, cy + dy, BLACK)
        fb.pixel(cx + wi, cy + dy, BLACK)
        fb.pixel(cx + dy, cy - wi, BLACK)
        fb.pixel(cx + dy, cy + wi, BLACK)
        # partie sombre en noir : tout sauf [x0, x1]
        for dx in range(int(-w), int(w) + 1):
            if not (x0 <= dx <= x1):
                fb.pixel(cx + dx, cy + dy, BLACK)
