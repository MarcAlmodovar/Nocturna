# -*- coding: utf-8 -*-
"""Modo historia, Acto II «La Llama Velada»: la historia de Odo y Garza en el cliente (mixin de GameClient).
Datos en llama.py; servidor en server_llama.py.

- La opción de Odo («Iré a los Palafitos») y la de Marisma («Garza está viva») en su diálogo.
- Lo que dicen después de elegirla, frase a frase con [E] (como las traducciones de Mirla, client_escritos).
- El objetivo del Diario y su rombo.
"""
import llama as LL
import mundo


class LlamaUI:
    def a2_stage(self):
        return self.me.get('a2', 'nada') if self.story else None

    def a2_vc_option(self, n):
        st = self.a2_stage()
        if n.get('k') == 'odo' and st == 'odo' and n.get('talks', 0) >= len(self.mol_lines(n)):   # tras oír toda su historia
            return ('a2', 'odo', '«Iré a los Palafitos»')
        if n.get('k') == 'marisma' and st == 'palafitos':
            return ('a2', 'marisma', '«Garza está viva. Está en Brezal, con el Hermano Odo»')
        return None

    def a2_choose(self, opt):
        self.pending_ev.append(['a2', opt[1]])
        q = list(LL.ACEPTA_ODO if opt[1] == 'odo' else LL.ACEPTA_MARISMA)
        self.vc_dlg = None
        self.es_queue = q[1:]
        self.es_say(*q[0])

    def a2_pev(self, pe):
        if pe[1] == 'camino':
            self.sfx.play('bell', 0.4)

    def a2_goal(self):
        st = self.a2_stage()
        if st not in LL.GOALS:
            return None
        if st == 'odo':
            return LL.GOALS[st], mundo.place_pt('brezal', '7')
        if st == 'palafitos':
            return LL.GOALS[st], mundo.place_pt('palafitos', '4')
        return LL.GOALS[st], None
