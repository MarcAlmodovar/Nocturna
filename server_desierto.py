# -*- coding: utf-8 -*-
"""Modo historia, Acto III: lo que pasa en el Desierto, en el servidor (mixin de World). Datos en desierto.py."""
import desierto as DE


class DesiertoMixin:
    def de_init(self, st=None):
        st = st if isinstance(st, dict) else {}
        self.de = {k: (1 if st.get(k) else 0) for k in DE.KEYS}

    def de_save(self):
        return {'desierto': dict(self.de)}

    def de_snap_me(self, p):
        return {'de': dict(self.de)}

    def de_action(self, p, a):
        """['de', clave]: le has dicho a alguien lo que sabes (Alondra, Hamid). Solo una vez y estando allí."""
        if not (isinstance(a, list) and len(a) == 2 and a[0] == 'de'):
            return False
        k = a[1]
        if not hasattr(self, 'de') or k not in DE.KEYS or self.de[k]:
            return True
        place, r = DE.WHERE[k]
        if not self.a2_near(p, place, r) or (k == 'ham' and 'zahir' not in self.j_done):
            return True
        self.de[k] = 1
        for q in self.plist():
            q.runes += DE.GIFT[k]
            q.pev.append(['de', k])
        self.story_save()
        return True
