# -*- coding: utf-8 -*-
"""Modo historia (H2): aspecto del personaje propio.

- LOOK: las opciones del creador (cuerpo, cara, pelo, barba, marcas, voz).
- draw_hero: el personaje en el juego (vista 3/4, usa gfx34.draw_humanoid con su pelo, piel y ropa del origen).
- draw_portrait: retrato frontal grande para el creador y el inventario.
Todo dibujado por código.
"""
import math
import random
import pygame
import gfx34
from gfx import shade, mix
import personaje as pj
import armaduras

# ------------------------------------------------------------------ opciones
SKINS = [(255, 224, 196), (241, 204, 170), (232, 190, 150), (214, 168, 128), (198, 150, 110), (176, 128, 92), (150, 104, 72),
         (124, 84, 58), (98, 66, 46), (76, 52, 38), (200, 205, 210), (170, 190, 160)]
HAIR_COLS = [(28, 24, 22), (60, 40, 28), (96, 64, 40), (140, 100, 60), (214, 180, 110), (160, 70, 30), (190, 100, 50), (130, 128, 128),
             (226, 224, 220), (60, 80, 160), (60, 130, 80), (110, 60, 150), (210, 110, 160), (90, 90, 96)]
EYE_COLS = [(70, 46, 30), (110, 74, 40), (60, 110, 60), (60, 100, 160), (120, 150, 170), (90, 90, 96), (150, 110, 40), (160, 40, 40),
            (140, 80, 200), (230, 200, 90)]
PAINT_COLS = [(160, 30, 30), (30, 30, 34), (40, 90, 170), (230, 230, 230), (200, 150, 40), (50, 120, 70), (120, 50, 140), (210, 90, 30)]

# peinados: nombre, casquete (0 nada, 1 fino, 2 normal, 3 volumen), flequillo, largo (0..4), extra
HAIRS = [
    ('Calvo', 0, '', 0, ''), ('Rapado', 1, '', 0, ''), ('Corto', 2, '', 0, ''), ('Despeinado', 2, 'spiky', 0, ''),
    ('Raya al lado', 2, 'side', 0, ''), ('Flequillo', 2, 'full', 1, ''), ('Media melena', 2, 'side', 2, ''), ('Melena', 2, '', 3, ''),
    ('Coleta', 2, '', 0, 'tail'), ('Moño', 2, '', 0, 'bun'), ('Trenza', 2, '', 0, 'braid'), ('Dos trenzas', 2, 'full', 0, 'braids2'),
    ('Cresta', 0, '', 0, 'mohawk'), ('Rizos', 3, 'curly', 1, ''), ('Afro', 3, '', 0, 'afro'), ('Ondulado largo', 2, 'side', 4, 'wavy'),
    ('Puntas', 2, 'spiky', 0, 'spikes'), ('Coleta alta', 2, '', 0, 'high_tail'), ('Lateral rapado', 2, 'side', 0, 'shaved'),
    ('Tupé', 2, 'pomp', 0, ''), ('Cola de lobo', 2, 'spiky', 2, 'mullet'), ('Melena salvaje', 3, 'spiky', 3, 'wild'),
]
BEARDS = ['Sin barba', 'Sombra', 'Perilla', 'Bigote', 'Barba corta', 'Barba larga', 'Patillas', 'Barba trenzada', 'Chivo y bigote']
FACES = ['Ovalada', 'Redonda', 'Cuadrada', 'Alargada', 'Afilada']
BROWS = ['Finas', 'Normales', 'Pobladas', 'Arqueadas', 'Fruncidas']
NOSES = ['Recta', 'Chata', 'Aguileña', 'Ancha', 'Respingona']
MOUTHS = ['Normal', 'Fina', 'Gruesa', 'Seria', 'Media sonrisa']
SCARS = ['Ninguna', 'Mejilla', 'Ojo', 'Cruz', 'Labio', 'Frente']
PAINTS = ['Ninguna', 'Franjas de guerra', 'Antifaz', 'Runas', 'Lágrimas', 'Media cara']
BUILDS = ['Delgada', 'Normal', 'Fornida']
HEIGHTS = ['Muy baja', 'Baja', 'Media', 'Alta', 'Muy alta']
VOICES = ['Grave', 'Media', 'Aguda', 'Ronca', 'Suave', 'Silenciosa']

# (clave, etiqueta, opciones, pestaña); las opciones son nombres o una paleta de colores
LOOK = [
    ('build', 'Complexión', BUILDS, 'Cuerpo'), ('height', 'Altura', HEIGHTS, 'Cuerpo'), ('skin', 'Piel', SKINS, 'Cuerpo'),
    ('voice', 'Voz', VOICES, 'Cuerpo'),
    ('face', 'Forma de la cara', FACES, 'Cara'), ('eyes', 'Color de ojos', EYE_COLS, 'Cara'), ('brows', 'Cejas', BROWS, 'Cara'),
    ('nose', 'Nariz', NOSES, 'Cara'), ('mouth', 'Boca', MOUTHS, 'Cara'),
    ('hair', 'Peinado', [h[0] for h in HAIRS], 'Pelo'), ('hcol', 'Color del pelo', HAIR_COLS, 'Pelo'),
    ('beard', 'Barba', BEARDS, 'Pelo'), ('bcol', 'Color de la barba', HAIR_COLS, 'Pelo'),
    ('scar', 'Cicatriz', SCARS, 'Marcas'), ('paint', 'Pintura', PAINTS, 'Marcas'), ('pcol', 'Color de la pintura', PAINT_COLS, 'Marcas'),
]
LOOK_BY_KEY = {k: (lab, opts, tab) for k, lab, opts, tab in LOOK}
DEFAULT_LOOK = dict(build=1, height=2, skin=2, voice=1, face=0, eyes=1, brows=1, nose=0, mouth=0, hair=4, hcol=1, beard=0, bcol=1,
                    scar=0, paint=0, pcol=0)


