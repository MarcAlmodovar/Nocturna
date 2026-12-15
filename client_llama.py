# -*- coding: utf-8 -*-
"""Modo historia, Acto II «La Llama Velada»: la historia de Odo y Garza en el cliente (mixin de GameClient).
Datos en llama.py; servidor en server_llama.py.

- La opción de Odo («Iré a los Palafitos») y la de Marisma («Garza está viva») en su diálogo.
- Lo que dicen después de elegirla, frase a frase con [E] (como las traducciones de Mirla, client_escritos).
- El objetivo del Diario y su rombo.
- II-b: tras vencer a los Hermanos Sanguijuela, [E] en la barca blanca del embarcadero (Pardal y el libro de cargas).
- II-f: la decisión de Odo (dos opciones, [1] y [2]), la lectura en el Atrio y su muerte.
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
        if n.get('k') == 'odo' and st == 'santa' and n.get('talks', 0) >= len(self.mol_lines(n)):     # II-f: decide
            return ('a2', 'atrio', LL.OPC_ATRIO, 'huida', LL.OPC_HUIDA)
        if n.get('k') == 'odo_atrio' and st == 'atrio' and not self.me.get('a2w'):
            return ('a2', 'leer', LL.OPC_LEER)
        if n.get('k') == 'aldren' and st in LL.FINAL and not self.me.get('a2o'):      # II-f3
            return ('a2', 'origen', LL.OPC_ORIGEN)
        return None

    def a2_choose(self, opt, second=False):
        k = opt[3] if second and len(opt) > 4 else opt[1]
        if k == 'ebano':                                 # Ébano: [2] canta (subir de nivel)
            self.eb_open()
            return
        if k.startswith('de_'):                          # Acto III (client_desierto.py)
            self.de_choose(k[3:])
            return
        if k == 'leer':                                  # II-f: Odo lee en el Atrio; al final, la emboscada
            q = list(LL.LECTURA) + [('!', ['a2', 'iglesia'])]
        elif k == 'origen':                              # II-f3: Aldren te cuenta quién eres (con bandas y su tema)
            self.pending_ev.append(['a2', 'origen'])
            q = list(LL.ORIGEN)
            self.a2_relato = 0.0
        else:
            self.pending_ev.append(['a2', k])
            q = list({'odo': LL.ACEPTA_ODO, 'marisma': LL.ACEPTA_MARISMA, 'atrio': LL.ACEPTA_ATRIO,
                      'huida': LL.ACEPTA_HUIDA, 'tilo': LL.TILO_EBANO, 'tilo_cinta': LL.TILO_VUELTA}[k])
        self.vc_dlg = None
        self.es_queue = q[1:]
        self.es_say(*q[0])

    def a2_pev(self, pe):
        if pe[1] in ('camino', 'barcas', 'santa'):
            self.sfx.play('bell', 0.4)
        elif pe[1] == 'iglesia':
            self.sfx.play('bell', 0.8)
            self.notify('¡La Iglesia viene a por Odo!', (255, 150, 120))
        elif pe[1] == 'tilo' and pe[2] == 2:            # II-f2: la cera de Tilo se raja
            self.sfx.play('crush', 0.4)
            tx, ty = self.a2_tilo_pt()
            self.parts.burst(tx, ty - 20, 18, (236, 222, 186), spd=70, life=1.0, size=3)
        elif pe[1] == 'martir':                          # II-f: Odo muere en el Atrio
            q = list(LL.MARTIR)
            self.vc_dlg = None
            self.es_queue = q[1:]
            self.es_say(*q[0])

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

    # ---------------------------------------------------------------- II-f2: Tilo, en el Coro de Cera
    def a2_tilo_pt(self):
        import catedral as CT
        return CT.px('r', ('ct_coro',))[0]

    def a2_near_tilo(self, x, y):
        if not self.story or self.me.get('a2t', 0) != 1:
            return False
        tx, ty = self.a2_tilo_pt()
        return (tx - x) ** 2 + (ty - y) ** 2 < 70 ** 2

    def a2_tilo_prompt(self, x, y):
        return LL.PROMPT_TILO if self.a2_near_tilo(x, y) else None

    def a2_key_e(self):
        if self.a2_near_tilo(self.px, self.py):
            q = list(LL.TILO_CANTA) + [('!', ['a2', 'tilo_canta'])]
            self.vc_dlg = None
            self.es_queue = q[1:]
            self.es_say(*q[0])
            self.sfx.play('grace', 0.5)
            return True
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
        if st not in LL.GOALS and not (st in LL.FINAL and not self.me.get('a2o')):
            return None
        if st == 'odo':
            return LL.GOALS[st], mundo.place_pt('brezal', '7')
        if st == 'palafitos':
            return LL.GOALS[st], mundo.place_pt('palafitos', '4')
        if st == 'camino':
            return LL.GOALS[st], mundo.anchor_pt('embarcadero', 0, -12)      # la pasarela del embarcadero
        if st == 'barcas':
            return LL.GOALS[st], self.a2_boat()
        if st in LL.FINAL and not self.me.get('a2o'):
            return LL.GOAL_ORIGEN, self.a2_aldren_pt()
        if st == 'santa':
            return LL.GOALS[st], mundo.place_pt('brezal', '7')
        if st == 'atrio':
            return LL.GOALS[st], self.a2_atrio_pt()
        return LL.GOALS[st], None

    def a2_atrio_pt(self):
        import catedral as CT
        from data import TILE
        ox, oy = CT.origin(CT.SURFACE)
        x, y = LL.ATRIO_ODO
        return (ox + x) * TILE + TILE // 2, (oy + y) * TILE + TILE // 2

    # ---------------------------------------------------------------- II-f3: la hoguera de Aldren
    def a2_aldren_pt(self):
        import prologo as PR
        return PR.P('camp')

    def a2_draw_relato(self, s):
        """Mientras Aldren cuenta, bandas negras arriba y abajo y el mundo más oscuro, como en una escena."""
        t = getattr(self, 'a2_relato', None)
        if t is None:
            return
        if not self.vc_dlg and not getattr(self, 'es_queue', None):
            self.a2_relato = None
            return
        self.a2_relato = t = t + 1 / 30
        a = min(1.0, t * 1.5)
        import pygame
        W_, H_ = s.get_size()
        dim = pygame.Surface((W_, H_), pygame.SRCALPHA)
        dim.fill((8, 4, 0, int(90 * a)))
        s.blit(dim, (0, 0))
        bh = int(64 * a)
        pygame.draw.rect(s, (0, 0, 0), (0, 0, W_, bh))
        pygame.draw.rect(s, (0, 0, 0), (0, H_ - bh, W_, bh))
