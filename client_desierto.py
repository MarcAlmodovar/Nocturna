# -*- coding: utf-8 -*-
"""Modo historia, Acto III: lo que pasa en el Desierto, en el cliente (mixin de GameClient). Datos en desierto.py.

- La opción de Alondra y la de Hamid en su diálogo, y lo que dicen después, frase a frase con [E].
- Quién está y quién no según lo que has hecho (vecinos con de_only=(clave, valores)).
- El objetivo de «El precio del oro».
"""
import atajos as AT
import desierto as DE
import jefes
import mundo
from data import TILE


class DesiertoUI:
    def de_st(self, k):
        return (self.me.get('de') or {}).get(k, 0)

    def de_vc_option(self, n):
        """('de', clave, texto) si a este vecino ya le puedes decir algo: cuando ha dicho todas sus frases."""
        o = DE.OPC.get(n.get('k'))
        if not o or 'de' not in self.me or self.de_st(o[0]) or (o[1] and not self.qs_cond(o[1])):
            return None
        if o[1] is None and n.get('talks', 0) < len(self.mol_lines(n)):
            return None
        return ('a2', 'de_' + o[0], o[2])

    def de_choose(self, k):
        q = [(who, text) for who, text in DE.DLG[k]] + [('!', ['de', k])]
        self.vc_dlg = None
        self.es_queue = q[1:]
        self.es_say(*q[0])

    def de_pev(self, pe):
        k = pe[1]
        if k in DE.KEYS:
            self.sfx.play('grace', 0.6)
            self.notify(DE.NOTE[k], (255, 226, 170))
            self.notify(f'+{DE.GIFT[k]} runas', (255, 220, 120))

    def de_goal(self):
        if 'peregrinos' not in (self.me.get('at') or []):
            x, y = AT.center('peregrinos')
            return DE.GOAL_PUERTA, (x - 60, y)
        jd = self.me.get('jd') or []
        if 'zahir' not in jd:
            a = jefes.ARENAS.get('garganta')
            cx, cy = mundo.anchor('caravana_enterrada')
            if a and self.py > (cy - 40) * TILE:
                return DE.GOAL_SIMUN, (a['x'], a['y'] - a['r'])
            return DE.GOAL_DUNAS, ((cx - 8) * TILE, cy * TILE)
        x, y = mundo.anchor('arena_eterna')
        return DE.GOAL_CIUDAD, ((x + 4) * TILE, (y - 52) * TILE)
