# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e): la Catedral de la Llama Velada en el servidor (mixin de World). Datos en catedral.py.

- La guarnición (los Hermanos de la Llama, los penitentes, los templarios, los inquisidores, las cantoras y el Cerero
  Mayor): cada uno aparece cuando alguien se le acerca; los muertos vuelven al descansar en una gracia.
- La Puerta Grande se abre con [E] desde dentro (el Nártex): el atajo del Atrio a la nave. Desde fuera está atrancada.
- La reja de la sacristía se abre con [E] cuando ha caído el Hermano Bastian (lleva la llave). Se guarda.
- La reja del presbiterio no se abre desde la nave (II-e3: se llega por debajo, por la escalera de la Santa).
- Al caer la Madre Ilse sube el rastrillo de la puerta de atrás y se abre la reja del presbiterio (atajo a la nave).
- [E] en lo que se mira (catedral.LOOKS): texto en el cliente.
"""
import catedral as CT
from data import ENEMIES

DOOR_MARKS = 'RDVQ'       # las puertas del plano de arriba que responden a [E]
# las del laboratorio (catedral.FLOOR_DOORS): marca → (clave, desde dónde se abren)
FLOOR_MARKS = {ch: (k, side) for k, (sec, ch, side) in CT.FLOOR_DOORS.items()}


def door_pts():
    out = {ch: CT.px(ch, (CT.SURFACE,)) for ch in DOOR_MARKS}
    for k, (sec, ch, side) in CT.FLOOR_DOORS.items():
        out[ch] = CT.px(ch, (sec,))
    return out


def from_side(side, x, y, qx, qy):
    """¿Está (x, y) del lado desde el que se abre la puerta de (qx, qy)?"""
    return {'sur': y > qy + 8, 'norte': y < qy - 8, 'este': x > qx + 8, 'oeste': x < qx - 8}[side]


class CatedralMixin:
    def ct_init(self, st=None):
        st = st if isinstance(st, dict) else {}
        self.ct_open = {d for d in st.get('open', []) if d in CT.DOORS or d in CT.FLOOR_DOORS}
        self.ct_applied = None
        self.ct_t = 0.0
        self.ct_pts = door_pts()
        self.ct_looks = CT.look_pts()
        self.ct_gar = CT.garrison()
        self.ct_live = {}            # número de la guarnición -> id del enemigo
        self.ct_dead = set()
        self.ct_apply()

    def ct_opened(self):
        op = set(self.ct_open)
        if 'ilse' in self.j_done:
            op.add('atras')                     # al caer Ilse sube el rastrillo de atrás
            op.add('presbiterio')               # y la reja del presbiterio se abre: atajo a la nave
        if getattr(self, 'a2_tilo', 0) >= 2:
            op.add('tilo')                      # II-f2: la cera de Tilo, rajada (catedral.cells)
        return op

    def ct_apply(self):
        op = self.ct_opened()
        if op != self.ct_applied:
            self.ct_applied = op
            self.gm.set_over(CT.cells(op), 'catedral')

    def ct_save(self):
        return {'catedral': {'open': sorted(self.ct_open)}}

    def ct_snap_me(self, p):
        return {'ct': sorted(self.ct_opened())}

    def ct_rest(self, p):
        self.ct_dead.clear()

    def ct_enemy_died(self, e):
        idx = getattr(e, 'ct', None)
        if idx is not None:
            self.ct_dead.add(idx)

    def ct_tick(self, dt):
        self.ct_t -= dt
        if self.ct_t > 0:
            return
        self.ct_t = 0.4
        self.ct_apply()
        for idx, eid in list(self.ct_live.items()):
            e = self.ents.get(eid)
            if e is None or not e.alive:
                del self.ct_live[idx]
        pl = [p for p in self.plist() if p.alive and not p.dead]
        for idx, (k, x, y) in enumerate(self.ct_gar):
            if idx in self.ct_live or idx in self.ct_dead:
                continue
            if not any((p.x - x) ** 2 + (p.y - y) ** 2 < 1300 ** 2 for p in pl):
                continue
            ex, ey = self.free_spot_near(x, y, ENEMIES[k]['r'], 40)
            e = self.spawn_enemy(k, ex, ey, CT.GLEVEL + (1 if ENEMIES[k].get('elite') else 0))
            e.st = True
            e.ct = idx
            self.ct_live[idx] = e.id

    # ------------------------------------------------------------ [E]
    def ct_near(self, x, y):
        best, bd = None, 62 ** 2
        for (key, qx, qy) in self.ct_looks:
            d2 = (qx - x) ** 2 + (qy - y) ** 2
            if d2 < bd:
                best, bd = ('look:' + key, qx, qy), d2
        for ch, pts in self.ct_pts.items():
            for (qx, qy) in pts:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < bd:
                    best, bd = (ch, qx, qy), d2
        return best

    def ct_interact(self, p):
        hit = self.ct_near(p.x, p.y)
        if not hit:
            return False
        ch, qx, qy = hit
        op = self.ct_opened()
        say = lambda k: p.pev.append(['ct', 'txt', k])
        if ch.startswith('look:'):
            say(ch[5:])
        elif ch == 'R':
            if 'puerta' in op:
                return False
            if p.x < qx + 8:
                say('puerta')                   # desde el Atrio no se abre: está atrancada por dentro
                return True
            self.ct_open.add('puerta')
            self.ct_apply()
            self.ev('ct', 'puerta', int(qx), int(qy))
            self.story_save()
        elif ch == 'D':
            if 'sacristia' in op:
                return False
            if 'bastian' not in self.j_done:
                say('sacristia')
                return True
            self.ct_open.add('sacristia')
            self.ct_apply()
            self.ev('ct', 'sacristia', int(qx), int(qy))
            self.story_save()
        elif ch == 'V':
            if 'presbiterio' in op:
                return False
            say('presbiterio')
        elif ch == 'Q':
            if 'atras' in op:
                return False
            say('atras')
        elif ch in FLOOR_MARKS:
            k, side = FLOOR_MARKS[ch]
            if k in op:
                return False
            if not from_side(side, p.x, p.y, qx, qy):
                say(k)                          # desde este lado no: el pasador está al otro
                return True
            self.ct_open.add(k)
            self.ct_apply()
            self.ev('ct', 'abre', k, int(qx), int(qy))
            self.story_save()
        return True