def get(look, k):
    """Valor válido de la opción k (índice)."""
    n = len(LOOK_BY_KEY[k][1])
    try:
        return int(look.get(k, DEFAULT_LOOK[k])) % n
    except (TypeError, ValueError):
        return DEFAULT_LOOK[k]


def random_look(rnd=None):
    rnd = rnd or random.Random()
    lk = {k: rnd.randrange(len(opts)) for k, lab, opts, tab in LOOK}
    lk['bcol'] = lk['hcol'] if rnd.random() < 0.8 else lk['bcol']
    lk['scar'] = lk['scar'] if rnd.random() < 0.35 else 0
    lk['paint'] = lk['paint'] if rnd.random() < 0.3 else 0
    lk['beard'] = lk['beard'] if rnd.random() < 0.6 else 0
    return lk


# ------------------------------------------------------------------ ropa por origen
ORIGIN_STYLE = {
    'caballero': dict(cape=(40, 62, 120), pauldron=True, shield=True),
    'mercenario': dict(cape=(90, 64, 40), fur=True),
    'hechicero': dict(cape=(40, 40, 90), robe=True, sash=(200, 180, 240)),
    'explorador': dict(cape=(50, 80, 46), quiver=True, scarf=(120, 90, 50)),
    'clerigo': dict(cape=(220, 214, 190), robe=True, sash=(170, 120, 60)),
    'ladron': dict(cape=None, scarf=(140, 40, 40)),
    'desdichado': dict(cape=None),
}


def _style(look, origin, arm=None):
    st = dict(ORIGIN_STYLE.get(origin, {}))
    st['skin'] = SKINS[get(look, 'skin')]
    st['eyes'] = EYE_COLS[get(look, 'eyes')]
    st['head'] = HAIR_COLS[get(look, 'hcol')]
    st['bw'] = (0.86, 1.0, 1.16)[get(look, 'build')]
    st['hair_fn'] = lambda *a: _hair_small(look, *a)
    st['cols'] = armaduras.style(arm, st) if arm else None
    return st


def hero_scale(look):
    return (0.9, 0.95, 1.0, 1.05, 1.1)[get(look, 'height')]


def draw_hero(s, x, y, face, look, origin, t, scale=1.0, wpn=None, wang=None, moving=True, glowc=None, fl=False, alpha=255, arm=None):
    """Personaje de la historia de pie, con los pies en (x, y). arm = {hueco: conjunto} de la armadura puesta."""
    o = pj.ORIGINS.get(origin, pj.ORIGINS['caballero'])
    st = _style(look, origin, arm)
    col, col2 = st.pop('cols') or (o['col'], o['col2'])
    k = scale * hero_scale(look)
    gfx34.draw_humanoid(s, x, y, face, col, col2, '_heroe', t, k, wpn, wang, fl, moving, glowc,
                        styles={'_heroe': st}, extra=lambda *a: _face_small(look, *a))


