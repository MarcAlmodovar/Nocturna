# -*- coding: utf-8 -*-
"""Modo historia en el cliente (H1): minimapa por trozos, mapa del mundo con zonas por descubrir,
avisos de región y precarga de trozos al moverse."""
import math
import os
import pygame
from data import *
import mundo
import historia_guardado as hg
import ui

OV = 576                 # resolución del mapa general (16 casillas por píxel)
DISC = 96                # casillas por celda de descubrimiento
NDISC = mundo.WORLD // DISC
WORLD_NAME = 'Las Tierras de Manolo'


def overview_surface():
    """Mapa general del mundo; se calcula una vez y se guarda en disco."""
    path = os.path.join(hg.SAVE_DIR, f'mapa_mundo_v{mundo.VERSION}_{OV}.png')
    try:
        s = pygame.image.load(path)
        if s.get_size() == (OV, OV):
            return s
    except (pygame.error, FileNotFoundError, OSError):
        pass
    s = pygame.image.frombytes(mundo.overview(OV), (OV, OV), 'RGB')
    try:
        os.makedirs(hg.SAVE_DIR, exist_ok=True)
        pygame.image.save(s, path)
    except (pygame.error, OSError):
        pass
    return s


class StoryUI:
    def story_client_init(self):
        self.st_mini = {}
        self.st_map = hg.load_map()
        self.st_seen = set(tuple(c) for c in self.st_map.get('seen', []))
        self.st_sites = set(int(i) for i in self.st_map.get('sites', []) if isinstance(i, int))
        self.st_seen_dirty = True
        self.st_disc_t = 0.0
        self.st_save_t = 20.0
        self.st_ov = overview_surface()
        self.st_big = None
        pal = [(0, 0, 0)] * 256
        for t, c in TILE_COLORS.items():
            pal[t] = c
            pal[t + 32] = gfx_shade(c, 0.66)
        pal[T_DEEP] = pal[T_DEEP + 32] = (16, 30, 58)
        self.st_pal = pal
        self.story_discover(force=True)

    # ------------------------------------------------------------ descubrir
    def story_discover(self, force=False):
        cx, cy = int(self.px // TILE // DISC), int(self.py // TILE // DISC)
        new = False
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                c = (cx + ox, cy + oy)
                if 0 <= c[0] < NDISC and 0 <= c[1] < NDISC and c not in self.st_seen:
                    self.st_seen.add(c)
                    new = True
        if new or force:
            self.st_seen_dirty = True

    def story_save_map(self):
        self.st_map['seen'] = sorted(self.st_seen)
        self.st_map['sites'] = sorted(self.st_sites)
        hg.save_map(self.st_map)

    def story_update(self, dt):
        self.st_disc_t -= dt
        if self.st_disc_t <= 0:
            self.st_disc_t = 0.5
            self.story_discover()
            tx, ty = self.px / TILE, self.py / TILE
            for st in self.gm.sites_near(self.px, self.py):
                if st['id'] not in self.st_sites and abs(st['x'] - tx) < 28 and abs(st['y'] - ty) < 22:
                    self.st_sites.add(st['id'])
                    self.notify(f"Descubierto: {st['name']}", (240, 220, 160))
                    self.sfx.play('ui', 0.4)
        self.st_save_t -= dt
        if self.st_save_t <= 0:
            self.st_save_t = 20.0
            self.story_save_map()
        self.story_prefetch()

    def story_prefetch(self):
        """Avanza un poco la generación de los trozos cercanos que falten y prepara uno ya generado."""
        tx, ty = int(self.px // TILE), int(self.py // TILE)
        if mundo.prefetch(tx, ty):
            return
        gx, gy = tx // mundo.GCH, ty // mundo.GCH
        for oy in (-1, 0, 1, -2, 2):
            for ox in (-1, 0, 1, -2, 2):
                k = (gx + ox, gy + oy)
                if 0 <= k[0] < mundo.NGC and 0 <= k[1] < mundo.NGC and not self.gm.has_chunk(*k):
                    self.gm.chunk(*k)
                    return

    # ------------------------------------------------------------ minimapa
    def story_chunk_img(self, gx, gy):
        k = (gx, gy)
        im = self.st_mini.get(k)
        if im is not None:
            return im
        if not (0 <= gx < mundo.NGC and 0 <= gy < mundo.NGC):
            return None
        if not self.gm.has_chunk(gx, gy):
            return None
        c = self.gm.chunk(gx, gy)
        t, s = c[0], c[3]
        buf = bytes(a + 32 if (b and a not in SOLID_TILES) else a for a, b in zip(t, s))
        im = pygame.image.frombytes(buf, (mundo.GCH, mundo.GCH), 'P')
        im.set_palette(self.st_pal)
        im = im.convert()
        self.st_mini[k] = im
        if len(self.st_mini) > 120:
            self.st_mini.pop(next(iter(self.st_mini)))
        return im

    def story_decor_changed(self, tx, ty):
        self.st_mini.pop((tx // mundo.GCH, ty // mundo.GCH), None)

    def story_minimap(self, mm, ox, oy, sc):
        """Dibuja el terreno del minimapa (sc píxeles por casilla) con su esquina en el mundo (ox, oy) en píxeles de minimapa."""
        N = mundo.GCH
        size = mm.get_width()
        g0x, g0y = int(ox / sc) // N, int(oy / sc) // N
        g1x, g1y = int((ox + size) / sc) // N, int((oy + size) / sc) // N
        for gy in range(g0y, g1y + 1):
            for gx in range(g0x, g1x + 1):
                im = self.story_chunk_img(gx, gy)
                X, Y = gx * N * sc - ox, gy * N * sc - oy
                if im is None:
                    pygame.draw.rect(mm, (34, 30, 28), (X, Y, N * sc, N * sc))
                    continue
                if sc != 1:
                    im = pygame.transform.scale(im, (N * sc, N * sc))
                mm.blit(im, (X, Y))

    # ------------------------------------------------------------ mapa grande
    def story_big_map(self):
        if self.st_big is not None and not self.st_seen_dirty:
            return self.st_big
        self.st_seen_dirty = False
        size = self.MAP_SIZE
        base = pygame.transform.smoothscale(self.st_ov, (size, size))
        fog = pygame.Surface((NDISC, NDISC), pygame.SRCALPHA)
        fog.fill((22, 18, 14, 255))
        for (x, y) in self.st_seen:
            fog.set_at((x, y), (0, 0, 0, 0))
        fog = pygame.transform.smoothscale(fog, (size, size))
        base.blit(fog, (0, 0))
        # pergamino: tono cálido general
        tint = pygame.Surface((size, size), pygame.SRCALPHA)
        tint.fill((60, 40, 10, 34))
        base.blit(tint, (0, 0))
        self.st_big = base
        return base

    def story_site_icon(self, mm, st, X, Y, k=1.0):
        kind = st['k']
        done = st.get('chest') is not None and st['chest'] in self.opened
        col = SITE_COLS.get(kind, (200, 200, 200))
        if done:
            col = (col[0] // 2 + 50, col[1] // 2 + 50, col[2] // 2 + 50)
        d = 3.5 * k
        dark = (24, 18, 14)
        if kind == 'campamento':
            pts = [(X, Y - d - 1), (X + d + 1, Y + d), (X - d - 1, Y + d)]
            pygame.draw.polygon(mm, dark, [(a + (1 if a > X else -1), b + 1) for a, b in pts])
            pygame.draw.polygon(mm, col, pts)
        elif kind in ('ruina', 'torre', 'mina'):
            r = pygame.Rect(0, 0, d * 2, d * (2.8 if kind == 'torre' else 2))
            r.center = (X, Y)
            pygame.draw.rect(mm, dark, r.inflate(2, 2))
            pygame.draw.rect(mm, col, r)
        elif kind == 'cementerio':
            pygame.draw.line(mm, dark, (X, Y - d - 1), (X, Y + d + 1), 4)
            pygame.draw.line(mm, col, (X, Y - d), (X, Y + d), 2)
            pygame.draw.line(mm, col, (X - d * 0.7, Y - d * 0.3), (X + d * 0.7, Y - d * 0.3), 2)
        elif kind == 'santuario':
            pts = [(X, Y - d), (X + d, Y), (X, Y + d), (X - d, Y)]
            pygame.draw.polygon(mm, dark, pts, 3)
            pygame.draw.polygon(mm, col, pts)
        elif kind == 'circulo':
            pygame.draw.circle(mm, dark, (X, Y), d + 1, 3)
            pygame.draw.circle(mm, col, (X, Y), d, 2)
        else:
            pygame.draw.circle(mm, dark, (X, Y), d + 1)
            pygame.draw.circle(mm, col, (X, Y), d)

    def story_place_seen(self, p):
        c = (p['x'] // DISC, p['y'] // DISC)
        return c in self.st_seen

    def story_map_labels(self, mm, fz, ox, oy):
        spots = []
        for p in mundo.PLACES:
            if self.story_place_seen(p):
                spots.append((p, p['x'] * TILE * fz - ox, p['y'] * TILE * fz - oy))
        # nombres de región (debajo), apartados de los pueblos
        for i, r in enumerate(mundo.REGIONS):
            cx, cy = mundo.plan().centers[i]
            c = (int(cx) // DISC, int(cy) // DISC)
            if not any((c[0] + a, c[1] + b) in self.st_seen for a in (-2, 0, 2) for b in (-2, 0, 2)):
                continue
            X, Y = cx * TILE * fz - ox, cy * TILE * fz - oy - 22
            for _ in range(4):
                if any(abs(X - sx) < 150 and -14 < sy - Y < 34 for _, sx, sy in spots):
                    Y -= 26
            self.F.blit(mm, 'med', r[1].split(',')[0].upper(), X, Y, (255, 240, 205), 'c', alpha=140)
        for p, X, Y in spots:
            big = p['plan'] in ('castillo', 'coliseo') or p['k'] == 'solmeria'
            pygame.draw.rect(mm, (40, 30, 24), (X - 4, Y - 4, 8, 8))
            pygame.draw.rect(mm, (230, 200, 140) if big else (200, 180, 140), (X - 3, Y - 3, 6, 6))
            self.F.blit(mm, 'small' if big else 'tiny', p['name'], X, Y + 7, (245, 232, 200), 'tc')

    def story_draw_bigmap(self, s):
        size, z, f, crop, x0, y0 = self.map_geom()
        ui.dim(s, 140)
        big = self.story_big_map()
        if crop.w >= size:
            mm = big.copy()
        else:
            mm = pygame.transform.smoothscale(big.subsurface(crop), (size, size))
        fz = f * z
        ox, oy = crop.x * z, crop.y * z
        self.story_map_labels(mm, fz, ox, oy)
        P = mundo.plan()
        for sid in self.st_sites:
            st = P.sites[sid]
            X, Y = st['x'] * TILE * fz - ox, st['y'] * TILE * fz - oy
            if -6 < X < size + 6 and -6 < Y < size + 6:
                self.story_site_icon(mm, st, X, Y, 1.0 if z < 2 else 1.4)
        for (x, y) in self.gm.graces:
            if (int(x // TILE) // DISC, int(y // TILE) // DISC) in self.st_seen:
                X, Y = x * fz - ox, y * fz - oy
                pygame.draw.polygon(mm, (255, 210, 90), [(X, Y - 5), (X + 4, Y), (X, Y + 5), (X - 4, Y)])
        X, Y = self.px * fz - ox, self.py * fz - oy
        a = self.facing
        k = 1.6
        pygame.draw.polygon(mm, (255, 255, 255), [(X + math.cos(a) * 6 * k, Y + math.sin(a) * 6 * k), (X + math.cos(a + 2.5) * 4 * k, Y + math.sin(a + 2.5) * 4 * k),
                                                  (X + math.cos(a - 2.5) * 4 * k, Y + math.sin(a - 2.5) * 4 * k)])
        for v in self.others.values():
            if v.d[0] != self.myid:
                pygame.draw.circle(mm, (100, 200, 255), (v.x * fz - ox, v.y * fz - oy), 4)
        self.draw_map_mark(mm, fz, ox, oy, 1.3)
        ui.panel(s, (x0 - 14, y0 - 48, size + 28, size + 96), 240)
        s.blit(mm, (x0, y0))
        pygame.draw.rect(s, ui._shade(ui.GOLD, 0.6), (x0, y0, size, size), 1)
        self.F.blit(s, 'med', WORLD_NAME, x0 + size / 2, y0 - 40, (240, 225, 190), 'tc')
        self.F.blit(s, 'tiny', f'x{z:.1f}', x0 + size - 4, y0 - 20, ui.DIM, 'tr')
        here = self.gm.region_name(self.px, self.py)
        pct = 100 * len(self.st_seen) / (NDISC * NDISC)
        self.F.blit(s, 'small', f'Estás en: {here}   ·   Explorado {pct:.0f}%', x0 + size / 2, y0 + size + 12, (220, 210, 190), 'tc')
        self.F.blit(s, 'tiny', f'◆ Gracia  ■ Pueblo  ▲ Campamento  ● Mercader / guarida  ✚ Cementerio   ·   Lugares descubiertos: {len(self.st_sites)}'
                    '   ·   Rueda: zoom  Clic: marca', x0 + size / 2, y0 + size + 34, ui.DIM, 'tc')


SITE_COLS = {'campamento': (235, 140, 60), 'ruina': (175, 172, 180), 'torre': (200, 190, 170), 'cementerio': (235, 235, 245),
             'santuario': (150, 210, 255), 'circulo': (190, 120, 255), 'mina': (170, 120, 80), 'mercader': (255, 205, 70),
             'guarida': (230, 70, 60)}


def gfx_shade(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k))
