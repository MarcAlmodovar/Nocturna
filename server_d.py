# -*- coding: utf-8 -*-
"""Mecánicas de la fase D en el servidor (mixin de World).

- Postura: cada golpe llena la barra de postura; al romperse el enemigo queda aturdido y el siguiente golpe
  es un golpe crítico devastador.
- Élites con rasgos (veloz, gigante, explosivo, escudo de escarcha, vampírico, errático, invocador, ardiente, espinoso).
"""
import math
import random

from data import *
from contenido_d import *


class DMixin:
    def d_init(self):
        self.d_t = 0.0
        self.d_cfg = getattr(self, 'd_cfg', None) or {}

    # ================================================================ postura
    def d_pmax(self, e):
        return e.mhp * (POSTURE_BOSS if e.boss else POSTURE_NORMAL)

    def d_pre_hurt(self, e, dmg, p):
        """Antes de aplicar el daño: golpe crítico sobre guardia rota y escudo de escarcha."""
        if p is not None and getattr(e, 'broken', 0) > self.time:
            e.broken = 0
            e.status.pop('stun', None)
            dmg *= RIPOSTE_MULT_BOSS if e.boss else RIPOSTE_MULT
            self.ev('crush', int(e.x), int(e.y), int(e.r))
            if hasattr(p, 'rs'):
                p.rs['crush'] = p.rs.get('crush', 0) + 1
        sh = getattr(e, 'shield', 0)
        if sh > 0:
            absorbed = min(sh, dmg * 0.7)
            e.shield = sh - absorbed
            dmg -= absorbed
            e.shield_t = self.time
            if e.shield <= 0:
                self.ev('shbreak', int(e.x), int(e.y), int(e.r))
        return dmg

    def d_post_hurt(self, e, dmg, p, crit, stun):
        if not e.alive or e.hp <= 0 or e.team == 'p' or e.d.get('ai') == 'dummy':
            return
        if getattr(e, 'broken', 0) > self.time or e.dormant:
            return
        k = 1.0 + (0.8 if crit else 0) + (1.4 if stun > 0 else 0)
        e.post = getattr(e, 'post', 0.0) + dmg * k
        e.post_t = self.time
        if e.post >= self.d_pmax(e):
            e.post = 0.0
            dur = BREAK_STUN_BOSS if e.boss else BREAK_STUN
            e.status['stun'] = [dur, 0]
            e.broken = self.time + dur
            if e.boss:
                e.gen = None
                e.hidden = False
            if e.state == 'windup':
                e.state, e.st_t = 'recover', 0.2
            self.ev('pbreak', int(e.x), int(e.y), int(e.r))
        # espinoso: devuelve daño cuerpo a cuerpo
        if p is not None and 'espinoso' in getattr(e, 'affixes', ()) and (p.x - e.x) ** 2 + (p.y - e.y) ** 2 < 110 ** 2:
            self.raw_hurt(p, dmg * 0.15, None)
            self.ev('dmg', p.x, p.y - 20, int(dmg * 0.15 + 0.5), 'p')

    def d_tick_ent(self, e, dt):
        """Cada tick por entidad: recuperación de postura, escudo y rasgos de élite."""
        if getattr(e, 'post', 0) > 0 and self.time - getattr(e, 'post_t', 0) > POSTURE_DELAY:
            e.post = max(0.0, e.post - self.d_pmax(e) * 0.3 * dt)
        aff = getattr(e, 'affixes', None)
        if not aff or not e.alive or 'stun' in e.status:
            return
        if 'veloz' in aff:
            e.cd -= dt * 0.45
        if 'escarcha' in aff and e.shield < e.shmax and self.time - getattr(e, 'shield_t', 0) > 6:
            e.shield = min(e.shmax, e.shield + e.shmax * 0.25 * dt)
        tgt = self.players.get(e.target) if e.target is not None else None
        if tgt is not None and not tgt.alive:
            tgt = None
        if 'teleporta' in aff and tgt is not None:
            e.tp_cd = getattr(e, 'tp_cd', 3.0) - dt
            if e.tp_cd <= 0 and math.hypot(tgt.x - e.x, tgt.y - e.y) > 110:
                e.tp_cd = self.rnd.uniform(4.0, 6.0)
                a = tgt.aim + math.pi
                x, y = self.free_spot_near(tgt.x + math.cos(a) * 70, tgt.y + math.sin(a) * 70, e.r, 40)
                self.ev('blink', int(e.x), int(e.y), int(x), int(y))
                e.x, e.y = x, y
                e.cd = min(e.cd, 0.4)
        if 'invocador' in aff and tgt is not None:
            e.sum_cd = getattr(e, 'sum_cd', 4.0) - dt
            if e.sum_cd <= 0:
                e.sum_cd = 8.5
                n_own = sum(1 for m in self.ents.values() if m.alive and getattr(m, 'parent', None) == e.id)
                if n_own < 4:
                    kind = ELITE_MINIONS.get(e.d.get('elem', ''), 'duende')
                    if kind in ENEMIES:
                        for i in range(2):
                            x, y = self.free_spot_near(e.x + self.rnd.uniform(-50, 50), e.y + self.rnd.uniform(-50, 50), 12, 40)
                            m = self.spawn_enemy(kind, x, y, max(1, e.lvl - 1))
                            m.parent = e.id
                            m.active = True
                            m.target = e.target
                            m.state = 'chase'
                        self.ev('spawn', int(e.x), int(e.y), 'alma')
        if 'ardiente' in aff:
            e.fire_t = getattr(e, 'fire_t', 0.0) - dt
            lx, ly = getattr(e, 'fire_xy', (e.x, e.y))
            if e.fire_t <= 0 and (e.x - lx) ** 2 + (e.y - ly) ** 2 > 30 ** 2:
                e.fire_t = 0.45
                e.fire_xy = (e.x, e.y)
                self.hazards.append({'k': 'field', 'kind': 'fuego', 'x': e.x, 'y': e.y, 'r': 34, 'dur': 3.5, 'dps': e.dmg * 0.9,
                                     'team': 'e', 'elem': 'fuego', 'owner': e.id, 'tick': 0})

    # ================================================================ élites
    def d_make_elite(self, e, n=None):
        """Convierte a `e` en élite con `n` rasgos (al azar si es None)."""
        if e.boss or e.team == 'p' or e.d.get('ai') in ('dummy', 'minion'):
            return
        if not e.elite:
            e.elite = True
            e.mhp *= 2.2
            e.hp = e.mhp
            e.dmg *= 1.3
        if n is None:
            n = 1 + (1 if self.day >= 2 and self.rnd.random() < 0.6 else 0) + (1 if self.day >= 3 and self.rnd.random() < 0.5 else 0)
            n += getattr(self, 'd_extra_aff', 0)
        pool = list(AFFIXES)
        if e.d.get('ai') in ('turret',):
            pool = [a for a in pool if a not in ('veloz', 'teleporta')]
        e.affixes = self.rnd.sample(pool, min(len(pool), max(1, n)))
        if 'gigante' in e.affixes:
            e.r = int(e.r * 1.35)
            e.mhp *= 1.5
            e.hp = e.mhp
            e.dmg *= 1.2
        if 'veloz' in e.affixes:
            e.spd *= 1.4
        if 'escarcha' in e.affixes:
            e.shmax = e.shield = e.mhp * 0.35
        e.acode = ''.join(AFFIXES[a][0] for a in e.affixes)

    def d_after_spawn_pack(self, e, elite_first):
        if elite_first:
            self.d_make_elite(e)
        elif not e.elite and self.rnd.random() < 0.03 + 0.025 * self.day + getattr(self, 'd_elite_bonus', 0.0):
            self.d_make_elite(e)

    def d_on_kill(self, e, p):
        aff = getattr(e, 'affixes', None)
        if aff and 'explosivo' in aff:
            self.hazards.append({'k': 'circle', 'x': e.x, 'y': e.y, 'r': 95, 't': 0.9, 'tt': 0.9, 'dmg': e.dmg * 2.2, 'team': 'e',
                                 'elem': 'fuego', 'owner': -1, 'typ': 1})
        if aff and p is not None:
            p.rs['elites'] = p.rs.get('elites', 0) + 1
        if p is not None:
            kk = p.rs.setdefault('kk', {})
            kk[e.kind] = kk.get(e.kind, 0) + 1

    def d_on_hurt_player(self, p, dmg, src):
        if src is not None and dmg > 0 and 'vampirico' in getattr(src, 'affixes', ()) and getattr(src, 'alive', False):
            src.hp = min(src.mhp, src.hp + dmg * 0.6)

    def d_snap_ent(self, e):
        """Campos extra de la instantánea de un enemigo: [postura 0..1 (-1 = rota), rasgos, escudo 0..1]."""
        if getattr(e, 'broken', 0) > self.time:
            post = -1
        else:
            post = round(min(1.0, getattr(e, 'post', 0.0) / max(1.0, self.d_pmax(e))), 2)
        sh = round(e.shield / e.shmax, 2) if getattr(e, 'shmax', 0) else 0
        return [post, getattr(e, 'acode', ''), sh]
