# -*- coding: utf-8 -*-
"""Modo historia: las cancelas que se abren con la historia en el servidor (mixin de World). Datos en atajos.py."""
import atajos as AT


class AtajosMixin:
    def at_init(self, st=None):
        self.at_open = {k for k in (st if isinstance(st, list) else []) if k in AT.GATES}
        self.at_applied = None
        self.at_apply()

    def at_apply(self):
        closed = tuple(sorted(k for k in AT.GATES if k not in self.at_open))
        if closed != self.at_applied:
            self.at_applied = closed
            self.gm.set_over(AT.cells(closed), 'atajos')

    def at_save(self):
        return {'atajos': sorted(self.at_open)}

    def at_snap_me(self, p):
        return {'at': sorted(self.at_open)}

    def at_can(self, k, p=None):
        """¿Ya se puede abrir la cancela k? (need: 'a2>=etapa' o 'jd:jefe'; side: solo desde ese lado, los atajos)"""
        if p is not None and not AT.from_side(k, p.x, p.y):
            return False
        need = AT.GATES[k].get('need')
        if not need:
            return True
        if need.startswith('jd:'):
            return need[3:] in getattr(self, 'j_done', ())
        return self.j_open({'need': need})

    def at_interact(self, p):
        if not hasattr(self, 'at_open'):
            return False
        k = AT.near(p.x, p.y)
        if not k or k in self.at_open:
            return False
        if self.at_can(k, p):
            self.at_open.add(k)
            self.at_apply()
            x, y = AT.center(k)
            self.ev('at', 'open', k, int(x), int(y))
            self.story_save()
        else:
            p.pev.append(['at', 'txt', k] + (['back'] if not AT.from_side(k, p.x, p.y) else []))
        return True
