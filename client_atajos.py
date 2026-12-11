# -*- coding: utf-8 -*-
"""Modo historia: las cancelas que se abren con la historia en el cliente (mixin de GameClient). Datos en atajos.py.

- Las cancelas cerradas se aplican a la capa 'atajos' del mapa (me['at'] = las abiertas).
- El aviso de [E] (abrir si ya se puede, si no mirar), lo que se lee al mirarla y el ruido al abrirla.
"""
import atajos as AT


class AtajosUI:
    def at_sync(self):
        if not self.story or 'at' not in self.me:
            return
        key = tuple(self.me.get('at') or [])
        if key == getattr(self, '_at_key', None) and getattr(self, '_at_gm', None) is self.gm:
            return
        self._at_key, self._at_gm = key, self.gm
        self.over_refresh(self.gm.set_over(AT.cells([k for k in AT.GATES if k not in key]), 'atajos'))

    def at_prompt(self, x, y):
        if not self.story or 'at' not in self.me:
            return None
        k = AT.near(x, y)
        if not k or k in self.me['at']:
            return None
        g = AT.GATES[k]
        if not AT.from_side(k, x, y):
            return '[E] Mirar ' + g.get('what', 'la cancela')
        ok = self.qs_cond(g['need']) if g.get('need') else True
        return ('[E] Abrir ' if ok else '[E] Mirar ') + g.get('what', 'la cancela')

    def at_pev(self, pe):
        if pe[1] == 'txt' and pe[2] in AT.GATES:
            g = AT.GATES[pe[2]]
            self.ca_say(*(g['back'] if len(pe) > 3 and pe[3] == 'back' and 'back' in g else g['look']))

    def at_ev(self, ev):
        if ev[1] == 'open' and ev[2] in AT.GATES:
            self.vc_dlg = None
            self.sfx.play('crush', 0.6)
            self.shake = max(self.shake, 5)
            self.parts.burst(ev[3], ev[4], 16, (120, 110, 105), spd=100, life=0.7, size=3)
            self.notify(AT.GATES[ev[2]]['opened'], (220, 210, 190))
