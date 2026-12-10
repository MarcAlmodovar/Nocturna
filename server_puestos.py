# -*- coding: utf-8 -*-
"""Modo historia: enemigos y animales en sitios fijos (2026-12-10, pedido por el usuario: «que los enemigos estén en un
sitio y que respawneen solo cuando descansas en la hoguera, hasta la vida sin historia»). Mixin de World.

El mundo se parte en celdas de CELL casillas. Cada celda decide (siempre igual, con su propia semilla) si tiene un grupo
de enemigos y/o un grupo de animales, dónde y de qué: el grupo de enemigos sale de server_story.PACKS (cada uno con su
razón) y el de animales de server_fauna.GROUPS. Aparecen cuando alguien se acerca y se retiran cuando todos se alejan,
pero siempre en su sitio y con los mismos miembros.

Los muertos quedan muertos (st_dead, se guarda con la partida) hasta que un jugador descansa en una gracia o muere: como
en los Souls, entonces vuelve todo (story_reset). Lo mismo para los sitios pequeños, las patrullas, el rebaño de Brezal,
la guarnición del Castillo Gris y la Perrera.

Claves de st_dead: 'e:cx:cy:i' enemigo de celda, 'f:cx:cy:i' animal de celda, 's:sitio:i', 'p:patrulla:k', 'h:rebaño:i'.
Un enemigo de puesto que persigue demasiado lejos de su sitio lo deja y vuelve (LEASH).
"""
import math
import random
import zlib
import mundo
from data import TILE, ENEMIES, BIOMES, B_MOUNTAIN, T_SHALLOW, T_DEEP, T_LAVA, T_ROAD, T_BRIDGE, T_FLOOR
from worldgen import blocked
import server_fauna as FA

CELL = 32                 # casillas por lado de celda (1024 px)
P_ENEMY = 0.42            # probabilidad de que una celda tenga un grupo de enemigos
P_FAUNA = 0.0             # ... y un grupo de animales (2026-12-10, decisión del usuario: fuera la fauna de relleno; los
                          # animales con historia, como las ovejas de Brezal o los perros de la Perrera, se quedan)
WAKE = 1450               # a esta distancia del sitio de un grupo, aparece
LEASH = 1000              # un enemigo de puesto no persigue más lejos de su sitio
SEED = 0x5EED


def _rnd(cx, cy, k):
    return random.Random((cx * 92821 + cy * 68917 + k * 7) ^ SEED)


