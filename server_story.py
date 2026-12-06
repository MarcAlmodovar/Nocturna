# -*- coding: utf-8 -*-
"""Modo historia en el servidor (H1): mundo grande sin tormenta ni días.

Los enemigos aparecen en grupos alrededor de los jugadores según la región en la que están y desaparecen
cuando nadie anda cerca. Al morir se vuelve al último Lugar de Gracia en el que se descansó.
"""
import math
TAU = math.tau
from data import *
from worldgen import blocked
import mundo

STORY_NEAR = 1500        # radio en el que se cuentan los enemigos de un jugador
STORY_FAR = 2700         # más lejos que esto de todos los jugadores, el enemigo se retira
STORY_PACKS = 4          # grupos que se intentan mantener cerca de cada jugador


class StoryMixin:
    def story_init(self):
        self.story = True
        self.storm = [0, 0, 1e9, 0, 0, 0, 0, 0, 1e9]
        self.phase_name = 'historia'
        self.phase_t = 0.0
        self.st_t = 0.0
        self.st_region = {}
        self.st_cleared = {}      # (cx, cy) celda de 512 px -> tiempo en que se limpió (no reaparecen enseguida)

    # ------------------------------------------------------------ zonas seguras
    def story_safe(self, x, y):
        """Pueblos, ciudades y alrededores de las gracias: no aparecen enemigos."""
        tx, ty = x / TILE, y / TILE
        for p in mundo.PLACES:
            if abs(tx - p['x']) < 60 and abs(ty - p['y']) < 50:
                return True
        for g in self.gm.graces:
            if (g[0] - x) ** 2 + (g[1] - y) ** 2 < 420 ** 2:
                return True
        return False

    # ------------------------------------------------------------ guardado
    def story_place(self, p):
        import historia_guardado as hg
        pos = hg.restore_player(self, p)
        if pos:
            p.stats = self.calc_stats(p)
            p.hp, p.st = p.mhp, p.mst = p.stats['mhp'], p.stats['mst']
            x, y = self.free_spot_near(pos[0], pos[1], 16, 60)
            self.tp(p, x, y)

    def story_save(self):
        import historia_guardado as hg
        hg.save(self)

    # ------------------------------------------------------------ bucle
    def story_update(self, dt):
        for p in self.plist():
            if mundo.prefetch(p.x // TILE, p.y // TILE):
                break
        self.st_save_t = getattr(self, 'st_save_t', 30.0) - dt
        if self.st_save_t <= 0:
            self.st_save_t = 30.0
            self.story_save()
        self.st_t -= dt
        if self.st_t > 0:
            return
        self.st_t = 1.0
        pl = [p for p in self.plist() if not p.dead]
        # región en la que está cada jugador
        for p in pl:
            name = self.gm.region_name(p.x, p.y)
            if self.st_region.get(p.id) != name:
                if p.id in self.st_region:
                    p.pev.append(['region', name])
                self.st_region[p.id] = name
        # retirar enemigos lejanos
        for k in [k for k, e in self.ents.items() if getattr(e, 'st', False) and not e.boss and
                  all(abs(e.x - p.x) > STORY_FAR or abs(e.y - p.y) > STORY_FAR for p in pl)]:
            del self.ents[k]
        # poblar alrededor de cada jugador
        for p in pl:
            n = sum(1 for e in self.ents.values() if e.team == 'e' and e.alive and abs(e.x - p.x) < STORY_NEAR and abs(e.y - p.y) < STORY_NEAR)
            if n >= STORY_PACKS * 3:
                continue
            for _ in range(3):
                a = self.rnd.random() * TAU
                d = self.rnd.uniform(800, 1250)
                x, y = p.x + math.cos(a) * d, p.y + math.sin(a) * d
                if self.story_try_pack(x, y, pl):
                    break

    def story_try_pack(self, x, y, pl):
        if any((q.x - x) ** 2 + (q.y - y) ** 2 < 700 ** 2 for q in pl):
            return False
        cell = (int(x) // 512, int(y) // 512)
        if self.time - self.st_cleared.get(cell, -999) < 240:
            return False
        if self.story_safe(x, y) or blocked(self.gm, x, y, 18):
            return False
        t = self.gm.tile_at(x, y)
        if t in (T_SHALLOW, T_DEEP, T_LAVA, T_ROAD, T_BRIDGE, T_FLOOR):
            return False
        b = self.gm.biome_at(x, y)
        pool = BIOMES.get(b, {}).get('enemies') or {}
        pool = {k: w for k, w in pool.items() if k in ENEMIES}
        if not pool:
            return False
        tier = BIOMES[b]['tier']
        lvl = tier * 2 - 1
        ks, ws = list(pool), list(pool.values())
        n = self.rnd.choice((1, 2, 2, 3, 3, 4))
        kinds = self.rnd.choices(ks, ws, k=n)
        for i, k in enumerate(kinds):
            ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 50 + 14 * n)
            e = self.spawn_enemy(k, ex, ey, lvl + (1 if self.rnd.random() < 0.3 else 0))
            e.st = True
            e.st_cell = cell
        return True

    def story_enemy_died(self, e):
        cell = getattr(e, 'st_cell', None)
        if cell is not None and not any(getattr(o, 'st_cell', None) == cell and o.alive and o is not e for o in self.ents.values()):
            self.st_cleared[cell] = self.time

    # ------------------------------------------------------------ gracias y muerte
    def story_rest(self, p, g):
        p.st_grace = (g[0], g[1])

    def story_respawn_point(self, p):
        g = getattr(p, 'st_grace', None)
        if g is None:
            best, bd = None, 1e18
            for gg in self.gm.graces:
                d = (gg[0] - p.x) ** 2 + (gg[1] - p.y) ** 2
                if d < bd:
                    best, bd = gg, d
            g = best or self.gm.spawn
        return g
