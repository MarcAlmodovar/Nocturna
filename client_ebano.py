# -*- coding: utf-8 -*-
"""Modo historia: Ébano, la Dama de Cera, en el cliente (mixin de GameClient). Datos e historia en ebano.py.

- Su muñeco es una vecina más (vecinos.py); aquí, su velo de encaje y su máscara de cera (hair_fn) y las velas de su casa.
- Con [1] en su diálogo, «Canta para mí»: se abre el panel de subir de nivel (client_story, pestaña 'lvl') con su cara y
  lo que canta. Al cerrarlo se cierra todo (no hay menú de gracia detrás).
"""
import math
import random
import pygame
import ebano as EB

W, H = 1280, 720

# velas alrededor de ella (píxeles desde sus pies): detrás, a los lados y una delante, en el suelo
CANDLES = [(-44, -22, 14), (-30, -34, 10), (-12, -40, 16), (14, -40, 12), (32, -32, 15), (46, -20, 9), (-40, 10, 8),
           (38, 12, 11)]


def veil_hair(col, veil, mask):
    """Pelo negro largo, el velo de encaje que cae hasta los hombros y la máscara de cera sobre los ojos."""
    def fn(s, x, hy, dx, dy, back, ex, hr, k, C):
        if back:
            pygame.draw.circle(s, C(col), (x, hy - 0.5 * k), hr)
        else:
            pygame.draw.ellipse(s, C(col), (x - hr, hy - hr - 1 * k, hr * 2, hr * 1.05))
            # la máscara: una banda de cera pálida sobre los ojos, con un goterón que baja por la mejilla
            mw = hr * (1.5 - 0.5 * abs(dx))
            mx = ex - mw / 2
            pygame.draw.ellipse(s, C(mask), (mx, hy - 2.2 * k, mw, 4.4 * k))
            pygame.draw.ellipse(s, C(tuple(int(c * 0.82) for c in mask)), (mx, hy - 2.2 * k, mw, 4.4 * k), 1)
            pygame.draw.line(s, C(mask), (ex + 2 * k, hy + 1.5 * k), (ex + 2.4 * k, hy + 4.5 * k), max(1, int(1.3 * k)))
        # el velo: encaje negro desde lo alto de la cabeza hasta los hombros, por los dos lados
        top = hy - hr - 1.5 * k
        for sd in (-1, 1):
            pts = [(x + sd * hr * 0.3, top), (x + sd * (hr + 1.5 * k), hy - 2 * k), (x + sd * (hr + 3 * k), hy + 9 * k),
                   (x + sd * (hr - 1 * k), hy + 10 * k), (x + sd * (hr - 2 * k), hy + 1 * k)]
            pygame.draw.polygon(s, C(veil), pts)
        pygame.draw.ellipse(s, C(veil), (x - hr - 1 * k, top, hr * 2 + 2 * k, hr * 0.9))
        # el borde de encaje: puntitos más claros
        lc = C(tuple(min(255, c + 46) for c in veil))
        for i in range(5):
            for sd in (-1, 1):
                pygame.draw.circle(s, lc, (x + sd * (hr + 2.6 * k), hy + (1 + i * 2) * k), max(1, int(0.6 * k)))
        if back:
            pygame.draw.polygon(s, C(veil), [(x - hr - 1 * k, hy - 2 * k), (x + hr + 1 * k, hy - 2 * k),
                                             (x + hr + 3 * k, hy + 11 * k), (x - hr - 3 * k, hy + 11 * k)])
    return fn


class EbanoUI:
    def eb_npc(self):
        for n in self.vc_all():
            if n.get('k') == 'ebano':
                return n
        return None

    def eb_vc_option(self, n):
        if n.get('k') != 'ebano':
            return None
        import llama as LL
        t = self.me.get('a2t', 0)
        if t == 0 and 'ilse' in (self.me.get('jd') or []):      # II-f2: lo de Tilo, y [2] para que cante
            return ('a2', 'tilo', LL.OPC_TILO, 'ebano', LL.OPC_CANTA)
        if t == 2:
            return ('a2', 'tilo_cinta', LL.OPC_CINTA, 'ebano', LL.OPC_CANTA)
        return ('ebano',)

    def eb_open(self):
        """[1] con Ébano: canta, y se abre el panel de subir de nivel."""
        import personaje as pj
        self.vc_dlg = None
        self.grace_menu = True
        self.st_g = {'tab': 'lvl', 'add': {a: 0 for a in pj.ATTRS}, 'sel': 0, 'scroll': 0, 'who': 'ebano',
                     'line': EB.sing_line(self.rng)}
        self.st_g_hit = []
        self.sfx.play('grace', 0.5)
        n = self.eb_npc()
        if n is not None:
            for _ in range(18):
                a = self.rng.uniform(0, math.tau)
                self.parts.add(n['x'] + math.cos(a) * 30, n['y'] + math.sin(a) * 12 - 20, 0, -self.rng.uniform(15, 45), 1.8,
                               2, (255, 226, 170), 1)

    def eb_sang(self):
        """Ha subido de nivel con ella: lo que dice al acabar."""
        if self.st_g.get('who') == 'ebano':
            self.st_g['line'] = random.choice(EB.DONE)

    def eb_draw_panel(self, s, x0, y0, w_, h_):
        """Su cara y lo que canta, abajo a la derecha del panel de subir de nivel."""
        g = self.st_g
        px_, py_ = x0 + 480, y0 + 362
        self.cf_draw(s, 'ebano', px_, py_, 84, 100)
        from client import wrap
        y = py_ + 4
        self.F.blit(s, 'small', 'Ébano', px_ + 96, y, (240, 210, 140))
        for row in wrap('«' + g.get('line', '') + '»', self.F.f['small'], w_ - 480 - 130):
            y += 20
            self.F.blit(s, 'small', row, px_ + 96, y, (226, 218, 200))

    def eb_items(self, ox, oy):
        n = self.eb_npc()
        if n is None or not (-200 < n['x'] - ox < W + 200 and -200 < n['y'] - oy < H + 200):
            return []
        return [(n['y'] - 41, 4, (lambda s, ox_, oy_, li, gl, n=n: self.eb_draw_candles(s, n, ox_, oy_, li)))]

    def eb_draw_candles(self, s, n, ox, oy, lights):
        lights.append((n['x'], n['y'] - 20, 150, (255, 196, 120)))
        for i, (dx, dy, hgt) in enumerate(CANDLES):
            x, y = n['x'] + dx - ox, n['y'] + dy - oy
            pygame.draw.rect(s, (226, 214, 186), (x - 2, y - hgt, 5, hgt))
            pygame.draw.ellipse(s, (236, 226, 200), (x - 4, y - 2, 9, 4))           # la cera derretida en el suelo
            f = 0.6 + 0.4 * math.sin(self.t * 7 + i * 1.7)
            pygame.draw.ellipse(s, (255, int(170 + 60 * f), 80), (x - 1.5, y - hgt - 6 - f, 4, 6 + f))
