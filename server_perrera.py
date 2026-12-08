# -*- coding: utf-8 -*-
"""Modo historia, H4f: la Perrera Real en el servidor (mixin de World). Datos en perrera.py.

- La guarnición (perreros de la Guardia Gris, sabuesos del Rey y Ilario, el montero) aparece cuando alguien se acerca y
  vuelve al descansar en una gracia, como la del Castillo Gris.
- El rastrillo del foso se abre con [E] cuando ha caído el montero (lleva la llave). Se guarda.
- [E] en el carro de la Cosecha, el libro de la Perrera y la jaula del zapato: lo que se ve (texto en el cliente).
"""
import perrera as PE
from data import ENEMIES


class PerreraMixin:
    def pe_init(self, st=None):
        st = st if isinstance(st, dict) else {}
        self.pe_open = {d for d in st.get('open', []) if d in PE.DOORS}
        self.pe_live = {}
        self.pe_dead = set()
        self.pe_applied = None
        self.pe_t = 0.0
        self.pe_pts = {ch: PE.px(ch) for ch in 'RLZc'}
        self.pe_gar = PE.garrison()
        self.pe_montero = next(i for i, (k, _, _) in enumerate(self.pe_gar) if k == 'gris_montero')
        cx, cy = PE.CENTER
        sx, sy = PE.origin()
        from data import TILE
        self.pe_c = ((sx + cx) * TILE, (sy + cy) * TILE)
        self.pe_apply()

    def pe_opened(self):
        return set(self.pe_open)

    def pe_apply(self):
        op = self.pe_opened()
        if op != self.pe_applied:
            self.pe_applied = op
            self.gm.set_over(PE.cells(op), 'perrera')

    def pe_save(self):
        return {'perrera': {'open': sorted(self.pe_open)}}

    def pe_snap_me(self, p):
        cx, cy = self.pe_c
        if abs(p.x - cx) > 3000 or abs(p.y - cy) > 3000:
            return {'pe': sorted(self.pe_opened())}
        return {'pe': sorted(self.pe_opened()), 'pek': 1 if self.pe_montero in self.pe_dead else 0}

    def pe_rest(self, p):
        self.pe_dead.clear()

    def pe_enemy_died(self, e):
        idx = getattr(e, 'pe', None)
        if idx is not None:
            self.pe_dead.add(idx)
            if idx == self.pe_montero and 'foso' not in self.pe_open:
                self.ev('pe', 'llave', int(e.x), int(e.y))

    def pe_tick(self, dt):
        self.pe_t -= dt
        if self.pe_t > 0:
            return
        self.pe_t = 0.4
        self.pe_apply()
        for idx, eid in list(self.pe_live.items()):
            e = self.ents.get(eid)
            if e is None or not e.alive:
                del self.pe_live[idx]
        pl = [p for p in self.plist() if p.alive and not p.dead]
        cx, cy = self.pe_c
        if not any((p.x - cx) ** 2 + (p.y - cy) ** 2 < 1600 ** 2 for p in pl):
            return
        for idx, (k, x, y) in enumerate(self.pe_gar):
            if idx in self.pe_live or idx in self.pe_dead:
                continue
            ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 40)
            e = self.spawn_enemy(k, ex, ey, 4 if k == 'gris_montero' else 3)
            e.st = True
            e.pe = idx
            self.pe_live[idx] = e.id

    # ------------------------------------------------------------ [E]
    def pe_near(self, x, y):
        best, bd = None, 62 ** 2
        for ch, pts in self.pe_pts.items():
            for (qx, qy) in pts:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < bd:
                    best, bd = (ch, qx, qy), d2
        return best

    def pe_interact(self, p):
        hit = self.pe_near(p.x, p.y)
        if not hit:
            return False
        ch, qx, qy = hit
        say = lambda k: p.pev.append(['pe', 'txt', k])
        if ch == 'R':
            if 'foso' in self.pe_open:
                return False
            if self.pe_montero not in self.pe_dead:
                say('foso')
                return True
            self.pe_open.add('foso')
            self.pe_apply()
            self.ev('pe', 'foso', int(qx), int(qy))
            self.story_save()
        elif ch == 'L':
            say('libro')
        elif ch == 'Z':
            say('jaula')
        elif ch == 'c':
            say('carro')
        return True
