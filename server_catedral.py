# -*- coding: utf-8 -*-
"""Modo historia, Acto II (II-e): la Catedral de la Llama Velada en el servidor (mixin de World). Datos en catedral.py.

- La reja de la sacristía se abre con [E] cuando ha caído el Hermano Bastian (lleva la llave). Se guarda.
- La reja del presbiterio no se abre desde la nave (II-e3: se llega por debajo).
- El rastrillo de la puerta de atrás sube solo cuando cae la Madre Ilse.
- [E] en las rejas, el libro de la sacristía, los santos de cera, los santos fundadores del atrio y el rastrillo de
  atrás: lo que se ve (texto en el cliente).
"""
import catedral as CT

LOOKS = 'DVJZSQ'          # las marcas del plano que se miran con [E]


class CatedralMixin:
    def ct_init(self, st=None):
        st = st if isinstance(st, dict) else {}
        self.ct_open = {d for d in st.get('open', []) if d in CT.DOORS}
        self.ct_applied = None
        self.ct_t = 0.0
        self.ct_pts = {ch: CT.px(ch) for ch in LOOKS}
        self.ct_apply()

    def ct_opened(self):
        op = set(self.ct_open)
        if 'ilse' in self.j_done:
            op.add('atras')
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

    def ct_tick(self, dt):
        self.ct_t -= dt
        if self.ct_t > 0:
            return
        self.ct_t = 0.5
        self.ct_apply()

    # ------------------------------------------------------------ [E]
    def ct_near(self, x, y):
        best, bd = None, 62 ** 2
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
        say = lambda k: p.pev.append(['ct', 'txt', k])
        if ch == 'D':
            if 'sacristia' in self.ct_open:
                return False
            if 'bastian' not in self.j_done:
                say('sacristia')
                return True
            self.ct_open.add('sacristia')
            self.ct_apply()
            self.ev('ct', 'sacristia', int(qx), int(qy))
            self.story_save()
        elif ch == 'V':
            say('presbiterio')
        elif ch == 'Q':
            if 'atras' in self.ct_opened():
                return False
            say('atras')
        else:
            say({'J': 'libro', 'Z': 'santo', 'S': 'santos'}[ch])
        return True
