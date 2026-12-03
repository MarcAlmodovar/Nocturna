# -*- coding: utf-8 -*-
"""Servidor: personajes desbloqueables, formas de transformación, aspectos y reliquias."""
import math
from data import *

TAU = math.tau
SONGS = ['guerra', 'viento', 'vida']


class ExtMixin:
    # ------------------------------------------------------------ utilidades
    def relic(self, p, k):
        return k in p.relics

    def form_weapon(self, p):
        if p.form and p.form_t > 0:
            c = WEAPON_CATS[p.form]
            return {'t': 'w', 'c': p.form, 'n': c['name'], 'r': 4, 'd': round(c['dmg'] * (1 + 0.09 * (p.lvl - 1)), 1), 'e': c.get('elem', ''),
                    'a': []}
        return None

    def set_form(self, p, form, dur):
        p.form = form
        p.form_t = dur
        p.combo_i = 0
        p.art_cd = 0
        p.mounted = False
        self.ev('form', p.id, form, int(p.x), int(p.y))
        self.ev('shake', p.x, p.y, 10)

    def in_timestop(self, e):
        for (x, y, r, t0, t1) in self.timestops:
            if self.time < t1 and (e.x - x) ** 2 + (e.y - y) ** 2 < r * r:
                if e.boss and self.time > t0 + 2.0:
                    continue
                return True
        return False

    def juglar_near(self, p):
        for j in self.plist():
            if j.char == 'juglar' and j.alive and (j is p or self.coop()) and (j.x - p.x) ** 2 + (j.y - p.y) ** 2 < 360 ** 2:
                return j
        return None

    # ------------------------------------------------------------ estadísticas
    def ext_stats(self, p, s):
        R = p.relics
        if 'pacto' in R:
            s['dmg'] *= 1.45
        if 'cadenas' in R:
            s['dr'] += 0.35
            s['spd'] *= 0.85
        if 'pluma' in R:
            s['spd'] *= 1.2
        if 'ancla' in R:
            s['aspd'] *= 0.9
        if 'ojo' in R:
            s['crit'] += 0.2
        if 'cristal' in R:
            s['mhp'] *= 0.7
        if 'moneda' in R:
            s['runes'] *= 2
        if 'grimorio' in R:
            s['ult'] *= 2
        n = p.ext.get('crowns', 0)
        if 'corona' in R and n:
            s['dmg'] *= 1 + 0.06 * n
            s['mhp'] *= 1 + 0.05 * n
        f = p.form if p.form_t > 0 else None
        if f == 'f_bestia':
            s['spd'] *= 1.3
            s['dr'] += 0.3
        elif f == 'f_dragon':
            s['spd'] *= 1.15
            s['dr'] += 0.15
        elif f == 'f_espectro':
            s['spd'] *= 1.4
            s['dr'] += 0.5
            s['ls'] += 0.2
        b = p.buffs
        if 'aullido' in b:
            s['spd'] *= 1.3
        if 'elixir_fuerza' in b or 'dado_furia' in b:
            s['dmg'] *= 1.3 if 'elixir_fuerza' in b else 1.5
        if 'elixir_prisa' in b or 'dado_prisa' in b:
            s['spd'] *= 1.3
        if 'escudo' in b:
            s['dr'] += 0.4
        c = p.char
        if c == 'alquimista':
            s['flask'] *= 1.4
        if c == 'segador':
            s['dmg'] *= 1 + 0.02 * p.ext.get('souls', 0)
        if p.tf > 0 and c == 'licantropa':
            s['ls'] += 0.25
            s['dmg'] *= 1.3
        j = self.juglar_near(p)
        if j:
            s['dmg'] *= 1.1
            s['spd'] *= 1.1
            allsongs = j.tf > 0
            if allsongs or 'cancion_guerra' in j.buffs:
                s['dmg'] *= 1.25
            if allsongs or 'cancion_viento' in j.buffs:
                s['spd'] *= 1.3

    # ------------------------------------------------------------ actualización por tick
    def ext_update(self, p, dt):
        e_ = p.ext
        c = p.char
        if c == 'cronomante':
            hist = e_.setdefault('hist', [])
            if not hist or self.time - hist[-1][0] >= 0.1:
                hist.append((self.time, p.x, p.y, p.hp))
                while hist and self.time - hist[0][0] > 3.6:
                    hist.pop(0)
        if c == 'licantropa' and self.time - e_.get('last_hurt', -99) > 4 and p.hp < p.mhp:
            self.heal(p, p.mhp * 0.02 * dt, show=False)
        if c == 'dracona':
            p.status.pop('burn', None)
        if p.form_t > 0:
            if c == 'licantropa' and p.tf > 0:
                p.form_t = max(p.form_t, p.tf)
            p.form_t -= dt
            if p.form_t <= 0:
                p.form = None
                p.form_t = 0
                p.combo_i = 0
                self.ev('form', p.id, '', int(p.x), int(p.y))
        elif c == 'licantropa' and p.tf > 0:
            self.set_form(p, 'f_bestia', p.tf)
        if c == 'titiritera' and self.tick_n % 15 == 0 and p.tf <= 0:
            n = sum(1 for m in self.ents.values() if m.team == 'p' and m.owner == p.id and m.alive and getattr(m, 'puppet', False))
            p.tf_m = max(p.tf_m, n / 3 * 0.999)
            if n >= 3:
                self.add_tf(p, 3)
        j = self.juglar_near(p)
        if j and (j.tf > 0 or 'cancion_vida' in j.buffs) and p.hp < p.mhp:
            self.heal(p, p.mhp * 0.025 * dt, show=False, src=j)
        # reliquias
        R = p.relics
        if not R:
            return
        if 'reloj' in R:
            e_['reloj'] = e_.get('reloj', 25.0) - dt
            if e_['reloj'] <= 0 and self.hostiles_of_player(p, p.x, p.y, 380):
                e_['reloj'] = 25.0
                self.timestop(p, 380, 2.5)
        if 'cristal' in R and not e_.get('cshield'):
            e_['cshield_t'] = e_.get('cshield_t', 6.0) - dt
            if e_['cshield_t'] <= 0:
                e_['cshield'] = True
                e_['cshield_t'] = 6.0
        if 'dado' in R:
            e_['dado'] = e_.get('dado', 15.0) - dt
            if e_['dado'] <= 0:
                e_['dado'] = 15.0
                r = self.rnd.randrange(5)
                txt = ['¡Furia!', '¡Prisa!', '¡Curación!', '¡Invisible!', '¡Definitiva!'][r]
                if r == 0:
                    p.buffs['dado_furia'] = 6.0
                elif r == 1:
                    p.buffs['dado_prisa'] = 6.0
                elif r == 2:
                    self.heal(p, p.mhp * 0.25)
                elif r == 3:
                    p.inv = 3.0
                else:
                    p.ult = min(100.0, p.ult + 25)
                self.ev('txt', p.x, p.y - 40, 'Dado: ' + txt, 255, 255, 255)
        if 'totem' in R and self.tick_n % 15 == 0:
            wid = e_.get('wolf')
            w = self.ents.get(wid) if wid else None
            if w is None or not w.alive:
                e_['wolf_t'] = e_.get('wolf_t', 0.0) - 0.5
                if e_['wolf_t'] <= 0:
                    x, y = self.free_spot_near(p.x, p.y, 14, 60)
                    m = self.spawn_enemy('lobo_espectral', x, y, p.lvl + 2, team='p')
                    m.owner, m.life, m.active = p.id, None, True
                    m.dmg *= p.stats['dmg']
                    e_['wolf'] = m.id
                    e_['wolf_t'] = 25.0
                    self.ev('spawn', x, y, 'alma')

    def timestop(self, p, r, dur):
        self.timestops = [t for t in self.timestops if self.time < t[4]]
        self.timestops.append((p.x, p.y, r, self.time, self.time + dur))
        self.ev('timestop', int(p.x), int(p.y), r, dur)
        for pr in self.projs:
            if pr['team'] == 'e' and (pr['x'] - p.x) ** 2 + (pr['y'] - p.y) ** 2 < r * r:
                pr['frz'] = dur

    # ------------------------------------------------------------ daño
    def ext_dmg(self, p, tgt, d, elem):
        if p.char == 'dracona' and elem == 'fuego':
            d *= 1.25
        if p.char == 'segador' and p.tf > 0 and hasattr(tgt, 'boss') and not tgt.boss and tgt.hp < tgt.mhp * 0.2:
            d = max(d, tgt.hp + 1)
        return d

    def ext_on_hit(self, p, tgt, dealt, d, elem, no_chain, crit):
        c = p.char
        is_ent = hasattr(tgt, 'boss')
        if c == 'licantropa' and is_ent and not no_chain and elem != 'sangrado' and self.rnd.random() < 0.4:
            self.player_hit(p, tgt, 2, 'sangrado', 0, 0, no_chain=True)
        if c == 'titiritera' and is_ent:
            tgt.status['frost'] = [2.0, 0.7]
        if c == 'cronomante' and is_ent and not no_chain and (p.tf > 0 or self.time >= p.ext.get('echo_t', 0)):
            p.ext['echo_t'] = self.time + 6

            def echo(t_=tgt, b_=d / max(0.01, p.stats['dmg'])):
                yield 0.35
                if t_.alive:
                    self.ev('spark', int(t_.x), int(t_.y))
                    self.player_hit(p, t_, b_ * 0.8, elem, 0, 40, no_chain=True)
            p.wgens.append([echo(), 0.0])
        if c == 'dracona':
            if elem == 'fuego' and is_ent:
                self.add_tf(p, 0.34)
            if p.tf > 0 and not no_chain:
                self.ev('boom', int(tgt.x), int(tgt.y), 70, 'fuego')
                for e in self.hostiles_of_player(p, tgt.x, tgt.y, 70):
                    if e is not tgt:
                        self.player_hit(p, e, d * 0.4 / max(0.01, p.stats['dmg']), 'fuego', 0, 120, no_chain=True)
        R = p.relics
        if 'semilla' in R and not no_chain:
            p.ext['hits6'] = p.ext.get('hits6', 0) + 1
            if p.ext['hits6'] >= 6:
                p.ext['hits6'] = 0
                self.hazards.append({'k': 'circle', 'x': tgt.x, 'y': tgt.y, 'r': 80, 't': 0.25, 'tt': 0.25, 'dmg': self.skill_base(p) * 1.5,
                                     'team': 'p', 'elem': 'rayo', 'owner': p.id, 'sky': 1})
        if 'ojo' in R and crit and is_ent:
            tgt.status['frost'] = [2.0, 0.6]

    def ext_on_kill(self, p, e):
        if e.boss:
            for q in self.plist():
                if 'corona' in q.relics and (q is p or self.coop()):
                    q.ext['crowns'] = q.ext.get('crowns', 0) + 1
                    self.ev('txt', q.x, q.y - 40, '¡La corona se fortalece!', 240, 200, 90)
        if p is None:
            return
        c = p.char
        if c == 'segador':
            s_ = min(20, p.ext.get('souls', 0) + 1)
            p.ext['souls'] = s_
            self.ev('soul', int(e.x), int(e.y), p.id)
            if p.tf <= 0:
                p.tf_m = max(p.tf_m, s_ / 20 * 0.999)
                if s_ >= 20:
                    self.add_tf(p, 20)
        if c == 'licantropa' and p.form == 'f_bestia' and p.form_t > 0:
            self.add_tf(p, 1)
        if 'pacto' in p.relics:
            self.heal(p, p.mhp * 0.06, show=False)
        if 'calavera' in p.relics and not e.boss:
            self.ev('boom', int(e.x), int(e.y), 90, 'fuego')
            for o in self.hostiles_of_player(p, e.x, e.y, 90):
                self.player_hit(p, o, self.skill_base(p) * 0.8 / p.stats['dmg'], 'fuego', math.atan2(o.y - e.y, o.x - e.x), 200, no_chain=True)

    def ext_hurt(self, p, dmg, src, elem, kbx, kby):
        e_ = p.ext
        e_['last_hurt'] = self.time
        if p.char == 'dracona' and elem == 'fuego':
            dmg *= 0.5
        if p.form == 'f_dragon' and p.form_t > 0 and src is None:
            dmg *= 0.2
        R = p.relics
        if 'cristal' in R and e_.get('cshield') and dmg > 0:
            e_['cshield'] = False
            self.ev('shatter', int(p.x), int(p.y), 50)
            self.ev('txt', p.x, p.y - 34, 'Escudo de cristal', 220, 160, 255)
            return 0, 0, 0
        if 'cadenas' in R:
            kbx = kby = 0
        if 'moneda' in R and p.runes > 0:
            lost = int(p.runes * 0.02)
            if lost:
                p.runes -= lost
                self.ev('txt', p.x + 20, p.y - 24, f'-{lost} runas', 255, 200, 90)
        return dmg, kbx, kby

    # ------------------------------------------------------------ acciones con reliquias
    def relic_on_roll(self, p):
        R = p.relics
        if 'pluma' in R:
            p.st = min(p.mst, p.st + 16)
        if 'brujula' in R:
            x, y = p.x, p.y

            def g():
                yield 0.3
                self.ev('implode', int(x), int(y), 90)
                for e in self.hostiles_of_player(p, x, y, 110):
                    self.player_hit(p, e, self.skill_base(p) * 1.1 / p.stats['dmg'], '', math.atan2(e.y - y, e.x - x), 260, stun=0.3,
                                    no_chain=True)
            p.wgens.append([g(), 0.0])

    def ext_on_flask(self, p):
        if p.char == 'alquimista':
            r = self.rnd.randrange(3)
            k = ['elixir_prisa', 'elixir_fuerza', 'escudo'][r]
            p.buffs[k] = 8.0
            self.ev('txt', p.x, p.y - 40, ['¡Elixir de prisa!', '¡Elixir de fuerza!', '¡Elixir de piedra!'][r], 230, 210, 110)
        if 'lagrima' in p.relics:
            p.buffs['escudo'] = 4.0
            for q in self.plist():
                if q is not p and self.coop() and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < 300 ** 2:
                    self.heal(q, q.mhp * p.stats['flask'] * 0.5, src=p)
            self.ev('heal', p.x, p.y)

    def relic_on_ult(self, p):
        if 'grimorio' in p.relics:
            p.hp = max(1.0, p.hp - p.hp * 0.2)
            self.ev('txt', p.x, p.y - 40, 'El grimorio cobra su precio', 180, 100, 240)

    def relic_on_attack(self, p, which):
        if which == 'h' and 'ancla' in p.relics:
            self.hazards.append({'k': 'ring', 'x': p.x, 'y': p.y, 'r': 20, 'spd': 480, 'w': 24, 'maxr': 230, 'dmg': self.skill_base(p) * 0.9 / p.stats['dmg'],
                                 'team': 'p', 'elem': '', 'hit': set(), 'owner': p.id})
            self.ev('slam', p.x, p.y, 90, '')

    def relic_revive(self, p):
        if 'fenix' not in p.relics or self.hub or p.ext.get('fenix_day') == self.day:
            return False
        p.ext['fenix_day'] = self.day
        p.hp = p.mhp * 0.5
        p.iframe = max(p.iframe, 3.0)
        self.ev('boom', int(p.x), int(p.y), 240, 'fuego')
        self.ev('shake', p.x, p.y, 16)
        self.ev('txt', p.x, p.y - 40, '¡Renaces de tus cenizas!', 255, 160, 60)
        for e in self.hostiles_of_player(p, p.x, p.y, 240):
            self.player_hit(p, e, self.skill_base(p) * 5 / p.stats['dmg'], 'fuego', math.atan2(e.y - p.y, e.x - p.x), 500, stun=1.0, no_chain=True)
        return True

    # ------------------------------------------------------------ habilidades [Q]
    def ext_skill(self, p, SB):
        c = p.char
        a = p.aim
        D = p.stats['dmg']
        if c == 'licantropa':
            self.ev('roar', p.x, p.y)
            self.ev('howl', int(p.x), int(p.y))
            p.buffs['aullido'] = 5.0
            for e in self.hostiles_of_player(p, p.x, p.y, 300):
                if hasattr(e, 'boss'):
                    e.status['stun'] = [0.5 if e.boss else 1.5, 0]
                    self.ev('txt', e.x, e.y - e.r - 20, '¡Aterrado!', 255, 220, 150)
        elif c == 'dracona':
            def g():
                for i in range(14):
                    for k in range(3):
                        aa = p.aim + self.rnd.uniform(-0.32, 0.32)
                        self.add_pproj(p, 'llama', aa, 560 * self.rnd.uniform(0.8, 1.15), SB * 0.32, 'fuego', life=0.55, r=11, pierce=1)
                    yield 0.085
            p.wgens.append([g(), 0.0])
            p.atk_cd = max(p.atk_cd, 1.2)
            self.ev('sw', p.id, 'lanza', round(a, 2), 'cast', 30, 0, 1, 1.2)
        elif c == 'cronomante':
            hist = p.ext.get('hist', [])
            old = hist[0] if hist else (self.time, p.x, p.y, p.hp)
            self.ev('rewind', int(p.x), int(p.y), int(old[1]), int(old[2]))
            self.tp(p, old[1], old[2])
            if old[3] > p.hp:
                self.heal(p, old[3] - p.hp)
            p.iframe = max(p.iframe, 0.5)
            p.ext['hist'] = []
            p.q_cd = p.q_max = 0.6 if p.tf > 0 else p.q_cd * 0.75
            self.add_tf(p, 1)
        elif c == 'titiritera':
            tx, ty = self.aim_point(p, 420)
            cands = [e for e in self.hostiles_of_player(p, tx, ty, 220) if hasattr(e, 'boss') and not e.boss and e.d.get('ai') != 'dummy']
            if not cands:
                cands = [e for e in self.hostiles_of_player(p, p.x, p.y, 380) if hasattr(e, 'boss') and not e.boss and e.d.get('ai') != 'dummy']
            if not cands:
                p.q_cd = 1.0
                p.pev.append(['msg', 'No hay ningún enemigo al que enhebrar'])
                return
            e = min(cands, key=lambda q: (q.x - tx) ** 2 + (q.y - ty) ** 2)
            e.team, e.owner, e.life, e.puppet = 'p', p.id, 14.0, True
            e.target = None
            e.state = 'chase'
            e.status.clear()
            e.hp = e.mhp
            e.dmg *= 1.5
            self.ev('puppet', int(p.x), int(p.y), int(e.x), int(e.y))
            if p.tf > 0:
                p.q_cd = p.q_max = 1.5
        elif c == 'alquimista':
            tx, ty = self.aim_point(p, 460)
            kinds = ['fuego', 'hielo', 'veneno', 'sagrado'] if p.tf > 0 else [self.rnd.choice(['fuego', 'hielo', 'veneno', 'sagrado'])]
            for i, k in enumerate(kinds):
                x, y = (tx, ty) if len(kinds) == 1 else (tx + math.cos(i / 4 * TAU) * 110, ty + math.sin(i / 4 * TAU) * 110)
                self.ev('flask', int(p.x), int(p.y), int(x), int(y), k)
                h = {'k': 'circle', 'x': x, 'y': y, 'r': 110, 't': 0.45, 'tt': 0.45, 'dmg': SB * D * (1.6 if k != 'sagrado' else 0.6),
                     'team': 'p', 'elem': k, 'owner': p.id}
                if k == 'fuego':
                    h['after'] = {'k': 'field', 'kind': 'fuego', 'x': x, 'y': y, 'r': 105, 'dur': 4.0, 'dps': SB * D * 0.8, 'team': 'p',
                                  'elem': 'fuego', 'owner': p.id, 'tick': 0}
                elif k == 'hielo':
                    h['after'] = {'k': 'field', 'kind': 'glaciar', 'x': x, 'y': y, 'r': 110, 'dur': 1.6, 'dps': 0, 'team': 'p', 'elem': 'hielo',
                                  'owner': p.id, 'tick': 0}
                    for e in self.hostiles_of_player(p, x, y, 130):
                        if hasattr(e, 'boss'):
                            e.status['stun'] = [0.45 + (0 if e.boss else 1.6), 0]
                            e.status['frost'] = [3.5, 0.5]
                elif k == 'veneno':
                    h['after'] = {'k': 'field', 'kind': 'veneno', 'x': x, 'y': y, 'r': 130, 'dur': 6.0, 'dps': SB * D * 0.7, 'team': 'p',
                                  'elem': 'veneno', 'owner': p.id, 'tick': 0}
                else:
                    h['after'] = {'k': 'field', 'kind': 'sagrado', 'x': x, 'y': y, 'r': 130, 'dur': 4.0, 'dps': SB * D * 0.3, 'team': 'p',
                                  'elem': 'sagrado', 'owner': p.id, 'tick': 0, 'heal': 0.07}
                self.hazards.append(h)
            self.ev('sw', p.id, 'vara', round(a, 2), 'throw', 40, 0, 1, 0.3)
            self.add_tf(p, 1)
        elif c == 'segador':
            n = max(3, p.ext.get('souls', 0))
            for i in range(n):
                aa = a + (i - (n - 1) / 2) * min(0.25, 2.4 / n)
                self.projs.append(dict(id=self.nid(), x=p.x, y=p.y, vx=math.cos(aa) * 420, vy=math.sin(aa) * 420, r=9, dmg=SB * 1.0, team='p',
                                       owner=p.id, kind='alma', life=4.0, pierce=0, hit=set(), elem='', boom=40, homing=3.0, ox=p.x, oy=p.y))
            p.ext['souls'] = 0
            if p.tf <= 0:
                p.tf_m = 0
        elif c == 'juglar':
            cur = p.ext.get('song', -1)
            nxt = (cur + 1) % 3
            p.ext['song'] = nxt
            for sname in SONGS:
                p.buffs.pop('cancion_' + sname, None)
            p.buffs['cancion_' + SONGS[nxt]] = 10.0
            self.ev('song', p.id, nxt, int(p.x), int(p.y))
            self.ev('txt', p.x, p.y - 40, ['♪ Canción de Guerra', '♪ Canción del Viento', '♪ Canción de la Vida'][nxt], 250, 220, 120)
            self.add_tf(p, 1)

    # ------------------------------------------------------------ definitivas [R]
    def ext_ult(self, p, SB):
        c = p.char
        if c == 'licantropa':
            self.set_form(p, 'f_bestia', 14.0)
            self.heal(p, p.mhp * 0.2)
            self.ev('roar', p.x, p.y)
        elif c == 'dracona':
            self.set_form(p, 'f_dragon', 12.0)
            self.ev('boom', int(p.x), int(p.y), 160, 'fuego')
        elif c == 'cronomante':
            self.timestop(p, 620, 5.0)
            self.add_tf(p, 1)
        elif c == 'titiritera':
            x, y = self.free_spot_near(p.x + math.cos(p.aim) * 80, p.y + math.sin(p.aim) * 80, 26, 60)
            m = self.spawn_enemy('titere_gigante', x, y, p.lvl + 3, team='p')
            m.owner, m.life, m.active = p.id, 22.0, True
            m.dmg *= p.stats['dmg'] * (2 if p.tf > 0 else 1)
            m.puppet = True
            self.ev('spawn', x, y, 'sombra')
            self.ev('puppet', int(p.x), int(p.y), int(x), int(y))
            self.ev('shake', x, y, 10)
        elif c == 'alquimista':
            self.ev('transmute', int(p.x), int(p.y), 420)
            for e in self.hostiles_of_player(p, p.x, p.y, 420):
                if not hasattr(e, 'boss'):
                    continue
                if not e.boss and not e.elite and e.d.get('ai') != 'dummy':
                    self.ev('gold', int(e.x), int(e.y))
                    self.give_runes(p, e.d.get('runes', 10) * (1 + 0.3 * (e.lvl - 1)) * 2, e.x, e.y)
                    e.hp = 0
                    self.kill_ent(e, p)
                else:
                    self.player_hit(p, e, SB * 6 / p.stats['dmg'], 'sagrado', 0, 0, stun=0.6, no_chain=True)
        elif c == 'segador':
            self.set_form(p, 'f_espectro', 9.0)
        elif c == 'juglar':
            for q in self.plist():
                if (q is p or self.coop()) and (q.x - p.x) ** 2 + (q.y - p.y) ** 2 < 520 ** 2:
                    self.heal(q, q.mhp * 0.3, src=p)
            for e in self.hostiles_of_player(p, p.x, p.y, 420):
                if hasattr(e, 'boss'):
                    e.status['stun'] = [0.6 if e.boss else 1.8, 0]

            def g():
                for i in range(3):
                    self.ev('song', p.id, 3, int(p.x), int(p.y))
                    self.hazards.append({'k': 'ring', 'x': p.x, 'y': p.y, 'r': 30, 'spd': 520, 'w': 30, 'maxr': 520, 'dmg': SB * 1.4 / p.stats['dmg'],
                                         'team': 'p', 'elem': '', 'hit': set(), 'owner': p.id})
                    yield 0.45
            p.wgens.append([g(), 0.0])