# ------------------------------------------------------------------ pelo y cara en pequeño (en el juego)
def _hair_small(look, s, x, hy, dx, dy, back, ex, hr, k, C):
    name, cap, fringe, length, extra = HAIRS[get(look, 'hair')]
    col = HAIR_COLS[get(look, 'hcol')]
    dk = shade(col, 0.75)
    side = -1 if dx > 0 else 1
    # lo largo cuelga a los lados (de frente) o tapa la espalda (de espaldas)
    if length:
        ly = hy + hr * (0.3, 0.9, 1.7, 2.4)[length - 1]
        if back:
            pygame.draw.rect(s, C(dk), (x - hr * 0.95, hy - hr * 0.2, hr * 1.9, ly - hy + hr * 0.2), border_radius=int(3 * k))
        else:
            for sd in (-1, 1):
                if abs(dx) > 0.7 and sd == (1 if dx > 0 else -1):
                    continue
                pygame.draw.rect(s, C(dk), (x + sd * hr * 0.8 - 2 * k, hy - hr * 0.3, 4 * k, ly - hy + hr * 0.3), border_radius=int(2 * k))
    if extra == 'afro':
        pygame.draw.circle(s, C(dk), (x, hy - 2 * k), hr * 1.45)
        pygame.draw.circle(s, C(col), (x - 1 * k, hy - 3 * k), hr * 1.3)
        if not back:
            gfx_face_window(s, x, hy, dx, hr, k, C, look)
        return
    if extra in ('tail', 'high_tail', 'braid', 'mullet') and (back or abs(dx) > 0.3):
        bx = x - dx * hr * 0.9
        top = hy - (hr * 0.7 if extra == 'high_tail' else 0)
        L = hr * (1.6 if extra != 'braid' else 2.2)
        if extra == 'braid':
            for i in range(5):
                pygame.draw.circle(s, C(col if i % 2 else dk), (bx, top + i * L / 5), max(1, int(2.2 * k)))
        else:
            pygame.draw.polygon(s, C(dk), [(bx - 2 * k, top), (bx + 2 * k, top), (bx - dx * 3 * k + 1 * k, top + L), (bx - dx * 3 * k - 1 * k, top + L)])
    if extra == 'braids2':
        for sd in (-1, 1):
            for i in range(4):
                pygame.draw.circle(s, C(col if i % 2 else dk), (x + sd * hr * 0.85, hy + i * 3 * k), max(1, int(1.8 * k)))
    if extra == 'bun':
        pygame.draw.circle(s, C(dk), (x - dx * 3 * k, hy - hr * 0.95), hr * 0.45)
    if cap:
        if back:
            pygame.draw.circle(s, C(col), (x, hy - 0.5 * k), hr + (cap - 2) * 1 * k)
        else:
            h = hr * (0.8, 1.1, 1.25)[cap - 1]
            pygame.draw.ellipse(s, C(col), (x - hr - (cap - 2) * k, hy - hr - 1 * k - (cap - 2) * k, hr * 2 + (cap - 2) * 2 * k, h))
            if extra == 'shaved':
                pygame.draw.ellipse(s, C(shade(col, 0.6)), (x + side * hr * 0.2 - hr * 0.5, hy - hr * 0.6, hr, hr * 0.5))
            if fringe == 'full':
                pygame.draw.rect(s, C(col), (ex - hr * 0.8, hy - hr * 0.75, hr * 1.6, hr * 0.5))
            elif fringe == 'side':
                pygame.draw.polygon(s, C(col), [(ex - hr * 0.8, hy - hr * 0.7), (ex + hr * 0.7, hy - hr * 0.8), (ex + side * hr * 0.6, hy - hr * 0.2)])
            elif fringe == 'pomp':
                pygame.draw.ellipse(s, C(col), (ex - hr * 0.6, hy - hr * 1.25, hr * 1.2, hr * 0.7))
            elif fringe == 'curly':
                for i in range(-2, 3):
                    pygame.draw.circle(s, C(col), (x + i * hr * 0.42, hy - hr * 0.75 + abs(i) * 1.2 * k), max(1, int(2.4 * k)))
    if fringe == 'spiky' or extra in ('spikes', 'wild'):
        n = 5 if extra != 'wild' else 7
        for i in range(n):
            a = math.pi * (1.1 + 0.8 * i / (n - 1))
            bx_, by_ = x + math.cos(a) * hr * 0.9, hy + math.sin(a) * hr * 0.9 - 1 * k
            tx, ty = x + math.cos(a) * hr * 1.45, hy + math.sin(a) * hr * 1.45 - 2 * k
            pygame.draw.polygon(s, C(col), [(bx_ - 2 * k, by_), (bx_ + 2 * k, by_), (tx, ty)])
    if extra == 'mohawk':
        pygame.draw.polygon(s, C(col), [(x - 2 * k, hy - hr * 0.6), (x + 2 * k, hy - hr * 0.6), (x + 1.5 * k, hy - hr * 1.6), (x - 1.5 * k, hy - hr * 1.6)])


def gfx_face_window(s, x, hy, dx, hr, k, C, look):
    sk = SKINS[get(look, 'skin')]
    ex = x + dx * 3.2 * k
    pygame.draw.circle(s, C(sk), (ex, hy + 0.5 * k), hr * 0.78)
    sp = 2.6 * k * (1 - 0.6 * abs(dx))
    for sd in (-1, 1):
        pygame.draw.circle(s, C((30, 22, 20)), (ex + sd * sp, hy), max(1, int(1.2 * k)))


def _face_small(look, s, x, y, hy, shy, dx, dy, k, C):
    """Barba y pintura (de frente o de lado) sobre la cabeza ya dibujada."""
    if dy < -0.25:
        return
    adx = abs(dx)
    ex = x + dx * 3.2 * k
    hr = 7 * k
    b = get(look, 'beard')
    bc = HAIR_COLS[get(look, 'bcol')]
    if b in (4, 5, 7):
        L = hr * (0.55 if b == 4 else 1.25)
        pygame.draw.polygon(s, C(bc), [(ex - hr * 0.75 * (1 - 0.4 * adx), hy + hr * 0.15), (ex + hr * 0.75 * (1 - 0.4 * adx), hy + hr * 0.15),
                                       (ex + hr * 0.35, hy + hr * 0.6 + L * 0.5), (ex, hy + hr * 0.6 + L), (ex - hr * 0.35, hy + hr * 0.6 + L * 0.5)])
    elif b in (2, 8):
        pygame.draw.polygon(s, C(bc), [(ex - 2 * k, hy + hr * 0.55), (ex + 2 * k, hy + hr * 0.55), (ex, hy + hr * 1.15)])
    elif b == 1:
        pygame.draw.arc(s, C(shade(bc, 1.2)), (ex - hr * 0.7, hy - hr * 0.3, hr * 1.4, hr * 1.1), math.pi * 1.15, math.pi * 1.85, max(1, int(1.5 * k)))
    elif b == 6:
        for sd in (-1, 1):
            pygame.draw.line(s, C(bc), (ex + sd * hr * 0.75, hy - hr * 0.1), (ex + sd * hr * 0.65, hy + hr * 0.5), max(1, int(1.6 * k)))
    if b in (3, 8):
        pygame.draw.line(s, C(bc), (ex - 2.2 * k, hy + hr * 0.38), (ex + 2.2 * k, hy + hr * 0.38), max(1, int(1.4 * k)))
    pt = get(look, 'paint')
    if pt:
        pc = PAINT_COLS[get(look, 'pcol')]
        sp = 2.6 * k * (1 - 0.6 * adx)
        if pt in (1, 5):
            for sd in ((-1, 1) if pt == 1 else (-1,)):
                pygame.draw.line(s, C(pc), (ex + sd * sp - 1.5 * k, hy + 1.5 * k), (ex + sd * sp + 1.5 * k, hy + 2.2 * k), max(1, int(1.2 * k)))
        elif pt == 2:
            pygame.draw.line(s, C(pc), (ex - sp - 2 * k, hy - 0.3 * k), (ex + sp + 2 * k, hy - 0.3 * k), max(1, int(1.4 * k)))


