# -*- coding: utf-8 -*-
"""Modo historia (H2): retrato de frente del personaje propio, con todo el detalle del aspecto.

Se dibuja a más resolución de la que se ve (se suaviza al reducir) y por capas: pelo de detrás, cuello y ropa, orejas,
cara con luces y sombras suaves, ojos, cejas, nariz, boca, marcas, barba, sombra del pelo y pelo de delante.
Las medidas van en «unidades»: el retrato mide 100 de ancho y el (0, 0) está en el centro de la línea de los ojos.
"""
import math
import random
import pygame
from gfx import shade, mix
import aspecto as A
import personaje as pj

CLEAR = (255, 255, 255, 0)
WHITE = (255, 255, 255, 255)
_CACHE = {}


# ------------------------------------------------------------------ utilidades
def _cr(pts, n=6, closed=True):
    """Curva suave (Catmull-Rom) que pasa por los puntos."""
    out = []
    N = len(pts)
    if N < 3:
        return list(pts)
    segs = range(N) if closed else range(N - 1)
    for i in segs:
        p0 = pts[(i - 1) % N] if closed else pts[max(0, i - 1)]
        p1 = pts[i]
        p2 = pts[(i + 1) % N] if closed else pts[i + 1]
        p3 = pts[(i + 2) % N] if closed else pts[min(N - 1, i + 2)]
        for j in range(n):
            t = j / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 +
                                    (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def _qb(a, c, b, n=12):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((u * u * a[0] + 2 * u * t * c[0] + t * t * b[0], u * u * a[1] + 2 * u * t * c[1] + t * t * b[1]))
    return out


def _lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def _ribbon(pts, widths):
    """Polígono de una cinta que sigue `pts` con el ancho dado en cada punto (lista o función de t)."""
    n = len(pts)
    left, right = [], []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy) or 1
        nx, ny = -dy / d, dx / d
        w = widths(i / max(1, n - 1)) if callable(widths) else widths[i]
        left.append((p[0] + nx * w / 2, p[1] + ny * w / 2))
        right.append((p[0] - nx * w / 2, p[1] - ny * w / 2))
    return left + right[::-1]


