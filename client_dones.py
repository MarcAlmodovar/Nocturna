# -*- coding: utf-8 -*-
"""Modo historia: los Dones divinos en el cliente (mixin de GameClient). Datos en dones.py.

- [G] usa el primer Don equipado (con mando: ver mando.py).
- En la cruz, junto a Q, R y V, el icono del Don con su tiempo de espera.
- Cuando ganas uno: el aviso «DON DIVINO» y lo que sientes.
- El Paso del Alba: una estela de luz de donde estabas a donde llegas.
"""
import math
import pygame
import dones as DN
from client_jefes import GOLDL


class DonesUI:
    def dn_icon(self, s, key, r):
        """Icono de un Don: un sol que sale (el Paso del Alba) sobre fondo oscuro."""
        D = DN.DONES[key]
        cx, cy = r.centerx, r.centery + 4
        pygame.draw.rect(s, (20, 18, 26), r)
        for i in range(7):
            a = math.pi + i / 6 * math.pi
            pygame.draw.line(s, D['col'], (cx + math.cos(a) * 9, cy + math.sin(a) * 9), (cx + math.cos(a) * 15, cy + math.sin(a) * 15), 2)
        pygame.draw.circle(s, D['col'], (cx, cy), 7)
        pygame.draw.rect(s, (20, 18, 26), (r.x + 1, cy + 1, r.w - 2, r.bottom - cy - 2))
        pygame.draw.line(s, (255, 250, 220), (r.x + 5, cy + 1), (r.right - 5, cy + 1), 2)

    def dn_hud(self, s, x, y):
        """El Don equipado, en la fila de Q, R y V."""
        me = self.me
        dq = me.get('dq') or []
        if not self.story or not dq:
            return
        key = dq[0]
        r = pygame.Rect(x, y, 40, 40)
        self.dn_icon(s, key, r)
        cd = me.get('dcd', 0)
        if cd > 0:
            self.hud_cd(s, r, cd / DN.DONES[key]['cd'], cd)
        pygame.draw.rect(s, GOLDL if cd <= 0 else (70, 66, 70), r, 1)
        self.F.blit(s, 'tiny', 'G', r.x + 3, r.y + 1, (230, 220, 200))

    def dn_pev(self, pe):
        if pe[1] == 'got' and pe[2] in DN.DONES:
            D = DN.DONES[pe[2]]
            self.banner('DON DIVINO', D['n'], 6.0)
            self.sfx.play('grace', 0.9)
            self.sfx.play('bell', 0.6)
            self.parts.burst(self.px, self.py - 30, 50, (255, 236, 170), spd=220, life=1.2, size=4)
            for text in D['got'] + [f"[G] {D['n']}: {D['desc']}"]:
                self.pr_dlg.append(['voz', text, 2.6 + len(text) * 0.05])
            self.notify(f"Don divino: {D['n']}  [G]", (255, 230, 160))

    def dn_ev(self, ev):
        if ev[1] == 'alba':
            x0, y0, x1, y1 = ev[2:6]
            n = max(6, int(math.hypot(x1 - x0, y1 - y0) / 14))
            for i in range(n + 1):
                u = i / n
                x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - 24
                self.parts.add(x, y, self.rng.uniform(-30, 30), -self.rng.uniform(20, 70), 0.7, 4,
                               (255, 240, 190) if i % 2 else (255, 210, 120), 1)
            self.jf_fx.append(['pillar', x1, y1, 0.0, 0, 0, 0.0, 0.8, GOLDL])
            self.parts.burst(x1, y1 - 24, 24, (255, 236, 170), spd=180, life=0.6, size=3)
            self.sfx.play('grace', 0.55)
        return True