# ------------------------------------------------------------------ retrato frontal grande
def _face_poly(cx, cy, u, ftype, build):
    a, b, n, chin = [(28, 37, 2.0, 0.25), (31, 34, 2.0, 0.1), (30, 36, 3.2, 0.15), (26, 41, 2.2, 0.25), (27, 38, 2.0, 0.5)][ftype]
    a *= (0.95, 1.0, 1.06)[build]
    pts = []
    for i in range(48):
        th = i / 48 * math.tau
        c, s_ = math.cos(th), math.sin(th)
        x = a * math.copysign(abs(c) ** (2 / n), c)
        y = b * math.copysign(abs(s_) ** (2 / n), s_)
        if s_ > 0:
            x *= 1 - chin * s_ ** 3
        pts.append((cx + x * u, cy + y * u))
    return pts


def draw_portrait(s, rect, look, origin='caballero', t=0.0, bg=True):
    """Busto de frente con todo el detalle de la cara. rect: zona donde dibujar."""
    rect = pygame.Rect(rect)
    u = rect.w / 100
    cx, cy = rect.centerx, rect.y + rect.h * 0.43
    o = pj.ORIGINS.get(origin, pj.ORIGINS['caballero'])
    sk = SKINS[get(look, 'skin')]
    hc = HAIR_COLS[get(look, 'hcol')]
    hdk = shade(hc, 0.7)
    bc = HAIR_COLS[get(look, 'bcol')]
    build = get(look, 'build')
    name, cap, fringe, length, extra = HAIRS[get(look, 'hair')]
    old_clip = s.get_clip()
    s.set_clip(rect)
    if bg:
        for i in range(12):
            c = mix((30, 24, 34), (70, 56, 60), i / 11)
            pygame.draw.rect(s, c, (rect.x, rect.y + rect.h * i / 12, rect.w, rect.h / 12 + 1))
        pygame.draw.circle(s, (90, 74, 70), (cx, cy - 4 * u), 46 * u, 0)
        pygame.draw.circle(s, (60, 48, 52), (cx, cy - 4 * u), 46 * u, max(1, int(u)))
    # pelo de detrás (largo, afro, trenzas)
    if extra == 'afro':
        pygame.draw.circle(s, hdk, (cx, cy - 10 * u), 50 * u)
        pygame.draw.circle(s, hc, (cx - 2 * u, cy - 12 * u), 46 * u)
    if length >= 2:
        L = (0, 0, 30, 52, 70)[length]
        w_ = 36 if extra != 'wild' else 44
        pts = [(cx - w_ * u, cy - 14 * u), (cx + w_ * u, cy - 14 * u), (cx + (w_ + 4) * u, cy + L * u), (cx - (w_ + 4) * u, cy + L * u)]
        if extra == 'wavy':
            pts = [(cx - w_ * u, cy - 14 * u), (cx + w_ * u, cy - 14 * u)] + \
                  [(cx + (w_ + 4 + 3 * math.sin(i)) * u, cy + (-10 + i * (L + 10) / 6) * u) for i in range(7)] + \
                  [(cx - (w_ + 4 + 3 * math.sin(i)) * u, cy + (L - i * (L + 10) / 6) * u) for i in range(7)]
        pygame.draw.polygon(s, hdk, pts)
    # hombros y ropa del origen
    sw = (38, 44, 52)[build]
    pygame.draw.polygon(s, shade(o['col'], 0.8), [(cx - sw * u, rect.bottom), (cx - sw * u * 0.9, cy + 52 * u), (cx - 12 * u, cy + 40 * u),
                                                  (cx + 12 * u, cy + 40 * u), (cx + sw * u * 0.9, cy + 52 * u), (cx + sw * u, rect.bottom)])
    pygame.draw.polygon(s, o['col'], [(cx - sw * u * 0.8, rect.bottom), (cx - sw * u * 0.75, cy + 56 * u), (cx - 12 * u, cy + 44 * u),
                                      (cx + 12 * u, cy + 44 * u), (cx + sw * u * 0.75, cy + 56 * u), (cx + sw * u * 0.8, rect.bottom)])
    st = ORIGIN_STYLE.get(origin, {})
    if st.get('pauldron'):
        for sd in (-1, 1):
            pygame.draw.ellipse(s, (160, 162, 176), (cx + sd * sw * 0.72 * u - 12 * u, cy + 46 * u, 24 * u, 14 * u))
            pygame.draw.ellipse(s, (210, 212, 224), (cx + sd * sw * 0.72 * u - 6 * u, cy + 48 * u, 10 * u, 5 * u))
    if st.get('fur'):
        for i in range(-4, 5):
            pygame.draw.circle(s, (150, 130, 100), (cx + i * 7 * u, cy + 46 * u + abs(i) * 1.2 * u), 6 * u)
    if st.get('cape') and not st.get('robe'):
        pygame.draw.line(s, st['cape'], (cx - 14 * u, cy + 44 * u), (cx + 14 * u, cy + 44 * u), max(2, int(3 * u)))
    if st.get('robe'):
        pygame.draw.polygon(s, o['col2'], [(cx - 6 * u, cy + 44 * u), (cx + 6 * u, cy + 44 * u), (cx, cy + 60 * u)])
    if st.get('scarf'):
        pygame.draw.ellipse(s, st['scarf'], (cx - 20 * u, cy + 34 * u, 40 * u, 14 * u))
    # cuello
    pygame.draw.rect(s, shade(sk, 0.82), (cx - 10 * u, cy + 20 * u, 20 * u, 24 * u))
    # orejas
    for sd in (-1, 1):
        pygame.draw.ellipse(s, shade(sk, 0.9), (cx + sd * 28 * u - 5 * u, cy - 6 * u, 10 * u, 16 * u))
    # cara
    fpts = _face_poly(cx, cy, u, get(look, 'face'), build)
    pygame.draw.polygon(s, shade(sk, 0.86), fpts)
    hl = _face_poly(cx - 2 * u, cy - 2 * u, u * 0.92, get(look, 'face'), build)
    pygame.draw.polygon(s, sk, hl)
    pygame.draw.ellipse(s, shade(sk, 1.06), (cx - 22 * u, cy - 28 * u, 26 * u, 18 * u))
    # mejillas
    for sd in (-1, 1):
        pygame.draw.ellipse(s, mix(sk, (220, 120, 110), 0.18), (cx + sd * 15 * u - 6 * u, cy + 8 * u, 12 * u, 7 * u))
    # ojos
    ec = EYE_COLS[get(look, 'eyes')]
    blink = (t % 4.2) > 4.05
    for sd in (-1, 1):
        ex, ey = cx + sd * 11 * u, cy - 2 * u
        if blink:
            pygame.draw.line(s, shade(sk, 0.5), (ex - 5 * u, ey), (ex + 5 * u, ey), max(1, int(1.2 * u)))
            continue
        pygame.draw.ellipse(s, (238, 236, 230), (ex - 5.5 * u, ey - 2.6 * u, 11 * u, 5.2 * u))
        pygame.draw.circle(s, ec, (ex + 0.3 * u, ey), 2.5 * u)
        pygame.draw.circle(s, (16, 12, 12), (ex + 0.3 * u, ey), 1.2 * u)
        pygame.draw.circle(s, (255, 255, 255), (ex - 0.5 * u, ey - 0.9 * u), max(1, int(0.6 * u)))
        pygame.draw.arc(s, shade(sk, 0.45), (ex - 5.5 * u, ey - 3 * u, 11 * u, 6 * u), 0.2, math.pi - 0.2, max(1, int(1.1 * u)))
    # cejas
    bw = get(look, 'brows')
    thick = (0.8, 1.4, 2.4, 1.3, 1.8)[bw]
    for sd in (-1, 1):
        ex, ey = cx + sd * 11 * u, cy - 8 * u
        if bw == 3:
            pygame.draw.arc(s, shade(hc, 0.85), (ex - 6 * u, ey - 2 * u, 12 * u, 6 * u), 0.3, math.pi - 0.3, max(1, int(thick * u)))
        else:
            tilt = 1.6 * u if bw == 4 else 0
            pygame.draw.line(s, shade(hc, 0.85), (ex - sd * 5.5 * u, ey + (tilt if sd else 0)), (ex + sd * 5.5 * u, ey - tilt * 0.3), max(1, int(thick * u)))
    # nariz
    ns = get(look, 'nose')
    nc = shade(sk, 0.7)
    if ns == 0:
        pygame.draw.line(s, nc, (cx + 1 * u, cy - 2 * u), (cx + 2 * u, cy + 9 * u), max(1, int(u)))
        pygame.draw.arc(s, nc, (cx - 4 * u, cy + 7 * u, 8 * u, 4 * u), math.pi, math.tau, max(1, int(u)))
    elif ns == 1:
        pygame.draw.ellipse(s, shade(sk, 0.82), (cx - 4 * u, cy + 5 * u, 8 * u, 5 * u))
    elif ns == 2:
        pygame.draw.lines(s, nc, False, [(cx, cy - 3 * u), (cx + 3.5 * u, cy + 6 * u), (cx + 0.5 * u, cy + 10 * u)], max(1, int(1.2 * u)))
    elif ns == 3:
        pygame.draw.ellipse(s, shade(sk, 0.8), (cx - 6 * u, cy + 6 * u, 12 * u, 5 * u))
        pygame.draw.line(s, nc, (cx, cy - 2 * u), (cx, cy + 6 * u), max(1, int(u)))
    else:
        pygame.draw.line(s, nc, (cx + 1 * u, cy - 2 * u), (cx + 1 * u, cy + 6 * u), max(1, int(u)))
        pygame.draw.circle(s, shade(sk, 0.85), (cx + 1 * u, cy + 7 * u), 2.5 * u)
    # boca
    def draw_mouth():
        ms = get(look, 'mouth')
        lc = mix(sk, (150, 60, 60), 0.45)
        my = cy + 16 * u
        if ms == 0:
            pygame.draw.arc(s, lc, (cx - 6 * u, my - 3 * u, 12 * u, 5 * u), math.pi + 0.3, math.tau - 0.3, max(1, int(1.6 * u)))
        elif ms == 1:
            pygame.draw.line(s, lc, (cx - 5 * u, my), (cx + 5 * u, my), max(1, int(u)))
        elif ms == 2:
            pygame.draw.ellipse(s, lc, (cx - 6 * u, my - 2 * u, 12 * u, 5 * u))
            pygame.draw.line(s, shade(lc, 0.6), (cx - 6 * u, my), (cx + 6 * u, my), max(1, int(u)))
        elif ms == 3:
            pygame.draw.arc(s, lc, (cx - 6 * u, my, 12 * u, 5 * u), 0.3, math.pi - 0.3, max(1, int(1.4 * u)))
        else:
            pygame.draw.arc(s, lc, (cx - 6 * u, my - 4 * u, 12 * u, 6 * u), math.pi + 0.2, math.tau - 0.6, max(1, int(1.6 * u)))

    draw_mouth()
    # pintura
    pt = get(look, 'paint')
    if pt:
        pc = PAINT_COLS[get(look, 'pcol')]
        lay = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        pa = pc + (170,)
        if pt == 1:
            for sd in (-1, 1):
                for i in range(3):
                    pygame.draw.line(lay, pa, (cx + sd * (8 + i * 4) * u, cy + 4 * u), (cx + sd * (12 + i * 4) * u, cy + 12 * u), max(1, int(1.8 * u)))
        elif pt == 2:
            pygame.draw.rect(lay, pa, (cx - 24 * u, cy - 7 * u, 48 * u, 10 * u), border_radius=int(4 * u))
        elif pt == 3:
            for sd in (-1, 1):
                X, Y = cx + sd * 18 * u, cy + 10 * u
                pygame.draw.polygon(lay, pa, [(X, Y - 5 * u), (X + 3 * u, Y), (X, Y + 5 * u), (X - 3 * u, Y)], max(1, int(u)))
            pygame.draw.line(lay, pa, (cx, cy - 26 * u), (cx, cy - 14 * u), max(1, int(1.5 * u)))
        elif pt == 4:
            for sd in (-1, 1):
                pygame.draw.line(lay, pa, (cx + sd * 11 * u, cy + 2 * u), (cx + sd * 12 * u, cy + 16 * u), max(1, int(1.6 * u)))
        elif pt == 5:
            pygame.draw.polygon(lay, pa, [p for p in fpts if p[0] <= cx] + [(cx, cy + 34 * u), (cx, cy - 36 * u)])
        s.blit(lay, (0, 0))
        if pt == 2:      # el antifaz no tapa los ojos
            for sd in (-1, 1):
                ex, ey = cx + sd * 11 * u, cy - 2 * u
                pygame.draw.ellipse(s, (238, 236, 230), (ex - 5.5 * u, ey - 2.6 * u, 11 * u, 5.2 * u))
                pygame.draw.circle(s, ec, (ex + 0.3 * u, ey), 2.5 * u)
                pygame.draw.circle(s, (16, 12, 12), (ex + 0.3 * u, ey), 1.2 * u)
    # cicatriz
    sc_ = get(look, 'scar')
    if sc_:
        scc = mix(sk, (150, 80, 80), 0.6)
        lw = max(1, int(1.6 * u))
        segs = {1: [((cx + 14 * u, cy + 2 * u), (cx + 22 * u, cy + 14 * u))],
                2: [((cx - 13 * u, cy - 12 * u), (cx - 8 * u, cy + 8 * u))],
                3: [((cx + 10 * u, cy + 4 * u), (cx + 20 * u, cy + 14 * u)), ((cx + 20 * u, cy + 4 * u), (cx + 10 * u, cy + 14 * u))],
                4: [((cx + 2 * u, cy + 12 * u), (cx + 4 * u, cy + 21 * u))],
                5: [((cx - 10 * u, cy - 24 * u), (cx + 6 * u, cy - 16 * u))]}[sc_]
        for a_, b_ in segs:
            pygame.draw.line(s, scc, a_, b_, lw)
            for i in range(1, 4):
                q = (a_[0] + (b_[0] - a_[0]) * i / 4, a_[1] + (b_[1] - a_[1]) * i / 4)
                pygame.draw.line(s, scc, (q[0] - 1.5 * u, q[1] + 1.2 * u), (q[0] + 1.5 * u, q[1] - 1.2 * u), max(1, int(u)))
    # barba
    b = get(look, 'beard')
    if b == 1:
        lay = pygame.Surface(s.get_size(), pygame.SRCALPHA)
        pygame.draw.polygon(lay, bc + (70,), [p for p in fpts if p[1] > cy + 4 * u])
        s.blit(lay, (0, 0))
    elif b in (4, 5, 7):
        L = (0, 0, 0, 0, 6, 18, 0, 22)[b]
        jaw = [p for p in fpts if p[1] > cy + 11 * u]
        jaw.sort(key=lambda p: p[0])
        pts = [jaw[0]] + [(p[0], p[1] + L * u * max(0.0, 1 - abs(p[0] - cx) / (30 * u)) ** 1.2) for p in jaw] + [jaw[-1]]
        pts += [(cx + 8 * u, cy + 12 * u), (cx - 8 * u, cy + 12 * u)]
        pygame.draw.polygon(s, bc, pts)
        pygame.draw.polygon(s, shade(bc, 1.15), [(cx - 7 * u, cy + 13 * u), (cx + 7 * u, cy + 13 * u), (cx, cy + 22 * u)])
        pygame.draw.ellipse(s, mix(sk, (120, 50, 50), 0.4), (cx - 6 * u, cy + 13.5 * u, 12 * u, 5 * u))
        if b == 7:
            for i in range(4):
                pygame.draw.circle(s, shade(bc, 0.75 if i % 2 else 1.1), (cx, cy + (34 + i * 6) * u), 3.4 * u)
    elif b in (2, 8):
        pygame.draw.polygon(s, bc, [(cx - 6 * u, cy + 21 * u), (cx + 6 * u, cy + 21 * u), (cx, cy + 33 * u)])
    elif b == 6:
        for sd in (-1, 1):
            pygame.draw.polygon(s, bc, [(cx + sd * 26 * u, cy - 4 * u), (cx + sd * 22 * u, cy - 4 * u), (cx + sd * 18 * u, cy + 16 * u),
                                        (cx + sd * 24 * u, cy + 12 * u)])
    if b in (3, 8):
        pygame.draw.polygon(s, bc, [(cx - 9 * u, cy + 14 * u), (cx, cy + 11.5 * u), (cx + 9 * u, cy + 14 * u), (cx + 6 * u, cy + 15.5 * u),
                                    (cx, cy + 13.5 * u), (cx - 6 * u, cy + 15.5 * u)])
    if b in (2, 3, 4, 5, 7, 8):
        draw_mouth()
    # pelo de delante
    top = [p for p in _face_poly(cx, cy - 2 * u, u * 1.08, get(look, 'face'), build) if p[1] < cy - 6 * u]
    top.sort(key=lambda p: p[0])
    if extra == 'mohawk':
        pygame.draw.polygon(s, hc, [(cx - 6 * u, cy - 30 * u), (cx + 6 * u, cy - 30 * u), (cx + 5 * u, cy - 52 * u), (cx - 5 * u, cy - 52 * u)])
    if cap and top:
        thick = (0, 4, 7, 11)[cap]
        outer = [(p[0], p[1] - thick * u * max(0.0, 1 - ((p[0] - cx) / (34 * u)) ** 2)) for p in top]
        x0_, x1_ = top[0][0], top[-1][0]
        hw = (x1_ - x0_) / 2
        inner = []
        for i in range(13):
            xx = x1_ - i / 12 * (x1_ - x0_)
            f = (xx - cx) / max(1, hw)
            inner.append((xx, cy - 20 * u + 14 * u * f ** 4))
        pts = outer + inner
        col_ = hc if cap > 1 else mix(hc, sk, 0.45)
        pygame.draw.polygon(s, col_, pts)
        if extra == 'shaved':
            pygame.draw.polygon(s, mix(hc, sk, 0.5), [(cx + 14 * u, cy - 30 * u), (cx + 30 * u, cy - 20 * u), (cx + 30 * u, cy - 6 * u), (cx + 18 * u, cy - 16 * u)])
        if fringe == 'full':
            pygame.draw.polygon(s, hc, [(cx - 26 * u, cy - 26 * u), (cx + 26 * u, cy - 26 * u), (cx + 24 * u, cy - 12 * u),
                                        (cx + 8 * u, cy - 14 * u), (cx - 8 * u, cy - 12 * u), (cx - 24 * u, cy - 14 * u)])
        elif fringe == 'side':
            pygame.draw.polygon(s, hc, [(cx - 28 * u, cy - 26 * u), (cx + 24 * u, cy - 32 * u), (cx - 20 * u, cy - 10 * u)])
        elif fringe == 'pomp':
            pygame.draw.ellipse(s, hc, (cx - 20 * u, cy - 50 * u, 40 * u, 22 * u))
        elif fringe == 'curly':
            for i in range(-4, 5):
                pygame.draw.circle(s, hc, (cx + i * 6.5 * u, cy - 30 * u + abs(i) * 1.6 * u), 6 * u)
                pygame.draw.circle(s, shade(hc, 1.2), (cx + i * 6.5 * u - 1.5 * u, cy - 32 * u + abs(i) * 1.6 * u), 2 * u)
        # mechones a los lados de la cara para el pelo largo
        if length >= 1:
            L = (0, 4, 18, 30, 40)[length]
            for sd in (-1, 1):
                pygame.draw.polygon(s, hc, [(cx + sd * 30 * u, cy - 20 * u), (cx + sd * 24 * u, cy - 22 * u), (cx + sd * 25 * u, cy + L * u),
                                            (cx + sd * 32 * u, cy + L * u)])
    if fringe == 'spiky' or extra in ('spikes', 'wild'):
        n = 7 if extra != 'wild' else 10
        for i in range(n):
            a = math.pi * (1.08 + 0.84 * i / (n - 1))
            bx_, by_ = cx + math.cos(a) * 26 * u, cy - 6 * u + math.sin(a) * 30 * u
            tx_, ty_ = cx + math.cos(a) * 40 * u, cy - 6 * u + math.sin(a) * 44 * u
            pygame.draw.polygon(s, hc, [(bx_ - 5 * u, by_), (bx_ + 5 * u, by_), (tx_, ty_)])
    if extra == 'bun':
        pygame.draw.circle(s, hdk, (cx, cy - 44 * u), 10 * u)
        pygame.draw.circle(s, hc, (cx - 1.5 * u, cy - 45.5 * u), 8 * u)
    if extra == 'high_tail':
        pygame.draw.circle(s, hc, (cx, cy - 42 * u), 6 * u)
    if extra == 'braids2':
        for sd in (-1, 1):
            for i in range(6):
                pygame.draw.circle(s, shade(hc, 0.8 if i % 2 else 1.05), (cx + sd * 30 * u, cy + (-4 + i * 7) * u), 4 * u)
    if extra in ('tail', 'braid', 'mullet'):
        for sd in (-1, 1):
            pygame.draw.polygon(s, hdk, [(cx + sd * 30 * u, cy - 10 * u), (cx + sd * 34 * u, cy - 10 * u), (cx + sd * 34 * u, cy + 4 * u)])
    s.set_clip(old_clip)


