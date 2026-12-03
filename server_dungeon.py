# -*- coding: utf-8 -*-
"""Servidor: jefes de las mazmorras únicas (uno por arma única).

Cada jefe duerme en el centro de su arena, despierta con una cinemática al acercarte, cambia el
escenario en su fase 2 (con peligros ambientales propios) y al morir suelta su arma única.
"""
import math
from data import *

TAU = math.tau


def _adiff(a, b):
    return (a - b + math.pi) % TAU - math.pi


class DungeonMixin:
    # ------------------------------------------------------------ aparición y estado
    def spawn_dbosses(self):
        self.dboss_ids = {}
        for d in self.gm.dungeons:
            b = self.spawn_boss(d['boss'], d['bx'], d['by'])
            b.dungeon = d['id']
            b.dboss = True
            b.awake = True
            b.dormant = True
            b.invuln = True
            b.dorm_t = 0.0
            b.env_t = 2.0
            b.face = math.pi / 2
            b.hx, b.hy = d['bx'], d['by']
            self.dboss_ids[d['id']] = b.id

    def darena(self, b):
        d = self.gm.dungeons[b.dungeon]
        return d['cx'], d['cy'], d['r']

    def dplayers(self, b):
        """Jugadores vivos dentro de la mazmorra de este jefe."""
        out = []
        for p in self.plist():
            if p.alive:
                d = self.gm.in_dungeon(p.x, p.y)
                if d and d['id'] == b.dungeon:
                    out.append(p)
        return out

    def dg_stage(self, p):
        """Estado del jefe de la mazmorra en la que está el jugador (para el escenario del cliente)."""
        d = self.gm.in_dungeon(p.x, p.y) if self.gm.dungeons else None
        if not d:
            return None
        b = self.ents.get(getattr(self, 'dboss_ids', {}).get(d['id']))
        if b is None or not b.alive:
            return [d['id'], 3]
        if b.dormant:
            return [d['id'], 0]
        return [d['id'], 2 if b.p2 else 1]

    def dboss_wake_check(self, b):
        pl = self.dplayers(b)
        return any((p.x - b.x) ** 2 + (p.y - b.y) ** 2 < 430 ** 2 for p in pl), pl

    # ------------------------------------------------------------ despertar
    def dintro_gen(self, b):
        k = b.kind
        dur = DB_INTRO_DUR.get(k, 6.0)
        beats = {
            'rey_ceniza': [(1.4, 6), (3.0, 10)],
            'dragon_trueno': [(0.6, 8), (2.6, 12)],
            'kagetsu': [(3.2, 6)],
            'reina_glacial': [(2.2, 10), (3.4, 14)],
            'conde_carmesi': [(2.6, 8)],
            'astrologo': [(2.4, 6)],
            'devoradora': [(1.0, 6), (3.0, 12)],
            'dragon_ancestral': [(1.8, 24)],
        }.get(k, [])
        t = 0.0
        for (tm, sh) in beats:
            yield tm - t
            t = tm
            self.ev('shake', b.x, b.y, sh)
        yield max(0.1, dur - 1.6 - t)
        self.final_scream(b, b.d['elem'] or 'sombra')

    # ------------------------------------------------------------ fase 2: el escenario cambia
    def dboss_phase(self, b):
        d = self.gm.dungeons[b.dungeon]
        A = DUNGEON_ARENAS[d['arena']]
        self.ev('dphase', b.x, b.y, d['arena'], d['id'])
        self.ev('fphase', b.x, b.y, b.kind, 1)
        for p in self.dplayers(b):
            p.pev.append(['msg', A['p2']])
        self.final_scream(b, b.d['elem'] or 'sombra')
        b.env_t = 2.5

    def dboss_env(self, dt):
        """Peligros del escenario en fase 2 de cada jefe de mazmorra con jugadores dentro."""
        for did, bid in getattr(self, 'dboss_ids', {}).items():
            b = self.ents.get(bid)
            if b is None or not b.alive or b.dormant or b.fin_intro or not b.p2:
                continue
            b.env_t -= dt
            if b.env_t > 0:
                continue
            pl = self.dplayers(b)
            if not pl:
                b.env_t = 1.0
                continue
            cx, cy, R = self.darena(b)
            rnd = self.rnd
            k = b.kind

            def spot(near=0.6, edge=False):
                if pl and rnd.random() < near:
                    p = rnd.choice(pl)
                    return p.x + rnd.uniform(-80, 80), p.y + rnd.uniform(-80, 80)
                a = rnd.random() * TAU
                dd = R * (rnd.uniform(0.78, 0.95) if edge else math.sqrt(rnd.random()) * 0.9)
                return cx + math.cos(a) * dd, cy + math.sin(a) * dd
            if k == 'rey_ceniza':
                b.env_t = 1.3
                x, y = spot(0.0, edge=True)
                self.hazards.append(self._fld('fuego', x, y, 95, 10.0, b.dmg * 0.5, 'fuego', b))
                if rnd.random() < 0.6:
                    x, y = spot(0.8)
                    self.circle(x, y, 80, 1.2, b.dmg * 1.0, 'fuego', meteor=1)
            elif k == 'dragon_trueno':
                b.env_t = 0.85
                x, y = spot(0.75)
                self.circle(x, y, 75, 1.0, b.dmg * 1.0, 'rayo', bolt=1)
            elif k == 'kagetsu':
                b.env_t = 1.1
                a = rnd.random() * TAU
                self.eproj(b, a, 140, 'petalo', b.dmg * 0.4, life=6.0, r=8, x=cx - math.cos(a) * R, y=cy - math.sin(a) * R)
                a2 = a + rnd.uniform(-0.6, 0.6)
                self.eproj(b, a2, 160, 'petalo', b.dmg * 0.4, life=6.0, r=8, x=cx - math.cos(a2) * R, y=cy - math.sin(a2) * R)
            elif k == 'reina_glacial':
                b.env_t = 1.5
                x, y = spot(0.55)
                self.circle(x, y, 95, 1.4, b.dmg * 1.0, 'hielo', after=self._fld('hielo', x, y, 90, 7.0, b.dmg * 0.15, 'hielo', b, slow=0.5))
                for p in pl:
                    p.pev.append(['kb', round(math.cos(self.time * 0.3) * 160), round(math.sin(self.time * 0.3) * 160)])
            elif k == 'conde_carmesi':
                b.env_t = 1.4
                x, y = spot(0.5)
                self.circle(x, y, 85, 1.2, b.dmg * 0.9, 'sangrado', after=self._fld('sangre', x, y, 80, 6.0, b.dmg * 0.4, 'sangrado', b))
                if rnd.random() < 0.5:
                    a = rnd.random() * TAU
                    for j in range(3):
                        self.eproj(b, a + math.pi + (j - 1) * 0.25, 260, 'murcielago', b.dmg * 0.5, life=4.5, r=9,
                                   x=cx + math.cos(a) * R, y=cy + math.sin(a) * R, homing=0.6)
            elif k == 'astrologo':
                b.env_t = 1.0
                x, y = spot(0.7)
                self.circle(x, y, 85, 1.3, b.dmg * 1.0, 'cristal', meteor=1)
            elif k == 'devoradora':
                b.env_t = 4.0
                self.hazards.append(self._fld('vortice', cx, cy, R * 1.1, 1.6, 0, '', b))
                for j in range(3):
                    x, y = spot(0.5)
                    self.circle(x, y, 90, 1.1 + j * 0.2, b.dmg * 0.9, 'sombra')
            elif k == 'dragon_ancestral':
                b.env_t = 1.2
                x, y = spot(0.3)
                self.hazards.append(self._fld('fuego', x, y, 85, 8.0, b.dmg * 0.45, 'fuego', b))
                if rnd.random() < 0.5:
                    x, y = spot(0.9)
                    self.circle(x, y, 70, 1.0, b.dmg * 0.9, 'fuego', meteor=1)

    # ------------------------------------------------------------ recompensa
    def dboss_reward(self, e, p):
        d = self.gm.dungeons[e.dungeon]
        u = make_unique(self.rnd, d['uniq'], 1 + 0.12 * (self.day - 1))
        self.add_loot(e.x, e.y + 30, u)
        self.add_loot(e.x + 60, e.y + 20, make_loot(self.rnd, 3, 1.5, 1 + 0.1 * (self.day - 1)))
        self.add_loot(e.x - 60, e.y + 20, make_loot(self.rnd, 3, 1.5, 1 + 0.1 * (self.day - 1)))
        self.ev('dclear', d['id'], d['arena'])
        who = p.name if p else 'Alguien'
        self.note(f'¡{who} ha vencido a {e.d["n"]}! Arma única: {u["n"]}', (255, 200, 80))
        for q in self.dplayers(e):
            q.pev.append(['msg', f'{e.d["n"]} ha caído. Recoge {u["n"]}'])

    # ------------------------------------------------------------ utilidades de ataque
    def _fld(self, kind, x, y, r, dur, dps, elem, b, **kw):
        h = {'k': 'field', 'kind': kind, 'x': x, 'y': y, 'r': r, 'dur': dur, 'dps': dps, 'team': 'e', 'elem': elem, 'owner': b.id, 'tick': 0}
        h.update(kw)
        return h

    def _line(self, b, x, y, a, L, w, t, dmg, elem, **kw):
        h = {'k': 'line', 'x': x, 'y': y, 'a': a, 'len': L, 'w': w, 't': t * self._tk, 'tt': t * self._tk, 'dmg': dmg, 'elem': elem,
             'owner': b.id}
        h.update(kw)
        self.hazards.append(h)

    def _beam(self, b, a, L, w, warn, dur, rot, dmg, elem, follow=True, x=None, y=None):
        self.hazards.append({'k': 'beam', 'x': b.x if x is None else x, 'y': b.y if y is None else y, 'a': a, 'len': L, 'w': w,
                             'warn': warn * self._tk, 'dur': dur, 'rot': rot, 'dmg': dmg, 'team': 'e', 'elem': elem,
                             'follow': b.id if follow else None, 'tick': 0, 'hit': {}})

    def _ring(self, b, x, y, spd, maxr, dmg, elem, w=28):
        self.hazards.append({'k': 'ring', 'x': x, 'y': y, 'r': 40, 'spd': spd, 'w': w, 'maxr': maxr, 'dmg': dmg, 'team': 'e', 'elem': elem,
                             'hit': set(), 'owner': b.id})

    def _land(self, b, x, y):
        x, y = self.free_spot_near(x, y, min(b.r, 30), 40)
        b.x, b.y = x, y
        b.hidden = False
        self.ev('bland', x, y, b.id)
        return x, y

    def _slash(self, b, a, rng, arc, dmg, kb=300):
        self.ev('esw', int(b.x), int(b.y), round(a, 2), int(rng), b.kind)
        for v in self.victims_of_enemy(b.x, b.y, rng):
            if abs(_adiff(math.atan2(v.y - b.y, v.x - b.x), a)) < arc / 2:
                self.enemy_hits(b, v, dmg, math.cos(a) * kb, math.sin(a) * kb)

    def _arena_spot(self, b, near=0.9, margin=0.85):
        cx, cy, R = self.darena(b)
        a = self.rnd.random() * TAU
        d = math.sqrt(self.rnd.random()) * R * margin * near
        return cx + math.cos(a) * d, cy + math.sin(a) * d

    # ============================================================ Azhrak, el Rey Ceniza
    def ba_ashwave(self, b):
        for i in range(4 if b.p2 else 3):
            a = self.face_target(b)
            rng = b.r + 120
            tt = 0.45 * self._tk
            self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a, 'rng': rng, 'arc': 2.4, 't': tt, 'tt': tt, 'follow': b.id})
            b.anim = tt
            yield tt
            self._slash(b, a, rng, 2.4, b.dmg * 1.25)
            for j in range(4):
                f = (j + 1) * 70
                self.hazards.append(self._fld('fuego', b.x + math.cos(a) * f, b.y + math.sin(a) * f, 46, 4.0, b.dmg * 0.4, 'fuego', b))
            for o in ((-0.3, 0, 0.3) if b.p2 else (0,)):
                self.eproj(b, a + o, 480, 'onda_f', b.dmg * 0.8, life=1.4, r=28)
            b.cvx, b.cvy = math.cos(a) * 360, math.sin(a) * 360
            b.dash_t = 0.14
            b.hitset = set()
            yield 0.3
        yield 0.6

    def ba_throneslam(self, b):
        b.hidden = True
        b.anim = 1.6
        self.ev('bjump', b.x, b.y, b.id)
        yield 0.35
        for i in range(4):
            tx, ty = self.tpos(b)
            self.circle(tx, ty, 190, 0.2, 0, 'fuego', vis=1)
            yield 0.18
        self.circle(tx, ty, 200, 0.6, b.dmg * 2.0, 'fuego')
        yield 0.6 * self._tk
        x, y = self._land(b, tx, ty)
        self.ev('shake', x, y, 18)
        self._ring(b, x, y, 460, 640, b.dmg * 0.9, 'fuego')
        for i in range(8):
            a = i / 8 * TAU
            self.hazards.append(self._fld('fuego', x + math.cos(a) * 170, y + math.sin(a) * 170, 55, 5.0, b.dmg * 0.45, 'fuego', b))
        yield 0.9

    def ba_eruption(self, b):
        b.anim = 1.4
        self.ev('roar', b.x, b.y)
        pts = [self._arena_spot(b) for _ in range(9 if b.p2 else 7)] + [(p.x, p.y) for p in self.dplayers(b)]
        for i, (x, y) in enumerate(pts):
            self.circle(x, y, 105, 1.1 + 0.12 * i, b.dmg * 1.3, 'fuego', after=self._fld('fuego', x, y, 90, 5.0, b.dmg * 0.4, 'fuego', b))
        yield 1.6
        for i in range(16):
            self.eproj(b, i / 16 * TAU, 300, 'fuego', b.dmg * 0.55, life=2.2, r=9)
        yield 0.8

    def ba_blacksunfall(self, b):
        b.anim = 3.0
        self.ev('roar', b.x, b.y)
        self.ev('blacksun', b.x, b.y - 260)
        for rep in range(3):
            for p in self.dplayers(b):
                self.circle(p.x, p.y, 120, 1.0, b.dmg * 1.6, 'fuego',
                            after=self._fld('fuego_negro', p.x, p.y, 100, 5.0, b.dmg * 0.55, 'fuego', b))
            yield 0.75 * self._tk
        cx, cy, R = self.darena(b)
        self._ring(b, b.x, b.y, 420, R * 1.8, b.dmg * 1.0, 'fuego', w=34)
        yield 0.9

    def ba_flamepillars(self, b):
        a0 = self.face_target(b)
        rot = self.rnd.choice((-1, 1)) * 0.7
        b.anim = 3.6
        for i in range(4):
            self._beam(b, a0 + i / 4 * TAU, 640, 46, 1.0, 3.0, rot, b.dmg * 0.8, 'fuego')
        yield 1.2
        for w in range(4):
            for i in range(10):
                self.eproj(b, i / 10 * TAU + w * 0.3, 240, 'fuego', b.dmg * 0.5, life=2.6, r=9)
            yield 0.55
        yield 0.5

    # ============================================================ Vyrnax, el Dragón del Cielo Partido
    def ba_thunderdive(self, b):
        n = 3 if b.p2 else 2
        for k in range(n):
            b.hidden = True
            self.ev('bjump', b.x, b.y, b.id)
            yield 0.3
            tx, ty = self.tpos(b)
            self.circle(tx, ty, 160, 0.85, b.dmg * 1.6, 'rayo', bolt=1)
            yield 0.85 * self._tk
            x, y = self._land(b, tx, ty)
            self.ev('shake', x, y, 14)
            self._ring(b, x, y, 520, 560, b.dmg * 0.8, 'rayo')
            yield 0.35
        yield 0.7

    def ba_chainbolt(self, b):
        b.anim = 1.6
        pl = self.dplayers(b)
        for rep in range(3 if b.p2 else 2):
            x, y = b.x, b.y
            for j in range(5):
                if pl and j % 2 == 0:
                    p = self.rnd.choice(pl)
                    tx, ty = p.x, p.y
                else:
                    tx, ty = self._arena_spot(b)
                a = math.atan2(ty - y, tx - x)
                L = math.hypot(tx - x, ty - y) + 80
                self._line(b, x, y, a, L, 44, 0.7 + j * 0.12, b.dmg * 1.0, 'rayo', bolt=1)
                x, y = tx, ty
            yield 1.4 * self._tk
        yield 0.5

    def ba_stormbreath(self, b):
        a = self.face_target(b)
        sweep = self.rnd.choice((-1, 1))
        b.anim = 3.2
        self._beam(b, a - sweep * 0.9, 820, 78, 0.9, 2.2, sweep * 0.85, b.dmg * 0.9, 'rayo')
        yield 1.0
        for i in range(10):
            self.eproj(b, b.face + self.rnd.uniform(-0.8, 0.8), 520, 'rayo_e', b.dmg * 0.5, life=1.6, r=10)
            yield 0.2
        yield 0.5

    def ba_tempest(self, b):
        b.anim = 3.0
        self.ev('roar', b.x, b.y)
        pl = self.dplayers(b)
        for i in range(22):
            if pl and i % 2 == 0:
                p = self.rnd.choice(pl)
                x, y = p.x + self.rnd.uniform(-60, 60), p.y + self.rnd.uniform(-60, 60)
            else:
                x, y = self._arena_spot(b)
            self.circle(x, y, 85, 0.9, b.dmg * 1.1, 'rayo', bolt=1)
            yield 0.1
        yield 1.0

    # ============================================================ Kagetsu, el Maestro de los Mil Cortes
    def ba_iaido(self, b):
        for k in range(3 if b.p2 else 2):
            a = self.face_target(b)
            tx, ty = self.tpos(b)
            L = min(760, math.hypot(tx - b.x, ty - b.y) + 220)
            b.anim = 0.75
            self._line(b, b.x, b.y, a, L, 54, 0.7, b.dmg * 1.8, 'hielo', iai=1)
            self.ev('iai', int(b.x), int(b.y), round(a, 2))
            yield 0.7 * self._tk
            b.hidden = True
            yield 0.05
            ex, ey = b.x + math.cos(a) * (L - 40), b.y + math.sin(a) * (L - 40)
            self._land(b, ex, ey)
            self.ev('islash', int(ex), int(ey), round(a, 2), int(L))
            yield 0.35
        yield 0.6

    def ba_mooncrescents(self, b):
        for k in range(3 if b.p2 else 2):
            a = self.face_target(b)
            b.anim = 0.4
            yield 0.4 * self._tk
            n = 5 if b.p2 else 3
            for j in range(n):
                self.eproj(b, a + (j - (n - 1) / 2) * 0.28, 620, 'luna_e', b.dmg * 0.9, life=1.3, r=24)
            self._slash(b, a, b.r + 80, 2.0, b.dmg * 1.0)
            yield 0.35
        yield 0.6

    def ba_petalstorm(self, b):
        b.anim = 2.0
        self.ev('roar', b.x, b.y)
        for w in range(3):
            for i in range(14):
                self.eproj(b, i / 14 * TAU + w * 0.22, 200 + w * 40, 'petalo', b.dmg * 0.5, life=3.0, r=8)
            yield 0.45
        g = self.ba_chase(b)
        for wt in g:
            yield wt

    def ba_thousandcuts(self, b):
        b.hidden = True
        b.anim = 2.5
        self.ev('tp', int(b.x), int(b.y), int(b.x), int(b.y), 'hielo')
        pl = self.dplayers(b)
        cx, cy, R = self.darena(b)
        for i in range(14):
            if pl:
                p = self.rnd.choice(pl)
                px_, py_ = p.x, p.y
            else:
                px_, py_ = cx, cy
            a = self.rnd.random() * TAU
            self._line(b, px_ - math.cos(a) * 420, py_ - math.sin(a) * 420, a, 840, 40, 0.75 + i * 0.07, b.dmg * 1.0, 'hielo', iai=1)
            yield 0.07
        yield 0.9 * self._tk
        tx, ty = self.tpos(b)
        self._land(b, tx + 140, ty)
        self.ev('islash', int(b.x), int(b.y), 0.0, 400)
        yield 0.8

    def ba_clonedance(self, b):
        for k in range(4):
            tx, ty = self.tpos(b)
            a = self.rnd.random() * TAU
            sx_, sy_ = tx + math.cos(a) * 280, ty + math.sin(a) * 280
            b.hidden = True
            self.ev('tp', int(b.x), int(b.y), int(sx_), int(sy_), 'hielo')
            yield 0.15
            x, y = self._land(b, sx_, sy_)
            aa = math.atan2(ty - y, tx - x)
            b.face = aa
            self._line(b, x, y, aa, 600, 50, 0.5, b.dmg * 1.3, 'hielo', iai=1)
            yield 0.5 * self._tk
            self._land(b, x + math.cos(aa) * 540, y + math.sin(aa) * 540)
            yield 0.15
        yield 0.6

    # ============================================================ Hrima, la Reina del Invierno Eterno
    def ba_icelances(self, b):
        for w in range(3 if b.p2 else 2):
            b.anim = 0.5
            yield 0.5 * self._tk
            for p in self.dplayers(b):
                a = math.atan2(p.y - b.y, p.x - b.x)
                for j in (-0.18, 0, 0.18):
                    self.eproj(b, a + j, 680, 'lanza_hielo', b.dmg * 0.8, life=1.6, r=11)
            yield 0.3
        yield 0.6

    def ba_iceprison(self, b):
        b.anim = 1.2
        for p in self.dplayers(b):
            for j in range(8):
                a = j / 8 * TAU
                self.circle(p.x + math.cos(a) * 150, p.y + math.sin(a) * 150, 70, 1.0, b.dmg * 1.0, 'hielo')
            self.circle(p.x, p.y, 120, 1.7, b.dmg * 1.6, 'hielo', after=self._fld('hielo', p.x, p.y, 110, 6.0, b.dmg * 0.15, 'hielo', b, slow=0.5))
        yield 1.9
        yield 0.4

    def ba_avalanche(self, b):
        cx, cy, R = self.darena(b)
        a = self.rnd.random() * TAU
        ca, sa = math.cos(a), math.sin(a)
        b.anim = 1.5
        self.ev('roar', b.x, b.y)
        n = 7
        for j in range(n):
            off = (j - (n - 1) / 2) * 150
            if j % 2 == (0 if self.rnd.random() < 0.5 else 1):
                continue
            x0 = cx - ca * R - sa * off
            y0 = cy - sa * R + ca * off
            self._line(b, x0, y0, a, R * 2, 120, 1.2, b.dmg * 1.4, 'hielo')
        yield 1.4
        for j in range(n):
            off = (j - (n - 1) / 2) * 150 + 75
            x0 = cx - ca * R - sa * off
            y0 = cy - sa * R + ca * off
            if j % 3 == 0:
                self._line(b, x0, y0, a, R * 2, 110, 0.9, b.dmg * 1.4, 'hielo')
        yield 1.2

    def ba_frostnova(self, b):
        cx, cy, R = self.darena(b)
        b.hidden = True
        self.ev('tp', int(b.x), int(b.y), int(cx), int(cy), 'hielo')
        yield 0.3
        self._land(b, cx, cy)
        b.anim = 2.2
        self.ev('roar', cx, cy)
        self.circle(cx, cy, 330, 2.0, b.dmg * 2.2, 'hielo', after=self._fld('hielo', cx, cy, 300, 6.0, b.dmg * 0.15, 'hielo', b, slow=0.5))
        yield 2.0 * self._tk
        self.ev('shake', cx, cy, 20)
        self._ring(b, cx, cy, 380, R * 1.1, b.dmg * 0.9, 'hielo', w=36)
        for i in range(18):
            self.eproj(b, i / 18 * TAU, 380, 'lanza_hielo', b.dmg * 0.6, life=2.0, r=10)
        yield 1.0

    # ============================================================ Conde Vaelor
    def ba_batswarm(self, b):
        b.hidden = True
        b.anim = 2.0
        self.ev('bats', int(b.x), int(b.y))
        for i in range(16 if b.p2 else 12):
            a = i / (16 if b.p2 else 12) * TAU
            self.eproj(b, a, 300, 'murcielago', b.dmg * 0.55, life=3.5, r=9, homing=1.2)
        yield 1.4
        tx, ty = self.tpos(b)
        a = self.rnd.random() * TAU
        self._land(b, tx + math.cos(a) * 160, ty + math.sin(a) * 160)
        self.ev('bats', int(b.x), int(b.y))
        g = self.ba_combo(b)
        for wt in g:
            yield wt

    def ba_bloodlance(self, b):
        for k in range(4 if b.p2 else 3):
            a = self.face_target(b)
            b.anim = 0.5
            self._line(b, b.x, b.y, a, 900, 38, 0.5, b.dmg * 1.5, 'sangrado')
            yield 0.5 * self._tk
            for j in range(5):
                f = 120 + j * 160
                self.hazards.append(self._fld('sangre', b.x + math.cos(a) * f, b.y + math.sin(a) * f, 50, 4.0, b.dmg * 0.4, 'sangrado', b))
            yield 0.25
        yield 0.6

    def ba_bloodrain(self, b):
        b.anim = 1.2
        pl = self.dplayers(b)
        pts = [(p.x, p.y) for p in pl] + [self._arena_spot(b) for _ in range(8)]
        for i, (x, y) in enumerate(pts):
            self.circle(x, y, 95, 1.0 + i * 0.08, b.dmg * 1.1, 'sangrado', after=self._fld('sangre', x, y, 85, 6.0, b.dmg * 0.4, 'sangrado', b))
        yield 1.8

    def ba_crimsonmoon(self, b):
        cx, cy, R = self.darena(b)
        b.hidden = True
        self.ev('bats', int(b.x), int(b.y))
        yield 0.5
        self._land(b, cx, cy - 40)
        self.ev('bats', int(b.x), int(b.y))
        self.ev('roar', b.x, b.y)
        b.anim = 4.0
        rot = self.rnd.choice((-1, 1)) * 0.5
        for i in range(4):
            self._beam(b, i / 4 * TAU + 0.4, R * 1.1, 52, 1.2, 3.4, rot, b.dmg * 0.9, 'sangrado')
        yield 1.3
        for w in range(5):
            for i in range(12):
                self.eproj(b, i / 12 * TAU + w * 0.26, 230, 'sangre', b.dmg * 0.55, life=3.0, r=9)
            yield 0.55
        yield 0.4

    # ============================================================ Orrevan, el Astrólogo Caído
    def ba_orbitstars(self, b):
        b.anim = 2.0
        for w in range(4):
            n = 10
            for i in range(n):
                self.eproj(b, i / n * TAU + w * 0.31, 150 + w * 35, 'estrella_e', b.dmg * 0.55, life=4.0, r=10, homing=0.25)
            yield 0.45
        yield 0.6

    def ba_comet(self, b):
        for k in range(2 if b.p2 else 1):
            tx, ty = self.tpos(b)
            b.anim = 1.6
            self.circle(tx, ty, 210, 1.6, b.dmg * 2.2, 'cristal', meteor=1)
            yield 1.6 * self._tk
            self.ev('shake', tx, ty, 16)
            for i in range(12):
                a = i / 12 * TAU
                self.eproj(b, a, 300, 'estrella_e', b.dmg * 0.6, life=2.2, r=10, x=tx + math.cos(a) * 60, y=ty + math.sin(a) * 60)
            yield 0.3
        yield 0.6

    def ba_constellation(self, b):
        b.anim = 2.4
        n = 6
        pts = [self._arena_spot(b, margin=0.8) for _ in range(n)]
        pl = self.dplayers(b)
        if pl:
            p = self.rnd.choice(pl)
            pts[2] = (p.x, p.y)
        for (x, y) in pts:
            self.circle(x, y, 60, 1.6, b.dmg * 1.0, 'cristal')
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            a = math.atan2(y1 - y0, x1 - x0)
            self._line(b, x0, y0, a, math.hypot(x1 - x0, y1 - y0), 34, 1.6, b.dmg * 1.1, 'cristal', star=1)
        yield 1.8
        yield 0.5

    def ba_starfall(self, b):
        b.anim = 3.0
        self.ev('roar', b.x, b.y)
        pl = self.dplayers(b)
        for i in range(24):
            if pl and i % 3 == 0:
                p = self.rnd.choice(pl)
                x, y = p.x, p.y
            else:
                x, y = self._arena_spot(b)
            self.circle(x, y, 95, 1.2, b.dmg * 1.2, 'cristal', meteor=1)
            yield 0.11
        yield 1.0

    def ba_gravitywell(self, b):
        cx, cy, R = self.darena(b)
        b.hidden = True
        self.ev('tp', int(b.x), int(b.y), int(cx), int(cy), 'cristal')
        yield 0.3
        self._land(b, cx, cy)
        b.anim = 3.0
        self.hazards.append(self._fld('vortice', cx, cy, R * 1.1, 2.6, 0, '', b))
        self.circle(cx, cy, 170, 2.6, b.dmg * 2.4, 'cristal')
        yield 2.6 * self._tk
        self._ring(b, cx, cy, 420, R * 1.1, b.dmg * 0.8, 'cristal')
        for i in range(20):
            self.eproj(b, i / 20 * TAU, 340, 'estrella_e', b.dmg * 0.5, life=2.0, r=9)
        yield 0.9

    # ============================================================ Nhal, la Que Devora la Luz
    def ba_singularity(self, b):
        b.anim = 2.6
        self.ev('roar', b.x, b.y)
        self.hazards.append(self._fld('vortice', b.x, b.y, 820, 2.4, 0, '', b))
        self.circle(b.x, b.y, 160, 2.4, b.dmg * 2.3, 'sombra')
        yield 2.4 * self._tk
        self.ev('shake', b.x, b.y, 18)
        self._ring(b, b.x, b.y, 440, 760, b.dmg * 0.9, 'sombra', w=34)
        yield 0.8

    def ba_voidrifts(self, b):
        cx, cy, R = self.darena(b)
        b.anim = 1.6
        for i in range(6 if b.p2 else 5):
            a = self.rnd.random() * TAU
            off = self.rnd.uniform(-R * 0.5, R * 0.5)
            x0 = cx - math.cos(a) * R - math.sin(a) * off
            y0 = cy - math.sin(a) * R + math.cos(a) * off
            self._line(b, x0, y0, a, R * 2, 64, 1.1 + i * 0.15, b.dmg * 1.3, 'sombra', tent=1)
        yield 2.0
        yield 0.3

    def ba_swallow(self, b):
        for k in range(3):
            a = self.face_target(b)
            tx, ty = self.tpos(b)
            L = min(620, math.hypot(tx - b.x, ty - b.y) + 120)
            self._line(b, b.x, b.y, a, L, b.r * 1.6, 0.55, 0, '')
            b.anim = 0.55
            yield 0.55 * self._tk
            sx_, sy_ = b.x, b.y
            T = 0.3
            b.cvx, b.cvy = math.cos(a) * L / T, math.sin(a) * L / T
            b.dash_t = T
            b.hitset = set()
            yield T
            for j in range(3):
                f = (j + 0.5) / 3
                self.hazards.append(self._fld('tinta', sx_ + math.cos(a) * L * f, sy_ + math.sin(a) * L * f, 60, 4.0, b.dmg * 0.35, 'sombra', b,
                                              slow=0.55))
            yield 0.15
        yield 0.5

    def ba_horizon(self, b):
        cx, cy, R = self.darena(b)
        b.hidden = True
        self.ev('tp', int(b.x), int(b.y), int(cx), int(cy), 'sombra')
        yield 0.3
        self._land(b, cx, cy)
        b.anim = 4.0
        for k, rr in enumerate((R - 70, R - 230, R - 370)):
            n = max(8, int(rr * TAU / 150))
            for i in range(n):
                a = i / n * TAU
                self.circle(cx + math.cos(a) * rr, cy + math.sin(a) * rr, 90, 1.2 + k * 1.0, b.dmg * 1.2, 'sombra')
        for w in range(5):
            for i in range(10):
                self.eproj(b, i / 10 * TAU + w * 0.3, 200, 'sombra', b.dmg * 0.5, life=2.0, r=9)
            yield 0.6
        yield 0.6

    # ============================================================ Ignareth, el Primer Dragón
    def ba_flamesweep(self, b):
        a = self.face_target(b)
        sd = self.rnd.choice((-1, 1))
        b.anim = 3.0
        self._beam(b, a - sd * 1.1, 640, 90, 0.9, 2.2, sd * 1.0, b.dmg * 0.9, 'fuego')
        yield 3.1
        yield 0.4

    def ba_winggust(self, b):
        b.anim = 1.0
        self.ev('roar', b.x, b.y)
        self.ev('gust', int(b.x), int(b.y))
        for p in self.dplayers(b):
            dx, dy = p.x - b.x, p.y - b.y
            d = math.hypot(dx, dy) + 1e-6
            if d < 700:
                p.pev.append(['kb', round(dx / d * 1100), round(dy / d * 1100)])
        self._ring(b, b.x, b.y, 600, 520, b.dmg * 0.6, '')
        yield 0.6
        a = self.face_target(b)
        for j in range(9):
            self.eproj(b, a + (j - 4) * 0.16, 460, 'bolafuego', b.dmg * 0.7, life=1.6, r=13)
        yield 0.8

    def ba_fireballs(self, b):
        b.anim = 1.6
        pl = self.dplayers(b)
        for i in range(7 if b.p2 else 5):
            if pl:
                p = self.rnd.choice(pl)
                x, y = p.x + p.vx * 0.5 if hasattr(p, 'vx') else p.x, p.y
            else:
                x, y = self._arena_spot(b)
            self.circle(x, y, 120, 1.1, b.dmg * 1.4, 'fuego', meteor=1, after=self._fld('fuego', x, y, 95, 5.0, b.dmg * 0.4, 'fuego', b))
            yield 0.35
        yield 1.0

    def ba_skydive(self, b):
        b.hidden = True
        self.ev('bjump', b.x, b.y, b.id)
        b.anim = 3.0
        yield 0.5
        for i in range(8):
            tx, ty = self.tpos(b)
            self.circle(tx, ty, 230, 0.25, 0, 'fuego', vis=1)
            yield 0.25
        self.circle(tx, ty, 240, 0.7, b.dmg * 2.4, 'fuego')
        yield 0.7 * self._tk
        x, y = self._land(b, tx, ty)
        self.ev('shake', x, y, 24)
        self._ring(b, x, y, 480, 900, b.dmg * 1.0, 'fuego', w=34)
        for i in range(10):
            a = i / 10 * TAU
            self.hazards.append(self._fld('fuego', x + math.cos(a) * 200, y + math.sin(a) * 200, 60, 6.0, b.dmg * 0.45, 'fuego', b))
        yield 1.0

    def ba_inferno(self, b):
        cx, cy, R = self.darena(b)
        b.anim = 4.0
        self.ev('roar', b.x, b.y)
        n = 14
        for i in range(n):
            a = i / n * TAU
            self.hazards.append(self._fld('fuego', cx + math.cos(a) * (R - 60), cy + math.sin(a) * (R - 60), 90, 9.0, b.dmg * 0.5, 'fuego', b))
        rot = self.rnd.choice((-1, 1)) * 1.1
        a0 = self.face_target(b)
        for i in range(3):
            self._beam(b, a0 + i / 3 * TAU, 700, 60, 1.0, 3.2, rot, b.dmg * 0.9, 'fuego')
        yield 4.4
