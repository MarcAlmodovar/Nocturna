# -*- coding: utf-8 -*-
"""Modo historia: la fauna que huye (2026-12-09, paso 5: «el mundo se siente muy vacío»). Mixin de World.

Ciervos y ciervas, conejos, zorros y cabras monteses viven por grupos según el bioma y la altura; las ovejas de Brezal
pastan al sur del pueblo (las del prado del Molino ya no van allí). Pastan, deambulan cerca de su sitio y huyen cuando
te acercas (o cuando a uno del grupo le pegan: huyen todos). No atacan. Si los cazas, dejan carne (CONSUMABLES 'carne').
Los lobos, jabalíes y osos (los que atacan) salen en los grupos sueltos de server_story.PACKS.
"""
import math
import mundo
from data import TILE, ENEMIES, B_PLAINS, B_FOREST, B_MOUNTAIN, B_SNOW, T_GRASS, T_FOREST, T_SAND, T_SNOW, T_ROCK
from worldgen import blocked

FAUNA_NEAR = 1700          # radio en el que se cuentan los animales de un jugador
FAUNA_WANT = 4             # grupos que se intentan mantener cerca de cada jugador
# bioma -> [(peso, especie, cuántos)]
GROUPS = {
    B_PLAINS: [(4, 'conejo', (2, 4)), (3, 'ciervos', (2, 4)), (2, 'zorro', (1, 1))],
    B_FOREST: [(4, 'ciervos', (2, 4)), (2, 'zorro', (1, 2)), (2, 'conejo', (1, 3))],
    B_MOUNTAIN: [(4, 'cabra', (2, 5)), (1, 'zorro', (1, 1))],
    B_SNOW: [(3, 'cabra', (2, 4))],
}
GROUND = {T_GRASS, T_FOREST, T_SAND, T_SNOW, T_ROCK}
# el rebaño de Brezal: al sur del pueblo (casillas desde su centro), con su sitio fijo
HERDS = [('brezal', 10, 58, 6)]


