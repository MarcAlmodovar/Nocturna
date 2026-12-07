# -*- coding: utf-8 -*-
"""Modo historia (H4a): el prólogo en el servidor (mixin de World). Los datos están en prologo.py.

Lleva la etapa del guion, las patrullas de la Guardia, a Marta y a Nela (que te siguen por la aldea), los límites del
valle mientras dura la noche, el punto donde reapareces si mueres y el salto al torrente que te lleva a Limhaven.
"""
import math
import prologo as PR
import jefes as J
from data import TILE

FAMILY_SPD = 92          # px/s
ESCORT = 330             # Marta y Nela solo avanzan si tienes a esta distancia o menos
TALK = 95                # distancia para hablar o usar algo del guion


class PrologoMixin:
    def pr_init(self, stage='hecho', ck=None):
        if stage not in PR.STAGES:
            stage = 'hecho'
        self.pr = {'st': stage, 't': 0.0, 'live': set(), 'fam': None, 'fi': 0, 'ck': tuple(ck) if ck else None, 'jump': None,
                   'heal': False}
        if stage in ('camino', 'plaza', 'huida', 'salto'):
            path = PR.family_path('huida' if stage in ('huida', 'salto') else 'camino')
            self.pr['fam'] = list(path[-1] if stage != 'camino' else path[0])
            self.pr['fi'] = len(path) - 1 if stage != 'camino' else 0
        if self.pr['ck'] is None and stage in PR.NIGHT:
            self.pr['ck'] = PR.P('start')

    def pr_on(self):
        return getattr(self, 'pr', None) is not None and self.pr['st'] != 'hecho'

    def pr_night(self):
        return getattr(self, 'pr', None) is not None and self.pr['st'] in PR.NIGHT

    # ================================================================ etapas
    def pr_set(self, st, dlg=None):
        self.pr['st'] = st
        self.pr['t'] = 0.0
        self.ev('pro', 'st', st)
        if dlg:
            self.ev('pro', 'dlg', dlg)
        if st in ('camino', 'huida'):
            self.pr['fi'] = 0
            self.pr['fam'] = list(PR.family_path(st)[0])
        self.story_save()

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
        """Jugador recién creado (o que vuelve en mitad de la noche): al punto del guion."""
        if not self.pr_night():
            return
        x, y = self.pr['ck'] or PR.P('start')
        x, y = self.free_spot_near(x, y, 16, 40)
        self.tp(p, x, y)
        p.st_grace = None

    def pr_respawn_point(self, p):
        if self.pr_night():
            return self.pr['ck'] or PR.P('start')
        return None

    # ================================================================ cada fotograma
    def pr_tick(self, dt):
        if not self.pr_on():
            return
        pr = self.pr
        pr['t'] += dt
        st = pr['st']
        pl = [p for p in self.plist() if not p.dead]
        if st in PR.NIGHT:
            self.pr_bounds()
        pr['live'] = {i for i in pr['live'] if i in self.ents and self.ents[i].alive}

        def near(pt, r):
            return any((p.x - pt[0]) ** 2 + (p.y - pt[1]) ** 2 < r * r for p in pl)

        if st == 'casas' and near(PR.P('house'), 80):
            self.pr_set('familia', 'familia')
        elif st == 'traicion' and not pr['live'] and pr['t'] > 1.0:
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
        elif st == 'despertar':
            if near(PR.P('brezal'), 45 * TILE):
                self.ev('pro', 'dlg', 'brezal')
                self.pr_set('hecho')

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
        step = FAMILY_SPD * (1.35 if not escort else 1.0) * dt
        if d <= step:
            pr['fam'] = [tx, ty]
            pr['fi'] += 1
        else:
            pr['fam'] = [fx + (tx - fx) / d * step, fy + (ty - fy) / d * step]
        return pr['fi'] >= len(path) - 1

    def pr_bounds(self):
        x0, y0, x1, y1 = PR.bounds_px()
        for p in self.plist():
            nx, ny = min(x1, max(x0, p.x)), min(y1, max(y0, p.y))
            if (nx, ny) != (p.x, p.y):
                if abs(nx - p.x) + abs(ny - p.y) > 24:
                    self.tp(p, nx, ny)
                else:
                    p.x, p.y = nx, ny
                if self.time - getattr(p, 'pr_warn', -9) > 4:
                    p.pr_warn = self.time
                    p.pev.append(['msg', 'La Guardia Gris vigila los trigales. Por ahí no sales del valle.'])

    def pr_wake(self):
        """Tras el salto: todos a la orilla del río, en Limhaven."""
        pr = self.pr
        pr['jump'] = None
        for k in [k for k, e in self.ents.items() if getattr(e, 'pr', None)]:
            del self.ents[k]
        wx, wy = PR.P('wake')
        for i, p in enumerate(self.plist()):
            x, y = self.free_spot_near(wx + i * 30, wy + 20, 16, 30)
            self.tp(p, x, y)
            p.dead = False
            p.hp = p.mhp
            p.flasks = p.mflasks
            p.st_grace = None
            self.st_region[p.id] = self.gm.region_name(x, y)   # el título lo pone el cliente
        pr['ck'] = None
        pr['fam'] = None
        self.pr_set('despertar', 'despertar')

    # ================================================================ el jugador
    def pr_interact(self, p):
        if not self.pr_on():
            return False
        st = self.pr['st']

        def close(pt):
            return (p.x - pt[0]) ** 2 + (p.y - pt[1]) ** 2 < TALK ** 2

        if st == 'orden' and close(PR.P('bertran')):
            self.pr_set('casas', 'orden')
            return True
        if st == 'familia' and close(PR.P('house')):
            self.pr['live'] = self.pr_spawn('traicion')
            self.pr_set('traicion', 'traicion')
            return True
        if st == 'salto' and close(PR.P('ledge')) and self.pr['jump'] is None:
            self.pr['jump'] = self.time + 1.4
            self.ev('pro', 'jump', int(p.x), int(p.y))
            return True
        return False

    def pr_action(self, p, a):
        if isinstance(a, list) and a and a[0] == 'pro':
            if a[1:2] == ['go'] and self.pr_on() and self.pr['st'] == 'intro':
                self.pr_set('orden')
            return True
        return False

    def pr_snap_me(self, p):
        if not self.pr_on():
            return {}
        st = self.pr['st']
        goal = {'orden': 'bertran', 'casas': 'house', 'familia': 'house', 'plaza': 'plaza', 'huida': 'ledge', 'salto': 'ledge',
                'despertar': 'brezal'}.get(st)
        out = {'s': st, 'g': [int(v) for v in PR.P(goal)] if goal else None}
        if st == 'camino' and self.pr['fam']:
            out['g'] = [int(v) for v in PR.family_path('camino')[-1]]
        if self.pr['fam']:
            out['f'] = [int(self.pr['fam'][0]), int(self.pr['fam'][1])]
        return {'pro': out}

    def pr_save(self):
        if getattr(self, 'pr', None) is None:
            return {}
        ck = self.pr['ck']
        return {'pro': self.pr['st'], 'pro_ck': [int(ck[0]), int(ck[1])] if ck else None}
