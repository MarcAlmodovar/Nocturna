# -*- coding: utf-8 -*-
"""Modo historia en el cliente (H1): minimapa por trozos, mapa del mundo con zonas por descubrir,
avisos de región y precarga de trozos al moverse."""
import math
import os
import pygame
from data import *
import mundo
import gfx
import personaje as pj
W, H = 1280, 720
from ui import GOLD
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
        """Nombres de lugares y regiones sin pisarse (la colocación se guarda mientras no cambie la vista)."""
        size = mm.get_width()
        key = (round(fz, 7), ox, oy, size, len(self.st_seen))
        lay = getattr(self, 'st_lab', None)
        if lay is None or lay[0] != key:
            lay = self.st_lab = (key, self.story_label_layout(fz, ox, oy, size))
        places, regions = lay[1]
        for fk, lines, X, Y in regions:
            h = self.F.f[fk].get_height() - 4
            for j, t in enumerate(lines):
                self.F.blit(mm, fk, t, X, Y + (j - (len(lines) - 1) / 2) * h, (255, 240, 205), 'c', alpha=150)
        for p, X, Y, big, (tx, ty) in places:
            pygame.draw.rect(mm, (40, 30, 24), (X - 4, Y - 4, 8, 8))
            pygame.draw.rect(mm, (230, 200, 140) if big else (200, 180, 140), (X - 3, Y - 3, 6, 6))
            self.F.blit(mm, 'small' if big else 'tiny', p['name'], tx, ty, (245, 232, 200))

    def story_label_layout(self, fz, ox, oy, size):
        """Coloca primero los nombres de los lugares (debajo, encima o a un lado de su marca) y después el de cada región en
        el hueco libre más cercano a su centro que quede dentro de la región (en una o dos líneas)."""
        P = mundo.plan()
        R = pygame.Rect
        used = []          # (rect, peso): textos pesan mucho, marcas poco

        def cost(r):
            c = 0.0
            for o, wgt in used:
                if r.colliderect(o):
                    c += r.clip(o).width * r.clip(o).height * wgt
            if r.left < 0 or r.top < 0 or r.right > size or r.bottom > size:
                c += 5000
            return c
        # marcas (gracias, lugares, sitios)
        for (x, y) in self.gm.graces:
            if (int(x // TILE) // DISC, int(y // TILE) // DISC) in self.st_seen:
                used.append((R(x * fz - ox - 6, y * fz - oy - 7, 12, 14), 6.0))
        for (lx, ly), lr in P.lakes:
            X, Y = lx * TILE * fz - ox, ly * TILE * fz - oy
            used.append((R(X - 15, Y - 15, 30, 30), 6.0))
        for sid in self.st_sites:
            st = P.sites[sid]
            used.append((R(st['x'] * TILE * fz - ox - 15, st['y'] * TILE * fz - oy - 15, 30, 30), 6.0))
        spots = []
        for p in mundo.PLACES:
            if self.story_place_seen(p):
                X, Y = p['x'] * TILE * fz - ox, p['y'] * TILE * fz - oy
                if not (-6 < X < size + 6 and -6 < Y < size + 6):
                    continue
                used.append((R(X - 6, Y - 6, 12, 12), 6.0))
                spots.append((p, X, Y))
        # nombres de lugares: el sitio de cada uno con menos choques
        places = []
        for p, X, Y in sorted(spots, key=lambda q: (q[0]['plan'] not in ('castillo', 'coliseo') and q[0]['k'] != 'solmeria', q[2])):
            big = p['plan'] in ('castillo', 'coliseo') or p['k'] == 'solmeria'
            w, h = self.F.f['small' if big else 'tiny'].size(p['name'])
            cands = [(X - w / 2, Y + 7), (X - w / 2, Y - 7 - h), (X + 8, Y - h / 2), (X - 8 - w, Y - h / 2),
                     (X - w / 2, Y + 7 + h), (X - w / 2, Y - 7 - 2 * h)]
            best = min(cands, key=lambda c: cost(R(c[0] - 2, c[1], w + 4, h)) + 30 * cands.index(c))
            r = R(best[0] - 2, best[1], w + 4, h)
            used.append((r, 8.0))
            places.append((p, X, Y, big, best))
        # nombres de región (la frontera se mira como la dibuja mundo.overview, con su ondulación)
        memo = self.__dict__.setdefault('st_regmemo', {})

        def reg_at(tx, ty):
            c = (int(tx) // 16, int(ty) // 16)
            v = memo.get(c)
            if v is None:
                x, y = c[0] * 16 + 8, c[1] * 16 + 8
                ri, bd = P.region(x + (mundo.fbm(x, y, 220, 11, 2) - 0.5) * 120, y + (mundo.fbm(x, y, 220, 23, 2) - 0.5) * 120)
                v = memo[c] = ri if bd > 25 and P.land(x, y) > 10 else -1
            return v
        regions = []
        for i, rg in enumerate(mundo.REGIONS):
            cx, cy = P.centers[i]
            c = (int(cx) // DISC, int(cy) // DISC)
            if not any((c[0] + a, c[1] + b) in self.st_seen for a in (-2, 0, 2) for b in (-2, 0, 2)):
                continue
            name = rg[1].split(',')[0].upper()
            words = name.split()
            variants = [('med', [name], 0)]
            if len(words) > 1:
                cut = min(range(1, len(words)), key=lambda k: abs(len(' '.join(words[:k])) - len(' '.join(words[k:]))))
                variants.append(('med', [' '.join(words[:cut]), ' '.join(words[cut:])], 250))
                variants.append(('reg', [' '.join(words[:cut]), ' '.join(words[cut:])], 700))
            variants.append(('reg', [name], 600))
            X0, Y0 = cx * TILE * fz - ox, cy * TILE * fz - oy
            best, bc = None, 1e18
            for fk, lines, pen in variants:
                F = self.F.f[fk]
                w = max(F.size(t)[0] for t in lines)
                h = (F.get_height() - 4) * len(lines)
                for rad in (0, 20, 40, 62, 86, 112, 140, 170, 205, 240):
                    for k in range(1 if rad == 0 else 16):
                        ang = k / 16 * math.tau
                        X, Y = X0 + math.cos(ang) * rad, Y0 + math.sin(ang) * rad * 0.8
                        r = R(X - w / 2, Y - h / 2, w, h)
                        # que el nombre quede dentro de su región y en tierra
                        bad = 0
                        for px_ in (r.left, X, r.right):
                            for py_ in (r.top, r.bottom):
                                if reg_at((px_ + ox) / (fz * TILE), (py_ + oy) / (fz * TILE)) != i:
                                    bad += 1
                        sc = cost(r) * 2 + bad * 3000 + rad * 4 + pen
                        if sc < bc:
                            best, bc = (fk, lines, X, Y, r), sc
            fk, lines, X, Y, r = best
            used.append((r, 4.0))
            regions.append((fk, lines, X, Y))
        return places, regions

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

    def story_hud_portrait(self, lk):
        """Retrato redondo del personaje propio para el marco del HUD (se guarda hecho)."""
        key = (lk[0], tuple(sorted(lk[1].items())), tuple(sorted((lk[2] or {}).items())) if len(lk) > 2 else ())
        c = getattr(self, 'st_hudp', None)
        if c and c[0] == key:
            return c[1]
        import heroe
        big = pygame.Surface((160, 160), pygame.SRCALPHA)
        heroe.draw_portrait(big, (0, -6, 160, 200), lk[1], lk[0], 0.0, arm=lk[2] if len(lk) > 2 else None)
        img = pygame.transform.smoothscale(big, (76, 76))
        mask = pygame.Surface((76, 76), pygame.SRCALPHA)
        pygame.draw.circle(mask, (255, 255, 255, 255), (38, 38), 37)
        img.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        self.st_hudp = (key, img)
        return img

    # ------------------------------------------------------------ Lugar de Gracia (H2)
    def story_grace_open(self):
        # al sentarte: la luz de la gracia sube a tu alrededor
        for _ in range(26):
            a_ = self.rng.uniform(0, 6.283)
            self.parts.add(self.px + math.cos(a_) * 24, self.py + math.sin(a_) * 10, 0, -self.rng.uniform(20, 70), 1.6, 3,
                           (255, 220, 140), 1)
        self.st_g = {'tab': 'menu', 'add': {a: 0 for a in pj.ATTRS}, 'sel': 0, 'scroll': 0}
        self.st_g_hit = []

    def story_grace_cost(self, me):
        """Nivel nuevo y coste total de los puntos repartidos."""
        pc = me.get('pc') or {}
        lv = me['lvl']
        n = sum(self.st_g['add'].values())
        return lv + n, sum(pj.level_cost(lv + i) for i in range(n))

    def story_grace_do(self, act):
        g = self.st_g
        me = self.me
        if self.mg_grace_do(act):
            return
        if act == 'lvl':
            g['tab'], g['sel'] = 'lvl', 0
        elif act == 'travel':
            g['tab'], g['sel'], g['scroll'] = 'travel', 0, 0
        elif act in ('exit', 'back'):
            if g['tab'] == 'menu' or act == 'exit':
                self.grace_menu = False
            else:
                g['tab'], g['sel'] = 'menu', 0
                g['add'] = {a: 0 for a in pj.ATTRS}
        elif isinstance(act, tuple) and act[0] in ('+', '-'):
            a = act[1]
            pc = me.get('pc') or {}
            cur = pc.get('a', {}).get(a, 10) + g['add'][a]
            if act[0] == '+':
                _, cost = self.story_grace_cost(me)
                nxt = pj.level_cost(me['lvl'] + sum(g['add'].values()))
                if cur < pj.ATTR_MAX and me['ru'] >= cost + nxt:
                    g['add'][a] += 1
                else:
                    self.sfx.play('ui', 0.2)
                    return
            elif g['add'][a] > 0:
                g['add'][a] -= 1
            self.sfx.play('ui', 0.4)
            return
        elif act == 'ok':
            add = {a: n for a, n in g['add'].items() if n > 0}
            if add:
                self.pending_ev.append(['lvlup', add])
                self.sfx.play('grace', 0.6)
                g['add'] = {a: 0 for a in pj.ATTRS}
            return
        elif isinstance(act, tuple) and act[0] == 'go':
            from client import mundo_grace_name
            self.tr_start(['travel', act[1]], mundo_grace_name(act[1]))
            self.grace_menu = False
        self.sfx.play('ui')

    def story_grace_key(self, k):
        g = self.st_g
        if k in (pygame.K_ESCAPE, pygame.K_e):
            self.story_grace_do('back' if k == pygame.K_ESCAPE else 'exit')
            return
        if g['tab'] in ('mem', 'fl'):
            self.mg_grace_key(k)
            return
        if g['tab'] == 'menu':
            opts = [a for _, a in GRACE_OPTS]
            if k in (pygame.K_UP, pygame.K_w):
                g['sel'] = (g['sel'] - 1) % len(opts)
            elif k in (pygame.K_DOWN, pygame.K_s):
                g['sel'] = (g['sel'] + 1) % len(opts)
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.story_grace_do(opts[g['sel']])
        elif g['tab'] == 'lvl':
            if k in (pygame.K_UP, pygame.K_w):
                g['sel'] = (g['sel'] - 1) % len(pj.ATTRS)
            elif k in (pygame.K_DOWN, pygame.K_s):
                g['sel'] = (g['sel'] + 1) % len(pj.ATTRS)
            elif k in (pygame.K_RIGHT, pygame.K_d, pygame.K_PLUS, pygame.K_KP_PLUS):
                self.story_grace_do(('+', pj.ATTRS[g['sel']]))
            elif k in (pygame.K_LEFT, pygame.K_a, pygame.K_MINUS, pygame.K_KP_MINUS):
                self.story_grace_do(('-', pj.ATTRS[g['sel']]))
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self.story_grace_do('ok')
        elif g['tab'] == 'travel':
            lst = self.story_grace_list()
            if not lst:
                return
            if k in (pygame.K_UP, pygame.K_w):
                g['sel'] = (g['sel'] - 1) % len(lst)
            elif k in (pygame.K_DOWN, pygame.K_s):
                g['sel'] = (g['sel'] + 1) % len(lst)
            elif k in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self.story_grace_do(('go', lst[g['sel']]))

    def story_grace_click(self, pos):
        for r, act in getattr(self, 'st_g_hit', []):
            if pygame.Rect(r).collidepoint(pos):
                self.story_grace_do(act)
                break
        self.lmb = False

    def story_grace_wheel(self, d):
        if self.st_g['tab'] == 'mem':
            n = len(self.mg_grace_list())
            self.st_g['scroll'] = max(0, min(max(0, n - 8), self.st_g['scroll'] - d))
        if self.st_g['tab'] == 'travel':
            n = len(self.story_grace_list())
            self.st_g['scroll'] = max(0, min(max(0, n - 9), self.st_g['scroll'] - d))

    def story_grace_list(self):
        """Gracias descubiertas a las que se puede viajar (menos en la que estás)."""
        P = mundo.plan()
        out = []
        for gi in self.me.get('sgr', []):
            gx, gy = P.graces[gi]
            if abs(gx - self.px) < 300 and abs(gy - self.py) < 300:
                continue
            out.append(gi)
        return sorted(out, key=lambda i: P.grace_names[i])

    def story_grace_here(self):
        P = mundo.plan()
        best = min(range(len(P.graces)), key=lambda i: (P.graces[i][0] - self.px) ** 2 + (P.graces[i][1] - self.py) ** 2)
        return P.grace_names[best]

    def story_draw_grace(self, s, me):
        F = self.F
        g = self.st_g
        hit = self.st_g_hit = []
        mpos = pygame.mouse.get_pos()
        w_, h_ = (420, 300 + 54 * (len(GRACE_OPTS) - 3)) if g['tab'] == 'menu' else (900, 560)
        x0, y0 = W / 2 - w_ / 2, H / 2 - h_ / 2
        ui.panel(s, (x0, y0, w_, h_), 238)
        gfx.add_glow(s, W / 2, y0 + 36, 70, (120, 90, 30))
        F.blit(s, 'big', self.story_grace_here(), W / 2, y0 + 14, (255, 220, 140), 'tc')

        def button(r, text, act, sel=False, on=True):
            r = pygame.Rect(r)
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (54, 44, 30) if (hov or sel) and on else (22, 19, 26), r, border_radius=4)
            pygame.draw.rect(s, (255, 220, 150) if (hov or sel) and on else gfx_shade(GOLD, 0.6), r, 1 + int(hov or sel), border_radius=4)
            F.blit(s, 'ui', text, r.centerx, r.centery, (250, 240, 215) if on else (110, 100, 95), 'c')
            if on:
                hit.append((r, act))

        if g['tab'] == 'menu':
            F.blit(s, 'small', 'Has descansado: vida, PM y frascos restaurados', W / 2, y0 + 58, (210, 200, 180), 'tc')
            for i, (t, a) in enumerate(GRACE_OPTS):
                button((W / 2 - 130, y0 + 100 + i * 54, 260, 42), t, a, g['sel'] == i)
            F.blit(s, 'tiny', '[Enter] Elegir   [Esc] Salir', W / 2, y0 + h_ - 22, (160, 150, 140), 'tc')
            return
        if g['tab'] in ('mem', 'fl'):
            self.mg_draw_grace(s, me, x0, y0, w_, h_)
            return
        if g['tab'] == 'lvl':
            pc = me.get('pc') or {'a': {a: 10 for a in pj.ATTRS}, 'o': 'caballero'}
            at = pc['a']
            new_lv, cost = self.story_grace_cost(me)
            lv = me['lvl']
            F.blit(s, 'med', f"Nivel {lv}" + (f"  →  {new_lv}" if new_lv != lv else ''), x0 + 30, y0 + 64, (240, 230, 210))
            F.blit(s, 'ui', f"Runas: {me['ru']}", x0 + 30, y0 + 100, (230, 220, 200))
            nxt = pj.level_cost(new_lv)
            F.blit(s, 'ui', f"Coste: {cost}" if cost else f"Siguiente punto: {nxt}", x0 + 220, y0 + 100,
                   (140, 255, 160) if me['ru'] >= max(cost, nxt) else (255, 150, 130))
            yy = y0 + 140
            for i, a in enumerate(pj.ATTRS):
                v0 = at.get(a, 10)
                add = g['add'][a]
                r = pygame.Rect(x0 + 24, yy, 420, 36)
                sel = g['sel'] == i
                if r.collidepoint(mpos):
                    g['sel'] = i
                    sel = True
                pygame.draw.rect(s, (40, 34, 30) if sel else (20, 18, 24), r, border_radius=4)
                if sel:
                    pygame.draw.rect(s, gfx_shade(GOLD, 0.8), r, 1, border_radius=4)
                F.blit(s, 'ui', pj.ATTR_NAMES[a], r.x + 12, r.centery, (230, 220, 200), 'ml')
                F.blit(s, 'uib', str(v0 + add), r.x + 250, r.centery, (140, 255, 160) if add else (240, 235, 225), 'mr')
                button((r.x + 270, r.y + 4, 40, 28), '-', ('-', a), on=add > 0)
                button((r.x + 318, r.y + 4, 40, 28), '+', ('+', a), on=v0 + add < pj.ATTR_MAX)
                if add:
                    F.blit(s, 'small', f"+{add}", r.x + 400, r.centery, (140, 255, 160), 'mr')
                yy += 42
            sa = pj.ATTRS[g['sel']]
            F.blit(s, 'small', pj.ATTR_DESC[sa], x0 + 30, yy + 6, (190, 185, 175))
            # vista previa de lo que cambia
            new = {a: at.get(a, 10) + g['add'][a] for a in pj.ATTRS}
            px_ = x0 + 480
            F.blit(s, 'uib', 'Resultado', px_, y0 + 140, (255, 215, 140))
            st = me.get('stats', {})
            w = (me.get('ws') or [None])[me.get('sl', 0)] if me.get('ws') else None
            cat = w['c'] if w else 'punos'
            rows = [('Vida', me['mhp'], me['mhp'] * pj.hp_mult(new['vig']) / pj.hp_mult(at.get('vig', 10)), '{:.0f}'),
                    ('Aguante', me['mst'], me['mst'] * pj.st_mult(new['agu']) / pj.st_mult(at.get('agu', 10)), '{:.0f}'),
                    ('Daño del arma', st.get('dmg', 1), st.get('dmg', 1) * pj.weapon_bonus(new, cat) / pj.weapon_bonus(at, cat), 'x{:.2f}')]
            for i, (lab, a_, b_, fmt) in enumerate(rows):
                y_ = y0 + 172 + i * 28
                F.blit(s, 'ui', lab, px_, y_, (215, 210, 200))
                F.blit(s, 'ui', fmt.format(a_), px_ + 230, y_, (230, 225, 215), 'tr')
                if abs(b_ - a_) > 1e-3:
                    F.blit(s, 'ui', '→ ' + fmt.format(b_), px_ + 340, y_, (140, 255, 160), 'tr')
            y_ = y0 + 270
            F.blit(s, 'uib', 'Escalado de tu arma' + (f" ({w['n']})" if w else ''), px_, y_, (255, 215, 140))
            y_ += 26
            sc_ = pj.scaling(cat)
            F.blit(s, 'ui', '   '.join(f"{pj.ATTR_NAMES[a]} {gr}" for a, gr in sc_.items()), px_, y_, (220, 215, 205))
            y_ += 40
            F.blit(s, 'small', 'Los atributos rinden menos a partir de 40 y de 60.', px_, y_, (170, 165, 160))
            can = cost > 0 and me['ru'] >= cost
            button((px_ + 60, y0 + h_ - 76, 260, 44), 'Confirmar  [Enter]', 'ok', on=can)
            button((x0 + 24, y0 + h_ - 62, 140, 36), 'Volver', 'back')
            F.blit(s, 'tiny', '↑↓ elegir   ←→ / clic quitar y poner   [Esc] Volver', W / 2, y0 + h_ - 18, (160, 150, 140), 'tc')
            return
        # viajar
        P = mundo.plan()
        lst = self.story_grace_list()
        F.blit(s, 'small', 'Viaja a cualquier Lugar de Gracia que hayas encendido', W / 2, y0 + 58, (210, 200, 180), 'tc')
        if not lst:
            F.blit(s, 'ui', 'Aún no has encontrado otros Lugares de Gracia.', W / 2, y0 + 200, (200, 190, 180), 'tc')
        g['sel'] = min(g['sel'], max(0, len(lst) - 1))
        if g['sel'] < g['scroll']:
            g['scroll'] = g['sel']
        elif g['sel'] >= g['scroll'] + 9:
            g['scroll'] = g['sel'] - 8
        for j, gi in enumerate(lst[g['scroll']:g['scroll'] + 9]):
            i = j + g['scroll']
            r = pygame.Rect(x0 + 24, y0 + 96 + j * 44, 470, 38)
            if r.collidepoint(mpos):
                g['sel'] = i
            gx, gy = P.graces[gi]
            reg = self.gm.region_name(gx, gy) if hasattr(self.gm, 'region_name') else ''
            button(r, '', ('go', gi), g['sel'] == i)
            F.blit(s, 'ui', P.grace_names[gi], r.x + 14, r.centery - 7, (250, 235, 200), 'ml')
            F.blit(s, 'tiny', reg, r.x + 14, r.centery + 10, (170, 165, 155), 'ml')
        # mapita con la gracia elegida
        mx0, my0, ms = x0 + 520, y0 + 96, 350
        ov = self.story_big_map() if hasattr(self, 'story_big_map') else None
        if ov is not None:
            s.blit(pygame.transform.smoothscale(ov, (ms, ms)), (mx0, my0))
        pygame.draw.rect(s, gfx_shade(GOLD, 0.7), (mx0, my0, ms, ms), 1)
        f = ms / (mundo.WORLD * TILE)
        for gi in self.me.get('sgr', []):
            gx, gy = P.graces[gi]
            on = lst and gi == lst[g['sel']]
            pygame.draw.circle(s, (255, 230, 140) if on else (200, 170, 90), (mx0 + gx * f, my0 + gy * f), 6 if on else 3)
        pygame.draw.circle(s, (120, 220, 255), (mx0 + self.px * f, my0 + self.py * f), 4)
        button((x0 + 24, y0 + h_ - 62, 140, 36), 'Volver', 'back')
        F.blit(s, 'tiny', '↑↓ elegir   [Enter] Viajar   [Esc] Volver', W / 2, y0 + h_ - 18, (160, 150, 140), 'tc')

    # ------------------------------------------------------------ objetos (H2): fichas al coger y armadura
    def story_item_icon(self, it, size):
        import heroe
        ic = self.mg_item_icon(it, size) or self.ar_item_icon(it, size)
        if ic is not None:
            return ic
        if it['t'] == 'w':
            return gfx.weapon_icon(it['c'], size, it['r'], it['e'])
        if it['t'] == 'a':
            return heroe.armor_icon(it, size)
        if it['t'] == 'c':
            from client_d import cons_icon
            return cons_icon(it['k'], size)
        return gfx.talisman_icon(it['k'], size, it['r'])

    def story_card(self, it):
        cards = getattr(self, 'st_cards', [])
        cards.append([it, self.t])
        self.st_cards = cards[-4:]

    def story_draw_cards(self, s):
        """Fichas de «objeto obtenido» como en Dark Souls (abajo a la izquierda, se apagan solas)."""
        cards = [c for c in getattr(self, 'st_cards', []) if self.t - c[1] < 4.0]
        self.st_cards = cards
        F = self.F
        for i, (it, t0) in enumerate(reversed(cards)):
            age = self.t - t0
            a = min(1.0, age / 0.25, (4.0 - age) / 0.6)
            x0, y0 = 20, H - 250 - i * 66
            w_, h_ = 360, 58
            surf = pygame.Surface((w_, h_), pygame.SRCALPHA)
            surf.fill((10, 8, 12, 215))
            pygame.draw.rect(surf, RARITY_COLORS[it['r']] + (255,), (0, 0, w_, h_), 1)
            pygame.draw.line(surf, RARITY_COLORS[it['r']] + (255,), (0, 0), (0, h_), 3)
            surf.blit(self.story_item_icon(it, 46), (8, 6))
            F.blit(surf, 'uib', it['n'], 64, 8, RARITY_COLORS[it['r']])
            sub = self.mg_card_text(it) or self.ar_card_text(it) or ('Objeto obtenido' if it['t'] != 'a' else 'Armadura guardada  ·  [Tab] para ponértela')
            F.blit(surf, 'tiny', sub, 64, 32, (190, 185, 175))
            surf.set_alpha(int(255 * max(0.0, a)))
            s.blit(surf, (x0 - (1 - min(1.0, age / 0.25)) * 30, y0))

    def story_inv_click(self, pos):
        for r, act in getattr(self, 'st_inv_hit', []):
            if pygame.Rect(r).collidepoint(pos):
                self.pending_ev.append(list(act))
                self.sfx.play('ui')
                break
        self.lmb = False

    def story_draw_inventory(self, s, me):
        """Inventario de la historia: personaje, atributos, armadura puesta, bolsa de armaduras y armas."""
        import heroe
        import armaduras as ar
        F = self.F
        hit = self.st_inv_hit = []
        mpos = pygame.mouse.get_pos()
        w_, h_ = 1060, 600
        x0, y0 = W / 2 - w_ / 2, H / 2 - h_ / 2
        ui.panel(s, (x0, y0, w_, h_), 240)
        pc = me.get('pc') or {'o': 'caballero', 'a': {a: 10 for a in pj.ATTRS}, 'n': self.name}
        lk = self.st_looks.get(self.myid)
        o = pj.ORIGINS.get(pc['o'], pj.ORIGINS['caballero'])
        # personaje
        fr = pygame.Rect(x0 + 18, y0 + 18, 230, 300)
        pygame.draw.rect(s, (16, 14, 20), fr)
        pygame.draw.ellipse(s, (30, 26, 24), (fr.centerx - 50, fr.bottom - 40, 100, 22))
        if lk:
            w = (me.get('ws') or [None])[me.get('sl', 0)]
            heroe.draw_hero(s, fr.centerx, fr.bottom - 30, math.pi / 2 + 0.35 * math.sin(self.t * 0.6), lk[1], lk[0], self.t, 3.2,
                            w['c'] if w else None, moving=False, arm=me.get('arm') and ar.vis(me['arm']))
        pygame.draw.rect(s, gfx_shade(GOLD, 0.7), fr, 1)
        F.blit(s, 'med', pc.get('n', ''), x0 + 20, fr.bottom + 8, (250, 235, 200))
        F.blit(s, 'small', f"{o['name']}  ·  Nivel {me['lvl']}", x0 + 20, fr.bottom + 40, (210, 200, 190))
        yy = fr.bottom + 66
        for i, a in enumerate(pj.ATTRS):
            xx = x0 + 20 + (i % 2) * 118
            F.blit(s, 'small', f"{pj.ATTR_NAMES[a][:5]}.", xx, yy + (i // 2) * 20, (190, 185, 175))
            F.blit(s, 'small', str(pc['a'].get(a, 10)), xx + 100, yy + (i // 2) * 20, (245, 238, 220), 'tr')
        # estadísticas
        st = me.get('stats', {})
        cx = x0 + 280
        F.blit(s, 'uib', 'Estado', cx, y0 + 20, (255, 215, 140))
        rows = [('Vida', f"{int(me['hp'])}/{int(me['mhp'])}"), ('Aguante', int(me['mst'])), ('Daño', f"x{st.get('dmg', 1):.2f}"),
                ('Reducción de daño', f"{st.get('dr', 0) * 100:.0f}%"), ('Crítico', f"{st.get('crit', 0) * 100:.0f}%"),
                ('Velocidad', int(st.get('spd', 0))), ('Frascos', f"{me['fl']}/{me['mfl'] - me.get('fbl', 0)}  ·  {me.get('bfl', 0)}/{me.get('fbl', 0)}"), ('Runas', me['ru'])]
        mats = me.get('mats') or {}
        rows.append(('Esquirlas (gris · juram.)', f"{mats.get('esquirla', 0)}  ·  {mats.get('esquirla_j', 0)}"))
        for i, (k_, v_) in enumerate(rows):
            F.blit(s, 'small', k_, cx, y0 + 46 + i * 18, (200, 195, 185))
            F.blit(s, 'small', str(v_), cx + 200, y0 + 46 + i * 18, (245, 238, 220), 'tr')
        # carga y voltereta
        eq = me.get('eq') or [0, 1]
        roll = ar.ROLLS.get(me.get('roll', 'media'), ar.ROLLS['media'])
        yy = y0 + 220
        F.blit(s, 'uib', 'Carga', cx, yy, (255, 215, 140))
        f = eq[0] / max(1, eq[1])
        bw = 200
        pygame.draw.rect(s, (24, 20, 26), (cx, yy + 26, bw, 12))
        colr = (120, 220, 140) if f <= 0.3 else (220, 210, 120) if f <= 0.7 else (230, 150, 80) if f <= 1.0 else (230, 70, 60)
        pygame.draw.rect(s, colr, (cx, yy + 26, int(bw * min(1.0, f)), 12))
        for q in (0.3, 0.7):
            pygame.draw.line(s, (90, 84, 80), (cx + bw * q, yy + 24), (cx + bw * q, yy + 40))
        pygame.draw.rect(s, (90, 84, 80), (cx, yy + 26, bw, 12), 1)
        F.blit(s, 'small', f"{eq[0]:.1f} / {eq[1]:.1f}", cx, yy + 44, (220, 215, 205))
        F.blit(s, 'small', f"Voltereta {roll['name'].lower()}", cx + 200, yy + 44, colr, 'tr')
        F.blit(s, 'tiny', 'Aguante sube la carga máxima.', cx, yy + 66, (160, 155, 148))
        # armas
        yy = y0 + 320
        F.blit(s, 'uib', 'Armas  (1-3 cambiar)', cx, yy, (255, 215, 140))
        wtip = None
        for i, w__ in enumerate(me['ws']):
            r = pygame.Rect(cx, yy + 26 + i * 56, 48, 48)
            if w__ and pygame.Rect(cx, r.y, 290, 48).collidepoint(mpos):
                wtip = w__
            pygame.draw.rect(s, (24, 22, 30), r)
            if w__:
                s.blit(gfx.weapon_icon(w__['c'], 44, w__['r'], w__['e']), (r.x + 2, r.y + 2))
                pygame.draw.rect(s, RARITY_COLORS[w__['r']], r, 2 if i != me['sl'] else 3)
                F.blit(s, 'small', w__['n'], r.right + 8, r.y + 4, RARITY_COLORS[w__['r']])
                sc_ = pj.scaling(w__['c'])
                F.blit(s, 'tiny', '  '.join(f"{pj.ATTR_NAMES[a][:3]} {g}" for a, g in sc_.items()), r.right + 8, r.y + 26, (190, 185, 175))
            else:
                pygame.draw.rect(s, (60, 56, 60), r, 1)
        # bolsa de armas (lo que no cabe en las manos)
        wb = me.get('wbag') or []
        yb = yy + 26 + 3 * 56 + 4
        F.blit(s, 'tiny', f"Bolsa de armas ({len(wb)})  ·  clic: cambiar por la de la mano", cx, yb, (200, 190, 160))
        for i, w__ in enumerate(wb[:5]):
            r = pygame.Rect(cx + i * 50, yb + 16, 44, 44)
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (40, 34, 30) if hov else (24, 22, 30), r)
            s.blit(gfx.weapon_icon(w__['c'], 40, w__['r'], w__['e']), (r.x + 2, r.y + 2))
            pygame.draw.rect(s, RARITY_COLORS[w__['r']], r, 1 + hov)
            hit.append((r, ('wbag', i)))
            if hov:
                wtip = w__
        # armadura puesta
        ax = x0 + 560
        F.blit(s, 'uib', 'Armadura puesta  (clic para quitar)', ax, y0 + 20, (255, 215, 140))
        arm = me.get('arm') or {}
        tip = None
        for i, sl in enumerate(ar.SLOTS):
            r = pygame.Rect(ax, y0 + 48 + i * 60, 470, 54)
            it = arm.get(sl)
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (40, 34, 30) if hov and it else (20, 18, 24), r, border_radius=4)
            pygame.draw.rect(s, RARITY_COLORS[it['r']] if it else (60, 56, 60), r, 1, border_radius=4)
            F.blit(s, 'tiny', ar.SLOT_NAMES[sl], r.x + 58, r.y + 4, (160, 155, 148))
            if it:
                s.blit(heroe.armor_icon(it, 46), (r.x + 4, r.y + 4))
                F.blit(s, 'small', it['n'], r.x + 58, r.y + 18, RARITY_COLORS[it['r']])
                F.blit(s, 'tiny', f"Def. {it['d'] * 100:.1f}%   Peso {it['w']:.1f}", r.right - 10, r.y + 6, (200, 195, 185), 'tr')
                hit.append((r, ('unequip', sl)))
                if hov:
                    tip = it
            else:
                F.blit(s, 'small', 'Nada', r.x + 58, r.y + 18, (120, 112, 105))
        # bolsa
        by = y0 + 300
        bag = me.get('bag') or []
        F.blit(s, 'uib', f'Bolsa  ({len(bag)})  (clic para ponerte)', ax, by, (255, 215, 140))
        n = 9
        for i, it in enumerate(bag[:2 * n]):
            r = pygame.Rect(ax + (i % n) * 52, by + 28 + (i // n) * 52, 48, 48)
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (40, 34, 30) if hov else (24, 22, 30), r)
            s.blit(heroe.armor_icon(it, 44), (r.x + 2, r.y + 2))
            pygame.draw.rect(s, RARITY_COLORS[it['r']], r, 1 + hov)
            hit.append((r, ('equip', i)))
            if hov:
                tip = it
        if not bag:
            F.blit(s, 'small', 'Vacía. Las armaduras se compran a los mercaderes de cada pueblo.', ax, by + 34, (150, 145, 138))
        if wtip:
            # ficha del arma (tapa la armadura mientras tanto)
            pygame.draw.rect(s, (14, 12, 18), (ax - 12, y0 + 12, 500, h_ - 44), border_radius=6)
            pygame.draw.rect(s, RARITY_COLORS[wtip['r']], (ax - 12, y0 + 12, 500, h_ - 44), 1, border_radius=6)
            self.ar_weapon_tip(s, wtip, ax, y0 + 24, 470, pc['a'])
            tip = None
        if tip:
            ty = by + 150
            F.blit(s, 'uib', tip['n'], ax, ty, RARITY_COLORS[tip['r']])
            cur = arm.get(tip['sl'])
            F.blit(s, 'small', f"{ar.SLOT_NAMES[tip['sl']]}  ·  Defensa {tip['d'] * 100:.1f}%  ·  Peso {tip['w']:.1f}", ax, ty + 24, (220, 215, 205))
            if cur and cur is not tip:
                dd = (tip['d'] - cur['d']) * 100
                dw = tip['w'] - cur['w']
                F.blit(s, 'small', f"vs. puesta: {'+' if dd >= 0 else ''}{dd:.1f}% defensa, {'+' if dw >= 0 else ''}{dw:.1f} peso", ax, ty + 44,
                       (140, 255, 160) if dd >= 0 else (255, 150, 130))
            from client import wrap
            for j, ln in enumerate(wrap(ar.SETS[tip['set']]['who'], F.f['small'], 470)):
                F.blit(s, 'small', ln, ax, ty + 70 + j * 18, (175, 170, 160))
        F.blit(s, 'tiny', '[Tab] Cerrar', W / 2, y0 + h_ - 20, (160, 150, 140), 'tc')


GRACE_OPTS = (('Subir de nivel', 'lvl'), ('Memorizar hechizos', 'mem'), ('Repartir frascos', 'fl'), ('Viajar', 'travel'), ('Salir', 'exit'))

SITE_COLS = {'campamento': (235, 140, 60), 'ruina': (175, 172, 180), 'torre': (200, 190, 170), 'cementerio': (235, 235, 245),
             'santuario': (150, 210, 255), 'circulo': (190, 120, 255), 'mina': (170, 120, 80), 'mercader': (255, 205, 70),
             'guarida': (230, 70, 60)}


def gfx_shade(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k))
