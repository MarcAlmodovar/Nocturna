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
from worldgen import blocked

TAU = math.tau


class DMixin:
    def d_init(self):
        self.d_t = 0.0
        self.d_cfg = getattr(self, 'd_cfg', None) or {}
        self.d_ev_init()
        self.d_mods_init()
        self.smiths = []
        self.d_wx_init()

    # ================================================================ postura
    def d_pmax(self, e):
        return e.mhp * (POSTURE_BOSS if e.boss else POSTURE_NORMAL)

    def d_pre_hurt(self, e, dmg, p, elem=''):
        """Antes de aplicar el daño: debilidades, golpe crítico sobre guardia rota y escudo de escarcha."""
        dmg *= self.d_wx_elem_mult(e.x, e.y, elem)
        ee = e.d.get('elem', '')
        if elem and ee and not e.boss:
            if WEAKNESS.get(ee) == elem:
                dmg *= 1.3
            elif elem == ee:
                dmg *= 0.6
        if e.d.get('trait') == 'caparazon' and p is not None and not getattr(e, 'broken', 0) > self.time:
            a = math.atan2(p.y - e.y, p.x - e.x)
            if abs((a - e.face + math.pi) % TAU - math.pi) < 1.2:
                dmg *= 0.35
                if self.time - getattr(e, 'shell_t', 0) > 0.6:
                    e.shell_t = self.time
                    self.ev('shell', int(e.x), int(e.y))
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
                if e.kind == 'zahir' and hasattr(self, 'zh_fall'):
                    self.zh_fall(e)              # se cae del caballo (server_zahir.py)
            if e.state == 'windup':
                e.state, e.st_t = 'recover', 0.2
            self.ev('pbreak', int(e.x), int(e.y), int(e.r))
        # espinoso: devuelve daño cuerpo a cuerpo
        if p is not None and 'espinoso' in getattr(e, 'affixes', ()) and (p.x - e.x) ** 2 + (p.y - e.y) ** 2 < 110 ** 2:
            self.raw_hurt(p, dmg * 0.15, None)
            self.ev('dmg', p.x, p.y - 20, int(dmg * 0.15 + 0.5), 'p')

    def d_tick_ent(self, e, dt):
        """Cada tick por entidad: recuperación de postura, escudo y rasgos de élite."""
        if e.team == 'e' and getattr(e, 'hunter', False):
            self.d_hunter_tick(e, dt)
        if getattr(e, 'post', 0) > 0 and self.time - getattr(e, 'post_t', 0) > POSTURE_DELAY:
            e.post = max(0.0, e.post - self.d_pmax(e) * 0.3 * dt)
        tr = e.d.get('trait')
        if tr and e.alive:
            self.d_trait_tick(e, tr, dt)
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
        if e.d.get('trait') == 'estallido':
            self.hazards.append({'k': 'circle', 'x': e.x, 'y': e.y, 'r': 80, 't': 0.8, 'tt': 0.8, 'dmg': e.dmg * 1.8, 'team': 'e',
                                 'elem': 'fuego', 'owner': -1, 'typ': 1})
        self.d_errant_loot(e)
        self.d_hunter_loot(e)
        self.d_loot_drops(e, p)
        if e.team == 'e':
            self.d_quest_progress('caza', e.kind)
            if aff:
                self.d_quest_progress('elite')
        if p is not None:
            kk = p.rs.setdefault('kk', {})
            kk[e.kind] = kk.get(e.kind, 0) + 1

    def d_on_hurt_player(self, p, dmg, src):
        tr = src.d.get('trait') if src is not None and hasattr(src, 'd') and not isinstance(src, type(p)) else None
        if tr == 'drenar' and dmg > 0 and src.alive:
            src.hp = min(src.mhp, src.hp + dmg * 0.8)
            self.ev('drain', int(src.x), int(src.y))
        elif tr == 'ralentiza' and dmg > 0:
            p.status['slow'] = [1.6, 0.65]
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

    # ================================================================ eventos del mundo (D1)
    def d_ev_init(self):
        self.wevs = []
        self.wev_id = 0
        self.wev_next = 75.0
        self.d_discount_day = 0

    def d_luna(self):
        return any(w['k'] == 'luna' for w in getattr(self, 'wevs', ()))

    def d_rune_mult(self):
        return 2.0 if self.d_luna() else 1.0

    def d_price_mult(self):
        return 0.7 if getattr(self, 'd_discount_day', 0) == self.day else 1.0

    def d_enemy_dmg_mult(self, src):
        return 1.25 if src is not None and getattr(src, 'team', '') == 'e' and self.d_luna() else 1.0

    def d_event_spot(self):
        pl = [p for p in self.plist() if p.alive and not self.gm.in_dungeon(p.x, p.y)]
        if not pl:
            return None
        s = self.storm
        cx, cy, R = s[6], s[7], s[8]
        for i in range(40):
            p = self.rnd.choice(pl)
            a = self.rnd.random() * TAU
            d = self.rnd.uniform(650, 1300)
            x, y = p.x + math.cos(a) * d, p.y + math.sin(a) * d
            if R < 90000 and (x - cx) ** 2 + (y - cy) ** 2 > (R - 250) ** 2:
                continue
            if not (200 < x < self.gm.w * TILE - 200 and 200 < y < self.gm.ih * TILE - 200):
                continue
            if self.gm.in_dungeon(x, y) or self.gm.tile_at(x, y) in (T_DEEP, T_SHALLOW, T_LAVA):
                continue
            x, y = self.free_spot_near(x, y, 40, 60)
            if any((w['x'] - x) ** 2 + (w['y'] - y) ** 2 < 900 ** 2 for w in self.wevs):
                continue
            return x, y
        return None

    def d_start_event(self, k=None):
        if k is None:
            opts = [(kk, v[3]) for kk, v in WORLD_EVENTS.items() if v[3] > 0 and not any(w['k'] == kk for w in self.wevs)]
            if not opts:
                return None
            tot = sum(w for _, w in opts)
            r = self.rnd.random() * tot
            for kk, wgt in opts:
                r -= wgt
                if r <= 0:
                    k = kk
                    break
            else:
                k = opts[-1][0]
        if k == 'luna':
            x = y = 0
        else:
            sp = self.d_event_spot()
            if sp is None:
                return None
            x, y = sp
        self.wev_id += 1
        w = {'id': self.wev_id, 'k': k, 'x': x, 'y': y, 'st': 0, 'wave': 0, 'end': self.time + 150}
        if k == 'luna':
            w['end'] = self.time + 100
            w['st'] = 1
        elif k == 'meteoro':
            w['end'] = self.time + 14
        elif k == 'errante':
            pool = [b for b, d in BOSSES.items() if 'biome' in d]
            b = self.spawn_boss(self.rnd.choice(pool), x, y)
            b.wander = w['id']
            b.wander_t = 0
            w['boss'] = b.id
            w['end'] = self.time + 260
        self.wevs.append(w)
        t, sub, col, _ = WORLD_EVENTS[k]
        self.banner(t, sub)
        self.ev('wev', k, int(x), int(y))
        return w

    def d_spawn_wave(self, w):
        k = w['k']
        n = 3 + w['wave'] + self.nplayers() - 1
        lvl = 1 + 2 * (self.day - 1) + w['wave'] + (2 if k == 'grieta' else 0)
        if k == 'caravana':
            kinds = [self.rnd.choice(CARAVAN_FOES) for _ in range(n)]
        else:
            b = self.gm.biome_at(w['x'], w['y'])
            pool = BIOMES[b]['enemies'] or BIOMES[2]['enemies']
            if self.day >= 2:
                pool = dict(pool)
                for bb in (7, 8, 9):
                    for kk in BIOMES[bb]['enemies']:
                        pool.setdefault(kk, 1)
            ks, ws = list(pool), list(pool.values())
            kinds = self.rnd.choices(ks, ws, k=n)
        pl = [p for p in self.plist() if p.alive]
        for i, kind in enumerate(kinds):
            a = self.rnd.random() * TAU
            x, y = self.free_spot_near(w['x'] + math.cos(a) * 280, w['y'] + math.sin(a) * 280, ENEMIES[kind]['r'], 60)
            e = self.spawn_enemy(kind, x, y, lvl)
            e.d_ev = w['id']
            e.active = True
            if pl:
                e.target = min(pl, key=lambda p: (p.x - x) ** 2 + (p.y - y) ** 2).id
            if i == 0 and (k == 'grieta' or w['wave'] == 2):
                self.d_make_elite(e)
        self.ev('wave', int(w['x']), int(w['y']), w['wave'] + 1, k)

    def d_reward(self, w):
        k = w['k']
        x, y = w['x'], w['y']
        pw = 1 + 0.1 * (self.day - 1)
        near = [p for p in self.plist() if p.alive and (p.x - x) ** 2 + (p.y - y) ** 2 < 900 ** 2]
        if k == 'caravana':
            self.d_discount_day = self.day
            for p in near:
                self.give_runes(p, 350 * (1 + 0.35 * (self.day - 1)), x, y)
                p.pev.append(['msg', 'Los mercaderes te harán un 30 % de descuento el resto del día'])
            self.add_loot(x + 30, y, make_loot(self.rnd, 2, 0.6, pw))
        elif k == 'grieta':
            self.add_loot(x - 30, y, make_weapon(self.rnd, self.rnd.choice((3, 3, 4)), power=pw))
            self.add_loot(x + 30, y, make_talisman(self.rnd, 3))
            for p in near:
                self.give_runes(p, 250 * (1 + 0.35 * (self.day - 1)), x, y)
        for p in near:
            p.rs['wev'] = p.rs.get('wev', 0) + 1
        self.ev('wevok', k, int(x), int(y))
        self.banner('EVENTO SUPERADO', EVENT_NAMES[k])

    def d_wave_left(self, w):
        return sum(1 for e in self.ents.values() if e.alive and getattr(e, 'd_ev', None) == w['id'])

    def d_update(self, dt):
        self.d_wx_update(dt)
        if self.hub or self.over:
            return
        self.d_traps_update(dt)
        self.d_zones_update(dt)
        self.d_quests_update(dt)
        if self.phase_name in ('explora', 'cierre') and not any(p.dropping for p in self.plist()):
            self.wev_next -= dt
            if self.wev_next <= 0:
                self.wev_next = self.rnd.uniform(70, 120) * self.speed
                if sum(1 for w in self.wevs if w['k'] not in ('luna', 'cazador')) < 2:
                    self.d_start_event()
            self.d_hunter_update(dt)
        elif self.phase_name in ('noche', 'final', 'alba'):
            for w in self.wevs:
                if w['k'] in ('caravana', 'grieta', 'meteoro') and w['st'] < 2:
                    w['end'] = min(w['end'], self.time)
        keep = []
        for w in self.wevs:
            k = w['k']
            if k == 'meteoro' and w['st'] == 0 and self.time >= w['end']:
                w['st'] = 2
                w['end'] = self.time + 60
                self.hazards.append({'k': 'circle', 'x': w['x'], 'y': w['y'], 'r': 170, 't': 0.05, 'tt': 0.05,
                                     'dmg': 60 * (1 + 0.3 * (self.day - 1)), 'team': 'e', 'elem': 'fuego', 'owner': -1})
                self.ev('meteor', int(w['x']), int(w['y']))
                self.ev('shake', w['x'], w['y'], 18)
                self.break_area(w['x'], w['y'], 150, 400)
                pw = 1 + 0.1 * (self.day - 1)
                for i in range(2):
                    a = i * math.pi + 0.5
                    self.add_loot(w['x'] + math.cos(a) * 26, w['y'] + math.sin(a) * 26, make_loot(self.rnd, 3, 0.6, pw))
                for i in range(3 + self.day):
                    kind = self.rnd.choice(METEOR_FOES)
                    a = self.rnd.random() * TAU
                    x, y = self.free_spot_near(w['x'] + math.cos(a) * 200, w['y'] + math.sin(a) * 200, 14, 50)
                    e = self.spawn_enemy(kind, x, y, 1 + 2 * self.day)
                    e.active = True
            elif k in ('caravana', 'grieta'):
                if w['st'] == 0:
                    if any(p.alive and (p.x - w['x']) ** 2 + (p.y - w['y']) ** 2 < 330 ** 2 for p in self.plist()):
                        w['st'] = 1
                        w['end'] = self.time + 150
                        self.d_spawn_wave(w)
                elif w['st'] == 1 and self.d_wave_left(w) == 0:
                    w['wave'] += 1
                    if w['wave'] >= 3:
                        w['st'] = 2
                        w['end'] = self.time + 8
                        self.d_reward(w)
                    else:
                        self.d_spawn_wave(w)
            elif k == 'cazador':
                self.d_hunter_events(w)
                if w['st'] < 2:
                    keep.append(w)
                    continue
            elif k == 'errante':
                b = self.ents.get(w.get('boss'))
                if b is None or not b.alive:
                    if w['st'] < 2:
                        w['st'] = 2
                        w['end'] = self.time + 5
                        self.ev('wevok', k, int(w['x']), int(w['y']))
                else:
                    w['x'], w['y'] = b.x, b.y
                    if not b.awake:
                        b.wander_t -= dt
                        if b.wander_t <= 0:
                            b.wander_t = self.rnd.uniform(8, 14)
                            a = self.rnd.random() * TAU
                            nx, ny = b.x + math.cos(a) * 400, b.y + math.sin(a) * 400
                            if not self.gm.in_dungeon(nx, ny) and self.gm.tile_at(nx, ny) not in (T_DEEP, T_SHALLOW, T_LAVA):
                                b.hx, b.hy = nx, ny
                        dd = math.hypot(b.hx - b.x, b.hy - b.y)
                        if dd > 20:
                            self.move_ent(b, (b.hx - b.x) / dd * b.spd * 0.35 * dt, (b.hy - b.y) / dd * b.spd * 0.35 * dt)
                            b.face = math.atan2(b.hy - b.y, b.hx - b.x)
                    if self.time >= w['end'] and not b.awake:
                        b.alive = False
                        self.ev('fade', int(b.x), int(b.y))
            if self.time >= w['end'] and not (k == 'errante' and w['st'] < 2 and w.get('boss') in self.ents
                                                and self.ents[w['boss']].awake):
                if w['st'] < 2 and k in ('caravana', 'grieta'):
                    self.ev('wevfail', k, int(w['x']), int(w['y']))
                    for e in self.ents.values():
                        if getattr(e, 'd_ev', None) == w['id']:
                            e.d_ev = None
                continue
            keep.append(w)
        self.wevs = keep

    def d_snap_events(self):
        return [[w['id'], w['k'], int(w['x']), int(w['y']), int(max(0, w['end'] - self.time)), w['st'], w['wave']]
                for w in self.wevs]

    def d_errant_loot(self, e):
        if getattr(e, 'wander', None):
            pw = 1 + 0.1 * (self.day - 1)
            self.add_loot(e.x + 30, e.y, make_weapon(self.rnd, 4 if self.rnd.random() < 0.35 else 3, power=pw))

    # ================================================================ pactos y niveles de Noche (D2, D15)
    def d_mods_init(self):
        cfg = getattr(self.gm, 'd_cfg', None) or {}
        self.pacts = [k for k in cfg.get('pacts', []) if k in PACTS]
        self.nl = max(0, min(NOCHE_MAX, int(cfg.get('nl', 0) or 0)))
        self.daily = cfg.get('daily', '')
        self.dm = run_mods(self.pacts, self.nl)
        self.d_elite_bonus = self.dm['elite']
        self.d_extra_aff = self.dm['aff']

    def d_enemy_spawned(self, e):
        if e.team == 'e':
            e.mhp *= self.dm['ehp']
            e.hp = e.mhp
            e.dmg *= self.dm['edmg']

    def d_boss_spawned(self, b):
        b.base_hp *= self.dm['bhp']
        b.base_dmg *= self.dm['bdmg']

    def d_player_stats(self, p, s):
        self.d_stats_buffs(p, s)
        self.d_wx_stats(p, s)
        if not self.hub:
            if p.up('o_jardin'):
                s['flask'] *= 1.1
            if p.up('o_murallas'):
                s['dr'] += 0.05
        if not self.hub:
            s['mhp'] *= self.dm['php']
            s['flask'] *= self.dm['fheal']
            s['runes'] *= self.dm['runes']

    def d_apply_start(self, p):
        if self.hub or getattr(p, 'd_applied', False):
            return
        p.d_applied = True
        if self.dm['flasks']:
            p.mflasks = max(1, p.mflasks + self.dm['flasks'])
            p.flasks = min(p.flasks, p.mflasks)
        self.d_apply_obras(p)
        p.rs['em'] = round(ecos_mult(self.pacts, self.nl), 2)
        p.rs['nl'] = self.nl
        p.rs['pacts'] = list(self.pacts)
        if self.daily:
            p.rs['daily'] = self.daily

    # ================================================================ herrero (D5)
    def d_create_smiths(self):
        self.smiths = []
        gs = [g for g in self.gm.graces[1:] if not any(abs(g[0] - m['x']) < 200 and abs(g[1] - m['y']) < 200 for m in self.merchants)]
        if len(gs) < SMITH_COUNT:
            gs = list(self.gm.graces[1:])
        pick = self.rnd.sample(gs, min(SMITH_COUNT, len(gs)))
        for i, (gx, gy) in enumerate(pick):
            x, y = self.free_spot_near(gx - 110, gy + 20, 22, 50)
            self.smiths.append({'id': i, 'x': x, 'y': y})

    def d_daymult(self):
        return 1 + 0.35 * (self.day - 1)

    def d_smith_costs(self, p):
        dm = self.d_daymult()
        ws = p.weapons
        fuse = []
        for i in range(3):
            for j in range(i + 1, 3):
                a, b = ws[i], ws[j]
                if a and b and a['c'] == b['c'] and a['r'] == b['r'] and a['r'] < 4 and not a.get('u') and not b.get('u'):
                    fuse.append([i, j, int(220 * (a['r'] + 1) * dm)])
        reforge = [int(140 * (w['r'] + 1) * dm) if w and not w.get('u') and w['r'] >= 1 else None for w in ws]
        infuse = [int(320 * dm) if w and not WEAPON_CATS[w['c']].get('elem') and not w.get('u') else None for w in ws]
        return {'fuse': fuse, 'reforge': reforge, 'infuse': infuse}

    def d_near_smith(self, p, sid=None, d=90):
        for m in getattr(self, 'smiths', ()):
            if (sid is None or m['id'] == sid) and (m['x'] - p.x) ** 2 + (m['y'] - p.y) ** 2 < d * d:
                return m
        return None

    def d_smith_interact(self, p):
        m = self.d_near_smith(p, d=80)
        if m:
            p.pev.append(['smith', m['id'], self.d_smith_costs(p)])
            return True
        return False

    def _w_rename(self, w):
        if w['r'] >= 4:
            return
        n = w['n']
        for suf in ELEM_SUFFIX.values():
            if n.endswith(' ' + suf):
                n = n[:-len(suf) - 1]
        up = ''
        if ' +' in n:
            n, up = n.rsplit(' +', 1)
            up = ' +' + up
        w['n'] = n + (' ' + ELEM_SUFFIX[w['e']] if w.get('e') else '') + up

    def d_smith_action(self, p, a):
        if len(a) < 3 or not isinstance(a[1], int):
            return
        m = self.d_near_smith(p, a[1], 170)
        if not m:
            return
        k = a[2]
        c = self.d_smith_costs(p)
        ws = p.weapons
        ok = False
        if k == 'fuse' and len(a) > 4:
            for i, j, cost in c['fuse']:
                if i == a[3] and j == a[4]:
                    if p.runes < cost:
                        break
                    p.runes -= cost
                    x, y = ws[i], ws[j]
                    r = x['r'] + 1
                    nw = make_weapon(self.rnd, r, x['c'], power=1 + 0.1 * (self.day - 1))
                    nw['d'] = max(nw['d'], round(max(x['d'], y['d']) * RARITY_MULT[r] / RARITY_MULT[r - 1], 1))
                    if x.get('e') and not nw.get('e') and r < 4:
                        nw['e'] = x['e']
                        self._w_rename(nw)
                    ws[i] = nw
                    ws[j] = None
                    if p.slot == j:
                        p.slot = i
                    self.ev('forge', int(m['x']), int(m['y']), r)
                    self.ev('txt', p.x, p.y - 34, f'¡{RARITY_NAMES[r]}: {nw["n"]}!', *RARITY_COLORS[r])
                    ok = True
                    break
        elif k == 'reforge' and len(a) > 3 and isinstance(a[3], int) and 0 <= a[3] < 3:
            cost = c['reforge'][a[3]]
            w = ws[a[3]]
            if cost is not None and p.runes >= cost:
                p.runes -= cost
                naff = max(1, len(w['a']))
                keys = self.rnd.sample(list(WEAPON_AFFIXES), naff)
                w['a'] = [[kk, round(WEAPON_AFFIXES[kk] * (1 + 0.45 * w['r']) * self.rnd.uniform(0.9, 1.3))] for kk in keys]
                self.ev('forge', int(m['x']), int(m['y']), w['r'])
                ok = True
        elif k == 'infuse' and len(a) > 4 and isinstance(a[3], int) and 0 <= a[3] < 3 and a[4] in ELEMENTS:
            cost = c['infuse'][a[3]]
            w = ws[a[3]]
            if cost is not None and p.runes >= cost and w.get('e') != a[4]:
                p.runes -= cost
                w['e'] = a[4]
                self._w_rename(w)
                self.ev('forge', int(m['x']), int(m['y']), w['r'])
                ok = True
        if not ok:
            p.pev.append(['msg', 'No tienes suficientes runas' if k in ('fuse', 'reforge', 'infuse') else 'No se puede'])
        else:
            p.rs['forge'] = p.rs.get('forge', 0) + 1
            p.stats = self.calc_stats(p)
        p.pev.append(['smith', m['id'], self.d_smith_costs(p)])

    # ================================================================ señales (D19)
    def d_ping(self, p, a):
        if len(a) < 4 or a[1] not in PINGS and a[1] != 'quitar':
            return
        if not isinstance(a[2], (int, float)) or not isinstance(a[3], (int, float)):
            return
        k = a[1]
        if k not in ('marca', 'quitar'):
            if self.time < getattr(p, 'ping_t', -9):
                return
            p.ping_t = self.time + 0.45
        x, y = (p.x, p.y) if k in ('ayuda', 'vamos') else (float(a[2]), float(a[3]))
        self.ev('ping', p.id, k, int(x), int(y))

    # ================================================================ consumibles e invocaciones (D6, D8)
    def d_cons_item(self, k, q=1):
        c = CONSUMABLES[k]
        return {'t': 'c', 'k': k, 'n': c[0], 'r': c[4], 'q': q}

    def d_random_cons(self):
        ks = [k for k in CONS_ORDER if not CONSUMABLES[k][5] and k != 'carne']
        k = self.rnd.choice(ks)
        return self.d_cons_item(k, 1 if CONSUMABLES[k][3] <= 4 else self.rnd.randint(1, 3))

    def d_random_ash(self):
        return self.d_cons_item(self.rnd.choice([k for k in CONS_ORDER if CONSUMABLES[k][5]]))

    def d_pick_cons(self, p, l, it):
        k = it['k']
        cs = p.__dict__.setdefault('cons', {})
        mx = CONSUMABLES[k][3]
        have = cs.get(k, 0)
        if have >= mx:
            p.pev.append(['msg', f'Ya llevas el máximo de {it["n"]}'])
            return False
        cs[k] = min(mx, have + it.get('q', 1))
        if getattr(p, 'csel', None) not in cs:
            p.csel = k
        self.ev('pick', l['x'], l['y'], it['r'])
        p.pev.append(['got', it['n'] + (f' x{it.get("q", 1)}' if it.get('q', 1) > 1 else ''), it['r']])
        return True

    def d_cons_cycle(self, p):
        cs = [k for k in CONS_ORDER if getattr(p, 'cons', {}).get(k)]
        if not cs:
            return
        cur = getattr(p, 'csel', None)
        p.csel = cs[(cs.index(cur) + 1) % len(cs)] if cur in cs else cs[0]

    def d_cons_use(self, p):
        cs = getattr(p, 'cons', {})
        k = getattr(p, 'csel', None)
        if not k or not cs.get(k) or not p.alive or p.downed:
            return
        cds = p.__dict__.setdefault('ccd', {})
        if self.time < cds.get(k, 0):
            p.pev.append(['msg', f'{CONSUMABLES[k][0]}: {cds[k] - self.time:.0f} s'])
            return
        SB = self.skill_base(p)
        aim = math.atan2(p.ay - p.y, p.ax - p.x)
        if k == 'bomba':
            d = min(380.0, math.hypot(p.ax - p.x, p.ay - p.y))
            tx, ty = p.x + math.cos(aim) * d, p.y + math.sin(aim) * d
            self.hazards.append({'k': 'circle', 'x': tx, 'y': ty, 'r': 95, 't': 0.6, 'tt': 0.6, 'dmg': SB * 3.2, 'team': 'p',
                                 'elem': 'fuego', 'owner': p.id})
            self.ev('throw', int(p.x), int(p.y), int(tx), int(ty), 0.6)
        elif k == 'cuchillos':
            for da in (-0.18, 0, 0.18):
                self.add_pproj(p, 'cuchillo', aim + da, 760, SB * 1.1, 'sangrado', life=0.7, r=7)
            self.ev('swing', int(p.x), int(p.y))
        elif k.startswith('aceite_'):
            p.oil = ({'fuego': 'fuego', 'hielo': 'hielo', 'rayo': 'rayo'}[k[7:]], self.time + 40)
            self.ev('txt', p.x, p.y - 34, CONSUMABLES[k][0], *CONSUMABLES[k][2])
        elif k == 'furia':
            p.buffs['grito'] = 20.0
        elif k == 'piedra':
            p.buffs['piedra'] = 15.0
        elif k == 'viento':
            p.buffs['viento'] = 15.0
        elif k == 'carne':
            p.buffs['carne'] = 10.0
        elif k in SUMMONS:
            kind, n, life, cd = SUMMONS[k]
            if kind not in ENEMIES:
                return
            for i in range(n):
                x, y = self.free_spot_near(p.x + math.cos(aim) * 50, p.y + math.sin(aim) * 50, 14, 50)
                m = self.spawn_enemy(kind, x, y, p.lvl + 2, team='p')
                m.owner, m.life, m.active = p.id, life, True
                m.dmg *= p.stats['dmg']
                self.ev('spawn', x, y, 'alma')
            cds[k] = self.time + cd
        if k not in ('bomba', 'cuchillos') and k not in SUMMONS:
            self.ev('quaff', int(p.x), int(p.y), k)
        if not CONSUMABLES[k][5]:
            cs[k] -= 1
            if cs[k] <= 0:
                del cs[k]
                self.d_cons_cycle(p)
        p.rs['cons'] = p.rs.get('cons', 0) + 1

    def d_oil(self, p, elem):
        o = getattr(p, 'oil', None)
        if o and self.time < o[1]:
            return o[0]
        return elem

    def d_stats_buffs(self, p, s):
        fam = tal_pair(p.tals)
        if fam:
            for k, v in TAL_FAMILIES[fam][3].items():
                if k in ('crit', 'ls', 'dr', 'cdr'):
                    s[k] += v
                else:
                    s[k] *= 1 + v
            s['cdr'] = min(0.5, s['cdr'])
        if 'piedra' in p.buffs:
            s['dr'] += 0.3
        if 'viento' in p.buffs:
            s['spd'] *= 1.3

    def d_snap_me(self, p):
        cs = getattr(p, 'cons', None)
        if not cs:
            return {}
        cds = getattr(p, 'ccd', {})
        o = getattr(p, 'oil', None)
        out = {'cs': [[k, cs[k], round(max(0.0, cds.get(k, 0) - self.time), 1)] for k in CONS_ORDER if k in cs],
               'csel': getattr(p, 'csel', None)}
        if o and self.time < o[1]:
            out['oil'] = [o[0], round(o[1] - self.time)]
        return out

    def d_loot_drops(self, e, p):
        """Consumibles e invocaciones que sueltan los enemigos."""
        if e.team != 'e' or self.hub:
            return
        if e.boss:
            if not e.final and self.rnd.random() < 0.5:
                self.add_loot(e.x - 30, e.y + 20, self.d_random_ash())
            return
        if self.rnd.random() < 0.045 + (0.15 if e.elite else 0):
            self.add_loot(e.x, e.y, self.d_random_cons())

    def d_chest_extra(self, x, y, tier):
        if self.rnd.random() < 0.5:
            self.add_loot(x - 40, y + 30, self.d_random_cons())
        if tier >= 2 and self.rnd.random() < 0.18:
            self.add_loot(x + 40, y + 34, self.d_random_ash())

    # ================================================================ clima (D17)
    def d_wx_init(self):
        self.wx = 'despejado'
        self.wx_t = self.rnd.uniform(90, 150)
        self.wx_strikes = []

    def d_wx_local(self, x, y):
        """Clima efectivo en un punto: el global o su variante del bioma ('ventisca', 'arena', 'ceniza')."""
        if self.wx in ('lluvia', 'tormenta'):
            b = self.gm.biome_at(x, y)
            if b in WX_BIOME:
                return WX_BIOME[b][0]
        return self.wx

    def d_wx_update(self, dt):
        if self.hub or self.over:
            return
        if self.phase_name in ('noche', 'final', 'alba', 'caida'):
            if self.wx != 'despejado':
                self.wx = 'despejado'
                self.ev('wxch', 'despejado')
            return
        self.wx_t -= dt
        if self.wx_t <= 0:
            opts = [(k, v[3]) for k, v in WEATHERS.items() if k != self.wx]
            r = self.rnd.random() * sum(w for _, w in opts)
            for k, wgt in opts:
                r -= wgt
                if r <= 0:
                    break
            self.wx = k
            self.wx_t = self.rnd.uniform(110, 190) if k != 'despejado' else self.rnd.uniform(120, 200)
            self.ev('wxch', k)
        if self.wx == 'tormenta':
            self.wx_bolt = getattr(self, 'wx_bolt', 3.0) - dt
            if self.wx_bolt <= 0:
                self.wx_bolt = self.rnd.uniform(2.0, 3.5)
                pl = [p for p in self.plist() if p.alive and not self.gm.in_dungeon(p.x, p.y)]
                if pl:
                    p = self.rnd.choice(pl)
                    if self.d_wx_local(p.x, p.y) == 'tormenta':
                        a = self.rnd.random() * TAU
                        d = self.rnd.uniform(60, 420)
                        x, y = p.x + math.cos(a) * d, p.y + math.sin(a) * d
                        dmg = 26 * (1 + 0.3 * (self.day - 1))
                        self.hazards.append({'k': 'circle', 'x': x, 'y': y, 'r': 75, 't': 1.1, 'tt': 1.1, 'dmg': dmg, 'team': 'e',
                                             'elem': 'rayo', 'owner': -1})
                        self.wx_strikes.append([x, y, self.time + 1.1, dmg * 2.5])
        keep = []
        for st in self.wx_strikes:
            if self.time >= st[2]:
                self.ev('sky', st[0], st[1])
                for e in list(self.ents.values()):
                    if e.alive and e.team == 'e' and not e.boss and (e.x - st[0]) ** 2 + (e.y - st[1]) ** 2 < 75 ** 2:
                        self.hurt_ent(e, st[3], 'rayo', None)
            else:
                keep.append(st)
        self.wx_strikes = keep

    def d_wx_elem_mult(self, x, y, elem):
        if not elem or self.wx == 'despejado':
            return 1.0
        w = self.d_wx_local(x, y)
        if w in ('lluvia', 'tormenta'):
            return 0.75 if elem == 'fuego' else (1.2 if elem == 'rayo' else 1.0)
        if w == 'ceniza' and elem == 'fuego':
            return 1.25
        return 1.0

    def d_wx_stats(self, p, s):
        if self.hub or self.wx == 'despejado':
            return
        w = self.d_wx_local(p.x, p.y)
        if w == 'niebla':
            s['crit'] += 0.08
        elif w == 'ventisca':
            s['spd'] *= 0.88
            s['stregen'] *= 0.8
        elif w == 'arena':
            s['spd'] *= 0.9

    # ================================================================ cazadores de la noche (D12)
    def d_hunter_update(self, dt):
        if self.mode == 'pvp' or self.day < 2 or self.phase_name not in ('explora', 'cierre'):
            return
        self.hunt_t = getattr(self, 'hunt_t', self.rnd.uniform(60, 120)) - dt
        if self.hunt_t > 0:
            return
        self.hunt_t = self.rnd.uniform(200, 320) * self.speed
        if any(w['k'] == 'cazador' for w in self.wevs):
            return
        self.d_spawn_hunter()

    def d_spawn_hunter(self, target=None):
        pl = [p for p in self.plist() if p.alive and not self.gm.in_dungeon(p.x, p.y)]
        if not pl:
            return None
        p = target or self.rnd.choice(pl)
        for i in range(30):
            a = self.rnd.random() * TAU
            x, y = p.x + math.cos(a) * 750, p.y + math.sin(a) * 750
            if self.gm.in_dungeon(x, y) or self.gm.tile_at(x, y) in (T_DEEP, T_SHALLOW, T_LAVA):
                continue
            x, y = self.free_spot_near(x, y, 16, 60)
            break
        else:
            x, y = self.free_spot_near(p.x + 500, p.y, 16, 200)
        kind = self.rnd.choice(list(HUNTERS))
        e = self.spawn_enemy(kind, x, y, 3 + 2 * self.day + self.nl // 2)
        self.d_make_elite(e, 1 + (1 if self.day >= 3 else 0))
        if 'gigante' in e.affixes:
            e.affixes.remove('gigante')
            e.acode = e.acode.replace('g', '')
        e.hunter = True
        e.flasks = 3
        e.active = True
        e.target = p.id
        e.state = 'chase'
        self.wev_id += 1
        w = {'id': self.wev_id, 'k': 'cazador', 'x': x, 'y': y, 'st': 1, 'wave': 0, 'end': self.time + 300, 'boss': e.id}
        self.wevs.append(w)
        name = HUNTER_NAMES[e.id % len(HUNTER_NAMES)]
        self.banner('CAZADOR DE LA NOCHE', f'{name} persigue a {p.name}')
        self.ev('wev', 'cazador', int(x), int(y))
        return e

    def d_hunter_tick(self, e, dt):
        if not getattr(e, 'hunter', False):
            return
        p = self.players.get(e.target) if e.target is not None else None
        if p is None or not p.alive:
            pl = [q for q in self.plist() if q.alive]
            if pl:
                e.target = min(pl, key=lambda q: (q.x - e.x) ** 2 + (q.y - e.y) ** 2).id
        e.active = True
        if e.hp < e.mhp * 0.4 and e.flasks > 0 and 'stun' not in e.status and self.time > getattr(e, 'flask_t', 0):
            e.flask_t = self.time + 2.0
            e.flasks -= 1
            e.hp = min(e.mhp, e.hp + e.mhp * 0.35)
            self.ev('eheal', e.x, e.y)
            self.ev('txt', e.x, e.y - 40, 'Bebe un frasco', 255, 150, 160)

    def d_hunter_events(self, w):
        e = self.ents.get(w.get('boss'))
        if e is None or not e.alive:
            if w['st'] < 2:
                w['st'] = 2
                w['end'] = self.time + 4
                self.ev('wevok', 'cazador', int(w['x']), int(w['y']))
            return
        w['x'], w['y'] = e.x, e.y
        if self.time >= w['end']:
            e.alive = False
            self.ev('fade', int(e.x), int(e.y))
            self.note('El cazador se retira entre las sombras', (200, 150, 170))

    def d_hunter_loot(self, e):
        if getattr(e, 'hunter', False):
            pw = 1 + 0.1 * (self.day - 1)
            self.add_loot(e.x, e.y + 20, make_weapon(self.rnd, 4 if self.rnd.random() < 0.35 else 3, power=pw))
            self.add_loot(e.x - 30, e.y, self.d_random_cons())
            self.add_loot(e.x + 30, e.y, self.d_random_cons())

    # ================================================================ obras del Bastión (D16)
    def d_apply_obras(self, p):
        if self.hub or getattr(p, 'o_applied', False) or not p.meta:
            return
        p.o_applied = True
        if p.up('o_taller'):
            cs = p.__dict__.setdefault('cons', {})
            cs['bomba'] = cs.get('bomba', 0) + 2
            cs['cuchillos'] = cs.get('cuchillos', 0) + 3
            p.csel = getattr(p, 'csel', None) or 'bomba'
        if p.up('o_capilla'):
            k = self.rnd.choice([k for k in CONS_ORDER if CONSUMABLES[k][5]])
            p.__dict__.setdefault('cons', {})[k] = 1
            p.csel = getattr(p, 'csel', None) or k

    # ================================================================ catacumbas y trampas (D3)
    def d_trap_phase(self, tr):
        per, win = TRAP_TIMING[tr['k']]
        return (self.time + tr['off']) % per, per, win

    def d_traps_update(self, dt):
        traps = getattr(self.gm, 'traps', None)
        if not traps:
            return
        self.trap_t = getattr(self, 'trap_t', 0) - dt
        if self.trap_t <= 0:
            self.trap_t = 0.5
            pl = [p for p in self.plist() if p.alive]
            self.trap_near = [i for i, tr in enumerate(traps) if any((p.x - tr['x']) ** 2 + (p.y - tr['y']) ** 2 < 700 ** 2 for p in pl)]
        dmgk = 1 + 0.3 * (self.day - 1)
        for i in getattr(self, 'trap_near', ()):
            tr = traps[i]
            ph, per, win = self.d_trap_phase(tr)
            cyc = int((self.time + tr['off']) // per)
            k = tr['k']
            if k == 'pinchos':
                if ph >= per - win:
                    hit = tr.setdefault('_hit', {})
                    for p in self.plist():
                        if p.alive and hit.get(p.id) != cyc and (p.x - tr['x']) ** 2 + (p.y - tr['y']) ** 2 < 22 ** 2:
                            hit[p.id] = cyc
                            self.hurt_player(p, 22 * dmgk, 'sangrado', None)
                    for e in self.grid.get((int(tr['x']) >> 7, int(tr['y']) >> 7), ()):
                        if e.alive and e.team == 'e' and not e.boss and hit.get(-e.id) != cyc and \
                                (e.x - tr['x']) ** 2 + (e.y - tr['y']) ** 2 < 22 ** 2:
                            hit[-e.id] = cyc
                            self.hurt_ent(e, 30 * dmgk, 'sangrado', None)
            else:
                last = tr.get('_cyc')
                if last != cyc:
                    tr['_cyc'] = cyc
                    if last is None:
                        continue
                    if k == 'flechas':
                        a = tr['a']
                        self.projs.append(dict(id=self.nid(), x=tr['x'], y=tr['y'], vx=math.cos(a) * 560, vy=math.sin(a) * 560, r=7,
                                               dmg=18 * dmgk, team='e', owner=-1, kind='flecha', life=1.1, pierce=0, hit=set(), elem='',
                                               boom=0, homing=0, slow=False, ox=tr['x'], oy=tr['y']))
                        self.ev('trap', int(tr['x']), int(tr['y']), 'flechas')
                    elif k == 'llamas':
                        self.hazards.append({'k': 'line', 'x': tr['x'], 'y': tr['y'], 'a': tr['a'], 'len': 96, 'w': 30, 't': 0.7, 'tt': 0.7,
                                             'dmg': 26 * dmgk, 'elem': 'fuego', 'owner': -1})

    # ================================================================ zonas especiales (D4)
    def d_zone_state(self):
        if not hasattr(self, 'zst'):
            self.zst = {}
            for z in getattr(self.gm, 'zones', ()):
                self.zst[z['id']] = {'st': 0, 'wave': 0, 'ids': [], 'away': 0.0, 'spawn': 0.0,
                                     'gold': [1] * len(z.get('gold', ())), 'puff': [0.0] * len(z.get('giants', ()))}
        return self.zst

    def d_zone_lvl(self, z, extra=0):
        return 1 + 2 * (self.day - 1) + z['tier'] + extra

    def d_zone_alive(self, S):
        S['ids'] = [i for i in S['ids'] if i in self.ents and self.ents[i].alive]
        return len(S['ids'])

    def d_zone_spawn(self, z, S, kind, x, y, lvl, elite=0):
        x, y = self.free_spot_near(x, y, 16, 60)
        e = self.spawn_enemy(kind, x, y, lvl)
        e.active = True
        e.d_zone = z['id']
        if elite:
            self.d_make_elite(e, elite)
        S['ids'].append(e.id)
        return e

    def d_zone_msg(self, z, text, col=None):
        for p in self.plist():
            if (p.x - z['x']) ** 2 + (p.y - z['y']) ** 2 < (z['r'] + 500) ** 2:
                p.pev.append(['msg', text])

    def d_zone_reward(self, z, S):
        S['st'] = 2
        self.d_quest_progress('zona', z['id'])
        pw = 1 + 0.1 * (self.day - 1)
        x, y = z['x'], z['y']
        self.add_loot(x - 30, y, make_talisman(self.rnd, self.rnd.choice((3, 3, 4))))
        self.add_loot(x + 30, y, make_weapon(self.rnd, self.rnd.choice((3, 4)), power=pw))
        self.add_loot(x, y + 30, make_loot(self.rnd, 3, 0.6, pw))
        for p in self.plist():
            if p.alive and (p.x - x) ** 2 + (p.y - y) ** 2 < (z['r'] + 400) ** 2:
                self.give_runes(p, 450 * (1 + 0.35 * (self.day - 1)), x, y)
                p.rs['zones'] = p.rs.get('zones', 0) + 1
        self.ev('zone', z['k'], 2, int(x), int(y))
        self.d_zone_msg(z, f"{ZONE_INFO[z['k']][0]}: ¡superada!")

    def d_zones_update(self, dt):
        zs = getattr(self.gm, 'zones', None)
        if not zs:
            return
        ST = self.d_zone_state()
        pl = [p for p in self.plist() if p.alive]
        night = self.phase_name in ('final',)
        for z in zs:
            S = ST[z['id']]
            k = z['k']
            r2 = z['r'] ** 2
            inside = [p for p in pl if (p.x - z['x']) ** 2 + (p.y - z['y']) ** 2 < r2]
            near = inside or any((p.x - z['x']) ** 2 + (p.y - z['y']) ** 2 < (z['r'] + 420) ** 2 for p in pl)
            if k == 'coliseo':
                if S['st'] == 0 and not night:
                    if any((p.x - z['x']) ** 2 + (p.y - z['y']) ** 2 < (z['r'] * 0.3) ** 2 for p in inside):
                        S['st'], S['wave'], S['away'] = 1, 0, 0.0
                        self.ev('zone', k, 1, int(z['x']), int(z['y']))
                        self.d_zone_msg(z, 'El público fantasma ruge: ¡que empiece la prueba!')
                        self.d_coliseo_wave(z, S)
                elif S['st'] == 1:
                    S['away'] = 0.0 if inside else S['away'] + dt
                    if S['away'] > 12:
                        S['st'] = 0
                        for i in S['ids']:
                            e = self.ents.get(i)
                            if e:
                                e.d_zone = None
                        S['ids'] = []
                        self.ev('zone', k, 3, int(z['x']), int(z['y']))
                        self.d_zone_msg(z, 'Has abandonado la arena. La prueba se reinicia.')
                    elif self.d_zone_alive(S) == 0:
                        S['wave'] += 1
                        if S['wave'] >= 3:
                            self.d_zone_reward(z, S)
                        else:
                            self.d_coliseo_wave(z, S)
            elif k == 'torre':
                if S['st'] == 0 and near:
                    S['st'] = 1
                    for (cx, cy) in z['crys']:
                        self.d_zone_spawn(z, S, 'centinela', cx, cy, self.d_zone_lvl(z, 1))
                    self.d_zone_spawn(z, S, self.rnd.choice(('mago_hielo', 'bruja', 'nigromante')), z['mage'][0], z['mage'][1],
                                      self.d_zone_lvl(z, 2), elite=2)
                elif S['st'] == 1 and self.d_zone_alive(S) == 0:
                    self.d_zone_reward(z, S)
            elif k == 'hundida':
                if inside and S['st'] < 2:
                    S['spawn'] -= dt
                    if S['spawn'] <= 0 and self.d_zone_alive(S) < 3 + len(inside):
                        S['spawn'] = self.rnd.uniform(6, 9)
                        p = self.rnd.choice(inside)
                        a = self.rnd.random() * TAU
                        x, y = p.x + math.cos(a) * 220, p.y + math.sin(a) * 220
                        if self.gm.tile_at(x, y) in (T_SHALLOW,) and (x - z['x']) ** 2 + (y - z['y']) ** 2 < r2:
                            e = self.d_zone_spawn(z, S, 'ahogado', x, y, self.d_zone_lvl(z))
                            self.ev('rise', int(e.x), int(e.y))
            elif k == 'setas':
                if not near:
                    continue
                for j, (gx, gy) in enumerate(z['giants']):
                    S['puff'][j] -= dt
                    if S['puff'][j] <= 0 and any((p.x - gx) ** 2 + (p.y - gy) ** 2 < 110 ** 2 for p in pl):
                        S['puff'][j] = 5.5
                        self.hazards.append({'k': 'field', 'kind': 'veneno', 'x': gx, 'y': gy, 'r': 95, 'dur': 3.0,
                                             'dps': 14 * (1 + 0.3 * (self.day - 1)), 'team': 'e', 'elem': 'veneno', 'owner': -1, 'tick': 0})
                        self.ev('spore', int(gx), int(gy))
                for j, (gx, gy) in enumerate(z['gold']):
                    if not S['gold'][j]:
                        continue
                    for p in pl:
                        if (p.x - gx) ** 2 + (p.y - gy) ** 2 < 30 ** 2:
                            S['gold'][j] = 0
                            p.hp = min(p.mhp, p.hp + p.mhp * 0.35)
                            self.add_loot(gx, gy + 24, self.d_random_cons())
                            self.ev('goldshroom', int(gx), int(gy))
                            p.pev.append(['msg', 'Seta dorada: recuperas vida y encuentras algo entre sus láminas'])
                            break

    def d_coliseo_wave(self, z, S):
        w = S['wave']
        n = 3 + w + self.nplayers() - 1
        lvl = self.d_zone_lvl(z, 1 + w)
        for i in range(n):
            a = i / n * TAU + self.rnd.random() * 0.3
            x, y = z['x'] + math.cos(a) * z['r'] * 0.6, z['y'] + math.sin(a) * z['r'] * 0.6
            self.d_zone_spawn(z, S, self.rnd.choice(COLISEO_POOL), x, y, lvl, elite=(1 if (w >= 1 and i < w) else 0) + (1 if w == 2 and i == 0 else 0))
        self.ev('wave', int(z['x']), int(z['y']), w + 1, 'coliseo')

    def d_snap_zones(self):
        ST = self.d_zone_state()
        return [[z['id'], S['st'], S['wave'], S['gold']] for z in getattr(self.gm, 'zones', ()) for S in (ST[z['id']],)]

    # ================================================================ rasgos de los enemigos nuevos (D11)
    def d_trait_tick(self, e, tr, dt):
        if tr == 'furia':
            if not getattr(e, 'enraged', False) and e.hp < e.mhp * 0.4:
                e.enraged = True
                e.spd *= 1.45
                e.dmg *= 1.3
                self.ev('enrage', int(e.x), int(e.y), int(e.r))
        elif tr == 'rastro':
            if not getattr(e, 'active', False) or e.d['spd'] <= 0:
                return
            if not hasattr(e, 'trail_p'):
                e.trail_p = (e.x, e.y)
            lx, ly = e.trail_p
            if (e.x - lx) ** 2 + (e.y - ly) ** 2 > 46 ** 2:
                e.trail_p = (e.x, e.y)
                el = e.d.get('elem', 'veneno') or 'veneno'
                self.hazards.append({'k': 'field', 'kind': el, 'x': e.x, 'y': e.y, 'r': 34, 'dur': 3.0, 'dps': e.dmg * 0.6,
                                     'team': 'e', 'elem': el, 'owner': -1, 'tick': 0})

    # ================================================================ personajes y encargos (D18)
    def d_quests(self):
        if not hasattr(self, 'quests'):
            self.quests = {}
            for npc in getattr(self.gm, 'npcs', ()):
                q = self.d_make_quest(npc)
                if q:
                    self.quests[npc['id']] = q
        return self.quests

    def d_make_quest(self, npc):
        N = NPCS[npc['k']]
        rnd = random.Random(self.gm.seed * 31 + npc['id'] * 7 + 1)
        types = list(N['quests'])
        rnd.shuffle(types)
        zones = [z for z in getattr(self.gm, 'zones', ()) if z['k'] in ('coliseo', 'torre')]
        for typ in types:
            q = {'nid': npc['id'], 'k': npc['k'], 'type': typ, 'st': 0, 'have': 0, 'n': 1, 'target': None, 'tname': ''}
            if typ == 'caza':
                b = self.gm.biome_at(npc['x'], npc['y'])
                pool = [k for k in (BIOMES.get(b, {}).get('enemies') or BIOMES[2]['enemies'])
                        if ENEMIES[k]['ai'] not in ('turret', 'minion', 'dummy')]
                if not pool:
                    continue
                q['target'] = rnd.choice(pool)
                q['tname'] = ENEMIES[q['target']]['n']
                q['n'] = rnd.randint(5, 8)
            elif typ == 'elite':
                q['n'] = rnd.choice((1, 2))
            elif typ == 'zona':
                if not zones:
                    continue
                z = rnd.choice(zones)
                q['target'] = z['id']
                q['tname'] = 'el ' + z['name'][0].lower() + z['name'][1:] if z['k'] == 'coliseo' else 'la ' + z['name'][0].lower() + z['name'][1:]
            elif typ == 'cofres':
                q['n'] = rnd.randint(3, 5)
            elif typ == 'entrega':
                spot = None
                for _ in range(200):
                    a = rnd.random() * TAU
                    d = rnd.uniform(900, 2200)
                    x, y = npc['x'] + math.cos(a) * d, npc['y'] + math.sin(a) * d
                    if 200 < x < self.gm.w * TILE - 200 and 200 < y < self.gm.ih * TILE - 200 and not blocked(self.gm, x, y, 14) \
                            and self.gm.tile_at(x, y) not in (T_DEEP, T_SHALLOW, T_LAVA) and not self.gm.in_dungeon(x, y):
                        spot = (x, y)
                        break
                if spot is None:
                    continue
                q['spot'] = spot
                q['tname'] = QUEST_ITEM_FOR.get(npc['k']) or rnd.choice(QUEST_ITEMS)
            q['desc'] = QUEST_DESC[typ].format(n=q['n'], target=q['tname'], pl='' if q['n'] == 1 else 's')
            return q
        return None

    def d_quest_progress(self, typ, target=None):
        for q in self.d_quests().values():
            if q['st'] != 1 or q['type'] != typ:
                continue
            if typ in ('caza', 'zona') and q['target'] != target:
                continue
            q['have'] = min(q['n'], q['have'] + 1)
            if q['have'] >= q['n']:
                self.d_quest_ready(q)
            else:
                self.d_quest_note(q, f"{q['desc']}: {q['have']}/{q['n']}")

    def d_quest_ready(self, q):
        q['st'] = 2
        N = NPCS[q['k']]
        self.d_quest_note(q, f"Encargo cumplido. Vuelve con {N['name']}.")
        self.ev('qready', q['k'], q['nid'])

    def d_quest_note(self, q, text):
        for p in self.plist():
            p.pev.append(['msg', text])

    def d_quests_update(self, dt):
        Q = self.d_quests()
        for q in Q.values():
            if q['st'] == 1 and q['type'] == 'entrega':
                x, y = q['spot']
                for p in self.plist():
                    if p.alive and (p.x - x) ** 2 + (p.y - y) ** 2 < 46 ** 2:
                        q['have'] = 1
                        self.ev('qitem', int(x), int(y))
                        self.d_quest_ready(q)
                        break

    def d_near_npc(self, p, rad=90):
        for npc in getattr(self.gm, 'npcs', ()):
            if (npc['x'] - p.x) ** 2 + (npc['y'] - p.y) ** 2 < rad * rad:
                return npc
        return None

    def d_npc_interact(self, p):
        if self.hub:
            return False
        npc = self.d_near_npc(p)
        if npc is None:
            return False
        q = self.d_quests().get(npc['id'])
        p.pev.append(['npc', npc['id'], npc['k'], self.d_quest_view(q)])
        return True

    def d_quest_view(self, q):
        if q is None:
            return None
        return {'type': q['type'], 'st': q['st'], 'have': q['have'], 'n': q['n'], 'desc': q['desc']}

    def d_npc_action(self, p, a):
        try:
            nid, op = int(a[1]), a[2]
        except (IndexError, TypeError, ValueError):
            return
        npc = next((n for n in getattr(self.gm, 'npcs', ()) if n['id'] == nid), None)
        if npc is None or (npc['x'] - p.x) ** 2 + (npc['y'] - p.y) ** 2 > 160 ** 2:
            return
        q = self.d_quests().get(nid)
        if q is None:
            return
        N = NPCS[q['k']]
        if op == 'accept' and q['st'] == 0:
            q['st'] = 1
            self.d_quest_note(q, f"Nuevo encargo de {N['name']}: {q['desc']}")
            self.ev('qnew', q['k'], nid)
        elif op == 'claim' and q['st'] == 2:
            q['st'] = 3
            pw = 1 + 0.1 * (self.day - 1)
            self.add_loot(npc['x'] + 30, npc['y'] + 20, make_loot(self.rnd, 3, 0.5, pw))
            if self.rnd.random() < 0.5:
                self.add_loot(npc['x'] - 30, npc['y'] + 20, self.d_random_cons())
            for pl in self.plist():
                self.give_runes(pl, 300 * (1 + 0.35 * (self.day - 1)), npc['x'], npc['y'])
                pl.rs['quests'] = pl.rs.get('quests', 0) + 1
                pl.rs.setdefault('npcq', []).append(q['k'])
            self.ev('qdone', q['k'], nid, int(npc['x']), int(npc['y']))
        p.pev.append(['npc', nid, q['k'], self.d_quest_view(q), 1])

    def d_snap_quests(self):
        out = []
        for q in self.d_quests().values():
            if q['st'] in (1, 2):
                out.append([q['nid'], q['k'], q['st'], q['have'], q['n'], q['desc'],
                            [int(q['spot'][0]), int(q['spot'][1])] if q['type'] == 'entrega' and q['st'] == 1 else None])
        return out
