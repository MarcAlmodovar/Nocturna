# -*- coding: utf-8 -*-
"""Kit de interfaz común: marcos, botones, deslizadores, interruptores, pestañas y teclas.

Todo dibujado por código. `panel()` sustituye al antiguo de client.py (misma firma), así que
todos los menús del juego heredan el estilo nuevo.
"""
import math
import time
import pygame

GOLD = (214, 182, 110)
TEXT = (235, 228, 214)
DIM = (160, 150, 140)
HOVER = (255, 226, 160)

_cache = {}


def _shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3])


def _mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _bg(w, h, alpha, tint):
    k = ('bg', w, h, alpha, tint)
    s = _cache.get(k)
    if s is None:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        top, bot = _mix((26, 21, 34), tint, 0.12), (9, 8, 14)
        for y in range(h):
            f = y / max(1, h - 1)
            c = _mix(top, bot, f ** 0.8)
            pygame.draw.line(s, (*c, alpha), (0, y), (w, y))
        if h > 60 and w > 120:
            # brillo suave en la parte de arriba
            gl = pygame.Surface((w, min(80, h // 3)), pygame.SRCALPHA)
            for y in range(gl.get_height()):
                a = int(22 * (1 - y / gl.get_height()) ** 2)
                pygame.draw.line(gl, (*_shade(tint, 1.0), a), (0, y), (w, y))
            s.blit(gl, (0, 0))
        if len(_cache) > 300:
            _cache.clear()
        _cache[k] = s
    return s


def _hline(surf, x0, x1, y, col, fade=True):
    """Línea horizontal que se desvanece hacia los extremos."""
    w = int(x1 - x0)
    if w <= 2:
        return
    k = ('hl', w, col, fade)
    s = _cache.get(k)
    if s is None:
        s = pygame.Surface((w, 1), pygame.SRCALPHA)
        for i in range(w):
            f = i / (w - 1)
            a = int(255 * (math.sin(f * math.pi) ** 0.6)) if fade else 255
            s.set_at((i, 0), (*col, a))
        _cache[k] = s
    surf.blit(s, (x0, y))


def diamond(surf, x, y, r, col, fill=True):
    pts = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
    pygame.draw.polygon(surf, col, pts, 0 if fill else 1)


def panel(surf, rect, alpha=200, border=GOLD, title=None, F=None, shadow=True):
    x, y, w, h = (int(v) for v in rect)
    if w <= 0 or h <= 0:
        return
    big = w > 150 and h > 80
    if shadow and big:
        sh = _cache.get(('sh', w, h))
        if sh is None:
            sh = pygame.Surface((w + 16, h + 16), pygame.SRCALPHA)
            for i in range(8, 0, -1):
                pygame.draw.rect(sh, (0, 0, 0, 12), (8 - i, 8 - i + 4, w + i * 2, h + i * 2), border_radius=6 + i)
            _cache[('sh', w, h)] = sh
        surf.blit(sh, (x - 8, y - 8))
    surf.blit(_bg(w, h, alpha, border), (x, y))
    pygame.draw.rect(surf, _shade(border, 0.42), (x, y, w, h), 1)
    if big:
        pygame.draw.rect(surf, _shade(border, 0.2), (x + 4, y + 4, w - 8, h - 8), 1)
    _hline(surf, x + 4, x + w - 4, y, border)
    _hline(surf, x + 20, x + w - 20, y + h - 1, _shade(border, 0.7))
    if big:
        L = 14
        for cx, cy, sx, sy in ((x, y, 1, 1), (x + w - 1, y, -1, 1), (x, y + h - 1, 1, -1), (x + w - 1, y + h - 1, -1, -1)):
            pygame.draw.line(surf, border, (cx, cy), (cx + sx * L, cy), 2)
            pygame.draw.line(surf, border, (cx, cy), (cx, cy + sy * L), 2)
            diamond(surf, cx + sx * 5, cy + sy * 5, 3, _shade(border, 1.15))
        diamond(surf, x + w // 2, y, 4, border)
        diamond(surf, x + w // 2, y, 2, (255, 245, 220))
    else:
        for cx, cy in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
            pygame.draw.rect(surf, border, (cx - 2, cy - 2, 4, 4))
    if title and F:
        F.blit(surf, 'big', title, x + w / 2, y + 12, (250, 225, 165), 'tc')
        tw = F.f['big'].size(title)[0]
        _hline(surf, x + w / 2 - tw / 2 - 60, x + w / 2 + tw / 2 + 60, y + 54, border)
        diamond(surf, x + w / 2 - tw / 2 - 66, y + 54, 3, border)
        diamond(surf, x + w / 2 + tw / 2 + 66, y + 54, 3, border)


def dim(surf, a=160, col=(0, 0, 0)):
    k = ('dim', surf.get_size(), col)
    d = _cache.get(k)
    if d is None:
        d = pygame.Surface(surf.get_size())
        d.fill(col)
        _cache[k] = d
    d.set_alpha(max(0, min(255, int(a))))
    surf.blit(d, (0, 0))


def vignette_dim(surf, a=200):
    """Oscurece más los bordes que el centro (para menús a pantalla completa)."""
    w, h = surf.get_size()
    k = ('vd', w, h, a)
    d = _cache.get(k)
    if d is None:
        sm = pygame.Surface((64, 36), pygame.SRCALPHA)
        for yy in range(36):
            for xx in range(64):
                dx, dy = (xx - 31.5) / 32, (yy - 17.5) / 18
                r = min(1.0, math.hypot(dx, dy))
                sm.set_at((xx, yy), (4, 3, 8, int(a * (0.55 + 0.45 * r * r))))
        d = pygame.transform.smoothscale(sm, (w, h))
        _cache[k] = d
    surf.blit(d, (0, 0))


def glow_text(surf, F, key, text, x, y, col, glow=(120, 70, 200), anchor='c', t=0.0, shine=True):
    """Texto grande con halo y un brillo que lo recorre."""
    f = F.f[key]
    img = f.render(text, True, col)
    w, h = img.get_size()
    gk = ('gt', key, text, glow)
    g = _cache.get(gk)
    if g is None:
        base = pygame.Surface((w + 40, h + 30))
        base.fill((0, 0, 0))
        base.blit(f.render(text, True, glow), (20, 15))
        sm = pygame.transform.smoothscale(base, (max(1, (w + 40) // 7), max(1, (h + 30) // 7)))
        g = pygame.transform.smoothscale(sm, (w + 40, h + 30))
        _cache[gk] = g
    if anchor == 'c':
        x0, y0 = x - w / 2, y - h / 2
    else:
        x0, y0 = x, y
    surf.blit(g, (x0 - 20, y0 - 15), special_flags=pygame.BLEND_ADD)
    surf.blit(f.render(text, True, (0, 0, 0)), (x0 + 3, y0 + 3))
    surf.blit(img, (x0, y0))
    if shine:
        p = (t * 0.35) % 1.6
        if p < 1:
            mk = ('gm', key, text)
            mask = _cache.get(mk)
            if mask is None:
                mask = pygame.Surface((w, h))
                mask.fill((0, 0, 0))
                mask.blit(f.render(text, True, (255, 255, 255)), (0, 0))
                _cache[mk] = mask
            band = pygame.Surface((w, h))
            band.fill((0, 0, 0))
            cx = -40 + p * (w + 80)
            pygame.draw.polygon(band, (120, 116, 100), [(cx - 18, 0), (cx + 4, 0), (cx - 10, h), (cx - 32, h)])
            band.blit(mask, (0, 0), special_flags=pygame.BLEND_MULT)
            surf.blit(band, (x0, y0), special_flags=pygame.BLEND_ADD)


def keycap(surf, F, label, x, y, anchor='tl'):
    """Dibuja una tecla (W, Espacio, Clic...) y devuelve su ancho."""
    f = F.f['small']
    tw = f.size(label)[0]
    w, h = max(26, tw + 14), 24
    if anchor == 'tr':
        x -= w
    r = pygame.Rect(x, y, w, h)
    pygame.draw.rect(surf, (12, 10, 16), r.move(0, 3), border_radius=5)
    pygame.draw.rect(surf, (52, 46, 58), r, border_radius=5)
    pygame.draw.rect(surf, (78, 70, 84), r.inflate(-4, -6).move(0, -1), border_radius=4)
    pygame.draw.rect(surf, _shade(GOLD, 0.6), r, 1, border_radius=5)
    F.blit(surf, 'small', label, r.centerx, r.centery - 1, (250, 240, 220), 'c', sh=False)
    return w


# =========================================================================== widgets
class Button:
    """Botón con estado de selección (ratón o teclado), brillo animado y sonido al pasar."""

    def __init__(self, rect, text, key=None, sub=None, danger=False):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.key = key
        self.sub = sub
        self.danger = danger
        self.h = 0.0          # animación de resalte 0..1
        self.enabled = True

    def hovered(self):
        return self.enabled and self.rect.collidepoint(pygame.mouse.get_pos())

    def draw(self, s, F, enabled=True, selected=False, dt=1 / 60):
        self.enabled = enabled
        on = (self.hovered() or selected) and enabled
        self.h += ((1.0 if on else 0.0) - self.h) * min(1.0, dt * 14)
        h = self.h
        r = self.rect
        base = (120, 40, 40) if self.danger else GOLD
        bg = _mix((18, 15, 22), (46, 36, 30) if not self.danger else (54, 22, 24), h)
        pygame.draw.rect(s, (0, 0, 0), r.move(0, 3), border_radius=4)
        pygame.draw.rect(s, bg, r, border_radius=4)
        if h > 0.02:
            gl = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
            for i in range(r.h):
                a = int(50 * h * (1 - abs(i / r.h - 0.5) * 2))
                pygame.draw.line(gl, (*_shade(base, 1.2), a), (0, i), (r.w, i))
            s.blit(gl, r.topleft)
        pygame.draw.rect(s, _mix(_shade(base, 0.55), HOVER if not self.danger else (255, 130, 120), h), r, 1 + int(h > 0.5), border_radius=4)
        if h > 0.05:
            diamond(s, r.x + 12 - 4 * (1 - h), r.centery, 3, _shade(base, 1.3))
            diamond(s, r.right - 12 + 4 * (1 - h), r.centery, 3, _shade(base, 1.3))
        col = _mix((225, 215, 200), (255, 245, 220), h) if enabled else (105, 98, 92)
        cy = r.centery if not self.sub else r.centery - 8
        F.blit(s, 'ui', self.text, r.centerx + 2 * h, cy, col, 'c')
        if self.sub:
            F.blit(s, 'tiny', self.sub, r.centerx, r.centery + 11, DIM, 'c')

    def hit(self, ev):
        return self.enabled and ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos)


class Slider:
    def __init__(self, rect, label, value, lo=0.0, hi=1.0, fmt=lambda v: f'{int(v * 100)} %'):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.value = value
        self.lo, self.hi = lo, hi
        self.fmt = fmt
        self.drag = False

    def bar(self):
        return pygame.Rect(self.rect.x + self.rect.w * 0.45, self.rect.centery - 4, self.rect.w * 0.42, 8)

    def handle(self, ev):
        b = self.bar()
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and b.inflate(16, 20).collidepoint(ev.pos):
            self.drag = True
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            if self.drag:
                self.drag = False
                return True
        if self.drag and ev.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            f = max(0.0, min(1.0, (ev.pos[0] - b.x) / b.w))
            self.value = self.lo + (self.hi - self.lo) * f
            return True
        return False

    def nudge(self, d):
        self.value = max(self.lo, min(self.hi, self.value + d * (self.hi - self.lo) * 0.1))

    def draw(self, s, F, selected=False):
        r = self.rect
        if selected:
            pygame.draw.rect(s, (40, 32, 28), r, border_radius=4)
            diamond(s, r.x + 8, r.centery, 3, GOLD)
        F.blit(s, 'ui', self.label, r.x + 20, r.centery - 10, HOVER if selected else TEXT)
        b = self.bar()
        f = (self.value - self.lo) / (self.hi - self.lo)
        pygame.draw.rect(s, (10, 8, 14), b, border_radius=4)
        pygame.draw.rect(s, _shade(GOLD, 0.8), (b.x, b.y, b.w * f, b.h), border_radius=4)
        pygame.draw.rect(s, _shade(GOLD, 0.5), b, 1, border_radius=4)
        kx = b.x + b.w * f
        diamond(s, kx, b.centery, 9, (30, 24, 20))
        diamond(s, kx, b.centery, 7, HOVER if selected or self.drag else GOLD)
        F.blit(s, 'small', self.fmt(self.value), r.right - 4, r.centery - 9, DIM, 'tr')



class Toggle:
    def __init__(self, rect, label, value, options=('No', 'Sí')):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.value = value          # índice en options
        self.options = options

    def handle(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and self.rect.collidepoint(ev.pos):
            self.value = (self.value + 1) % len(self.options)
            return True
        return False

    def nudge(self, d):
        self.value = (self.value + d) % len(self.options)

    def draw(self, s, F, selected=False):
        r = self.rect
        if selected:
            pygame.draw.rect(s, (40, 32, 28), r, border_radius=4)
            diamond(s, r.x + 8, r.centery, 3, GOLD)
        F.blit(s, 'ui', self.label, r.x + 20, r.centery - 10, HOVER if selected else TEXT)
        txt = self.options[self.value]
        bx = r.x + r.w * 0.45
        bw = r.w * 0.42
        F.blit(s, 'small', '‹', bx, r.centery - 9, DIM)
        F.blit(s, 'small', '›', bx + bw, r.centery - 9, DIM, 'tr')
        on = self.value > 0 if len(self.options) == 2 else True
        F.blit(s, 'uib', txt, bx + bw / 2, r.centery - 10, (150, 230, 150) if on and len(self.options) == 2 else HOVER, 'tc')


class Tabs:
    def __init__(self, x, y, labels, w=150):
        self.labels = labels
        self.rects = [pygame.Rect(x + i * (w + 6), y, w, 32) for i in range(len(labels))]
        self.cur = 0

    def handle(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            for i, r in enumerate(self.rects):
                if r.collidepoint(ev.pos):
                    self.cur = i
                    return True
        return False

    def draw(self, s, F):
        for i, (r, lb) in enumerate(zip(self.rects, self.labels)):
            on = i == self.cur
            hov = r.collidepoint(pygame.mouse.get_pos())
            pygame.draw.rect(s, (44, 36, 30) if on else (20, 17, 24), r, border_radius=4)
            pygame.draw.rect(s, GOLD if on else _shade(GOLD, 0.45 if not hov else 0.8), r, 1, border_radius=4)
            if on:
                pygame.draw.line(s, HOVER, (r.x + 8, r.bottom - 2), (r.right - 8, r.bottom - 2), 2)
            F.blit(s, 'uib' if on else 'ui', lb, r.centerx, r.centery, HOVER if on else TEXT, 'c')


class MenuNav:
    """Navegación con teclado (↑ ↓ / W S, ← → para ajustar, Enter para aceptar) sobre una lista de elementos."""

    def __init__(self, n):
        self.n = n
        self.sel = -1

    def handle(self, ev):
        """Devuelve 'up'/'down'/'left'/'right'/'ok'/None."""
        if ev.type == pygame.MOUSEMOTION:
            return None
        if ev.type != pygame.KEYDOWN:
            return None
        k = ev.key
        if k in (pygame.K_UP, pygame.K_w):
            self.sel = (self.sel - 1) % self.n if self.sel >= 0 else self.n - 1
            return 'up'
        if k in (pygame.K_DOWN, pygame.K_s):
            self.sel = (self.sel + 1) % self.n
            return 'down'
        if k in (pygame.K_LEFT, pygame.K_a):
            return 'left'
        if k in (pygame.K_RIGHT, pygame.K_d):
            return 'right'
        if k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            return 'ok'
        return None


def ease_out(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def open_anim(surf, content_fn, t, rect=None):
    """Dibuja `content_fn(surf)` con una entrada suave (fundido + leve escala) durante 0,18 s."""
    p = ease_out(t / 0.18)
    if p >= 1:
        content_fn(surf)
        return
    w, h = surf.get_size()
    tmp = pygame.Surface((w, h), pygame.SRCALPHA)
    content_fn(tmp)
    k = 0.94 + 0.06 * p
    img = pygame.transform.smoothscale(tmp, (int(w * k), int(h * k)))
    img.set_alpha(int(255 * p))
    surf.blit(img, ((w - img.get_width()) / 2, (h - img.get_height()) / 2 + 10 * (1 - p)))