class PuestosMixin:
    def pu_init(self):
        self.st_dead = set()        # claves de los muertos (vuelven al descansar o morir)
        self.pu_live = {}           # clave de grupo -> ids vivos
        self.pu_cache = {}          # (cx, cy) -> grupos de la celda

    def pu_load(self, sv):
        """Al cargar la partida: los que estaban muertos siguen muertos."""
        self.st_dead = set(str(k) for k in (sv.get('muertos') or []))
        if hasattr(self, 'cg_dead'):
            self.cg_dead.update(int(i) for i in (sv.get('cg_muertos') or []))
        if hasattr(self, 'pe_dead'):
            self.pe_dead.update(int(i) for i in (sv.get('pe_muertos') or []))

    def pu_save(self):
        out = {'muertos': sorted(self.st_dead)}
        if hasattr(self, 'cg_dead'):
            out['cg_muertos'] = sorted(self.cg_dead)
        if hasattr(self, 'pe_dead'):
            out['pe_muertos'] = sorted(self.pe_dead)
        return out

    # ------------------------------------------------------------ qué hay en cada celda
    def pu_cell(self, cx, cy):
        k = (cx, cy)
        if k not in self.pu_cache:
            self.pu_cache[k] = self.pu_make(cx, cy)
        return self.pu_cache[k]

    def pu_spot(self, rnd, cx, cy, ok):
        for _ in range(8):
            x = (cx * CELL + rnd.uniform(3, CELL - 3)) * TILE
            y = (cy * CELL + rnd.uniform(3, CELL - 3)) * TILE
            if ok(x, y):
                return x, y
        return None

    def pu_enemy_ok(self, x, y):
        if self.story_safe(x, y) or blocked(self.gm, x, y, 18):
            return False
        if mundo.zone_d(x / TILE, y / TILE) < 8:          # mundo lineal: solo dentro de las zonas, lejos del muro
            return False
        if self.gm.tile_at(x, y) in (T_SHALLOW, T_DEEP, T_LAVA, T_ROAD, T_BRIDGE, T_FLOOR):
            return False
        return self.gm.biome_at(x, y) in BIOMES

    def pu_fauna_ok(self, x, y):
        if blocked(self.gm, x, y, 16) or self.gm.tile_at(x, y) not in FA.GROUND:
            return False
        tx, ty = x / TILE, y / TILE
        return not any(abs(tx - q['x']) < 40 and abs(ty - q['y']) < 34 for q in mundo.PLACES)

    def pu_make(self, cx, cy):
        from server_story import PACKS
        out = []
        r = _rnd(cx, cy, 1)
        if r.random() < P_ENEMY:
            at = self.pu_spot(r, cx, cy, self.pu_enemy_ok)
            if at:
                b = self.gm.biome_at(*at)
                lvl = BIOMES[b]['tier'] * 2 - 1
                says = None
                if b in PACKS:
                    _, _, parts, says = r.choices(PACKS[b], [o[0] for o in PACKS[b]])[0]
                    kinds = [k for k, (n0, n1) in parts for _ in range(r.randint(n0, n1))]
                else:
                    pool = {k: w for k, w in (BIOMES[b].get('enemies') or {}).items() if k in ENEMIES}
                    kinds = r.choices(list(pool), list(pool.values()), k=r.choice((1, 2, 2, 3, 3, 4))) if pool else []
                if kinds:
                    out.append(dict(key=f'e:{cx}:{cy}', x=at[0], y=at[1], kinds=kinds, says=says,
                                    lvls=[lvl + (1 if r.random() < 0.3 else 0) for _ in kinds],
                                    elite=[r.random() < 0.06 for _ in kinds], fauna=False))
        r = _rnd(cx, cy, 2)
        if P_FAUNA and r.random() < P_FAUNA:
            at = self.pu_spot(r, cx, cy, self.pu_fauna_ok)
            if at:
                b = self.gm.biome_at(*at)
                tx, ty = int(at[0] // TILE), int(at[1] // TILE)
                if self.gm.hgt[ty * self.gm.w + tx] >= 2:
                    b = B_MOUNTAIN
                opts = FA.GROUPS.get(b)
                if opts:
                    _, sp, (n0, n1) = r.choices(opts, [o[0] for o in opts])[0]
                    n = r.randint(n0, n1)
                    kinds = [('ciervo' if i == 0 else 'cierva') if sp == 'ciervos' else sp for i in range(n)]
                    out.append(dict(key=f'f:{cx}:{cy}', x=at[0], y=at[1], kinds=kinds, fauna=True))
        return out

    # ------------------------------------------------------------ aparecer y retirarse
    def pu_tick(self, pl):
        """Cada segundo (desde story_update): los grupos cerca de algún jugador, en su sitio."""
        if not hasattr(self, 'pu_live'):
            self.pu_init()
        for gk in list(self.pu_live):
            if not any(j in self.ents and self.ents[j].alive for j in self.pu_live[gk]):
                del self.pu_live[gk]              # muertos o retirados (los vivos vuelven al acercarse)
        cells = set()
        R = WAKE // (CELL * TILE) + 1
        for p in pl:
            px, py = int(p.x // (CELL * TILE)), int(p.y // (CELL * TILE))
            for oy in range(-R, R + 1):
                for ox in range(-R, R + 1):
                    cells.add((px + ox, py + oy))
        for (cx, cy) in cells:
            if cx < 0 or cy < 0:
                continue
            # solo con el terreno ya hecho: generarlo aquí de golpe congelaba el juego al entrar (2026-12-10); lo va
            # haciendo poco a poco mundo.prefetch, y el grupo sale en cuanto su trozo está listo
            if (cx, cy) not in self.pu_cache and (cx * CELL // mundo.GCH, cy * CELL // mundo.GCH) not in mundo._base_cache:
                continue
            for g in self.pu_cell(cx, cy):
                if g['key'] in self.pu_live:
                    continue
                if any((p.x - g['x']) ** 2 + (p.y - g['y']) ** 2 < WAKE ** 2 for p in pl):
                    self.pu_spawn(g)

    def pu_spawn(self, g):
        alive = [i for i in range(len(g['kinds'])) if f"{g['key']}:{i}" not in self.st_dead]
        if not alive:
            return
        old, self.rnd = self.rnd, random.Random(zlib.crc32(g['key'].encode()))   # mismos sitios y mismas marcas cada vez
        try:
            ids = []
            n = len(g['kinds'])
            for i in alive:
                k = g['kinds'][i]
                ex, ey = self.free_spot_near(g['x'], g['y'], ENEMIES[k]['r'], (40 + 18 * n) if g['fauna'] else (50 + 14 * n))
                if g['fauna']:
                    e = self.fauna_one(k, ex, ey, g['x'], g['y'], g['key'])
                else:
                    e = self.spawn_enemy(k, ex, ey, g['lvls'][i])
                    e.st = True
                    if g['elite'][i]:
                        self.d_make_elite(e)
                    if i == alive[0] and g.get('says'):
                        e.st_says = g['says']          # lo grita el primero del grupo al verte (story_shouts)
                e.st_key = f"{g['key']}:{i}"
                e.hx, e.hy = g['x'], g['y']
                ids.append(e.id)
        finally:
            self.rnd = old
        self.pu_live[g['key']] = ids

    # ------------------------------------------------------------ morir y volver
    def pu_died(self, e):
        k = getattr(e, 'st_key', None)
        if k:
            self.st_dead.add(k)

    def story_reset(self, p, rest=True):
        """Descansar en una gracia o morir: vuelven todos los muertos y los vivos regresan a su sitio sanos."""
        self.st_dead.clear()
        self.st_site_clear.clear()
        if hasattr(self, 'cg_dead'):
            if rest:
                self.cg_rest(p)
            else:
                self.cg_dead.clear()
        if hasattr(self, 'pe_dead'):
            self.pe_rest(p)
        others = [q for q in self.plist() if q is not p and q.alive and not q.dead]
        for j in [j for j, e in self.ents.items() if e.team == 'e' and not e.boss and
                  (getattr(e, 'st_key', None) or getattr(e, 'pt_id', None) is not None) and
                  not any((q.x - e.x) ** 2 + (q.y - e.y) ** 2 < 1300 ** 2 for q in others)]:
            del self.ents[j]
        self.st_site_live = {s: v for s, v in self.st_site_live.items() if any(j in self.ents for j in v)}
        for pa in getattr(self, 'pt_list', ()):
            pa['ids'] = [j for j in pa['ids'] if j in self.ents]
            pa['back'] = 0.0
        self.pu_live = {k: v for k, v in self.pu_live.items() if any(j in self.ents for j in v)}
        if hasattr(self, 'fa_herds'):
            self.fa_herds = {k: v for k, v in self.fa_herds.items() if any(j in self.ents for j in v)}

    def pu_leash(self, e):
        """True si un enemigo de puesto se ha ido demasiado lejos de su sitio: deja la caza y vuelve (sano)."""
        if self.time < getattr(e, 'pu_home', 0):
            return True
        if not getattr(e, 'st_key', None) or getattr(e, 'pt_id', None) is not None or (e.x - e.hx) ** 2 + (e.y - e.hy) ** 2 < LEASH ** 2:
            return False
        e.pu_home = self.time + 5.0
        e.target = None
        return True