class FaunaMixin:
    def fauna_init(self):
        self.fa_t = 0.0
        self.fa_gid = 0
        self.fa_herds = {}          # índice de HERDS -> ids vivos

    # ------------------------------------------------------------ aparecer
    def fauna_tick(self, dt, pl):
        """Cada segundo (desde story_update): grupos de animales alrededor de cada jugador, fuera de su vista."""
        if not hasattr(self, 'fa_herds'):
            self.fauna_init()
        for i, (place, dx, dy, n) in enumerate(HERDS):
            hx, hy = mundo.anchor_pt(place, dx, dy)
            live = [e for e in (self.ents.get(j) for j in self.fa_herds.get(i, ())) if e is not None and e.alive]
            near = any(abs(p.x - hx) < 2200 and abs(p.y - hy) < 2200 for p in pl)
            if near and not live and not any(abs(p.x - hx) < 700 and abs(p.y - hy) < 500 for p in pl):
                self.fauna_group('oveja', n, hx, hy, herd=i)
        for p in pl:
            n = sum(1 for e in self.ents.values() if e.alive and e.d.get('ai') == 'flee' and abs(e.x - p.x) < FAUNA_NEAR
                    and abs(e.y - p.y) < FAUNA_NEAR)
            if n >= FAUNA_WANT * 2.5:
                continue
            a = self.rnd.random() * math.tau
            d = self.rnd.uniform(900, 1350)
            x, y = p.x + math.cos(a) * d, p.y + math.sin(a) * d
            if any((q.x - x) ** 2 + (q.y - y) ** 2 < 750 ** 2 for q in pl):
                continue
            if blocked(self.gm, x, y, 16) or self.gm.tile_at(x, y) not in GROUND:
                continue
            tx, ty = x / TILE, y / TILE
            if any(abs(tx - q['x']) < 40 and abs(ty - q['y']) < 34 for q in mundo.PLACES):
                continue                                  # dentro de los pueblos, no
            b = self.gm.biome_at(x, y)
            if self.gm.hgt[int(ty) * self.gm.w + int(tx)] >= 2:
                b = B_MOUNTAIN
            opts = GROUPS.get(b)
            if not opts:
                continue
            _, sp, (n0, n1) = self.rnd.choices(opts, [o[0] for o in opts])[0]
            self.fauna_group(sp, self.rnd.randint(n0, n1), x, y)
            break

    def fauna_group(self, sp, n, x, y, herd=None):
        self.fa_gid += 1
        ids = []
        for i in range(n):
            k = sp
            if sp == 'ciervos':
                k = 'ciervo' if i == 0 else 'cierva'
            ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 40 + 18 * n)
            e = self.spawn_enemy(k, ex, ey, 1)
            e.st = True                   # se retira cuando todos están lejos (server_story)
            e.fa_g = self.fa_gid
            e.fa_home = (x, y)
            e.fa_flee = 0.0
            e.fa_wait = self.rnd.uniform(0.5, 4.0)
            e.fa_to = None
            e.fa_hp = e.hp
            e.aim = self.rnd.uniform(0, math.tau)
            ids.append(e.id)
        if herd is not None:
            self.fa_herds[herd] = ids

    # ------------------------------------------------------------ comportamiento
    def fauna_update(self, e, dt):
        d = e.d
        fear = d.get('fear', 260)
        if getattr(e, 'fa_hp', e.hp) > e.hp:            # le han pegado: huye él y todo su grupo
            self.fauna_scare(e, 5.0)
        e.fa_hp = e.hp
        threat = None
        bd = fear ** 2
        for p in self.plist():
            if not p.alive or getattr(p, 'dead', False):
                continue
            dd = (p.x - e.x) ** 2 + (p.y - e.y) ** 2
            # a caballo se oye antes; andando despacio (agachado no hay) un poco menos
            if dd < bd * (1.6 if p.mounted else 1.0):
                threat, bd = p, dd
        if threat is not None:
            self.fauna_scare(e, 2.5, threat)
        e.fa_flee = max(0.0, getattr(e, 'fa_flee', 0.0) - dt)
        if e.fa_flee > 0:
            src = getattr(e, 'fa_from', None)
            if src is not None:
                want = math.atan2(e.y - src[1], e.x - src[0])
                diff = (want - e.aim + math.pi) % math.tau - math.pi
                e.aim += max(-6 * dt, min(6 * dt, diff))
            spd = d['spd']
            hit = self.move_ent(e, math.cos(e.aim) * spd * dt, math.sin(e.aim) * spd * dt)
            if hit:
                e.aim += self.rnd.choice((-1, 1)) * 1.2       # algo le corta el paso: tuerce
            e.fa_home = (e.x, e.y)                        # donde se para, se queda
            return
        # tranquilo: pasta y, de vez en cuando, da unos pasos cerca de su sitio
        if e.fa_to is None:
            e.fa_wait -= dt
            if e.fa_wait <= 0:
                hx, hy = e.fa_home
                a = self.rnd.uniform(0, math.tau)
                r = self.rnd.uniform(20, 110)
                e.fa_to = (hx + math.cos(a) * r, hy + math.sin(a) * r)
            return
        tx, ty = e.fa_to
        dx, dy = tx - e.x, ty - e.y
        dist = math.hypot(dx, dy)
        if dist < 8:
            e.fa_to = None
            e.fa_wait = self.rnd.uniform(2.0, 7.0)
            return
        e.aim = math.atan2(dy, dx)
        spd = d['spd'] * 0.22
        if self.move_ent(e, dx / dist * spd * dt, dy / dist * spd * dt):
            e.fa_to = None
            e.fa_wait = self.rnd.uniform(1.0, 3.0)

    def fauna_scare(self, e, t, src=None):
        """Que huya (y con él los de su grupo que estén cerca), lejos de src (o de donde estaba)."""
        g = getattr(e, 'fa_g', None)
        sx, sy = (src.x, src.y) if src is not None else (e.x - math.cos(e.aim) * 50, e.y - math.sin(e.aim) * 50)
        for o in self.near_ents(e.x, e.y, 260, 'e') if g is not None else (e,):
            if getattr(o, 'fa_g', None) != g:
                continue
            if o.fa_flee <= 0:
                o.aim = math.atan2(o.y - sy, o.x - sx) + self.rnd.uniform(-0.4, 0.4)
            o.fa_flee = max(o.fa_flee, t)
            o.fa_from = (sx, sy)
            o.fa_to = None

    def fauna_died(self, e):
        """Al cazarlo: su carne (y el grupo sale corriendo)."""
        if e.d.get('ai') != 'flee':
            return
        self.fauna_scare(e, 6.0)
        n = e.d.get('meat', 0)
        if n:
            self.add_loot(e.x, e.y, self.d_cons_item('carne', n))
