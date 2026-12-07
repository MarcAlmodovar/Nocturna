# -*- coding: utf-8 -*-
"""Modo historia (H4a): el prólogo en el servidor (mixin de World). Los datos están en prologo.py.

Lleva la etapa del guion, las lecciones del patio, las patrullas de la Guardia, a Marta y a Nela (que te siguen por la
aldea), los límites del cuartel y del valle, los fundidos (la marcha, el salto), el punto donde reapareces si mueres y
quién te da el caballo.
"""
import math
import prologo as PR
import jefes as J
from data import TILE

FAMILY_SPD = 92          # px/s
ESCORT = 330             # Marta y Nela solo avanzan si tienes a esta distancia o menos
TALK = 95                # distancia para hablar o usar algo del guion
NOTE = {'l': 'atk', 'h': 'heavy', 'a': 'art', 'roll': 'roll', 'f': 'flask'}


class PrologoMixin:
    def pr_init(self, stage='hecho', ck=None):
        if stage not in PR.STAGES:
            stage = 'hecho'
        self.pr = {'st': stage, 't': 0.0, 'live': set(), 'fam': None, 'fi': 0, 'ck': tuple(ck) if ck else None, 'jump': None,
                   'les': 0, 'cnt': 0, 'flags': set(), 'dummies': set(), 'tp_t': None}
        if stage in ('camino', 'plaza', 'huida', 'salto'):
            path = PR.family_path('huida' if stage in ('huida', 'salto') else 'camino')
            self.pr['fam'] = list(path[-1] if stage != 'camino' else path[0])
            self.pr['fi'] = len(path) - 1 if stage != 'camino' else 0
        if stage == 'leccion':           # a mitad de las lecciones: vuelven a empezar
            self.pr['st'] = 'patio'
        if stage == 'marcha':
            self.pr['st'] = 'reunion'
        if self.pr['ck'] is None:
            if stage in PR.CUARTEL:
                self.pr['ck'] = PR.P('bunk')
            elif stage in PR.NIGHT:
                self.pr['ck'] = PR.P('start')
            elif stage == 'aldren':
                self.pr['ck'] = PR.P('wake')

    def pr_on(self):
        return getattr(self, 'pr', None) is not None and self.pr['st'] != 'hecho'

    def pr_stage(self):
        return self.pr['st'] if getattr(self, 'pr', None) is not None else 'hecho'

    def pr_night(self):
        """Mientras dura la parte guiada (cuartel y Espigal) no aparecen enemigos sueltos."""
        return self.pr_stage() in PR.CUARTEL or self.pr_stage() in PR.NIGHT

    def pr_no_horse(self):
        return self.pr_stage() in PR.NO_HORSE

    # ================================================================ etapas
    def pr_set(self, st, dlg=None):
        self.pr['st'] = st
        self.pr['t'] = 0.0
        self.ev('pro', 'st', st)
        if dlg:
            self.pr_say(dlg)
        if st in ('camino', 'huida'):
            self.pr['fi'] = 0
            self.pr['fam'] = list(PR.family_path(st)[0])
        self.story_save()

    def pr_say(self, key):
        self.ev('pro', 'dlg', key)

    def pr_once(self, flag):
        """True la primera vez (para cosas que pasan una sola vez en una etapa)."""
        if flag in self.pr['flags']:
            return False
        self.pr['flags'].add(flag)
        return True

    def pr_spawn(self, key, lvl=1):
        ch, kinds = PR.PATROLS[key]
        if key == 'traicion':
            x, y = PR.P('door')
        else:
            x, y = PR.P({'1': 'g1', '2': 'g2', '3': 'g3'}[ch])
        ids = set()
        for k in kinds:
            ex, ey = self.free_spot_near(x, y, 16, 50)
            e = self.spawn_enemy(k, ex, ey, lvl)
            e.pr = key
            ids.add(e.id)
        return ids

    def pr_place(self, p):
        """Jugador recién creado (o que vuelve en mitad del prólogo): al punto del guion."""
        st = self.pr_stage()
        if not (st in PR.CUARTEL or st in PR.NIGHT or st == 'aldren'):
            return
        x, y = self.pr['ck'] or PR.P('bunk')
        x, y = self.free_spot_near(x, y, 16, 30)
        self.tp(p, x, y)
        p.st_grace = None

    def pr_respawn_point(self, p):
        st = self.pr_stage()
        if st in PR.CUARTEL or st in PR.NIGHT or st == 'aldren':
            return self.pr['ck'] or PR.P('bunk')
        return None

    def pr_tp_all(self, pt):
        for i, p in enumerate(self.plist()):
            x, y = self.free_spot_near(pt[0] + i * 30, pt[1] + 20, 16, 30)
            p.mounted = False
            self.tp(p, x, y)
            p.dead = False
            p.hp = p.mhp
            p.flasks = p.mflasks
            p.st_grace = None
            self.st_region[p.id] = self.gm.region_name(x, y)     # el título lo pone el cliente

    # ================================================================ cada fotograma
    def pr_tick(self, dt):
        if not self.pr_on():
            return
        pr = self.pr
        pr['t'] += dt
        st = pr['st']
        pl = [p for p in self.plist() if not p.dead]
        if st in PR.CUARTEL or st in PR.NIGHT:
            self.pr_bounds(st)
        pr['live'] = {i for i in pr['live'] if i in self.ents and self.ents[i].alive}

        def near(pt, r):
            return any((p.x - pt[0]) ** 2 + (p.y - pt[1]) ** 2 < r * r for p in pl)

        if st in PR.CUARTEL:
            self.pr_dummies()
        else:
            self.pr_dummies(remove=True)
        if st == 'cuartel':
            if pr['t'] > 3.0 and self.pr_once('despierta'):
                self.pr_say('despierta')
        elif st == 'leccion':
            if pr.get('next_t') and self.time >= pr['next_t']:
                pr['next_t'] = None
                pr['les'] += 1
                pr['cnt'] = 0
                if pr['les'] >= len(PR.LESSONS):
                    self.pr_set('reunion', 'brask_fin')
                else:
                    self.pr_lesson()
        elif st == 'reunion':
            if near(PR.P('gate'), 170) and self.pr_once('arenga'):
                self.pr_say('reunion')
                pr['tp_t'] = self.time + PR.dlg_time('reunion') + 0.6
            if pr['tp_t'] and self.time >= pr['tp_t']:
                pr['tp_t'] = self.time + 1.6
                pr['flags'].discard('arenga')
                self.ev('pro', 'fade', 'marcha')
                self.pr_set('marcha')
        elif st == 'marcha':
            if pr['tp_t'] and self.time >= pr['tp_t']:
                pr['tp_t'] = None
                pr['ck'] = PR.P('start')
                self.pr_tp_all(PR.P('start'))
                self.pr_set('orden')
        elif st == 'casas' and near(PR.P('house'), 80):
            self.pr_set('familia', 'familia')
        elif st == 'traicion':
            if not pr.get('spawned') and pr['t'] > 6.5:
                pr['spawned'] = True
                pr['live'] = self.pr_spawn('traicion')
            elif pr.get('spawned') and not pr['live'] and pr['t'] > 8:
                pr['spawned'] = False
                pr['live'] = self.pr_spawn('g1') | self.pr_spawn('g2')
                self.pr_set('camino', 'camino')
        elif st == 'camino':
            if self.pr_walk(dt, PR.family_path('camino'), pl) and near(pr['fam'], 300):
                pr['ck'] = PR.P('plaza_n')
                self.pr_set('plaza', 'plaza')
                for p in pl:
                    p.hp = p.mhp
                    p.flasks = p.mflasks
                    self.mg_refill(p)
                    self.ev('heal', p.x, p.y, 0)
        elif st == 'plaza':
            if pr['t'] > PR.dlg_time('plaza') + 0.5 and 'cosecha' not in self.j_fight and self.pr_once('ulric_pre'):
                b = self.j_get('cosecha')
                if b:
                    self.ev('pro', 'cam', int(b.x), int(b.y), round(min(9.0, PR.dlg_time('ulric_pre') * 0.6), 1))
                self.pr_say('ulric_pre')
            if 'ulric' in self.j_done:
                if pr.get('won') is None:
                    pr['won'] = self.time
                elif self.time - pr['won'] > J.DEATH_T + 1.2:
                    pr.pop('won', None)
                    pr['ck'] = PR.P('plaza')
                    pr['live'] = self.pr_spawn('huida', 2)
                    self.ev('shake', PR.P('plaza')[0], PR.P('plaza')[1], 6)
                    self.pr_set('huida', 'huida')
        elif st == 'huida':
            self.pr_walk(dt, PR.family_path('huida'), pl, escort=False)
            if near(PR.P('ledge'), 150):
                self.pr_set('salto', 'salto')
        elif st == 'salto':
            self.pr_walk(dt, PR.family_path('huida'), pl, escort=False)
            if pr['jump'] is not None and self.time >= pr['jump']:
                self.pr_wake()
        elif st == 'aldren':
            if pr['t'] > 9.5 and self.pr_once('aldren1'):
                self.pr_say('aldren1')
        elif st == 'mision':
            if near(PR.P('brezal'), 45 * TILE) and self.pr_once('brezal'):
                self.pr_say('brezal')

    def pr_dummies(self, remove=False):
        pr = self.pr
        if remove:
            for i in pr['dummies']:
                self.ents.pop(i, None)
            pr['dummies'] = set()
            return
        if pr['dummies'] and all(i in self.ents for i in pr['dummies']):
            return
        for i in pr['dummies']:
            self.ents.pop(i, None)
        pr['dummies'] = set()
        for x, y in PR.all_at('cuartel', 'Y'):
            e = self.spawn_enemy('muneco', x, y, 1)
            e.pr = 'muneco'
            e.active = True
            pr['dummies'].add(e.id)

    def pr_lesson(self):
        key = PR.LESSONS[self.pr['les']][0]
        self.pr_say('l_' + key)
        if key == 'flask':
            for p in self.plist():
                p.flasks = max(1, p.flasks)
                p.hp = max(1.0, p.mhp * 0.45)
                self.ev('hit', p.x, p.y, 0)
                self.ev('shake', p.x, p.y, 4)

    def pr_note(self, p, what):
        """Algo que ha hecho el jugador (para las lecciones del patio)."""
        pr = getattr(self, 'pr', None)
        if pr is None or pr['st'] != 'leccion' or pr.get('next_t'):
            return
        key, n, _ = PR.LESSONS[pr['les']]
        if NOTE.get(what) != key:
            return
        if key in ('atk', 'heavy', 'art'):
            if not any(i in self.ents and (self.ents[i].x - p.x) ** 2 + (self.ents[i].y - p.y) ** 2 < 230 ** 2 for i in pr['dummies']):
                return
        pr['cnt'] += 1
        if pr['cnt'] >= n:
            pr['next_t'] = self.time + 1.2
            self.ev('pro', 'ok', key)

    def pr_walk(self, dt, path, pl, escort=True):
        """Marta y Nela avanzan por su camino. Devuelve True al llegar al final."""
        pr = self.pr
        if pr['fam'] is None:
            pr['fam'] = list(path[0])
            pr['fi'] = 0
        fx, fy = pr['fam']
        if pr['fi'] >= len(path) - 1:
            return True
        if escort:
            if not any((p.x - fx) ** 2 + (p.y - fy) ** 2 < ESCORT ** 2 for p in pl):
                return False
            # si hay soldados cerca, se esconden y esperan
            if any(e.alive and e.team == 'e' and not e.boss and (e.x - fx) ** 2 + (e.y - fy) ** 2 < 320 ** 2 for e in self.ents.values()):
                return False
        tx, ty = path[pr['fi'] + 1]
        d = math.hypot(tx - fx, ty - fy)
        step = FAMILY_SPD * (2.0 if not escort else 1.0) * dt
        if d <= step:
            pr['fam'] = [tx, ty]
            pr['fi'] += 1
        else:
            pr['fam'] = [fx + (tx - fx) / d * step, fy + (ty - fy) / d * step]
        return pr['fi'] >= len(path) - 1

    def pr_bounds(self, st):
        x0, y0, x1, y1 = PR.bounds_px(st)
        for p in self.plist():
            nx, ny = min(x1, max(x0, p.x)), min(y1, max(y0, p.y))
            if (nx, ny) != (p.x, p.y):
                if abs(nx - p.x) + abs(ny - p.y) > 24:
                    self.tp(p, nx, ny)
                else:
                    p.x, p.y = nx, ny
                if self.time - getattr(p, 'pr_warn', -9) > 4:
                    p.pr_warn = self.time
                    p.pev.append(['msg', 'Ahora no puedes irte del cuartel.' if st in PR.CUARTEL else
                                  'La Guardia Gris vigila los trigales. Por ahí no sales del valle.'])

    def pr_wake(self):
        """Tras el salto: al campamento del caballero sin blasón, en la orilla del río (Limhaven)."""
        pr = self.pr
        pr['jump'] = None
        for k in [k for k, e in self.ents.items() if getattr(e, 'pr', None)]:
            del self.ents[k]
        pr['live'] = set()
        pr['ck'] = PR.P('wake')
        pr['fam'] = None
        self.pr_tp_all(PR.P('wake'))
        self.pr_set('aldren')

    # ================================================================ el jugador
    def pr_interact(self, p):
        if not self.pr_on():
            return False
        st = self.pr['st']

        def close(pt, r=TALK):
            return (p.x - pt[0]) ** 2 + (p.y - pt[1]) ** 2 < r * r

        if st == 'cuartel' and close(PR.P('tobias')):
            self.pr_set('patio', 'tobias')
            return True
        if st == 'patio' and close(PR.P('brask')):
            self.pr['les'] = 0
            self.pr['cnt'] = 0
            self.pr_set('leccion', 'brask')
            self.pr_lesson()
            return True
        if st == 'orden' and close(PR.P('bertran')):
            self.pr_set('casas', 'orden')
            return True
        if st == 'familia' and close(PR.P('house')):
            self.pr['spawned'] = False
            self.pr_set('traicion', 'traicion')
            return True
        if st == 'salto' and close(PR.P('ledge')) and self.pr['jump'] is None:
            self.pr['jump'] = self.time + 1.4
            self.ev('pro', 'jump', int(p.x), int(p.y))
            return True
        if st == 'aldren' and close(PR.P('camp'), 110):
            self.pr_set('mision', 'aldren2')
            return True
        if st == 'mision':
            m = getattr(self, 'mirla', None)
            if m and close(m, 100):
                self.pr_set('hecho', 'mirla')
                return True
        return False

    def pr_action(self, p, a):
        if isinstance(a, list) and a and a[0] == 'pro':
            if a[1:2] == ['go'] and self.pr_stage() == 'intro':
                self.pr['ck'] = PR.P('bunk')
                self.pr_set('cuartel')
            return True
        return False

    def pr_snap_me(self, p):
        if not self.pr_on():
            return {}
        st = self.pr['st']
        goal = {'cuartel': 'tobias', 'patio': 'brask', 'leccion': 'yard', 'reunion': 'gate', 'orden': 'bertran', 'casas': 'house',
                'familia': 'house', 'plaza': 'plaza', 'huida': 'ledge', 'salto': 'ledge', 'aldren': 'camp'}.get(st)
        out = {'s': st, 'g': [int(v) for v in PR.P(goal)] if goal else None}
        if st == 'camino' and self.pr['fam']:
            out['g'] = [int(v) for v in PR.family_path('camino')[-1]]
        if st == 'mision':
            m = getattr(self, 'mirla', None)
            out['g'] = [int(m[0]), int(m[1])] if m else [int(v) for v in PR.P('brezal')]
        if st == 'leccion':
            out['les'] = [self.pr['les'], self.pr['cnt']]
        if self.pr['fam']:
            out['f'] = [int(self.pr['fam'][0]), int(self.pr['fam'][1])]
        return {'pro': out}

    def pr_save(self):
        if getattr(self, 'pr', None) is None:
            return {}
        ck = self.pr['ck']
        return {'pro': self.pr['st'], 'pro_ck': [int(ck[0]), int(ck[1])] if ck else None}
