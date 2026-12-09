# -*- coding: utf-8 -*-
"""Modo historia: los sitios pequeños con historia en el cliente (2026-12-09, paso 5c; datos en sitios.py).

Al descubrir un sitio se cuenta su historia en el cuadro de diálogo; lo que tiene marcado (sitios.LOOKS) se mira con [E].
Todo es del cliente: no hace falta el servidor para leer.
"""
import mundo
import planos
import sitios as SI
from data import TILE


class SitiosUI:
    def si_pts(self):
        """[(x, y, título, texto)] en píxeles de todo lo que se mira en los sitios."""
        if getattr(self, '_si_pts', None) is None:
            out = []
            for st in mundo.plan().sites:
                for ch, (title, text) in SI.LOOKS.get(st['k'], {}).items():
                    for (x, y) in planos.find(st['plan'], ch):
                        out.append(((st['sx'] + x) * TILE + TILE // 2, (st['sy'] + y) * TILE + TILE // 2, title, text, st['k'], ch))
            self._si_pts = out
        return self._si_pts

    def si_near(self, x, y, rad=58):
        best, bd = None, rad * rad
        for q in self.si_pts():
            d2 = (q[0] - x) ** 2 + (q[1] - y) ** 2
            if d2 < bd:
                best, bd = q, d2
        return best

    def si_prompt(self, x, y):
        q = self.si_near(x, y) if self.story else None
        if q is None or (self.vc_dlg and self.vc_dlg['n'].get('name') == q[2]):
            return None
        return f'[E] Mirar: {q[2].lower()}'

    def si_key_e(self):
        if not self.story:
            return False
        q = self.si_near(self.px, self.py)
        if q is None:
            return False
        self.ca_say(q[2], q[3])
        self.es_read(q[4], q[5], q[2], q[3])          # ¿una inscripción que calcar o un libro que llevarse? (client_escritos)
        return True

    def si_discovered(self, st):
        """Al descubrir un sitio: su historia, contada (si no hay ya alguien hablando)."""
        if st.get('story') and st['k'] in SI.LOOKS and not self.vc_dlg:
            self.ca_say(st['name'], st['story'])
