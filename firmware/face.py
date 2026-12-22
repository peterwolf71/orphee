# Horloge ronde 24 h (sans chiffres) et mascotte.
# Horloge : midi en haut, minuit en bas ; nuit = zone noire étoilée avec la
# lune, jour = zone blanche avec le soleil, sieste = zone hachurée,
# bientôt dodo = zone grisée juste avant la nuit, bientôt réveil = zone
# grisée à la fin de la nuit.
import math
import gfx
from gfx import BLACK, WHITE

TWO_PI = 2 * math.pi


def _angle(minutes):
    """Angle (radians, sens horaire depuis le haut) ; midi en haut."""
    return ((minutes - 720) % 1440) / 1440 * TWO_PI


def _pt(cx, cy, a, r):
    return cx + int(r * math.sin(a) + 0.5), cy - int(r * math.cos(a) + 0.5)


def _in_arc(m, start, end):
    m %= 1440
    start %= 1440
    end %= 1440
    if start <= end:
        return start <= m < end
    return m >= start or m < end


def _arc_mid(start, end):
    span = (end - start) % 1440
    return (start + span // 2) % 1440, span


def dial(fb, cx, cy, r, now, night, siesta=None, dusk=0, dawn=0):
    bed, wake = night
    rin = r - 3
    # remplissage des zones (pixel par pixel)
    for dy in range(-rin, rin + 1):
        w = int(math.sqrt(rin * rin - dy * dy))
        for dx in range(-w, w + 1):
            m = (math.atan2(dx, -dy) / TWO_PI * 1440 + 720) % 1440
            if dawn and _in_arc(m, wake - dawn, wake):
                if (dx + dy) % 2 == 0:  # gris : bientôt le réveil
                    fb.pixel(cx + dx, cy + dy, BLACK)
            elif _in_arc(m, bed, wake):
                fb.pixel(cx + dx, cy + dy, BLACK)
            elif dusk and _in_arc(m, bed - dusk, bed) and (dx + dy) % 2 == 0:
                fb.pixel(cx + dx, cy + dy, BLACK)  # gris (damier) : bientôt dodo
            elif siesta and _in_arc(m, siesta[0], siesta[1]) and (dx + dy) % 4 == 0:
                fb.pixel(cx + dx, cy + dy, BLACK)
    # contour épais
    for k in range(3):
        gfx.circle(fb, cx, cy, r - k)
    # repères des heures importantes : petits traits sur le bord
    marks = [bed, wake] + (list(siesta) if siesta else [])
    for m in marks:
        a = _angle(m)
        x0, y0 = _pt(cx, cy, a, r - 10)
        x1, y1 = _pt(cx, cy, a, r)
        gfx.thick_line(fb, x0, y0, x1, y1, 1)
    # lune et étoiles dans la nuit
    mid, span = _arc_mid(bed, wake)
    mx, my = _pt(cx, cy, _angle(mid), r * 0.55)
    gfx.icon(fb, "moon", mx - 8, my - 8, 1, WHITE)
    for i, frac in enumerate((0.15, 0.32, 0.68, 0.85)):
        a = _angle(bed + span * frac)
        sx, sy = _pt(cx, cy, a, r * (0.78 if i % 2 else 0.5))
        gfx.star(fb, sx, sy, 2, WHITE)
    # soleil au milieu de la journée
    dmid, _ = _arc_mid(wake, bed)
    sx, sy = _pt(cx, cy, _angle(dmid), r * 0.55)
    gfx.icon(fb, "sun", sx - 8, sy - 8)
    # aiguille unique (contour noir, cœur blanc : visible sur le jour et la nuit)
    a = _angle(now)
    hx, hy = _pt(cx, cy, a, r - 12)
    gfx.thick_line(fb, cx, cy, hx, hy, 3, BLACK)
    gfx.thick_line(fb, cx, cy, hx, hy, 1, WHITE)
    gfx.fill_circle(fb, hx, hy, 5, BLACK)
    gfx.fill_circle(fb, hx, hy, 3, WHITE)
    gfx.fill_circle(fb, cx, cy, 6, BLACK)
    gfx.fill_circle(fb, cx, cy, 3, WHITE)


def _closed_eye(fb, x, y):
    for dx in range(-5, 6):
        yy = y + (25 - dx * dx) // 10  # arc vers le bas (paupière fermée)
        fb.fill_rect(x + dx, yy, 1, 2, BLACK)


def _open_eye(fb, x, y, big=False):
    gfx.fill_circle(fb, x, y, 6 if big else 5, BLACK)
    fb.fill_rect(x + 1, y - 3, 2, 2, WHITE)


def _smile(fb, x, y, w=8):
    for dx in range(-w, w + 1):
        yy = y + (w * w - dx * dx) // (2 * w)
        fb.fill_rect(x + dx, yy, 1, 2, BLACK)


def mascot(fb, x, y, mood, party=False):
    """mood : 'sleep', 'tired', 'happy', 'joy', 'wink'."""
    r = 26
    # oreilles
    gfx.fill_circle(fb, x - 17, y - 18, 8)
    gfx.fill_circle(fb, x + 17, y - 18, 8)
    gfx.fill_circle(fb, x - 17, y - 18, 4, WHITE)
    gfx.fill_circle(fb, x + 17, y - 18, 4, WHITE)
    # tête
    gfx.fill_circle(fb, x, y, r)
    gfx.fill_circle(fb, x, y, r - 3, WHITE)
    ex, ey = 9, y - 4
    if mood == "sleep":
        _closed_eye(fb, x - ex, ey)
        _closed_eye(fb, x + ex, ey)
        gfx.circle(fb, x, y + 12, 3)  # petite bouche ronde
    elif mood == "tired":
        for sx in (x - ex, x + ex):
            gfx.fill_circle(fb, sx, ey + 1, 4)
            fb.fill_rect(sx - 5, ey - 5, 11, 5, WHITE)  # paupière mi-close
            fb.hline(sx - 5, ey, 11, BLACK)
        gfx.fill_circle(fb, x, y + 13, 5)  # bâillement
    elif mood == "wink":
        _closed_eye(fb, x - ex, ey)
        _open_eye(fb, x + ex, ey)
        _smile(fb, x, y + 8)
    else:
        big = mood == "joy"
        _open_eye(fb, x - ex, ey, big)
        _open_eye(fb, x + ex, ey, big)
        if big:
            # grande bouche ouverte
            for dx in range(-9, 10):
                h = (81 - dx * dx) // 9
                fb.vline(x + dx, y + 7, h + 1, BLACK)
        else:
            _smile(fb, x, y + 8)
    # joues
    for cx in (x - 17, x + 17):
        gfx.star(fb, cx, y + 7, 1)
    if party:
        # chapeau de fête
        for k in range(18):
            w = k * 10 // 18
            fb.hline(x - w, y - 44 + k, 2 * w + 1, BLACK)
        gfx.fill_circle(fb, x, y - 46, 3)


def _heart(fb, x, y, c=BLACK):
    """Petit cœur centré en (x, y), ~13 px de large."""
    gfx.fill_circle(fb, x - 3, y - 2, 3, c)
    gfx.fill_circle(fb, x + 3, y - 2, 3, c)
    for k in range(7):
        fb.hline(x - 6 + k, y - 1 + k, 13 - 2 * k, c)


def sleep_scene(fb, top=110):
    """Scène de dodo : l'ourson dans son lit, bonnet de nuit, couverture à
    pois, et une bulle de rêve (cœur) ; ni chiffres ni Zzz.
    Occupe de top+16 à top+136 (250 px d'écran : top <= 112)."""
    # étoiles dans le ciel
    for x, y in ((14, 30), (60, 20), (118, 34), (10, 62)):
        gfx.star(fb, x, top + y, 2)
    # bulle de rêve : petites bulles puis grosse bulle avec un cœur
    gfx.fill_circle(fb, 60, top + 98, 2)
    gfx.fill_circle(fb, 68, top + 88, 4)
    gfx.fill_circle(fb, 80, top + 74, 6)
    gfx.fill_circle(fb, 96, top + 46, 23)
    gfx.fill_circle(fb, 96, top + 46, 20, WHITE)
    _heart(fb, 96, top + 46)
    # lit : tête de lit, pied de lit, cadre, pieds
    fb.fill_rect(6, top + 84, 6, 50, BLACK)
    gfx.fill_circle(fb, 9, top + 84, 5)
    fb.fill_rect(116, top + 104, 6, 30, BLACK)
    gfx.fill_circle(fb, 119, top + 104, 4)
    fb.fill_rect(6, top + 118, 116, 6, BLACK)
    fb.fill_rect(10, top + 124, 4, 10, BLACK)
    fb.fill_rect(114, top + 124, 4, 10, BLACK)
    # oreiller
    fb.fill_rect(14, top + 102, 42, 16, BLACK)
    fb.fill_rect(16, top + 104, 38, 12, WHITE)
    # tête de l'ourson (couchée sur l'oreiller)
    hx, hy, r = 35, top + 88, 21
    gfx.fill_circle(fb, hx - 15, hy - 14, 8)
    gfx.fill_circle(fb, hx + 15, hy - 14, 8)
    gfx.fill_circle(fb, hx - 15, hy - 14, 4, WHITE)
    gfx.fill_circle(fb, hx + 15, hy - 14, 4, WHITE)
    gfx.fill_circle(fb, hx, hy, r)
    gfx.fill_circle(fb, hx, hy, r - 3, WHITE)
    for ex in (-8, 8):  # yeux fermés (arcs)
        for dx in range(-4, 5):
            fb.fill_rect(hx + ex + dx, hy - 1 + (16 - dx * dx) // 8, 1, 2, BLACK)
    gfx.fill_circle(fb, hx, hy + 4, 2)  # petit nez
    for dx in range(-4, 5):  # sourire paisible
        fb.fill_rect(hx + dx, hy + 8 + (16 - dx * dx) // 8, 1, 2, BLACK)
    for cx in (hx - 14, hx + 14):  # joues
        gfx.star(fb, cx, hy + 6, 1)
    # bonnet de nuit : pointe posée sur le front, bande, pompon
    for k in range(22):
        w = 34 - k * 3 // 2
        fb.hline(hx - 17 + k // 2, hy - 13 - k, w, BLACK)
    fb.fill_rect(hx - 19, hy - 15, 38, 6, BLACK)
    gfx.fill_circle(fb, hx - 5, hy - 37, 4)
    # couverture à pois : remonte jusqu'au menton
    bx0, bx1, by0, by1 = 42, 114, top + 98, top + 118
    fb.fill_rect(bx0, by0, bx1 - bx0 + 1, by1 - by0 + 1, WHITE)
    fb.hline(bx0 + 3, by0, bx1 - bx0 - 3, BLACK)
    fb.hline(bx0 + 1, by0 + 1, 2, BLACK)
    fb.vline(bx0, by0 + 2, by1 - by0 - 1, BLACK)
    fb.hline(bx0, by1, bx1 - bx0 + 1, BLACK)
    fb.vline(bx1, by0, by1 - by0 + 1, BLACK)
    for j, y in enumerate(range(by0 + 5, by1 - 2, 7)):
        for x in range(bx0 + 7 + (j % 2) * 6, bx1 - 3, 12):
            gfx.fill_circle(fb, x, y, 2)