def _soft(s, k):
    """Desenfoque barato: reducir y volver a ampliar."""
    w, h = s.get_size()
    k = max(1, int(k))
    small = pygame.transform.smoothscale(s, (max(1, w // k), max(1, h // k)))
    return pygame.transform.smoothscale(small, (w, h))


def _mul(layer, mask):
    layer.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)


# ------------------------------------------------------------------ dibujante
class _R:
    def __init__(self, look, origin, W, H, cols, bg, st=None):
        self.st = st
        self.lk = look
        self.origin = origin if origin in pj.ORIGINS else 'caballero'
        self.cols = cols
        self.bg = bg
        self.W, self.H = W, H
        self.U = W / 108.0
        self.ox, self.oy = W / 2.0, H * 0.45
        self.s = pygame.Surface((W, H), pygame.SRCALPHA)
        self.rnd = random.Random(7)
        self.geom()

    # --- coordenadas
    def P(self, x, y):
        return (self.ox + x * self.U, self.oy + y * self.U)

    def PP(self, pts):
        return [self.P(x, y) for x, y in pts]

    def u(self, v):
        return v * self.U

    def lw(self, v):
        return max(1, int(round(v * self.U)))

    def g(self, k):
        return A.get(self.lk, k)

    def f(self, k):
        return A.f(self.lk, k)

    def soft(self, s, r):
        """Desenfoque de radio r (en unidades): a media resolución y en dos pasadas."""
        px = r * self.U
        if px < 1.5:
            return s
        w, h = s.get_size()
        f = 2 if px < 14 else 4
        small = pygame.transform.smoothscale(s, (max(1, w // f), max(1, h // f)))
        rr = max(1, int(px / f / 1.4))
        small = pygame.transform.box_blur(small, rr)
        small = pygame.transform.box_blur(small, rr)
        return pygame.transform.smoothscale(small, (w, h))

    def layer(self, fill=(0, 0, 0, 0)):
        s = pygame.Surface((self.W, self.H), pygame.SRCALPHA)
        s.fill(fill)
        return s

    def mask(self):
        return self.layer(CLEAR)

    # --- medidas de la cara
    def geom(self):
        f, g = self.f, self.g
        pre = A.FACE_PRESETS[g('face')]
        build = f('build')
        self.Wf = Wf = 26.5 * (1 + (f('fwid') - 0.5) * 0.22) * (1 + (build - 0.5) * 0.05)
        self.Lf = Lf = pre[5] * (1 + (f('flen') - 0.5) * 0.18)
        fore = pre[0]
        cheek = pre[1] * (1 + (f('cheek') - 0.5) * 0.16)
        jaw = pre[2] * (1 + (f('jaw') - 0.5) * 0.32)
        chinw = pre[3] * (1 + (f('chinw') - 0.5) * 0.6)
        chinl = pre[4] * (1 + (f('chinl') - 0.5) * 0.22)
        R = [(0, -41 * Lf), (0.6 * Wf * fore, -37.5 * Lf), (0.92 * Wf * fore, -24 * Lf), (0.99 * Wf * (fore + cheek) / 2, -11 * Lf),
             (Wf * cheek, 2), (0.94 * Wf * (cheek * 0.4 + jaw * 0.6), 13 * Lf), (0.8 * Wf * jaw, 22.5 * Lf * chinl ** 0.3),
             (0.42 * Wf * chinw, 31.5 * Lf * chinl), (0, 34.5 * Lf * chinl)]
        Lp = [(-x, y) for x, y in reversed(R[1:-1])]
        self.contour = _cr(R + Lp, 5, True)
        self.chin_y = 34.5 * Lf * chinl
        self.jaw = jaw
        # ojos
        es = A.EYE_PRESETS[g('eshape')]
        self.es = es
        self.ew = 4.4 * (0.86 + 0.3 * f('esize'))
        self.sep = 10.6 * (0.9 + 0.2 * f('esep')) * (Wf / 26.5) ** 0.5
        self.ey = (f('eyh') - 0.5) * 4
        self.tilt = es[2] + (f('etilt') - 0.5) * 0.24
        # nariz
        npre = [(1, 0, 1, 0, 1, 1), (0.8, 0.5, 0.85, 0, 0.8, 1.1), (0.95, 1.2, 1.0, 1.0, 0.7, 1.4), (0.95, -1.2, 0.9, -0.8, 1.5, 0.8),
                (1.25, -1.8, 1.2, 0, 1.3, 0.6), (1.05, 1.6, 1.1, 0.4, 0.9, 1.5), (1.4, 0, 1.25, 0, 1.2, 1.0)][g('nose')]
        self.npre = npre
        self.nw = 3.7 * npre[0] * (0.82 + 0.4 * f('nwid'))
        self.nb = (12 + 4 * f('nlen') + npre[1]) * Lf ** 0.5
        self.ntip = (0.8 + 0.5 * f('ntip')) * npre[2]
        # boca
        my = 20.5 * Lf ** 0.6 + (f('mouy') - 0.5) * 4
        self.my = max(self.nb + 4.8, min(self.chin_y - 7.5, my))
        self.mw = 7.0 * (0.82 + 0.42 * f('mwid'))
        self.tu = 1.3 + 2.4 * f('lipu')
        self.tl = 1.7 + 3.0 * f('lipl')
        self.mexp = (f('mexp') - 0.5) * 2
        # pelo
        self.hy0 = (-20.5 - 5 * f('fore')) * Lf
        self.Wt = self.x_at(-14)
        self.Wc = self.x_at(-2)
        self.skin = A.SKINS[g('skin')]
        self.hst = A.hair(self.lk)
        hc = A.HAIR_COLS[g('hcol')]
        gr = f('hgray')
        self.hc = mix(hc, (206, 206, 206), gr * 0.65)
        bc = A.HAIR_COLS[g('bcol')]
        self.bc = mix(bc, (206, 206, 206), gr * 0.5)
        self.sgn = -1 if g('hpart') == 0 else 1
        self.hlen = f('hlen')
        self.hvol = f('hvol')

    def x_at(self, y):
        """Anchura de la cara (lado derecho) a la altura y."""
        best = None
        pts = [p for p in self.contour if p[0] >= 0]
        for a, b in zip(pts, pts[1:]):
            if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
                t = (y - a[1]) / (b[1] - a[1])
                x = a[0] + (b[0] - a[0]) * t
                best = x if best is None else max(best, x)
        return best if best is not None else self.Wf

    # ------------------------------------------------------------------ todo
    def draw(self):
        if self.bg:
            self.background()
        self.hair_back()
        self.neck_clothes()
        self.ears()
        self.face()
        self.features()
        self.beard()
        self.hair_front()
        self.patch()
        self.headgear()
        if self.bg:
            self.vignette()
        return self.s

    # ------------------------------------------------------------------ fondo
    def background(self):
        s = self.s
        for i in range(24):
            c = mix((22, 18, 28), (64, 52, 58), (i / 23) ** 1.3)
            pygame.draw.rect(s, c, (0, self.H * i / 24, self.W, self.H / 24 + 2))
        lay = self.layer((255, 220, 170, 0))
        pygame.draw.circle(lay, (255, 214, 160, 60), self.P(-6, -14), self.u(46))
        pygame.draw.circle(lay, (255, 230, 190, 50), self.P(-10, -20), self.u(26))
        s.blit(self.soft(lay, 8), (0, 0))

    def vignette(self):
        lay = self.layer((0, 0, 0, 150))
        pygame.draw.ellipse(lay, (0, 0, 0, 0), (self.W * 0.06, self.H * 0.02, self.W * 0.88, self.H * 1.1))
        self.s.blit(self.soft(lay, 9), (0, 0))

    # ------------------------------------------------------------------ cuello y ropa
    def neck_clothes(self):
        s = self.s
        sk = self.skin
        f = self.f
        build, neck, sh, mus = f('build'), f('neck'), f('shoul'), f('muscle')
        nw = 8.2 + 5 * neck + 2.5 * build + 1.5 * mus
        self.nw_ = nw
        neck_pts = _cr([(-nw, 8), (-nw * 0.96, 30), (-nw * 1.08, 46), (-nw * 1.35, 60), (nw * 1.35, 60), (nw * 1.08, 46), (nw * 0.96, 30), (nw, 8)], 4, False)
        nm = self.mask()
        pygame.draw.polygon(nm, WHITE, self.PP(neck_pts))
        lay = self.layer(shade(sk, 0.94) + (255,))
        # sombra de la mandíbula sobre el cuello y músculos
        dk = self.layer()
        pygame.draw.polygon(dk, (0, 0, 0, 150), self.PP([(x, y + 4) for x, y in self.contour if y > 0]))
        pygame.draw.polygon(dk, (0, 0, 0, 60), self.PP([(nw * 0.2, 14), (nw, 14), (nw, 60), (nw * 0.4, 60)]))
        for sd in (-1, 1):
            pygame.draw.line(dk, (0, 0, 0, 45), self.P(sd * nw * 0.7, 22), self.P(sd * nw * 0.25, 46), self.lw(1.6))
        lay.blit(self.soft(dk, 2.5), (0, 0))
        _mul(lay, nm)
        s.blit(lay, (0, 0))
        # ropa
        o = pj.ORIGINS[self.origin]
        col, col2 = self.cols or (o['col'], o['col2'])
        st = dict(self.st if self.st is not None else A.ORIGIN_STYLE.get(self.origin, {}))
        sw = 33 + 12 * sh + 6 * build + 4 * mus
        y0 = 47 - 2 * mus
        body = _cr([(-sw - 6, 80), (-sw, 64), (-sw * 0.9, y0 + 5), (-sw * 0.62, y0), (-nw - 4, y0 - 4.5), (nw + 4, y0 - 4.5),
                    (sw * 0.62, y0), (sw * 0.9, y0 + 5), (sw, 64), (sw + 6, 80)], 5, False)
        cm = self.mask()
        pygame.draw.polygon(cm, WHITE, self.PP(body + [(sw + 6, 90), (-sw - 6, 90)]))
        lay = self.layer(col + (255,))
        if st.get('cape'):
            # capa por detrás de los hombros
            pygame.draw.polygon(s, shade(st['cape'], 0.75), self.PP([(-sw - 8, 90), (-sw - 3, 60), (-sw * 0.7, y0 - 1), (sw * 0.7, y0 - 1),
                                                                    (sw + 3, 60), (sw + 8, 90)]))
        # pliegues y luz
        lt = self.layer((255, 255, 255, 0))
        pygame.draw.ellipse(lt, (255, 255, 255, 70), (*self.P(-sw * 0.95, y0 - 2), self.u(sw * 0.8), self.u(12)))
        lay.blit(self.soft(lt, 4), (0, 0))
        dk = self.layer()
        pygame.draw.ellipse(dk, (0, 0, 0, 90), (*self.P(sw * 0.2, y0 - 2), self.u(sw), self.u(40)))
        for sd in (-1, 1):
            pygame.draw.line(dk, (0, 0, 0, 70), self.P(sd * sw * 0.55, y0 + 2), self.P(sd * sw * 0.48, 80), self.lw(1.2))
        lay.blit(self.soft(dk, 3), (0, 0))
        if st.get('fur'):
            pass
        # escote / cuello de la prenda
        if st.get('robe'):
            pygame.draw.polygon(lay, col2 + (255,), self.PP([(-nw - 4, y0 - 4.5), (0, y0 + 12), (nw + 4, y0 - 4.5), (nw + 1, y0 - 4.5), (0, y0 + 8),
                                                            (-nw - 1, y0 - 4.5)]))
            pygame.draw.polygon(lay, shade(col, 0.6) + (255,), self.PP([(-nw - 1, y0 - 4.5), (0, y0 + 8), (nw + 1, y0 - 4.5)]))
            if st.get('sash'):
                pygame.draw.polygon(lay, st['sash'] + (255,), self.PP([(-sw * 0.7, y0 + 2), (-sw * 0.5, y0), (sw * 0.6, 80), (sw * 0.35, 80)]))
        else:
            pygame.draw.ellipse(lay, shade(col, 0.55) + (255,), (*self.P(-nw - 2.5, y0 - 7), self.u(2 * nw + 5), self.u(8)))
            pygame.draw.ellipse(lay, col2 + (255,), (*self.P(-nw - 3.5, y0 - 7.5), self.u(2 * nw + 7), self.u(9)), self.lw(1.6))
        if st.get('quiver'):
            pygame.draw.polygon(lay, (96, 64, 40, 255), self.PP([(-sw * 0.62, y0 - 1), (-sw * 0.42, y0 - 2), (sw * 0.7, 80), (sw * 0.48, 80)]))
            pygame.draw.circle(lay, (190, 170, 110, 255), self.P(-sw * 0.25, y0 + 6.5), self.u(1.4))
        _mul(lay, cm)
        s.blit(lay, (0, 0))
        if st.get('fur'):
            fc = (150, 128, 96)
            for i in range(26):
                a = math.pi * (1.05 + 0.9 * i / 25)
                x, y = math.cos(a) * (nw + 9), y0 - 2 + math.sin(a) * -5 + 2
                pygame.draw.circle(s, shade(fc, 0.8 + 0.3 * (i % 3) / 2), self.P(x, y + self.rnd.uniform(-1, 1)), self.u(3.6))
        if st.get('scarf'):
            sc = st['scarf']
            pts = _cr([(-nw - 3, y0 - 10), (0, y0 - 6), (nw + 3, y0 - 10), (nw + 5, y0 - 2), (0, y0 + 2), (-nw - 5, y0 - 2)], 5, True)
            pygame.draw.polygon(s, sc, self.PP(pts))
            pygame.draw.lines(s, shade(sc, 0.7), False, self.PP([(-nw - 3, y0 - 5), (0, y0 - 1.5), (nw + 3, y0 - 5)]), self.lw(0.8))
        if st.get('pauldron'):
            mc = st.get('pauldc', (150, 154, 170))
            for sd in (-1, 1):
                cx = sd * (sw * 0.82)
                pts = _cr([(cx - sd * 12, y0 + 1), (cx - sd * 4, y0 - 5), (cx + sd * 8, y0 - 1), (cx + sd * 12, y0 + 9), (cx + sd * 2, y0 + 11),
                           (cx - sd * 9, y0 + 6)], 5, True)
                pygame.draw.polygon(s, shade(mc, 0.7), self.PP(pts))
                pygame.draw.polygon(s, mc, self.PP([(x, y - 0.8) for x, y in pts[:len(pts) * 2 // 3]] + [self.cen(pts)]))
                pygame.draw.ellipse(s, (220, 224, 236), (*self.P(cx - sd * 3 - 3, y0 - 3), self.u(6), self.u(2.4)))
                for j in range(3):
                    pygame.draw.circle(s, (90, 92, 104), self.P(cx - sd * 8 + sd * j * 7, y0 + 6 - j * 2.5), self.u(0.7))

    def cen(self, pts):
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))

    # ------------------------------------------------------------------ orejas
    def ears(self):
        sk = self.skin
        typ = self.g('ears')
        e = 0.95 + 0.45 * self.f('earsz')
        base = [(0, -6), (3.2, -7.8), (5.4, -5.4), (5.8, -0.5), (4.8, 4.6), (2.8, 8.8), (0.6, 10.6), (-0.4, 8)]
        if typ == 3:
            base = [(0, -6), (2.4, -9), (7.2, -17), (5.2, -6.5), (5.8, -0.5), (4.8, 4.6), (2.8, 8.8), (0.6, 10.6), (-0.4, 8)]
        sx = (1.2, 0.8, 1.6, 1.2)[typ]
        bx = self.x_at(2) - 2.0
        for sd in (-1, 1):
            pts = [(sd * (bx + x * sx * e), 1 + y * e) for x, y in base]
            pts = _cr(pts, 4, True)
            pygame.draw.polygon(self.s, shade(sk, 0.84), self.PP(pts))
            inner = [(sd * (bx + (x * 0.62 + 0.6) * sx * e), 1.2 + y * e * 0.72) for x, y in base[1:-2]]
            pygame.draw.lines(self.s, shade(sk, 0.66), False, self.PP(_cr(inner, 4, False)), self.lw(0.7))
            pygame.draw.ellipse(self.s, shade(sk, 0.7), (*self.P(sd * (bx + 1.6 * sx * e) - 1.1 * e, 1.5 * e), self.u(2.2 * e), self.u(3.4 * e)))
            # luz en el borde
            pygame.draw.lines(self.s, shade(sk, 1.06), False, self.PP(pts[2:9]), self.lw(0.5))

    # ------------------------------------------------------------------ cara
    def face(self):
        sk = self.skin
        fm = self.mask()
        pygame.draw.polygon(fm, WHITE, self.PP(self.contour))
        self.fmask = fm
        lay = self.layer(sk + (255,))
        u = self.u
        # sombras suaves (la luz viene de arriba a la izquierda)
        dk = self.layer()
        rim = self.layer((0, 0, 0, 175))
        rim.blit(self.soft(fm, 3.2), (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        dk.blit(rim, (0, 0))
        W = self.Wf
        big = self.layer()
        pygame.draw.ellipse(big, (0, 0, 0, 46), (*self.P(W * 0.3, -34), u(W * 1.1), u(76)))
        dk.blit(self.soft(big, 7), (0, 0))
        for sd, a in ((-1, 34), (1, 56)):
            pygame.draw.ellipse(dk, (0, 0, 0, a), (*self.P(sd * W * 0.72 - 5, 9), u(10), u(8)))
            pygame.draw.ellipse(dk, (0, 0, 0, 34), (*self.P(sd * W * 0.88 - 4, -24), u(8), u(14)))
            ex = sd * self.sep
            deep = 60 if self.es[5] else 30
            pygame.draw.ellipse(dk, (40, 10, 10, deep), (*self.P(ex - self.ew * 1.35, self.ey - self.ew * 1.15), u(self.ew * 2.7), u(self.ew * 1.8)))
        nw, nb = self.nw, self.nb
        st = self.npre[5]
        pygame.draw.polygon(dk, (0, 0, 0, int(42 * st)), self.PP([(1.4, -6), (2.8, -6), (nw * 1.0, nb - 1.5), (nw * 0.45, nb - 1.0)]))
        pygame.draw.ellipse(dk, (0, 0, 0, 90), (*self.P(-nw * 0.85, nb - 0.4), u(nw * 1.7), u(2.6)))
        for sd in (-1, 1):
            pygame.draw.ellipse(dk, (0, 0, 0, 50), (*self.P(sd * nw * 0.85 - 1.6, nb - 3), u(3.2), u(3.4)))
        my = self.my
        pygame.draw.ellipse(dk, (0, 0, 0, 40), (*self.P(-self.mw * 0.5, my + self.tl + 0.8), u(self.mw * 1.0), u(2.4)))
        for sd in (-1, 1):
            pygame.draw.line(dk, (0, 0, 0, 28), self.P(sd * 1.1, nb + 1.2), self.P(sd * 1.3, my - self.tu), self.lw(0.8))
        lay.blit(self.soft(dk, 2.4), (0, 0))
        # rubor y ojeras
        col = self.layer((200, 90, 96, 0))
        bl = self.f('blush')
        for sd in (-1, 1):
            pygame.draw.ellipse(col, (225, 100, 100, int(115 * bl)), (*self.P(sd * W * 0.55 - 6, 6), u(12), u(7)))
            bg = self.f('bags')
            pygame.draw.ellipse(col, (80, 50, 80, int(90 * bg)), (*self.P(sd * self.sep - self.ew, self.ey + self.ew * 0.55), u(self.ew * 2), u(2.8)))
        lay.blit(self.soft(col, 3), (0, 0))
        # luces
        lt = self.layer((255, 244, 230, 0))
        pygame.draw.ellipse(lt, (255, 244, 230, 55), (*self.P(-14, -33), u(22), u(12)))
        pygame.draw.line(lt, (255, 244, 230, 38), self.P(-0.9, -4), self.P(-0.8, nb - 4), self.lw(1.6))
        pygame.draw.ellipse(lt, (255, 244, 230, 50), (*self.P(-W * 0.6 - 5, 0), u(10), u(5)))
        pygame.draw.ellipse(lt, (255, 244, 230, 22), (*self.P(W * 0.6 - 5, 0), u(10), u(5)))
        pygame.draw.ellipse(lt, (255, 244, 230, 30), (*self.P(-4.5, self.chin_y - 6.5), u(8), u(3.5)))
        lay.blit(self.soft(lt, 2.4), (0, 0))
        _mul(lay, fm)
        self.s.blit(lay, (0, 0))

    # ------------------------------------------------------------------ rasgos
    def features(self):
        self.wrinkles()
        self.freckles()
        self.tattoo()
        self.paint(True)
        self.eyes()
        self.brows()
        self.nose()
        self.mouth()
        self.paint(False)
        self.scar()

    def eyes(self):
        s = self.s
        sk = self.skin
        ew, es = self.ew, self.es
        ec = A.EYE_COLS[self.g('eyes')]
        state = self.g('eyest')
        side_bad = 1 if self.g('scars') == 1 else -1
        self.blink = []
        u = self.u
        for sd in (-1, 1):
            cx = sd * self.sep
            inner = (cx - sd * ew, self.ey + self.tilt * ew * 0.5)
            outer = (cx + sd * ew, self.ey - self.tilt * ew)
            m = _lerp(inner, outer, 0.5)
            upc = (m[0] + sd * es[3] * ew, m[1] - 2 * es[0] * ew * 0.85)
            loc = (m[0] + sd * es[3] * ew * 0.3, m[1] + 2 * es[1] * ew * 0.85)
            upper = _qb(inner, upc, outer, 16)
            lower = _qb(outer, loc, inner, 16)
            poly = self.PP(upper + lower)
            xs = [p[0] for p in poly]
            ys = [p[1] for p in poly]
            bx, by = int(min(xs)) - 4, int(min(ys)) - 4
            bw, bh = int(max(xs)) - bx + 8, int(max(ys)) - by + 8
            loc_ = lambda p: (p[0] - bx, p[1] - by)
            e = pygame.Surface((bw, bh), pygame.SRCALPHA)
            e.fill((236, 232, 226, 255))
            ii = self.P(*inner)
            pygame.draw.circle(e, (225, 160, 150), loc_(ii), u(0.9))
            sh = pygame.Surface((bw, bh), pygame.SRCALPHA)
            pygame.draw.circle(sh, (90, 70, 70, 90), loc_(ii), u(1.8))
            pygame.draw.circle(sh, (90, 70, 70, 90), loc_(self.P(*outer)), u(1.8))
            e.blit(self.soft(sh, 0.35), (0, 0))
            ic = (m[0] + sd * 0.04 * ew, m[1] - 0.12 * ew)
            ir = ew * 0.5
            blind = state == 1 and sd == side_bad
            c = mix(ec, (232, 232, 238), 0.72) if blind else ec
            icp = loc_(self.P(*ic))
            pygame.draw.circle(e, shade(c, 0.5), icp, u(ir))
            pygame.draw.circle(e, c, icp, u(ir * 0.86))
            low = pygame.Surface((bw, bh), pygame.SRCALPHA)
            pygame.draw.circle(low, shade(c, 1.45) + (130,), (icp[0], icp[1] + u(ir * 0.45)), u(ir * 0.55))
            e.blit(self.soft(low, 0.25), (0, 0))
            for i in range(16):
                a = i / 16 * math.tau
                pygame.draw.line(e, shade(c, 1.3), (icp[0] + math.cos(a) * u(ir * 0.42), icp[1] + math.sin(a) * u(ir * 0.42)),
                                 (icp[0] + math.cos(a) * u(ir * 0.8), icp[1] + math.sin(a) * u(ir * 0.8)), 1)
            if not blind:
                pygame.draw.circle(e, (14, 10, 10), icp, u(ir * 0.42))
            else:
                pygame.draw.circle(e, (170, 170, 180), icp, u(ir * 0.3))
            pygame.draw.circle(e, (255, 255, 255), (icp[0] - u(ir * 0.36), icp[1] - u(ir * 0.38)), u(ir * 0.22))
            pygame.draw.circle(e, (255, 255, 255), (icp[0] + u(ir * 0.32), icp[1] + u(ir * 0.26)), max(1, u(ir * 0.1)))
            # sombra del párpado
            sh = pygame.Surface((bw, bh), pygame.SRCALPHA)
            pygame.draw.lines(sh, (50, 30, 30, 120), False, [loc_(p) for p in self.PP([(x, y + 0.5) for x, y in upper])], self.lw(ew * 0.35))
            e.blit(self.soft(sh, 0.3), (0, 0))
            m_ = pygame.Surface((bw, bh), pygame.SRCALPHA)
            m_.fill(CLEAR)
            pygame.draw.polygon(m_, WHITE, [loc_(p) for p in poly])
            _mul(e, m_)
            s.blit(e, (bx, by))
            # línea de las pestañas (más gruesa hacia fuera)
            lash = self.f('lash')
            up = self.PP(upper)
            rib = _ribbon(up, lambda t: u(0.35 + 0.75 * t ** 1.4 + 0.3 * lash * t))
            pygame.draw.polygon(s, (30, 22, 22), rib)
            n = int(3 + lash * 8)
            for i in range(n):
                t = 0.45 + 0.55 * i / max(1, n - 1)
                p = upper[min(16, int(t * 16))]
                L = (0.9 + 1.4 * lash) * (0.6 + 0.6 * t)
                pygame.draw.line(s, (26, 20, 20), self.P(*p), self.P(p[0] + sd * L * (0.3 + 0.6 * t), p[1] - L * (1 - 0.3 * t)), self.lw(0.35))
            # pliegue del párpado
            off = 0.8 if es[4] else 1.6 + es[0] * 1.2
            crease = [(x, y - off * (0.4 + 0.6 * math.sin(i / 16 * math.pi))) for i, (x, y) in enumerate(upper)]
            pygame.draw.lines(s, shade(sk, 0.72), False, self.PP(crease[3:]), self.lw(0.4))
            if es[4]:
                pygame.draw.lines(s, shade(sk, 0.86), False, self.PP([(x, y + 0.2) for x, y in crease[4:]]), self.lw(0.9))
            # párpado de abajo
            pygame.draw.lines(s, mix(sk, (90, 50, 50), 0.35), False, self.PP(lower), self.lw(0.32))
            self.blink.append((poly, self.PP(lower)))

    def brows(self):
        f = self.f
        shp = [(0.5, 0.6, 1, 0, 0), (2.0, 0.62, 1, 0, 0), (2.2, 0.66, 1, 1, 0), (1.6, 0.5, 1, 0, 0), (1.4, 0.6, 0.55, 0, 0),
               (0.8, 0.55, 1.6, 0, 0), (1.0, 0.58, 1.3, 0, 1)][self.g('brow')]
        th = (0.55 + 0.9 * f('browt')) * shp[2]
        by = self.ey - self.ew * 1.45 - 1.2 - (f('browh') - 0.5) * 4.5
        ang = (f('browa') - 0.5) * 3.5
        bc = self.bc
        col = shade(bc, 0.88) if sum(bc) > 200 else bc
        lay = self.layer(col + (0,))
        strokes = self.layer()
        rnd = random.Random(11)
        for sd in (-1, 1):
            inner = (sd * (self.sep - self.ew * 0.95), by + ang)
            outer = (sd * (self.sep + self.ew * 1.35), by + 0.8 - ang * 0.3)
            pk = _lerp(inner, outer, shp[1])
            if shp[3]:
                c = (pk[0], pk[1] - shp[0])
                line = _qb(inner, _lerp(inner, c, 0.5), c, 6)[:-1] + _qb(c, _lerp(c, outer, 0.5), outer, 6)
            else:
                line = _qb(inner, (pk[0], pk[1] - 2 * shp[0]), outer, 14)
            base = 1.9 * th
            rib = _ribbon(line, lambda t: self.u(base * (1.1 - 0.7 * t) if t > 0.1 else base * (0.6 + 5 * t)))
            pygame.draw.polygon(lay, col + (235,), rib)
            n = int(60 * th)
            for i in range(n):
                t = rnd.random()
                k = int(t * (len(line) - 1))
                p = line[k]
                q = line[min(len(line) - 1, k + 1)]
                dx_, dy_ = q[0] - p[0], q[1] - p[1]
                d = math.hypot(dx_, dy_) or 1
                tx, ty = dx_ / d, dy_ / d
                w = base * (1.15 - 0.78 * t) * 0.5
                o = rnd.uniform(-w, w)
                px_, py_ = p[0] - ty * o, p[1] + tx * o
                a = math.atan2(ty, tx) - sd * (0.45 + (rnd.uniform(-0.7, 0.7) if shp[4] else rnd.uniform(-0.2, 0.2)))
                L = 1.4 + rnd.random() * 0.8
                cc = shade(col, 0.7 if rnd.random() < 0.6 else 1.35)
                pygame.draw.line(strokes, cc + (200,), self.P(px_, py_), self.P(px_ + math.cos(a) * L, py_ + math.sin(a) * L), self.lw(0.32))
        self.s.blit(self.soft(lay, 0.15), (0, 0))
        self.s.blit(strokes, (0, 0))

    def nose(self):
        s = self.s
        sk = self.skin
        nw, nb, tip = self.nw, self.nb, self.ntip
        vis = self.npre[4]
        drop = self.npre[3]
        for sd in (-1, 1):
            pts = _qb((sd * nw * 0.95, nb - 2.8), (sd * nw * 1.3, nb - 0.2), (sd * nw * 0.5, nb + 0.7), 10)
            pygame.draw.lines(s, shade(sk, 0.72), False, self.PP(pts), self.lw(0.42))
            pygame.draw.ellipse(s, mix(sk, (40, 18, 18), 0.6), (*self.P(sd * nw * 0.42 - 1.0 * tip * vis, nb - 0.2), self.u(2.0 * tip * vis), self.u(0.95 * vis)))
        lt = self.layer((255, 248, 236, 0))
        pygame.draw.ellipse(lt, (255, 248, 236, 120), (*self.P(-1.6 * tip, nb - 3.2 + drop), self.u(2.6 * tip), self.u(1.9 * tip)))
        s.blit(self.soft(lt, 0.35), (0, 0))
        dk = self.layer()
        pygame.draw.arc(dk, (0, 0, 0, 70), (*self.P(-nw * 0.55, nb - 3.6 + drop), self.u(nw * 1.1), self.u(4)), math.pi * 1.1, math.pi * 1.9, self.lw(0.6))
        s.blit(self.soft(dk, 0.3), (0, 0))

    def lip_color(self):
        lc = A.LIP_COLS[self.g('lipc')]
        if lc is None:
            return shade(mix(self.skin, (176, 84, 84), 0.36), 0.95)
        return mix(self.skin, lc, 0.78)

    def mouth(self):
        s = self.s
        mw, my, tu, tl, e = self.mw, self.my, self.tu, self.tl, self.mexp
        L = (-mw, my - e * 1.6)
        R = (mw, my - e * 1.6)
        line = _qb(L, (0, my + e * 0.9 + 0.2), R, 18)
        top = _cr([R, (mw * 0.55, my - tu * 0.75 - e * 0.6), (mw * 0.2, my - tu), (0, my - tu * 0.7), (-mw * 0.2, my - tu),
                   (-mw * 0.55, my - tu * 0.75 - e * 0.6), L], 4, False)
        bot = _cr([L, (-mw * 0.55, my + tl * 0.8 - e * 0.5), (0, my + tl), (mw * 0.55, my + tl * 0.8 - e * 0.5), R], 4, False)
        lc = self.lip_color()
        self.lips = line + top
        self.lips_low = bot + line[::-1]
        pygame.draw.polygon(s, shade(lc, 0.84), self.PP(line + top))
        pygame.draw.polygon(s, lc, self.PP(bot + line[::-1]))
        lt = self.layer((255, 240, 235, 0))
        pygame.draw.ellipse(lt, (255, 240, 235, 100), (*self.P(-mw * 0.45, my + tl * 0.25), self.u(mw * 0.8), self.u(tl * 0.45)))
        pygame.draw.lines(lt, (255, 240, 235, 60), False, self.PP(top[2:-2]), self.lw(0.4))
        s.blit(self.soft(lt, 0.35), (0, 0))
        pygame.draw.lines(s, shade(lc, 0.42), False, self.PP(line), self.lw(0.5))
        for p in (L, R):
            pygame.draw.circle(s, shade(lc, 0.5), self.P(*p), self.u(0.45))

    def wrinkles(self):
        a = self.f('age')
        s = self.s
        sk = self.skin
        c = shade(sk, 0.68)
        lay = self.layer(c + (0,))
        nw, nb, mw, my = self.nw, self.nb, self.mw, self.my
        smile = max(0.0, self.mexp)
        al = int(min(220, 25 + 190 * a + 80 * smile))
        for sd in (-1, 1):
            pygame.draw.lines(lay, c + (al,), False, self.PP(_qb((sd * nw * 1.3, nb - 1.6), (sd * (nw * 1.3 + 3.4), my - 3), (sd * (mw + 1.4), my + 2.6), 10)),
                              self.lw(0.45))
        if a > 0.25:
            al = int(200 * (a - 0.25) / 0.75 + 30)
            for sd in (-1, 1):
                ox = sd * (self.sep + self.ew * 1.1)
                for j in range(3):
                    pygame.draw.line(lay, c + (al,), self.P(ox, self.ey - 1 + j * 1.4), self.P(ox + sd * 2.6, self.ey - 1.8 + j * 2.0), self.lw(0.3))
                pygame.draw.lines(lay, c + (al,), False, self.PP(_qb((sd * (self.sep - self.ew * 0.7), self.ey + self.ew * 0.75),
                                                                      (sd * self.sep, self.ey + self.ew * 1.25), (sd * (self.sep + self.ew * 0.8), self.ey + self.ew * 0.8), 8)),
                                  self.lw(0.3))
            for j in range(3):
                y = self.hy0 + 4 + j * 2.6
                pygame.draw.lines(lay, c + (al,), False, self.PP([(x, y + math.sin(x * 0.3 + j) * 0.5) for x in range(-12, 13, 3)]), self.lw(0.3))
        if a > 0.55:
            al = int(220 * (a - 0.55) / 0.45 + 20)
            for sd in (-1, 1):
                pygame.draw.line(lay, c + (al,), self.P(sd * (mw + 0.6), my + 1), self.P(sd * (mw + 1.4), my + 6), self.lw(0.4))
                pygame.draw.line(lay, c + (al,), self.P(sd * 1.6, self.ey - self.ew * 1.6), self.P(sd * 1.2, self.ey - self.ew * 0.9), self.lw(0.35))
        lay.blit(self.fmask, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        s.blit(self.soft(lay, 0.15) if a < 0.1 else lay, (0, 0))

    def freckles(self):
        n = int(self.f('freck') * 110)
        if not n:
            return
        rnd = random.Random(21)
        c = mix(self.skin, (110, 58, 32), 0.5)
        lay = self.layer()
        for _ in range(n):
            x = rnd.gauss(0, 10)
            y = rnd.gauss(3, 4.5)
            if abs(x) < 3 and y > self.nb:
                continue
            pygame.draw.circle(lay, c + (rnd.randint(110, 210),), self.P(x, y), self.u(rnd.uniform(0.3, 0.6)))
        _mul(lay, self.fmask)
        self.s.blit(lay, (0, 0))

    def scar(self):
        t = self.g('scar')
        if not t:
            return
        sd = -1 if self.g('scars') == 0 else 1
        sk = self.skin
        c1 = mix(sk, (236, 200, 190), 0.5)
        c2 = mix(sk, (170, 80, 80), 0.55)
        lay = self.layer()
        ex, ey = sd * self.sep, self.ey

        def cut(a, b, w=1.0, stitches=True):
            pygame.draw.line(lay, c1 + (230,), self.P(*a), self.P(*b), self.lw(1.3 * w))
            pygame.draw.line(lay, c2 + (230,), self.P(*a), self.P(*b), self.lw(0.5 * w))
            if stitches:
                for i in range(1, 5):
                    q = _lerp(a, b, i / 5)
                    dx_, dy_ = b[0] - a[0], b[1] - a[1]
                    d = math.hypot(dx_, dy_) or 1
                    nx, ny = -dy_ / d, dx_ / d
                    pygame.draw.line(lay, c1 + (200,), self.P(q[0] - nx * 0.9, q[1] - ny * 0.9), self.P(q[0] + nx * 0.9, q[1] + ny * 0.9), self.lw(0.4))
        if t == 1:
            cut((sd * 13, 3), (sd * 21, 15))
        elif t == 2:
            by = ey - self.ew * 1.45 - 1.2
            pygame.draw.line(self.s, mix(sk, (250, 230, 220), 0.3), self.P(ex + sd * 1, by - 3), self.P(ex + sd * 2.4, by + 2), self.lw(1.0))
            cut((ex + sd * 0.8, by - 4), (ex + sd * 2.6, by - 1), 0.8, False)
        elif t == 3:
            cut((ex + sd * 1.5, ey - 10), (ex + sd * 0.5, ey - 3.5), 1, False)
            cut((ex + sd * 0.2, ey + 3.2), (ex - sd * 0.8, ey + 10), 1, False)
        elif t == 4:
            cut((sd * 2.6, self.my - 6), (sd * 1.6, self.my + 2), 0.8, False)
        elif t == 5:
            cut((sd * 12, self.hy0 + 3), (-sd * 2, self.hy0 + 9), 1.1)
        elif t == 6:
            for j in range(3):
                cut((sd * (9 + j * 3.2), -2 + j * 1.0), (sd * (15 + j * 3.2), 14 + j * 1.0), 0.9, False)
        elif t == 7:
            rnd = random.Random(5)
            for _ in range(40):
                x, y = sd * rnd.uniform(10, 24), rnd.uniform(-8, 16)
                pygame.draw.circle(lay, mix(sk, (200, 120, 110), rnd.uniform(0.3, 0.6)) + (150,), self.P(x, y), self.u(rnd.uniform(1.4, 3.2)))
        elif t == 8:
            cut((-4, -2), (4, 1), 0.9, False)
        _mul(lay, self.fmask)
        self.s.blit(lay, (0, 0))

    def paint(self, under):
        t = self.g('paint')
        if not t:
            return
        if under != (t in (5, 2)):
            return
        pc = A.PAINT_COLS[self.g('pcol')]
        lay = self.layer(pc + (0,))
        a = (pc + (175,))
        W = self.Wf
        sd_ = -1 if self.g('scars') == 0 else 1
        if t == 1:
            for sd in (-1, 1):
                for j in range(2):
                    pygame.draw.polygon(lay, a, self.PP([(sd * (8 + j * 4.5), 3), (sd * (11 + j * 4.5), 3), (sd * (14 + j * 4.5), 13), (sd * (11 + j * 4.5), 13)]))
        elif t == 2:
            pygame.draw.polygon(lay, a, self.PP(_cr([(-W, self.ey - 3), (0, self.ey - 5), (W, self.ey - 3), (W * 0.9, self.ey + 4), (0, self.ey + 2.5),
                                                     (-W * 0.9, self.ey + 4)], 5, True)))
        elif t == 3:
            for sd in (-1, 1):
                X, Y = sd * 15, 10
                pygame.draw.polygon(lay, a, self.PP([(X, Y - 4), (X + 2.4, Y), (X, Y + 4), (X - 2.4, Y)]), self.lw(0.9))
            pygame.draw.line(lay, a, self.P(0, self.hy0 + 2), self.P(0, self.hy0 + 9), self.lw(1.2))
            pygame.draw.line(lay, a, self.P(-2.5, self.hy0 + 5), self.P(2.5, self.hy0 + 5), self.lw(1.0))
        elif t == 4:
            for sd in (-1, 1):
                pygame.draw.line(lay, a, self.P(sd * self.sep, self.ey + 2), self.P(sd * (self.sep + 0.6), self.ey + 15), self.lw(1.1))
        elif t == 5:
            pygame.draw.polygon(lay, a, self.PP([(0, -60), (sd_ * 40, -60), (sd_ * 40, 50), (0, 50)]))
        elif t == 6:
            for sd in (-1, 1):
                ex = sd * self.sep
                pygame.draw.ellipse(lay, a, (*self.P(ex - self.ew * 1.25, self.ey - self.ew * 0.75), self.u(self.ew * 2.5), self.u(self.ew * 1.5)))
                pygame.draw.polygon(lay, a, self.PP([(ex + sd * self.ew, self.ey - 1), (ex + sd * (self.ew + 4), self.ey - 3), (ex + sd * self.ew, self.ey + 0.6)]))
        elif t == 7:
            pygame.draw.circle(lay, a, self.P(0, self.hy0 + 7), self.u(1.6))
        elif t == 8:
            for j in range(-2, 3):
                pygame.draw.line(lay, a, self.P(j * 2.2, self.my + self.tl + 1.5), self.P(j * 2.6, self.chin_y - 0.5), self.lw(1.0))
        _mul(lay, self.fmask)
        self.s.blit(self.soft(lay, 0.35) if t in (2, 5) else lay, (0, 0))

    def tattoo(self):
        t = self.g('tat')
        if not t:
            return
        c = A.TAT_COLS[self.g('tcol')] + (150,)
        lay = self.layer()
        sd = -1 if self.g('scars') == 0 else 1
        if t == 1:
            pts = [(sd * (self.Wt * 0.85 - 3 + math.cos(a) * a * 0.55), -16 + math.sin(a) * a * 0.55) for a in [i * 0.35 for i in range(22)]]
            pygame.draw.lines(lay, c, False, self.PP(pts), self.lw(0.6))
        elif t == 2:
            for j in range(-2, 3):
                pygame.draw.line(lay, c, self.P(j * 1.8, self.my + self.tl + 2), self.P(j * 1.8, self.chin_y - 0.6), self.lw(0.6))
        elif t == 3:
            for j in range(4):
                X = -7 + j * 4.6
                pygame.draw.polygon(lay, c, self.PP([(X, 30), (X + 1.4, 33), (X, 36), (X - 1.4, 33)]), self.lw(0.5))
        elif t == 4:
            X, Y = sd * 16, 9
            pygame.draw.circle(lay, c, self.P(X, Y), self.u(2.4), self.lw(0.6))
            pygame.draw.line(lay, c, self.P(X, Y - 3.6), self.P(X, Y + 3.6), self.lw(0.5))
        elif t == 5:
            X, Y = sd * (self.sep + self.ew * 0.6), self.ey + 4.5
            pygame.draw.polygon(lay, c, self.PP([(X, Y - 1.4), (X + 0.8, Y + 0.4), (X, Y + 1.2), (X - 0.8, Y + 0.4)]))
        elif t == 6:
            for j in (-1, 0, 1):
                pygame.draw.circle(lay, c, self.P(j * 2.8, self.hy0 + 6 - abs(j) * 0.6), self.u(0.8))
        nm = self.mask()
        pygame.draw.polygon(nm, WHITE, self.PP(self.contour))
        pygame.draw.rect(nm, WHITE, (*self.P(-self.nw_, 20), self.u(self.nw_ * 2), self.u(25)))
        _mul(lay, nm)
        self.s.blit(lay, (0, 0))

    # ------------------------------------------------------------------ lo que se lleva en la cabeza
    def headgear(self):
        """Capucha, toca, pañuelo o yelmo (st: 'hood', 'veil', 'kerchief', 'helm'): para los retratos de los NPCs
        (caras.py), igual que lo que llevan en el juego."""
        st = self.st or {}
        Wf, Lf, hy0 = self.Wf, self.Lf, self.hy0
        top = -41 * Lf
        if st.get('wax'):
            # la máscara de cera de Ébano (ebano.py): tapa los ojos del todo; el borde de abajo, derretido, con goterones
            wc = st['wax']
            ey, sep = self.ey, self.sep
            low = [(Wf * 0.96, ey + 5), (sep + 3, ey + 7.5), (sep * 0.55, ey + 6), (sep * 0.4, ey + 12), (sep * 0.2, ey + 6.5),
                   (0, ey + 5), (-sep * 0.5, ey + 6.5), (-sep - 1, ey + 8), (-sep - 2.5, ey + 14.5), (-sep - 4, ey + 8),
                   (-Wf * 0.96, ey + 5.5)]
            band = _cr([(-Wf * 1.02, ey - 6), (-sep, ey - 9.5), (0, ey - 8.5), (sep, ey - 9.5), (Wf * 1.02, ey - 6)] + low, 6, True)
            lay = self.layer()
            pygame.draw.polygon(lay, wc + (255,), self.PP(band))
            dk = self.layer()
            pygame.draw.lines(dk, (60, 40, 20, 80), True, self.PP(band), self.lw(1.0))
            for sd in (-1, 1):                     # dos hundimientos donde estaban los ojos
                pygame.draw.ellipse(dk, (110, 84, 50, 70), (*self.P(sd * sep - self.ew * 1.1, ey - 2), self.u(self.ew * 2.2),
                                                            self.u(4)))
            pygame.draw.polygon(dk, (90, 70, 40, 45), self.PP([(x, y) for x, y in band if y > ey + 2]) or self.PP(band), 0)
            lay.blit(self.soft(dk, 1.0), (0, 0))
            lt = self.layer((255, 255, 255, 0))
            pygame.draw.ellipse(lt, (255, 252, 240, 130), (*self.P(-Wf * 0.75, ey - 8), self.u(Wf * 1.5), self.u(4)))
            for sd in (-1, 1):
                pygame.draw.ellipse(lt, (255, 252, 240, 90), (*self.P(sd * sep - 3, ey - 1), self.u(3), self.u(1.6)))
            lay.blit(self.soft(lt, 1.4), (0, 0))
            _mul(lay, self.fmask)
            self.s.blit(lay, (0, 0))
        if st.get('ash'):
            # Sir Aldren (II-f3): la mitad izquierda de la cara, gris como la ceniza de un fuego viejo, con grietas
            ac = st['ash']
            ey = self.ey
            lay = self.layer()
            half = [(x, y) for x, y in self.contour if x <= 2] + [(2, hy0)]
            edge = [(2, hy0), (-1, ey - 6), (3, ey + 4), (-2, ey + 14), (2, ey + 24), (-1, 60)]
            pygame.draw.polygon(lay, ac + (178,), self.PP([(x, y) for x, y in half] + edge[::-1]))
            cr = self.layer()
            import random as _r
            rr = _r.Random(9)
            for _ in range(9):                    # las grietas
                x, y = -rr.uniform(2, Wf * 0.85), rr.uniform(hy0 + 4, 50)
                pts = [(x, y)]
                for _ in range(3):
                    x, y = x + rr.uniform(-5, 4), y + rr.uniform(3, 7)
                    pts.append((x, y))
                pygame.draw.lines(cr, (40, 34, 32, 190), False, self.PP(pts), self.lw(0.7))
            lay.blit(cr, (0, 0))
            pygame.draw.lines(lay, (70, 60, 56, 150), False, self.PP(edge), self.lw(0.9))
            _mul(lay, self.fmask)
            self.s.blit(lay, (0, 0))
        if st.get('hood') or st.get('veil'):
            col = st.get('hood') or st.get('veil')
            # la cara asoma por un hueco con la forma de la cara, cortado en la frente
            hole = [(x * 1.05, max(y * 1.02, hy0 + 1.5 + 7 * (abs(x) / Wf) ** 2)) for x, y in self.contour]
            outer = _cr([(-Wf - 15, 90), (-Wf - 12, 50), (-Wf - 9, 14), (-Wf - 7, -18), (-Wf * 0.66, top - 6), (0, top - 9),
                         (Wf * 0.66, top - 6), (Wf + 7, -18), (Wf + 9, 14), (Wf + 12, 50), (Wf + 15, 90)], 6, False)
            lay = self.layer()
            pygame.draw.polygon(lay, col + (255,), self.PP(outer))
            # sombra dentro del hueco y pliegues
            dk = self.layer()
            pygame.draw.polygon(dk, (0, 0, 0, 150), self.PP([(x * 1.1, y - 1.5) for x, y in hole]))
            for sd in (-1, 1):
                pygame.draw.line(dk, (0, 0, 0, 80), self.P(sd * (Wf + 6), -6), self.P(sd * (Wf + 12), 60), self.lw(1.4))
                pygame.draw.line(dk, (0, 0, 0, 60), self.P(sd * (Wf * 0.4), top - 10), self.P(sd * (Wf + 4), -14), self.lw(1.0))
            lay.blit(self.soft(dk, 2.2), (0, 0))
            lt = self.layer((255, 255, 255, 0))
            pygame.draw.ellipse(lt, (255, 255, 255, 50), (*self.P(-Wf * 0.9, top - 12), self.u(Wf * 1.1), self.u(18)))
            lay.blit(self.soft(lt, 3), (0, 0))
            m = self.mask()
            pygame.draw.polygon(m, WHITE, self.PP(outer))
            pygame.draw.polygon(m, CLEAR, self.PP(hole))
            _mul(lay, m)
            if st.get('veil') and st.get('lace'):
                # velo de luto (Ébano): el borde de encaje, en puntitos más claros
                for i, (x_, y_) in enumerate(hole):
                    if i % 3 == 0:
                        pygame.draw.circle(lay, tuple(min(255, c + 36) for c in col) + (255,), self.P(x_ * 1.05, y_), self.u(0.6))
            elif st.get('veil'):
                # toca de monja: la banda blanca que enmarca la cara
                pygame.draw.lines(lay, (236, 232, 222, 255), True, self.PP(hole), self.lw(3.2))
            self.s.blit(lay, (0, 0))
        if st.get('kerchief'):
            col = st['kerchief']
            edge = [(x, hy0 + 3.5 - 4 * (1 - (x / (Wf + 2)) ** 2)) for x in [(-Wf - 2) + i * (2 * Wf + 4) / 12 for i in range(13)]]
            cap = _cr([(-Wf - 2.5, hy0 + 7), (-Wf - 2, -24 * Lf), (-Wf * 0.6, top - 3), (0, top - 4.5), (Wf * 0.6, top - 3),
                       (Wf + 2, -24 * Lf), (Wf + 2.5, hy0 + 7)], 6, False)
            pts = cap + list(reversed(edge))
            lay = self.layer()
            pygame.draw.polygon(lay, col + (255,), self.PP(pts))
            dk = self.layer()
            for i in range(4):
                x = -Wf * 0.6 + i * Wf * 0.4
                pygame.draw.line(dk, (0, 0, 0, 60), self.P(x, top - 2), self.P(x * 1.15, hy0), self.lw(0.9))
            pygame.draw.lines(dk, (0, 0, 0, 120), False, self.PP(edge), self.lw(1.2))
            lay.blit(self.soft(dk, 1.4), (0, 0))
            self.s.blit(lay, (0, 0))
            # las puntas del nudo, que asoman por detrás de la oreja
            pygame.draw.polygon(self.s, shade(col, 0.8), self.PP([(Wf + 1, hy0 + 6), (Wf + 6, hy0 + 9), (Wf + 4, hy0 + 20),
                                                                  (Wf + 1.5, hy0 + 14)]))
        if st.get('helm'):
            mc = st['helm']
            rim = hy0 + 4
            dome = _cr([(-Wf - 3.5, rim), (-Wf - 3, -22 * Lf), (-Wf * 0.78, top + 1), (-Wf * 0.4, top - 5), (0, top - 6.5),
                        (Wf * 0.4, top - 5), (Wf * 0.78, top + 1), (Wf + 3, -22 * Lf), (Wf + 3.5, rim)], 6, False)
            lay = self.layer()
            pygame.draw.polygon(lay, mc + (255,), self.PP(dome))
            dk = self.layer()
            pygame.draw.ellipse(dk, (0, 0, 0, 120), (*self.P(Wf * 0.1, top - 6), self.u(Wf * 1.1), self.u(36)))
            lay.blit(self.soft(dk, 3), (0, 0))
            lt = self.layer((255, 255, 255, 0))
            pygame.draw.ellipse(lt, (255, 255, 255, 140), (*self.P(-Wf * 0.7, top - 8), self.u(Wf * 0.5), self.u(14)))
            lay.blit(self.soft(lt, 2), (0, 0))
            m = self.mask()
            pygame.draw.polygon(m, WHITE, self.PP(dome))
            _mul(lay, m)
            self.s.blit(lay, (0, 0))
            # el borde, la cresta y la nasal
            pygame.draw.polygon(self.s, shade(mc, 0.7), self.PP([(-Wf - 5, rim - 2.5), (Wf + 5, rim - 2.5), (Wf + 4.5, rim + 1.5),
                                                                 (-Wf - 4.5, rim + 1.5)]))
            pygame.draw.line(self.s, shade(mc, 1.25), self.P(-Wf - 4.5, rim - 2.5), self.P(Wf + 4.5, rim - 2.5), self.lw(0.8))
            for i in range(7):
                pygame.draw.circle(self.s, shade(mc, 1.3), self.P(-Wf - 2 + i * (2 * Wf + 4) / 6, rim - 0.5), self.u(0.8))
            pygame.draw.line(self.s, shade(mc, 0.8), self.P(0, top - 6), self.P(0, rim - 3), self.lw(1.0))
            pygame.draw.polygon(self.s, shade(mc, 0.85), self.PP([(-2.2, rim), (2.2, rim), (1.6, self.nb - 2), (-1.6, self.nb - 2)]))
            pygame.draw.line(self.s, shade(mc, 1.3), self.P(-0.8, rim + 1), self.P(-0.6, self.nb - 3), self.lw(0.6))
            if st.get('crest'):
                pygame.draw.polygon(self.s, st['crest'], self.PP([(-2.5, top - 6), (2.5, top - 6), (3, top - 20), (-4, top - 24)]))

    def patch(self):
        if self.g('eyest') != 2:
            return
        sd = -1 if self.g('scars') == 0 else 1
        ex = sd * self.sep
        s = self.s
        pygame.draw.line(s, (40, 30, 26), self.P(-self.Wt - 2, -14 - sd * 4), self.P(self.Wt + 2, -14 + sd * 4), self.lw(1.2))
        pts = _cr([(ex - self.ew * 1.4, self.ey - self.ew * 1.0), (ex + self.ew * 1.4, self.ey - self.ew * 1.0), (ex + self.ew * 1.2, self.ey + self.ew * 0.9),
                   (ex, self.ey + self.ew * 1.3), (ex - self.ew * 1.2, self.ey + self.ew * 0.9)], 4, True)
        pygame.draw.polygon(s, (34, 26, 24), self.PP(pts))
        pygame.draw.polygon(s, (70, 56, 48), self.PP(pts), self.lw(0.5))
        bad = 0 if sd == -1 else 1
        self.blink = [b for i, b in enumerate(self.blink) if i != bad]

    # ------------------------------------------------------------------ barba
    def beard(self):
        b, mu = self.g('beard'), self.g('must')
        if not b and not mu:
            return
        bc = self.bc
        mw, my, tu, tl = self.mw, self.my, self.tu, self.tl
        cy = self.chin_y
        Lb = (0.6 + 0.8 * self.f('blen'))
        den = 0.8 + 0.2 * self.f('bden')
        mk = self.mask()
        guides = []
        jaw = [p for p in self.contour if p[1] > -2]
        jaw.sort(key=lambda p: p[0])

        def full(ext, point=0.0, fork=False):
            out = []
            for x, y in jaw:
                d = 1 - abs(x) / (self.Wc + 0.01)
                extra = ext * (0.25 + 0.75 * max(0.0, d) ** (0.8 + point))
                out.append((x * (1.04), y + extra + 0.6))
            if fork:
                n = len(out)
                out = [(x, y - (ext * 0.35 if abs(x) < 3 else 0)) for x, y in out]
            inner = [(self.Wc * 0.96, -1), (self.Wc * 0.9, 6), (self.Wc * 0.62, 11.5), (mw + 2.5, my - 1.5), (mw * 0.5, my + 0.3),
                     (-mw * 0.5, my + 0.3), (-mw - 2.5, my - 1.5), (-self.Wc * 0.64, 14.5), (-self.Wc * 0.88, 9), (-self.Wc * 0.96, -1)]
            return [(-self.Wc * 0.98, -1)] + out + inner
        stub = b == 1
        if b in (7, 8, 9, 10, 11):
            ext = {7: 2.5, 8: 8, 9: 22, 10: 22, 11: 22}[b] * Lb
            pts = full(ext, 0.8 if b in (9, 10) else 0.2, b == 11)
            pygame.draw.polygon(mk, WHITE, self.PP(_cr(pts, 3, True)))
            for i in range(70):
                x = -self.Wc + 2 * self.Wc * i / 69
                y0 = 6 if abs(x) > mw + 2 else my + tl + 0.5
                y1 = cy + ext * max(0.0, 1 - abs(x) / self.Wc) * 0.9 + 2
                n = max(2, int((y1 - y0) / 3.5))
                for j in range(n):
                    a = y0 + (y1 - y0) * j / n
                    b = a + (y1 - y0) / n * 1.4
                    guides.append([(x + self.rnd.uniform(-0.6, 0.6), a), (x * 1.02 + self.rnd.uniform(-0.8, 0.8), b)])
            if b == 10:
                for j in range(4):
                    pygame.draw.circle(mk, WHITE, self.P(0, cy + ext + 2 + j * 4.2), self.u(2.6 - j * 0.25))
        elif b == 1:
            pts = full(1.0)
            pygame.draw.polygon(mk, WHITE, self.PP(_cr(pts, 3, True)))
        elif b in (2, 3, 4):
            L = (4 if b != 4 else 14) * Lb
            pts = [(-mw * 0.6, my + tl + 0.6), (mw * 0.6, my + tl + 0.6), (mw * 0.55, cy - 1), (0, cy + L), (-mw * 0.55, cy - 1)]
            if b == 4:
                pts = [(-mw * 0.35, my + tl + 0.6), (mw * 0.35, my + tl + 0.6), (mw * 0.3, cy), (0, cy + L), (-mw * 0.3, cy)]
            pygame.draw.polygon(mk, WHITE, self.PP(_cr(pts, 4, True)))
            if b == 3:
                for sd in (-1, 1):
                    pygame.draw.polygon(mk, WHITE, self.PP([(sd * (mw + 0.4), my - 1.5), (sd * (mw + 2.6), my - 1.5), (sd * (mw * 0.8), cy - 0.5), (sd * mw * 0.4, cy - 1.5)]))
            for i in range(16):
                x = -mw * 0.6 + 1.2 * mw * i / 15
                guides.append([(x, my + tl + 0.5), (x * 0.8, cy + L * 0.9)])
        elif b == 5:
            for sd in (-1, 1):
                pts = [(sd * self.Wc * 1.01, -7), (sd * self.Wc * 1.01, 4), (sd * self.x_at(13) * 1.0, 13), (sd * self.x_at(13) * 0.84, 12),
                       (sd * self.Wc * 0.86, 3), (sd * self.Wc * 0.88, -7)]
                pygame.draw.polygon(mk, WHITE, self.PP(pts))
                for j in range(6):
                    x = sd * (self.Wc * 0.82 + j * 0.8)
                    guides.append([(x, -2), (x - sd * 0.5, 16)])
        elif b == 6:
            band = [(x * 0.97, y + 0.6) for x, y in jaw if y > 2]
            rib = _ribbon(band, [4.2] * len(band))
            pygame.draw.polygon(mk, WHITE, self.PP(rib))
            for x, y in band[::1]:
                guides.append([(x * 0.95, y - 2), (x * 1.0, y + 2.4)])
        # quitar los labios
        if b and b != 1:
            lm = [(x * 1.12, y) for x, y in self.lips_low] + [(x * 1.1, y - 0.3) for x, y in self.lips]
            pygame.draw.polygon(mk, CLEAR, self.PP(lm))
        # bigote
        nb = self.nb
        if mu or b in (3,):
            m = mu if mu else 2
            th = {1: 1.4, 2: 3.0, 3: 2.2, 4: 4.6, 5: 3.0, 6: 0.9}[m]
            top = my - tu - 0.2
            pts = [(-mw - 0.8, my - 0.3), (-mw * 0.5, top - th * 0.55), (0, top - th * 0.6), (mw * 0.5, top - th * 0.55), (mw + 0.8, my - 0.3),
                   (mw * 0.5, top + (1.6 if m == 4 else 0.6)), (0, top + (1.4 if m == 4 else 0.3)), (-mw * 0.5, top + (1.6 if m == 4 else 0.6))]
            if m == 6:
                for sd in (-1, 1):
                    pygame.draw.line(mk, WHITE, self.P(sd * 0.8, top - 0.4), self.P(sd * (mw + 0.4), top + 0.4), self.lw(0.9))
            else:
                pygame.draw.polygon(mk, WHITE, self.PP(_cr(pts, 4, True)))
            if m == 3:
                for sd in (-1, 1):
                    curl = _qb((sd * (mw + 0.5), my - 0.6), (sd * (mw + 5), my + 1.5), (sd * (mw + 5.2), my - 4), 10)
                    pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(curl, lambda t: 1.8 * (1 - t) + 0.3)))
            if m == 5:
                for sd in (-1, 1):
                    pygame.draw.polygon(mk, WHITE, self.PP([(sd * (mw + 0.2), my - 1.5), (sd * (mw + 2.4), my - 1), (sd * (mw + 2.0), cy - 2), (sd * (mw + 0.2), cy - 2)]))
            for i in range(18):
                x = -mw + 2 * mw * i / 17
                guides.append([(x * 0.3, top - th * 0.5), (x * 1.05, my + 0.3)])
        self.paint_hair(mk, guides, bc, beard=True, den=den, stubble=stub and not mu)

    # ------------------------------------------------------------------ pelo
    def paint_hair(self, mk, guides, col, beard=False, den=1.0, stubble=False, buzz=False, curls=0, shine=None):
        if stubble or buzz:
            lay = self.layer(shade(col, 0.8) + (255,))
            dots = self.layer()
            rnd = random.Random(3)
            n = 2600 if buzz else 1800
            for _ in range(n):
                pygame.draw.circle(dots, shade(col, rnd.uniform(0.5, 0.9)) + (rnd.randint(120, 255),),
                                   (rnd.uniform(0, self.W), rnd.uniform(0, self.H * 0.75)), max(1, self.u(0.28)))
            lay.blit(dots, (0, 0))
            m2 = mk.copy()
            a = int((150 if buzz else 70) * den)
            fill = self.layer((255, 255, 255, a))
            m2.blit(fill, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            _mul(lay, self.soft(m2, 0.25 if buzz else 1.2))
            self.s.blit(lay, (0, 0))
            return
        base = shade(col, 0.82)
        lay = self.layer(base + (255,))
        li = self.layer(shade(col, 1.6) + (0,))
        if shine:
            cx_, cy_, rx, ry = shine
            sc = shade(col, 1.6) if sum(col) > 90 else mix(col, (150, 150, 170), 0.45)
            pygame.draw.arc(li, sc + (120,), (*self.P(cx_ - rx, cy_ - ry), self.u(rx * 2), self.u(ry * 2)), math.pi * 0.45, math.pi * 0.95, self.lw(4.5))
            pygame.draw.circle(li, sc + (60,), self.P(cx_ - rx * 0.35, cy_ - ry * 0.55), self.u(rx * 0.45))
            lay.blit(self.soft(li, 2.2), (0, 0))
        st = self.layer()
        rnd = random.Random(17)
        gray = self.f('hgray') if not beard else self.f('hgray') * 0.8
        dark = shade(col, 0.55)
        light = shade(col, 1.4) if sum(col) > 60 else shade(mix(col, (120, 120, 130), 0.3), 1.5)
        for gl in guides:
            pts = self.PP(gl if len(gl) > 2 else _qb(gl[0], _lerp(gl[0], gl[1], 0.5), gl[1], 6))
            for j in range(3):
                o = rnd.uniform(-1.2, 1.2) * self.U
                q = [(x + o, y + rnd.uniform(-0.3, 0.3) * self.U) for x, y in pts]
                if rnd.random() < gray * 0.6:
                    c = (230, 230, 232, 160)
                elif j == 0:
                    c = dark + (150,)
                else:
                    c = light + (rnd.randint(60, 130),)
                pygame.draw.lines(st, c, False, q, max(1, self.lw(0.3)))
        for _ in range(curls):
            x, y = rnd.uniform(0, self.W), rnd.uniform(0, self.H * 0.8)
            r = self.u(rnd.uniform(0.8, 1.5))
            pygame.draw.arc(st, (dark if rnd.random() < 0.6 else light) + (95,), (x - r, y - r, 2 * r, 2 * r), rnd.uniform(0, 6), rnd.uniform(0, 6) + 3.5,
                            max(1, self.lw(0.35)))
        lay.blit(st, (0, 0))
        # sombra en los bordes: da volumen
        ms = self.soft(mk, 2.2 if not beard else 1.1)
        rim = self.layer((0, 0, 0, 225 if not beard else 170))
        rim.blit(ms, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
        lay.blit(rim, (0, 0))
        m2 = self.soft(mk, 0.35) if beard else mk
        if den < 1:
            m2 = m2.copy()
            m2.blit(self.layer((255, 255, 255, int(255 * den))), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        _mul(lay, m2)
        self.s.blit(lay, (0, 0))

    def hairline(self):
        h = self.hst['hl']
        Wt, Wc, hy0 = self.Wt, self.Wc, self.hy0
        if h == 'entradas':
            r = [(Wc, -1), (Wt * 0.97, -10), (Wt * 0.88, -19), (Wt * 0.72, hy0 - 5), (Wt * 0.45, hy0 - 3), (Wt * 0.18, hy0 - 0.5), (0, hy0 + 0.5)]
        elif h == 'alta':
            r = [(Wc, -1), (Wt * 0.98, -11), (Wt * 0.88, -20), (Wt * 0.68, hy0 - 2.5), (Wt * 0.32, hy0 - 3.6), (0, hy0 - 4)]
        else:
            r = [(Wc, -1), (Wt * 0.98, -9), (Wt * 0.9, -16 + 0.3 * (hy0 + 23)), (Wt * 0.7, hy0 + 2.0), (Wt * 0.35, hy0 + 0.4), (0, hy0)]
        full = r + [(-x, y) for x, y in reversed(r[:-1])]
        return _cr(full, 4, False)

    def hy_at(self, x):
        hl = self.hairline()
        best = None
        for a, b in zip(hl, hl[1:]):
            if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]:
                t = (x - a[0]) / (b[0] - a[0])
                y = a[1] + (b[1] - a[1]) * t
                best = y if best is None else min(best, y)
        return best if best is not None else self.hy0

    def outer(self, vol):
        """Contorno de la cabeza por arriba, ensanchado `vol` unidades (de izquierda a derecha)."""
        c = self.contour
        i0 = 0
        right = []
        for p in c:
            if p[1] < -1:
                right.append(p)
            else:
                break
        left = []
        for p in reversed(c):
            if p[1] < -1:
                left.append(p)
            else:
                break
        pts = sorted(set(list(reversed(left)) + right), key=lambda p: math.atan2(p[0], -(p[1] + 8)))
        out = []
        for x, y in pts:
            dx, dy = x, y + 8
            d = math.hypot(dx, dy) or 1
            out.append((x + dx / d * vol, y + dy / d * vol))
        for _ in range(3):
            out = [out[0]] + [((a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4) for a, b, c in zip(out, out[1:], out[2:])] + [out[-1]]
        return out

    def vol(self):
        h = self.hst
        base = {0: 0, 1: 0.25, 2: 0.9, 3: 1.6, 4: 2.6}[h['cap']]
        return (base + h['vol'] * 1.3) * (0.55 + 0.9 * self.hvol)

    def back_len(self, n):
        return [0, 10, 24, 46, 72, 98][n] * (0.75 + 0.5 * self.hlen)

    def hair_back(self):
        h = self.hst
        W = self.Wt
        v = self.vol()
        mk = self.mask()
        guides = []
        ropes = []
        curls = 0
        any_ = False
        n = h['back']
        sg = self.sgn
        if 'afro' in h['ex']:
            R = (W + v) * 1.45 * (0.85 + 0.3 * self.hvol)
            c = (0, -16)
            pygame.draw.circle(mk, WHITE, self.P(*c), self.u(R))
            for i in range(30):
                a = i / 30 * math.tau
                pygame.draw.circle(mk, WHITE, self.P(c[0] + math.cos(a) * R, c[1] + math.sin(a) * R), self.u(4.2))
            curls = 1500
            any_ = True
        if n:
            Ly = self.back_len(n)
            Wb = W + v + 1.5
            fl = 2 + Ly * 0.12 + v
            tex = h['tex']
            any_ = True
            if tex == 'rastas':
                k = 18
                for i in range(k):
                    x0 = -Wb + 2 * Wb * i / (k - 1)
                    y0 = -30 + abs(x0) / Wb * 14
                    x1 = x0 * (1 + 0.15 * Ly / 60) + self.rnd.uniform(-2, 2)
                    y1 = Ly * self.rnd.uniform(0.85, 1.05)
                    line = _qb((x0, y0), (x0 * 1.05, (y0 + y1) / 2), (x1, y1), 12)
                    pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, lambda t: 3.6 - 0.8 * t)))
                    ropes.append(line)
            else:
                sides = []
                short = n <= 2
                for i in range(12):
                    t = i / 11
                    y = -24 + (Ly + 24) * t
                    x = Wb + 1.6 * math.sin(math.pi * min(1.0, t * 1.4)) + fl * t ** 1.3 - (3.5 * t ** 3 if short else 0)
                    if tex == 'ondulado':
                        x += 1.8 * math.sin(y * 0.22)
                    if tex == 'salvaje':
                        x += (3 if i % 2 else -1) * t
                    sides.append((x, y))
                bottom = []
                for i in range(9):
                    t = i / 8
                    x = sides[-1][0] * (1 - 2 * t)
                    y = Ly + (2.5 if not short else -2.5) * math.sin(t * math.pi) + (1.2 if i % 2 else 0) * (tex != 'liso')
                    if tex == 'salvaje':
                        y += 4 if i % 2 else -2
                    bottom.append((x, y))
                pts = [(-x, y) for x, y in reversed(sides)] + [(0, -44)] + sides + bottom[1:-1]
                pygame.draw.polygon(mk, WHITE, self.PP(pts))
                if tex in ('rizado',):
                    for x, y in sides[3:] + bottom:
                        for sd in (-1, 1):
                            pygame.draw.circle(mk, WHITE, self.P(sd * x if (x, y) in sides else x, y), self.u(3.6))
                    curls += 900
                for i in range(30):
                    x = -Wb - fl + 2 * (Wb + fl) * i / 29
                    line = [(x * 0.85, -26)] + [(x * (0.85 + 0.15 * t) + (1.8 * math.sin((-26 + (Ly + 26) * t) * 0.22) if tex == 'ondulado' else 0),
                                                  -26 + (Ly + 26) * t) for t in (0.25, 0.5, 0.75, 1.0)]
                    guides.append(_cr(line, 3, False))
        # extras por detrás
        tl = 0.6 + 0.8 * self.hlen
        if 'coleta_alta' in h['ex']:
            line = _cr([(0, -44), (sg * 0.5 * W, -54), (sg * 1.15 * W, -40), (sg * 1.35 * W, -12), (sg * 1.3 * W, 22 * tl)], 4, False)
            pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, lambda t: 8 + 3 * math.sin(t * math.pi) - 5 * t ** 2)))
            guides += [[(x + j, y) for x, y in line] for j in (-2, 0, 2)]
            any_ = True
        if 'coletas' in h['ex']:
            for sd in (-1, 1):
                line = _cr([(sd * 0.85 * W, -24), (sd * 1.3 * W, -20), (sd * 1.55 * W, 0), (sd * 1.45 * W, 30 * tl)], 4, False)
                pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, lambda t: 8 + 3 * math.sin(t * math.pi) - 5 * t ** 2)))
                guides += [[(x + j, y) for x, y in line] for j in (-2, 0, 2)]
            any_ = True
        if not any_:
            return
        self.paint_hair(mk, guides, self.hc, curls=curls)
        self.ropes(ropes)

    def ropes(self, ropes):
        """Rastas: cada cuerda con su borde oscuro y sus vueltas."""
        if not ropes:
            return
        dk = shade(self.hc, 0.5)
        lt = shade(self.hc, 1.3)
        for line in ropes:
            pygame.draw.polygon(self.s, dk, self.PP(_ribbon(line, lambda t: 3.6 - 0.8 * t)), self.lw(0.35))
            for i in range(1, len(line) - 1):
                (x, y), (x2, y2) = line[i], line[i + 1]
                w = (3.6 - 0.8 * i / len(line)) * 0.45
                pygame.draw.line(self.s, dk, self.P(x - w, y - 0.6), self.P(x + w, y + 0.9), self.lw(0.3))
                pygame.draw.line(self.s, lt, self.P(x - w * 0.5, y + 0.6), self.P(x + w * 0.2, y + 1.2), self.lw(0.25))

    def hair_front(self):
        h = self.hst
        if h['cap'] == 0 and not h['ex']:
            return
        W, hy0, sg = self.Wt, self.hy0, self.sgn
        v = self.vol()
        hl = self.hairline()
        drop = 0.7 + 0.6 * self.hlen
        # rapado (también por debajo de los lados rapados)
        if h['cap'] == 1 or h['shave']:
            bm = self.mask()
            pygame.draw.polygon(bm, WHITE, self.PP(self.outer(0.3) + hl))
            self.paint_hair(bm, [], self.hc, buzz=True)
            if h['cap'] == 1 and not h['ex']:
                return
        mk = self.mask()
        guides = []
        ropes_f = []
        curls = 0
        fr = h['fr']
        if h['cap'] >= 2:
            pygame.draw.polygon(mk, WHITE, self.PP(self.outer(v) + hl))
            if h['shave']:
                for sd in (-1, 1):
                    pygame.draw.polygon(mk, CLEAR, self.PP([(sd * 0.64 * W, -28), (sd * 2 * W, -40), (sd * 2 * W, 10), (sd * 0.64 * W, 10)]))
            if 'coronilla' in h['ex']:
                pygame.draw.ellipse(mk, CLEAR, (*self.P(-0.62 * W, -62), self.u(1.24 * W), self.u(62 + hy0 + 4)))
            # mechones del casquete: desde la raya hasta la línea del pelo
            if fr in ('raya', 'cortinas', 'flequillo', 'rizos'):
                part = (0, -40)
            elif fr == 'atras':
                part = (0, -70)
            else:
                part = (sg * 0.38 * W, -38)
            targets = hl[::2] + self.outer(v)[::3]
            for tx, ty in targets:
                if 'coronilla' in h['ex'] and abs(tx) < 0.6 * W:
                    continue
                if fr == 'atras':
                    a = (tx, ty)
                    guides.append(_qb(a, (tx * 0.9, ty - 10), (tx * 0.5, -48), 8))
                    continue
                mid = _lerp(part, (tx, ty), 0.5)
                d = math.hypot(mid[0], mid[1] + 10) or 1
                c = (mid[0] + mid[0] / d * (v + 3), mid[1] + (mid[1] + 10) / d * (v + 3))
                guides.append(_qb((part[0] + self.rnd.uniform(-2, 2), part[1]), c, (tx, ty), 10))
        if 'cresta' in h['ex']:
            crest = [(-4.5, hy0 + 1), (-5.5, -36)]
            for i in range(7):
                t = i / 6
                y = -36 - 22 * math.sin(t * math.pi) * (0.7 + 0.6 * self.hvol)
                crest.append((-5.5 + 11 * t, y - (4 if i % 2 else 0)))
            crest += [(5.5, -36), (4.5, hy0 + 1)]
            pygame.draw.polygon(mk, WHITE, self.PP(crest))
            for i in range(10):
                x = -4 + 8 * i / 9
                guides.append(_qb((x, hy0 + 1), (x * 1.3, -40), (x * 1.6, -58), 8))
        # flequillo
        if fr == 'lado':
            s_, o = sg, -sg
            pts = [(s_ * .42 * W, hy0 - 5), (s_ * .42 * W, hy0 + .5), (s_ * .1 * W, hy0 + 4 * drop), (o * .35 * W, hy0 + 7.5 * drop),
                   (o * .72 * W, hy0 + 7 * drop), (o * .95 * W, -10), (o * 1.02 * W, -16), (o * .6 * W, hy0 - 5), (0, hy0 - 6)]
            pygame.draw.polygon(mk, WHITE, self.PP(_cr(pts, 5, True)))
            bottom = _cr(pts[1:6], 4, False)
            for i in range(16):
                p = bottom[int(i / 15 * (len(bottom) - 1))]
                guides.append(_qb((s_ * .42 * W + self.rnd.uniform(-2, 2), hy0 - 6), (p[0] + s_ * 4, hy0 - 3), p, 10))
        elif fr == 'flequillo':
            yb = -12.5 + 3 * (self.hlen - 0.5)
            teeth = []
            n = 14
            for i in range(n + 1):
                x = -0.86 * W + 1.72 * W * i / n
                teeth.append((x, yb + (0 if i % 2 else -1.3) + abs(x) / W * 1.5))
            pts = [(-0.99 * W, -6)] + teeth + [(0.99 * W, -6), (0.97 * W, hy0 - 4), (0, hy0 - 6), (-0.97 * W, hy0 - 4)]
            pygame.draw.polygon(mk, WHITE, self.PP(pts))
            for x, y in teeth:
                guides.append(_qb((x * 0.9, hy0 - 6), (x, (hy0 + y) / 2), (x, y), 8))
        elif fr == 'cortinas':
            for sd in (-1, 1):
                pts = [(0, hy0 - 5), (sd * .08 * W, hy0 + 1.0), (sd * .3 * W, hy0 + 5.5 * drop), (sd * .62 * W, -9.5 + 2 * (drop - 1)),
                       (sd * .9 * W, -5), (sd * 1.0 * W, -12), (sd * .85 * W, hy0 - 3), (sd * .4 * W, hy0 - 6)]
                pygame.draw.polygon(mk, WHITE, self.PP(_cr(pts, 5, True)))
                bottom = _cr(pts[1:5], 4, False)
                for i in range(10):
                    p = bottom[int(i / 9 * (len(bottom) - 1))]
                    guides.append(_qb((sd * 1.5, hy0 - 5), (p[0] * 0.5, hy0 - 2), p, 10))
        elif fr == 'despeinado':
            for i in range(11):
                x = -0.8 * W + 1.6 * W * i / 10 + self.rnd.uniform(-1, 1)
                y0 = self.hy_at(x) - 4
                L = self.rnd.uniform(3.5, 8) * drop
                bend = self.rnd.uniform(-4, 4) - x * 0.12
                line = _qb((x, y0), (x + bend * 0.3, y0 + L * 0.6), (x + bend, y0 + 4 + L), 8)
                wd = self.rnd.uniform(3.6, 5.2)
                pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, lambda t: wd * (1 - t) ** 0.8 + 0.2)))
                guides.append(line)
            for x, y in self.outer(v)[2:-2:4]:
                d = math.hypot(x, y + 8) or 1
                nx, ny = x / d, (y + 8) / d
                L = self.rnd.uniform(1.5, 3.5)
                tx = -ny * self.rnd.uniform(-2.5, 2.5)
                pygame.draw.polygon(mk, WHITE, self.PP([(x - ny * 3.5, y + nx * 3.5), (x + ny * 3.5, y - nx * 3.5), (x + nx * L + tx, y + ny * L)]))
        elif fr == 'puntas':
            out = self.outer(v)
            for i in range(9):
                x, y = out[int((i + 0.5) / 9 * (len(out) - 1))]
                d = math.hypot(x, y + 8) or 1
                nx, ny = x / d, (y + 8) / d
                L = 3 + self.rnd.uniform(0, 3) * (0.6 + 0.8 * self.hvol)
                tip = (x + nx * L, y + ny * L)
                pygame.draw.polygon(mk, WHITE, self.PP([(x - ny * 4, y + nx * 4), (x + ny * 4, y - nx * 4), tip]))
                guides.append([(x * 0.6, y * 0.8), tip])
            for i in range(4):
                x = -0.5 * W + W * i / 3
                pygame.draw.polygon(mk, WHITE, self.PP([(x - 3.5, hy0 - 2), (x + 3.5, hy0 - 2), (x + 1.5, hy0 + 5)]))
        elif fr == 'tupe':
            k = 0.8 + 0.4 * self.hvol
            pts = [(-0.86 * W, hy0 - 1), (-0.8 * W, hy0 - 8), (-0.45 * W, -47 * k), (0.05 * W, -50.5 * k), (0.5 * W, -49 * k), (0.85 * W, -42 * k),
                   (0.95 * W, hy0 - 3), (0.6 * W, hy0 - 1), (0, hy0 + 0.5)]
            pygame.draw.polygon(mk, WHITE, self.PP(_cr(pts, 5, True)))
            for i in range(14):
                x = -0.7 * W + 1.4 * W * i / 13
                guides.append(_qb((x, hy0), (x - 4, -46 * k), (x * 0.4 + 6, -50 * k), 10))
        elif fr == 'rizos':
            for i in range(15):
                x = -0.94 * W + 1.88 * W * i / 14
                pygame.draw.circle(mk, WHITE, self.P(x, self.hy_at(x) + self.rnd.uniform(0.5, 2.5)), self.u(self.rnd.uniform(2.6, 3.6)))
            for x, y in self.outer(v)[::2]:
                pygame.draw.circle(mk, WHITE, self.P(x, y), self.u(3.4))
            curls += 1000
        elif fr == 'mechon':
            line = _cr([(sg * 0.4 * W, hy0 - 5), (0, hy0 + 3), (-sg * 0.3 * W, -6), (-sg * 0.36 * W, 4 + 6 * (self.hlen - 0.5))], 4, False)
            pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, lambda t: 10 * (1 - t) + 2)))
            guides += [[(x + j, y) for x, y in line] for j in (-3, -1, 1, 3)]
        elif fr == 'corto':
            for i in range(16):
                x = -0.8 * W + 1.6 * W * i / 15
                y = self.hy_at(x)
                pygame.draw.polygon(mk, WHITE, self.PP([(x - 1.6, y - 1), (x + 1.6, y - 1), (x + 0.6, y + 1.4)]))
        # mechones de delante a los lados
        if h['side']:
            Ly = self.back_len(h['side'])
            for sd in (-1, 1):
                if fr == 'lado' and sd == -sg and h['side'] < 2:
                    continue
                line = _cr([(sd * 0.9 * W, hy0 + 1), (sd * 1.02 * W, -8), (sd * 1.06 * W, 6), (sd * (1.08 * W + 0.05 * Ly), Ly * 0.6),
                            (sd * (1.12 * W + 0.09 * Ly), Ly)], 4, False)
                if h['tex'] == 'ondulado':
                    line = [(x + sd * 1.5 * math.sin(y * 0.25), y) for x, y in line]
                if h['tex'] == 'rastas':
                    for j in range(3):
                        rl = [(x + sd * (j * 2.8 - 1.5) + 0.3 * j * (y + 10) / 10 * sd, y + j * 1.5) for x, y in line]
                        pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(rl, lambda t: 3.6 - 0.8 * t)))
                        ropes_f.append(rl)
                    continue
                pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, lambda t: 7 + 3 * math.sin(t * math.pi) - 3 * t)))
                if h['tex'] == 'rizado':
                    for x, y in line[::2]:
                        pygame.draw.circle(mk, WHITE, self.P(x, y), self.u(4))
                guides += [[(x + j, y) for x, y in line] for j in (-2.5, -0.8, 0.8, 2.5)]
        tl = 0.6 + 0.8 * self.hlen
        ties = []
        if 'coleta' in h['ex']:
            s_ = -sg
            line = _cr([(s_ * 0.92 * W, -4), (s_ * 1.12 * W, 12), (s_ * 1.2 * W, 30), (s_ * 1.12 * W, 30 + 30 * tl)], 4, False)
            pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, lambda t: 9 + 2 * math.sin(t * math.pi) - 6 * t ** 2)))
            guides += [[(x + j, y) for x, y in line] for j in (-2.5, -0.8, 0.8, 2.5)]
            ties.append((s_ * 0.97 * W, 0, 4.5, 2.6))
        if 'coleta_alta' in h['ex']:
            pygame.draw.circle(mk, WHITE, self.P(0, -46), self.u(4.4))
            ties.append((0, -43.5, 6, 2.4))
        if 'mono' in h['ex'] or 'samurai' in h['ex']:
            r = 8 * (0.8 + 0.4 * self.hvol) if 'mono' in h['ex'] else 5.5
            cy_ = -46 - r * 0.5
            pygame.draw.circle(mk, WHITE, self.P(0, cy_), self.u(r))
            for i in range(10):
                a = i / 10 * math.tau
                guides.append([(math.cos(a + d) * r * 0.9 * (1 - d / 3), cy_ + math.sin(a + d) * r * 0.9 * (1 - d / 3)) for d in (0, 0.6, 1.2, 1.8)])
            ties.append((0, cy_ + r * 0.85, r * 1.1, 2.4))
        if 'trenza' in h['ex'] or 'trenzas' in h['ex']:
            sides = (-sg,) if 'trenza' in h['ex'] else (-1, 1)
            for sd in sides:
                y0, y1 = 0, 2 + 60 * tl
                x0, x1 = sd * 0.97 * W, sd * 1.1 * W
                n = 9
                for i in range(n):
                    a = _lerp((x0, y0), (x1, y1), i / n)
                    b = _lerp((x0, y0), (x1, y1), (i + 1) / n)
                    w = 5.2 * (1 - 0.3 * i / n)
                    off = w * 0.45 * (1 if i % 2 else -1)
                    pygame.draw.polygon(mk, WHITE, self.PP(_cr([(a[0] - off, a[1]), (b[0] + off, b[1] + 1.5), (b[0] - off * 0.3, b[1] + 2), (a[0] - off * 1.4, a[1] + 1)], 3, True)))
                    pygame.draw.ellipse(mk, WHITE, (*self.P(a[0] - w * 0.55, a[1]), self.u(w * 1.1), self.u((y1 - y0) / n + 2)))
                    guides.append([(a[0] - off, a[1]), (b[0] + off, b[1] + 1.5)])
                pygame.draw.polygon(mk, WHITE, self.PP([(x1 - 2, y1 + 1), (x1 + 2, y1 + 1), (x1 + 0.5, y1 + 7)]))
                ties.append((x1, y1, 4, 2.2))
                line = [(x0 * 0.98, -16), (x0, y0)]
                pygame.draw.polygon(mk, WHITE, self.PP(_ribbon(line, [7, 6])))
        if 'coletas' in h['ex']:
            for sd in (-1, 1):
                ties.append((sd * 0.9 * W, -23, 3.6, 3.6))
        # sombra del pelo sobre la frente
        sh = self.soft(mk, 1.3)
        dk = self.layer((0, 0, 0, 255))
        dk.blit(sh, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        dk.set_alpha(110)
        tmp = self.layer()
        tmp.blit(dk, (0, int(self.u(1.6))))
        _mul(tmp, self.fmask)
        self.s.blit(tmp, (0, 0))
        tex = h['tex']
        self.paint_hair(mk, guides, self.hc, curls=curls + (400 if tex == 'rizado' else 0),
                        shine=(-W * 0.15, -30 if 'tupe' != fr else -40, W * 0.75, 11))
        self.ropes(ropes_f)
        for x, y, w, hh in ties:
            pygame.draw.ellipse(self.s, (54, 36, 28), (*self.P(x - w / 2, y - hh / 2), self.u(w), self.u(hh)))
            pygame.draw.ellipse(self.s, (110, 80, 56), (*self.P(x - w / 2 + 0.4, y - hh / 2 + 0.2), self.u(w * 0.6), self.u(hh * 0.4)))


# ------------------------------------------------------------------ uso
def render(look, origin='caballero', size=(300, 360), bg=True, cols=None, st=None, fast=False):
    """Retrato hecho (y guardado en caché). Devuelve (superficie, datos para parpadear)."""
    w, h = int(size[0]), int(size[1])
    key = (tuple(sorted(A.clean(look).items())), origin, w, h, bg, tuple(map(tuple, cols)) if cols else None,
           tuple(sorted((k, str(v)) for k, v in st.items())) if st is not None else None, fast)
    if key in _CACHE:
        return _CACHE[key]
    ss = 1 if fast else 2 if w >= 160 else 3 if w >= 80 else 5
    r = _R(look, origin, w * ss, h * ss, cols, bg, st)
    big = r.draw()
    img = pygame.transform.smoothscale(big, (w, h))
    k = 1.0 / ss
    blink = [([(x * k, y * k) for x, y in poly], [(x * k, y * k) for x, y in low]) for poly, low in getattr(r, 'blink', [])]
    res = (img, blink, shade(r.skin, 0.92))
    if len(_CACHE) > 40:
        _CACHE.pop(next(iter(_CACHE)))
    _CACHE[key] = res
    return res


def draw(s, rect, look, origin='caballero', t=0.0, bg=True, cols=None, st=None, fast=False):
    """Dibuja el retrato en rect. fast: a menos resolución (para cuando se arrastra un deslizador)."""
    rect = pygame.Rect(rect)
    img, blink, sk = render(look, origin, rect.size, bg, cols, st, fast)
    s.blit(img, rect.topleft)
    if blink and (t % 4.6) > 4.46:
        for poly, low in blink:
            pts = [(rect.x + x, rect.y + y) for x, y in poly]
            pygame.draw.polygon(s, sk, pts)
            pygame.draw.lines(s, (40, 28, 26), False, [(rect.x + x, rect.y + y) for x, y in low], max(1, rect.w // 160))