# ------------------------------------------------------------------ iconos de armadura
_ICONS = {}


def armor_icon(it, size):
    """Icono de una pieza de armadura (casco, torso, guantes o botas) con los colores de su conjunto."""
    key = (it['set'], it['sl'], size)
    if key in _ICONS:
        return _ICONS[key]
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    L = armaduras.SETS[it['set']]['look']
    u = size / 40
    c1, c2 = L['col'], L['col2']
    hc = L.get('head', c1)
    ol = (20, 16, 18)
    sl = it['sl']
    if sl == 'cabeza':
        helm = L.get('helm', '')
        if helm in ('yelmo', 'cuernos'):
            pygame.draw.ellipse(s, hc, (8 * u, 6 * u, 24 * u, 28 * u))
            pygame.draw.rect(s, ol, (11 * u, 17 * u, 18 * u, 3 * u))
            pygame.draw.line(s, shade(hc, 1.3), (20 * u, 7 * u), (20 * u, 16 * u), max(1, int(2 * u)))
            if helm == 'cuernos':
                for sd in (-1, 1):
                    pygame.draw.polygon(s, (230, 220, 200), [(20 * u + sd * 10 * u, 12 * u), (20 * u + sd * 18 * u, 2 * u), (20 * u + sd * 13 * u, 14 * u)])
        elif helm == 'sombrero':
            pygame.draw.ellipse(s, hc, (3 * u, 24 * u, 34 * u, 9 * u))
            pygame.draw.polygon(s, hc, [(12 * u, 27 * u), (28 * u, 27 * u), (22 * u, 4 * u)])
            pygame.draw.line(s, c2, (12 * u, 25 * u), (28 * u, 25 * u), max(1, int(2 * u)))
        elif helm == 'turbante':
            for i in range(3):
                pygame.draw.ellipse(s, shade(hc, 1 - i * 0.08), (8 * u, (10 + i * 7) * u, 24 * u, 10 * u))
            pygame.draw.circle(s, c2, (20 * u, 18 * u), 3 * u)
        elif helm == 'astas':
            pygame.draw.ellipse(s, (90, 120, 70), (8 * u, 16 * u, 24 * u, 10 * u))
            for sd in (-1, 1):
                pygame.draw.lines(s, hc, False, [(20 * u + sd * 6 * u, 18 * u), (20 * u + sd * 12 * u, 8 * u), (20 * u + sd * 16 * u, 4 * u)], max(2, int(3 * u)))
        elif helm == 'velo':
            pygame.draw.polygon(s, hc, [(10 * u, 8 * u), (30 * u, 8 * u), (34 * u, 34 * u), (6 * u, 34 * u)])
            pygame.draw.line(s, c2, (10 * u, 12 * u), (30 * u, 12 * u), max(1, int(2 * u)))
        elif helm == 'capucha':
            pygame.draw.polygon(s, hc, [(20 * u, 3 * u), (34 * u, 22 * u), (30 * u, 35 * u), (10 * u, 35 * u), (6 * u, 22 * u)])
            pygame.draw.ellipse(s, ol, (13 * u, 16 * u, 14 * u, 16 * u))
        else:      # trapo
            pygame.draw.ellipse(s, c1, (8 * u, 12 * u, 24 * u, 16 * u))
            pygame.draw.line(s, shade(c1, 0.7), (28 * u, 20 * u), (35 * u, 30 * u), max(2, int(3 * u)))
    elif sl == 'torso':
        pygame.draw.polygon(s, c1, [(8 * u, 8 * u), (32 * u, 8 * u), (30 * u, 34 * u), (10 * u, 34 * u)])
        pygame.draw.polygon(s, shade(c1, 1.2), [(13 * u, 10 * u), (20 * u, 10 * u), (18 * u, 30 * u), (13 * u, 30 * u)])
        pygame.draw.line(s, c2, (10 * u, 26 * u), (30 * u, 26 * u), max(1, int(2 * u)))
        if L.get('pauldron'):
            for sd in (-1, 1):
                pygame.draw.ellipse(s, L.get('pauldc', (165, 168, 182)), (20 * u + sd * 12 * u - 6 * u, 4 * u, 12 * u, 9 * u))
        if L.get('fur'):
            for i in range(-2, 3):
                pygame.draw.circle(s, (150, 130, 100), (20 * u + i * 5 * u, 8 * u), 3.5 * u)
    elif sl == 'brazos':
        for sd in (-1, 1):
            cx = 20 * u + sd * 8 * u
            pygame.draw.rect(s, L['handc'], (cx - 5 * u, 10 * u, 10 * u, 16 * u), border_radius=int(2 * u))
            pygame.draw.ellipse(s, shade(L['handc'], 0.85), (cx - 6 * u, 24 * u, 12 * u, 10 * u))
            pygame.draw.line(s, c2, (cx - 5 * u, 13 * u), (cx + 5 * u, 13 * u), max(1, int(2 * u)))
    else:
        for sd in (-1, 1):
            cx = 20 * u + sd * 7 * u
            pygame.draw.rect(s, L['legc'], (cx - 4 * u, 6 * u, 8 * u, 22 * u), border_radius=int(2 * u))
            pygame.draw.ellipse(s, L['bootc'], (cx - 5 * u + sd * 2 * u, 26 * u, 12 * u, 8 * u))
    # contorno suave
    m = pygame.mask.from_surface(s)
    for p_ in m.outline():
        s.set_at(p_, ol + (255,))
    _ICONS[key] = s
    return s
