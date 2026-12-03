# -*- coding: utf-8 -*-
"""Señores de la Noche: despertar cinemático, ataques propios y cambios de arena por fase."""
import math
from data import *
from worldgen import blocked

TAU = math.tau


def _adiff(a, b):
    return (a - b + math.pi) % TAU - math.pi


class FinalsMixin:
    # ------------------------------------------------------------ inicio y despertar
    def final_kind(self):
        k = getattr(self, 'final_choice', 'nocturnus')
        if k not in FINALS:
            k = self.rnd.choice(getattr(self, 'final_pool', None) or FINALS)
        return k

    def spawn_final(self):
        fx, fy = self.gm.final_arena
        kind = self.final_kind()
        y = fy - 200 if kind == 'nocturnus' else fy
        b = self.spawn_boss(kind, fx, y)
        b.final = True
        b.awake = True
        b.dormant = True
        b.dorm_t = 0.0
        b.invuln = True
        b.env_t = 0.0
        self.night_boss = b.id
        names = {'nocturnus': 'Un sol negro late sobre la arena...', 'rey_empalado': 'Un rey arrodillado espera en el centro de la arena...',
                 'madre_abismo': 'Algo respira bajo el charco negro del centro...', 'bestia_eclipse': 'El cielo se oscurece sobre la arena...'}
        self.note(names.get(kind, ''), (220, 180, 255))
        return b

    def update_dormant(self, b, dt):
        b.dorm_t += dt
        db = getattr(b, 'dboss', False)
        if db:
            near, who = self.dboss_wake_check(b)
            if not near:
                return
        else:
            near = any(p.alive and (p.x - b.x) ** 2 + (p.y - b.y) ** 2 < 520 ** 2 for p in self.plist())
            if not near and b.dorm_t < 14:
                return
            who = self.plist()
        b.dormant = False
        dur = DB_INTRO_DUR.get(b.kind, 6.0) if db else FINTRO_DUR.get(b.kind, 6.0)
        b.intro = dur
        b.fin_intro = True
        b.invuln = True
        b.igen = self.fintro_gen(b)
        b.iwait = 0.0
        self.ev('fintro', b.x, b.y, b.kind, b.id, dur)
        for p in who:
            p.iframe = max(p.iframe, dur + 0.5)
            p.mounted = False

    def step_intro(self, b, dt):
        if b.igen is not None:
            b.iwait -= dt
            while b.igen is not None and b.iwait <= 0:
                try:
                    b.iwait += next(b.igen)
                except StopIteration:
                    b.igen = None
        if b.intro - dt <= 0 and getattr(b, 'fin_intro', False):
            b.fin_intro = False
            b.invuln = False
            b.idle_t = 0.6

    def fintro_gen(self, b):
        k = b.kind
        if getattr(b, 'dboss', False):
            yield from self.dintro_gen(b)
            return
        if k == 'rey_empalado':
            yield 3.8
            self.ev('shake', b.x, b.y, 12)
            yield 0.5
            self.final_scream(b, 'sangrado')
        elif k == 'madre_abismo':
            yield 1.5
            self.ev('shake', b.x, b.y, 10)
            yield 3.4
            self.final_scream(b, 'veneno')
        elif k == 'bestia_eclipse':
            yield 2.2
            self.ev('shake', b.x, b.y, 22)
            self.break_area(b.x, b.y, 160, 9999)
            yield 1.8
            self.final_scream(b, 'fuego')
        else:
            yield 4.5
            self.final_scream(b, 'sombra')

    def final_scream(self, b, elem):
        self.ev('shake', b.x, b.y, 20)
        self.ev('roar', b.x, b.y)
        for p in self.plist():
            dx, dy = p.x - b.x, p.y - b.y
            d = math.hypot(dx, dy) + 1e-6
            if d < 560:
                p.pev.append(['kb', round(dx / d * 900), round(dy / d * 900)])

    # ------------------------------------------------------------ fases y entorno
    def final_phase(self, b, stage):
        k = b.kind
        fx, fy = self.gm.final_arena
        self.arena_target = 700 if stage == 1 else 520
        self.ev('collapse', b.x, b.y, stage)
        self.ev('fphase', b.x, b.y, k, stage)
        if k == 'nocturnus':
            if stage == 1:
                self.note('¡La arena se derrumba hacia el vacío!', (220, 120, 255))
            else:
                a0 = self.rnd.random() * TAU
                for i in range(2):
                    self.hazards.append({'k': 'beam', 'x': fx, 'y': fy, 'a': a0 + i * math.pi, 'len': 1000, 'w': 24, 'warn': 2.5, 'dur': 99999,
                                         'rot': 0.22, 'dmg': b.dmg * 0.5, 'team': 'e', 'elem': 'sombra', 'follow': None, 'tick': 0, 'hit': {},
                                         'fault': 1})
                self.note('¡Grietas del Eclipse recorren la arena!', (255, 100, 220))
        elif k == 'rey_empalado':
            if stage == 1:
                self.note('¡Llueve sangre sobre la arena!', (255, 80, 90))
            else:
                self.note('¡Las espadas de los caídos cierran el círculo!', (255, 120, 120))
        elif k == 'madre_abismo':
            if stage == 1:
                self.note('¡La marea de tinta inunda la arena!', (90, 255, 210))
            else:
                self.note('¡La oscuridad lo devora todo! Sigue la luz de su ojo', (150, 255, 220))
        elif k == 'bestia_eclipse':
            if stage == 1:
                self.note('¡Un anillo de fuego rodea la arena!', (255, 160, 60))
            else:
                self.note('¡ECLIPSE! El sol ha sido devorado', (255, 120, 40))

    def final_env(self, dt):
        """Peligros ambientales continuos de cada Señor de la Noche según su fase."""
        b = self.ents.get(self.night_boss) if self.night_boss else None
        if b is None or not b.alive or not b.final or b.dormant or b.intro > 0 or not b.p2:
            return
        b.env_t -= dt
        if b.env_t > 0:
            return
        fx, fy = self.gm.final_arena
        R = self.storm[2]
        pl = [p for p in self.plist() if p.alive and p.in_arena]
        rnd = self.rnd
        k = b.kind

        def spot(near=0.6):
            if pl and rnd.random() < near:
                p = rnd.choice(pl)
                return p.x + rnd.uniform(-90, 90), p.y + rnd.uniform(-90, 90)
            a = rnd.random() * TAU
            d = math.sqrt(rnd.random()) * R * 0.9
            return fx + math.cos(a) * d, fy + math.sin(a) * d
        if k == 'rey_empalado':
            b.env_t = 1.1 if not b.p3 else 0.8
            x, y = spot(0.5)
            self.circle(x, y, 90, 1.2, b.dmg * 0.9, 'sangrado', after={'k': 'field', 'kind': 'sangre', 'x': x, 'y': y, 'r': 85, 'dur': 7.0,
                                                                        'dps': b.dmg * 0.45, 'team': 'e', 'elem': 'sangrado', 'owner': b.id,
                                                                        'tick': 0})
            if b.p3 and rnd.random() < 0.5:
                a = rnd.random() * TAU
                sx_, sy_ = fx + math.cos(a) * R, fy + math.sin(a) * R
                self.hazards.append({'k': 'line', 'x': sx_, 'y': sy_, 'a': a + math.pi, 'len': R * 2, 'w': 46, 't': 1.3, 'tt': 1.3,
                                     'dmg': b.dmg * 1.2, 'elem': 'sangrado', 'owner': b.id, 'sword': 1})
        elif k == 'madre_abismo':
            b.env_t = 1.6 if not b.p3 else 1.1
            x, y = spot(0.45)
            self.hazards.append({'k': 'field', 'kind': 'tinta', 'x': x, 'y': y, 'r': 110, 'dur': 9.0, 'dps': b.dmg * 0.25, 'team': 'e',
                                 'elem': 'veneno', 'owner': b.id, 'tick': 0, 'slow': 0.55})
            if b.p3 and pl:
                p = rnd.choice(pl)
                a = rnd.random() * TAU
                self.hazards.append({'k': 'line', 'x': p.x - math.cos(a) * 260, 'y': p.y - math.sin(a) * 260, 'a': a, 'len': 520, 'w': 54,
                                     't': 0.95, 'tt': 0.95, 'dmg': b.dmg * 1.1, 'elem': 'veneno', 'owner': b.id, 'tent': 1})
        elif k == 'bestia_eclipse':
            b.env_t = 0.9 if not b.p3 else 0.55
            if not b.p3:
                a = rnd.random() * TAU
                d = R * rnd.uniform(0.75, 0.95)
                x, y = fx + math.cos(a) * d, fy + math.sin(a) * d
                self.hazards.append({'k': 'field', 'kind': 'fuego', 'x': x, 'y': y, 'r': 80, 'dur': 8.0, 'dps': b.dmg * 0.5, 'team': 'e',
                                     'elem': 'fuego', 'owner': b.id, 'tick': 0})
            else:
                x, y = spot(0.7)
                self.circle(x, y, 95, 1.3, b.dmg * 1.3, 'fuego', meteor=1)
        elif k == 'nocturnus':
            b.env_t = 99

    # ------------------------------------------------------------ Valdrak, el Rey Empalado
    def ba_bloodwave(self, b):
        n = 4 if b.p2 else 3
        for i in range(n):
            a = self.face_target(b)
            rng = b.r + 130
            self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a, 'rng': rng, 'arc': 2.6, 't': 0.5 * self._tk, 'tt': 0.5 * self._tk,
                                 'follow': b.id})
            b.anim = 0.5
            yield 0.5 * self._tk
            self.ev('esw', int(b.x), int(b.y), round(a, 2), int(rng), b.kind)
            for v in self.victims_of_enemy(b.x, b.y, rng):
                if abs(_adiff(math.atan2(v.y - b.y, v.x - b.x), a)) < 1.3:
                    self.enemy_hits(b, v, b.dmg * 1.3, math.cos(a) * 320, math.sin(a) * 320)
            fan = (-0.35, 0, 0.35) if b.p3 else (0,)
            for o in fan:
                self.eproj(b, a + o, 520, 'onda_s', b.dmg * 0.9, life=1.6, r=30)
            b.cvx, b.cvy = math.cos(a) * 380, math.sin(a) * 380
            b.dash_t = 0.14
            b.hitset = set()
            yield 0.28
        yield 0.6

    def ba_impale(self, b):
        fx, fy = self.gm.final_arena
        R = self.storm[2]
        horiz = self.rnd.random() < 0.5
        step = 120
        b.anim = 1.6
        self.ev('roar', b.x, b.y)
        for wave in range(2):
            for row in range(-int(R // step), int(R // step) + 1):
                if (row + wave) % 2:
                    continue
                for col in range(-int(R // 95), int(R // 95) + 1):
                    if horiz:
                        x, y = fx + col * 95, fy + row * step
                    else:
                        x, y = fx + row * step, fy + col * 95
                    if (x - fx) ** 2 + (y - fy) ** 2 > R * R:
                        continue
                    self.circle(x, y, 56, 1.25 + abs(row) * 0.05, b.dmg * 1.4, 'sangrado', sword=1)
            yield 1.45 * self._tk
        yield 0.5

    def ba_bloodchain(self, b):
        for i in range(5 if b.p3 else 4):
            a = self.face_target(b)
            tx, ty = self.tpos(b)
            L = min(650, math.hypot(tx - b.x, ty - b.y) + 160)
            self.hazards.append({'k': 'line', 'x': b.x, 'y': b.y, 'a': a, 'len': L, 'w': b.r * 1.6, 't': 0.45 * self._tk, 'tt': 0.45 * self._tk})
            b.anim = 0.45
            yield 0.45 * self._tk
            sx_, sy_ = b.x, b.y
            T = 0.22
            b.cvx, b.cvy = math.cos(a) * L / T, math.sin(a) * L / T
            b.dash_t = T
            b.hitset = set()
            yield T
            for j in range(4):
                f = (j + 0.5) / 4
                self.hazards.append({'k': 'field', 'kind': 'sangre', 'x': sx_ + math.cos(a) * L * f, 'y': sy_ + math.sin(a) * L * f, 'r': 50,
                                     'dur': 4.0, 'dps': b.dmg * 0.5, 'team': 'e', 'elem': 'sangrado', 'owner': b.id, 'tick': 0})
            yield 0.12
        yield 0.5

    def ba_execution(self, b):
        b.hidden = True
        b.anim = 2.0
        self.ev('bjump', b.x, b.y, b.id)
        yield 0.4
        tx, ty = self.tpos(b)
        for i in range(6):
            tx, ty = self.tpos(b)
            self.circle(tx, ty, 200, 0.22, 0, 'sangrado', vis=1)
            yield 0.2
        self.circle(tx, ty, 210, 0.55, b.dmg * 2.3, 'sangrado')
        yield 0.55 * self._tk
        x, y = self.free_spot_near(tx, ty, 30, 40)
        b.x, b.y = x, y
        b.hidden = False
        self.ev('bland', x, y, b.id)
        self.ev('shake', x, y, 18)
        self.hazards.append({'k': 'ring', 'x': x, 'y': y, 'r': 40, 'spd': 420, 'w': 26, 'maxr': 700, 'dmg': b.dmg * 1.0, 'team': 'e',
                             'elem': 'sangrado', 'hit': set(), 'owner': b.id})
        for i in range(3):
            a = i / 3 * TAU + self.rnd.random()
            self.hazards.append({'k': 'field', 'kind': 'sangre', 'x': x + math.cos(a) * 140, 'y': y + math.sin(a) * 140, 'r': 70, 'dur': 5.0,
                                 'dps': b.dmg * 0.5, 'team': 'e', 'elem': 'sangrado', 'owner': b.id, 'tick': 0})
        yield 0.9

    def ba_kneel(self, b):
        b.anim = 4.6
        self.ev('roar', b.x, b.y)
        self.circle(b.x, b.y, b.r + 70, 0.8, b.dmg * 1.5, 'sangrado')
        yield 0.8 * self._tk
        self.ev('shake', b.x, b.y, 16)
        a0 = self.face_target(b)
        n = 4 if not b.p3 else 6
        rot = self.rnd.choice((-1, 1)) * 0.55
        for i in range(n):
            self.hazards.append({'k': 'beam', 'x': b.x, 'y': b.y, 'a': a0 + i / n * TAU, 'len': 1100, 'w': 40, 'warn': 0.9 * self._tk, 'dur': 3.2,
                                 'rot': rot, 'dmg': b.dmg * 0.9, 'team': 'e', 'elem': 'sangrado', 'follow': b.id, 'tick': 0, 'hit': {}})
        yield 1.0
        for w in range(3):
            for i in range(12):
                a = i / 12 * TAU + w * 0.26
                self.eproj(b, a, 260, 'sangre', b.dmg * 0.6, life=3.0, r=9)
            yield 0.9
        yield 0.6

    # ------------------------------------------------------------ Ysolde, Madre del Abismo
    def ba_tentacles(self, b):
        b.anim = 1.2
        for wave in range(3 if b.p2 else 2):
            pl = [p for p in self.plist() if p.alive and (p.x - b.x) ** 2 + (p.y - b.y) ** 2 < 1500 ** 2]
            for p in pl:
                for j in range(2 if not b.p3 else 3):
                    a = self.rnd.random() * TAU
                    self.hazards.append({'k': 'line', 'x': p.x - math.cos(a) * 280, 'y': p.y - math.sin(a) * 280, 'a': a, 'len': 560, 'w': 50,
                                         't': 0.85 * self._tk, 'tt': 0.85 * self._tk, 'dmg': b.dmg * 1.15, 'elem': 'veneno', 'owner': b.id,
                                         'tent': 1})
            yield 0.75 * self._tk
        yield 0.7

    def ba_gaze(self, b):
        a = self.face_target(b)
        rot = self.rnd.choice((-1, 1)) * (1.0 if not b.p3 else 1.25)
        n = 2 if b.p2 else 1
        for i in range(n):
            self.hazards.append({'k': 'beam', 'x': b.x, 'y': b.y, 'a': a + i * math.pi - rot * 0.6, 'len': 1300, 'w': 62, 'warn': 1.1 * self._tk,
                                 'dur': 3.4, 'rot': rot, 'dmg': b.dmg * 1.0, 'team': 'e', 'elem': 'veneno', 'follow': b.id, 'tick': 0, 'hit': {},
                                 'gaze': 1})
        b.anim = 4.5
        yield 4.6

    def ba_inkflood(self, b):
        b.anim = 1.0
        pl = [p for p in self.plist() if p.alive]
        spots = [(p.x, p.y) for p in pl]
        fx, fy = self.gm.final_arena
        for i in range(5):
            a = self.rnd.random() * TAU
            d = self.rnd.uniform(100, self.storm[2] * 0.8)
            spots.append((fx + math.cos(a) * d, fy + math.sin(a) * d))
        for (x, y) in spots:
            self.circle(x, y, 120, 1.0, b.dmg * 0.9, 'veneno', after={'k': 'field', 'kind': 'tinta', 'x': x, 'y': y, 'r': 115, 'dur': 8.0,
                                                                     'dps': b.dmg * 0.3, 'team': 'e', 'elem': 'veneno', 'owner': b.id,
                                                                     'tick': 0, 'slow': 0.55})
        yield 1.2
        for i in range(24):
            self.eproj(b, i / 24 * TAU, 280, 'sombra', b.dmg * 0.6, life=3.0, r=9)
        yield 0.8

    def ba_abyssrise(self, b):
        b.hidden = True
        b.anim = 2.0
        self.ev('dive', int(b.x), int(b.y), b.id)
        yield 0.9
        for k in range(2 if b.p2 else 1):
            tx, ty = self.tpos(b)
            self.circle(tx, ty, 175, 1.0, b.dmg * 1.9, 'veneno')
            yield 1.0 * self._tk
            x, y = self.free_spot_near(tx, ty, 30, 40)
            b.x, b.y = x, y
            self.ev('bland', x, y, b.id)
            self.ev('dive', int(x), int(y), b.id)
            for i in range(10):
                a = i / 10 * TAU
                self.hazards.append({'k': 'line', 'x': x, 'y': y, 'a': a, 'len': 420, 'w': 40, 't': 0.6 * self._tk, 'tt': 0.6 * self._tk,
                                     'dmg': b.dmg * 0.9, 'elem': 'veneno', 'owner': b.id, 'tent': 1})
            yield 0.7
        b.hidden = False
        yield 0.6

    def ba_eyes(self, b):
        b.anim = 1.4
        for w in range(2 if not b.p2 else 3):
            n = 10
            for i in range(n):
                self.eproj(b, i / n * TAU + w * 0.3, 210, 'ojo', b.dmg * 0.7, life=4.0, r=11, homing=0.9)
            yield 0.9
        yield 0.6

    # ------------------------------------------------------------ Gharok, la Bestia que Devora el Sol
    def ba_pounce(self, b):
        for k in range(5 if b.p3 else (4 if b.p2 else 3)):
            b.hidden = True
            self.ev('bjump', b.x, b.y, b.id)
            tx, ty = self.tpos(b)
            self.circle(tx, ty, 140, 0.62, b.dmg * 1.5, 'fuego')
            yield 0.62 * self._tk
            x, y = self.free_spot_near(tx, ty, 30, 40)
            b.x, b.y = x, y
            b.hidden = False
            self.ev('bland', x, y, b.id)
            self.ev('shake', x, y, 10)
            yield 0.22
        yield 0.6

    def ba_clawcombo(self, b):
        for i in range(6 if b.p2 else 5):
            a = self.face_target(b)
            rng = b.r + 95
            tt = 0.32 * self._tk
            self.hazards.append({'k': 'arc', 'x': b.x, 'y': b.y, 'a': a, 'rng': rng, 'arc': 2.0, 't': tt, 'tt': tt, 'follow': b.id})
            b.anim = tt
            yield tt
            self.ev('esw', int(b.x), int(b.y), round(a, 2), int(rng), b.kind)
            for v in self.victims_of_enemy(b.x, b.y, rng):
                if abs(_adiff(math.atan2(v.y - b.y, v.x - b.x), a)) < 1.05:
                    self.enemy_hits(b, v, b.dmg * 1.0, math.cos(a) * 240, math.sin(a) * 240)
            b.cvx, b.cvy = math.cos(a) * 420, math.sin(a) * 420
            b.dash_t = 0.12
            b.hitset = set()
            yield 0.14
        yield 0.6

    def ba_howl(self, b):
        b.anim = 1.4
        self.ev('roar', b.x, b.y)
        self.ev('howl', int(b.x), int(b.y))
        self.hazards.append({'k': 'ring', 'x': b.x, 'y': b.y, 'r': b.r, 'spd': 520, 'w': 30, 'maxr': 900, 'dmg': b.dmg * 0.8, 'team': 'e',
                             'elem': 'fuego', 'hit': set(), 'owner': b.id})
        n_own = sum(1 for m in self.ents.values() if m.parent == b.id and m.alive)
        if n_own < 6:
            for i in range(3):
                x, y = self.free_spot_near(b.x, b.y, 14, b.r + 120)
                m = self.spawn_enemy(b.d['summon'], x, y, 8 + self.day)
                m.parent, m.active, m.target = b.id, True, b.target
                self.ev('spawn', x, y, 'fuego')
        yield 1.3

    def ba_sundevour(self, b):
        fx, fy = self.gm.final_arena
        b.hidden = True
        self.ev('bjump', b.x, b.y, b.id)
        yield 0.6
        b.x, b.y = fx, fy
        b.hidden = False
        self.ev('bland', fx, fy, b.id)
        self.hazards.append({'k': 'field', 'kind': 'vortice', 'x': fx, 'y': fy, 'r': 1100, 'dur': 2.2, 'dps': 0, 'team': 'e', 'elem': '',
                             'owner': b.id, 'tick': 0})
        self.circle(fx, fy, 260, 2.2, b.dmg * 2.2, 'fuego')
        b.anim = 2.4
        self.ev('devour', int(fx), int(fy))
        yield 2.2 * self._tk
        self.ev('shake', fx, fy, 20)
        for k in range(3):
            self.hazards.append({'k': 'ring', 'x': fx, 'y': fy, 'r': 60, 'spd': 460 + k * 60, 'w': 28, 'maxr': 1000, 'dmg': b.dmg * 1.0,
                                 'team': 'e', 'elem': 'fuego', 'hit': set(), 'owner': b.id})
            for i in range(20):
                self.eproj(b, i / 20 * TAU + k * 0.16, 300, 'fuego', b.dmg * 0.55, life=3.0, r=9)
            yield 0.45
        yield 0.6

    def ba_firecharge(self, b):
        for i in range(4 if b.p2 else 3):
            a = self.face_target(b)
            L = b.spd * 4.6 * 0.55
            self.hazards.append({'k': 'line', 'x': b.x, 'y': b.y, 'a': a, 'len': L, 'w': b.r * 1.8, 't': 0.55 * self._tk, 'tt': 0.55 * self._tk})
            b.anim = 0.55
            yield 0.55 * self._tk
            sx_, sy_ = b.x, b.y
            b.cvx, b.cvy = math.cos(a) * b.spd * 4.6, math.sin(a) * b.spd * 4.6
            b.dash_t = 0.55
            b.hitset = set()
            yield 0.55
            for j in range(5):
                f = (j + 0.5) / 5
                self.hazards.append({'k': 'field', 'kind': 'fuego', 'x': sx_ + math.cos(a) * L * f, 'y': sy_ + math.sin(a) * L * f, 'r': 55,
                                     'dur': 4.5, 'dps': b.dmg * 0.5, 'team': 'e', 'elem': 'fuego', 'owner': b.id, 'tick': 0})
            yield 0.15
        yield 0.5
