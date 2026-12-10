# -*- coding: utf-8 -*-
"""Modo historia, Acto II «La Llama Velada»: la historia de Odo y Garza en el cliente (mixin de GameClient).
Datos en llama.py; servidor en server_llama.py.

- La opción de Odo («Iré a los Palafitos») y la de Marisma («Garza está viva») en su diálogo.
- Lo que dicen después de elegirla, frase a frase con [E] (como las traducciones de Mirla, client_escritos).
- El objetivo del Diario y su rombo.
- II-b: tras vencer a los Hermanos Sanguijuela, [E] en la barca blanca del embarcadero (Pardal y el libro de cargas).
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
        if pe[1] in ('camino', 'barcas'):
            self.sfx.play('bell', 0.4)

    # ---------------------------------------------------------------- II-b: la barca blanca
    def a2_boat(self):
        """(x, y) de la barca blanca del embarcadero (marca 3 del plano, sitios.py)."""
        for q in self.si_pts():
            if q[4] == 'embarcadero' and q[5] == '3':
                return q[0], q[1]
        return None

    def a2_near_boat(self, x, y):
        b = self.a2_boat() if self.a2_stage() == 'barcas' else None
        return b is not None and (b[0] - x) ** 2 + (b[1] - y) ** 2 < 70 ** 2

    def a2_prompt(self, x, y):
        return '[E] Mirar bajo la lona de la barca blanca' if self.story and self.a2_near_boat(x, y) else None

    def a2_key_e(self):
        if not (self.story and self.a2_near_boat(self.px, self.py)):
            return False
        self.pending_ev.append(['a2', 'barca'])
        q = list(LL.BARCA)
        self.vc_dlg = None
        self.es_queue = q[1:]
        self.es_say(*q[0])
        return True

    def a2_goal(self):
        st = self.a2_stage()
        if st not in LL.GOALS:
            return None
        if st == 'odo':
            return LL.GOALS[st], mundo.place_pt('brezal', '7')
        if st == 'palafitos':
            return LL.GOALS[st], mundo.place_pt('palafitos', '4')
        if st == 'camino':
            return LL.GOALS[st], mundo.anchor_pt('embarcadero', 0, -12)      # la pasarela del embarcadero
        if st == 'barcas':
            return LL.GOALS[st], self.a2_boat()
        return LL.GOALS[st], None
