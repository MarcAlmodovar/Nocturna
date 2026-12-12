# -*- coding: utf-8 -*-
"""Modo historia, H4c: el Castillo Gris y el diezmo de Brezal en el cliente (mixin de GameClient). Datos en castillo.py.

- Las puertas abiertas (rastrillo, reja del atajo, celda) se aplican a la capa 'castillo' del mapa (me['cg']).
- Los avisos de [E] del rastrillo, la torre, la reja, la palanca y las celdas.
- Las escenas: lo que te cuentan en Brezal la mañana del diezmo, los niños en la celda y la vuelta a casa.
- El objetivo de arriba (con el de molino.py, en mol_draw_hud).
"""
import castillo as CG
import jefes
import mundo
from data import TILE


class CastilloUI:
    def cg_stage(self):
        st = self.me.get('cg') if self.story else None
        return st[0] if st else ('antes' if self.story else None)

    def cg_opened(self):
        st = self.me.get('cg') or ['antes']
        return set(st[1:])

    def over_refresh(self, changed):
        """Vuelve a dibujar los trozos del mapa que ha cambiado una capa de la historia."""
        for (gx, gy) in changed:
            for ty in range(gy * 64, gy * 64 + 64, 8):
                for tx in range(gx * 64, gx * 64 + 64, 8):
                    self.terrain.invalidate(tx, ty)
            if hasattr(self, 'story_decor_changed'):
                self.story_decor_changed(gx * 64 + 32, gy * 64 + 32)

    def cg_sync(self):
        st = self.me.get('cg') if self.story else None
        if st is None:
            return
        key = tuple(st)
        if key == getattr(self, '_cg_key', None) and getattr(self, '_cg_gm', None) is self.gm:
            return
        self._cg_key, self._cg_gm = key, self.gm
        self.over_refresh(self.gm.set_over(CG.cells(set(st[1:])), 'castillo'))

    # ------------------------------------------------------------ [E]
    def cg_pts(self):
        if getattr(self, '_cg_pts', None) is None:
            self._cg_pts = {ch: CG.px(ch) for ch in CG.ACT_MARKS}
            self._cg_looks = CG.look_pts()
        return self._cg_pts

    def cg_near(self, x, y):
        best, bd = None, 60 ** 2
        self.cg_pts()
        for (key, qx, qy) in self._cg_looks:
            d2 = (qx - x) ** 2 + (qy - y) ** 2
            if d2 < bd:
                best, bd = 'look:' + key, d2
        for ch, pts in self.cg_pts().items():
            r2 = 46 ** 2 if ch == '!' else 60 ** 2
            for (qx, qy) in pts:
                d2 = (qx - x) ** 2 + (qy - y) ** 2
                if d2 < min(bd, r2):
                    best, bd = ch, d2
        return best

    def cg_prompt(self, x, y):
        if not self.story:
            return None
        ch = self.cg_near(x, y)
        if ch is None:
            return None
        op = self.cg_opened()
        if ch.startswith('look:'):
            return {'carro': '[E] Mirar el carro', 'libro': '[E] Leer el Libro de la Cosecha',
                    'cartas': '[E] Leer las cartas', 'tablon': '[E] Leer el tablón', 'obra': '[E] Mirar la traza',
                    'cuaderno': '[E] Leer el cuaderno', 'granero': '[E] Leer el libro del granero',
                    'escudos': '[E] Mirar los escudos', 'aldric': '[E] Mirar la pared'}.get(ch[5:], '[E] Mirar')
        if ch == 'Q':
            if 'poterna' in op:
                return None
            return '[E] Quitar la tranca' if x > self.cg_pts()['Q'][0][0] + 8 else '[E] Mirar la poterna'
        if ch == 'R':
            return None if 'rastrillo' in op else '[E] Mirar el rastrillo'
        if ch == 'K':
            return None if 'torre' in op else '[E] Mirar la torre'
        if ch == 'U':
            return None if 'alto' in op else '[E] Mirar la reja'
        if ch == 'Z':
            if 'barricada' in op:
                return None
            return '[E] Echar abajo la barricada' if y < self.cg_pts()['Z'][0][1] - 8 else '[E] Mirar la barricada'
        if ch == 'W':
            return None if 'reja' in op else '[E] Mirar la reja'
        if ch == '!':
            if y > self.cg_pts()['W'][0][1] - 16:
                return None
            return '[E] Mirar la palanca' if 'reja' in op else '[E] Tirar de la palanca'
        if ch == 'D':
            return '[E] Abrir la celda' if self.cg_stage() == 'castillo' and 'celda' not in op else '[E] Mirar la celda'
        return None

    # ------------------------------------------------------------ eventos
    def cg_pev(self, pe):
        if pe[1] == 'txt' and pe[2] in CG.LOOK:
            self.ca_say(*CG.LOOK[pe[2]])
            self.es_cg_text(pe[2])                     # el Libro de la Cosecha y las cartas se guardan (client_escritos)
        elif pe[1] == 'noche':
            self.banner('ESA NOCHE', 'Lejos, hacia Brezal, se oyen cascos de caballo y se ven antorchas', 5.0)

    def cg_ev(self, ev):
        k = ev[1]
        if k == 'diezmo':
            self.vc_dlg = None
            self.sfx.play('bell', 0.5)
            for who, text in CG.DIEZMO:
                self.pr_dlg.append([who, text, 2.6 + len(text) * 0.05])
        elif k == 'reja':
            self.sfx.play('crush', 0.6)
            self.shake = max(self.shake, 6)
            self.parts.burst(ev[2], ev[3] + 40, 18, (150, 140, 130), spd=110, life=0.8, size=3)
            self.notify('La reja sube con un chirrido: el patio de armas queda a un paso', (220, 210, 190))
        elif k == 'barricada':
            self.sfx.play('crush', 0.8)
            self.shake = max(self.shake, 10)
            for i in range(4):
                self.parts.burst(ev[2] + (i - 2) * 60, ev[3] + 50, 14, (120, 96, 70), spd=150, life=0.9, size=4)
            self.notify('Los carros bajan rodando por la escalinata: el Patio de Armas ya da al de los Carros', (220, 210, 190))
        elif k == 'poterna':
            self.sfx.play('crush', 0.4)
            self.parts.burst(ev[2], ev[3], 12, (150, 120, 90), spd=90, life=0.6, size=3)
            self.notify('Quitas la tranca de la poterna: ya se puede entrar por aquí desde la Encrucijada', (220, 210, 190))
        elif k == 'libres':
            self.vc_dlg = None
            self.sfx.play('crush', 0.5)
            self.sfx.play('pickup', 0.8)
            for who, text in CG.CELDA:
                self.pr_dlg.append([who, text, 2.6 + len(text) * 0.05])
        elif k == 'vuelta':
            self.vc_dlg = None
            self.sfx.play('grace', 0.6)
            for who, text in CG.VUELTA:
                self.pr_dlg.append([who, text, 2.6 + len(text) * 0.05])
            self.notify(f'Brezal te da lo que guardaba para el diezmo: {ev[2]} runas', (255, 220, 150))

    # ------------------------------------------------------------ objetivo
    def cg_goal_torre(self):
        """Lady Corvina: sube a la torre (el rombo, en el rastrillo de la torre y luego en la escalera del salón)."""
        if self.cg_stage() != 'vuelta' or 'corvina' in (self.me.get('jd') or []):
            return None
        a = jefes.ARENAS['torre']
        return 'Sube a la torre del Castillo Gris: Lady Corvina te espera', (a['x'], a['y'] + a['r'] + 40)

    def cg_goal(self):
        """(texto, punto del rombo o None) del objetivo del castillo, o None. Mientras Gaspar guarde el patio, el rombo
        está delante del rastrillo; luego, si estás fuera de las murallas, en la rampa de la obra (o en la poterna, si ya
        la has abierto); dentro, en la celda."""
        st = self.cg_stage()
        if st not in CG.GOALS:
            return None
        if st in ('diezmo', 'libres'):
            return CG.GOALS[st], mundo.place_pt('brezal', 0, 0)
        if 'rastrillo' not in self.cg_opened() and 'gaspar' not in (self.me.get('jd') or []):
            a = jefes.ARENAS['puerta_gris']
            return CG.GOALS[st], (a['x'], a['y'] + a['r'] + 20)
        if not CG.inside(self.px, self.py):
            if 'poterna' in self.cg_opened():
                return CG.GOAL_POTERNA, CG.px('Q')[0]
            x0, y0, x1, y1 = CG.RAMPA
            return CG.GOAL_RODEO, CG.plan_pt(x0, (y0 + y1) // 2)
        return CG.GOALS[st], CG.px('D')[0]
