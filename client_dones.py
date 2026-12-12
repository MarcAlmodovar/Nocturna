# -*- coding: utf-8 -*-
"""Modo historia: los Dones divinos en el cliente (mixin de GameClient). Datos en dones.py.

- [G] usa el primer Don equipado y [Y] el segundo (con mando: LT + LB y LT + RB; mando.py).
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
        """Icono de un Don: un sol que sale (el Paso del Alba) o una vela con su llama (la Nana de la Madre)."""
        D = DN.DONES[key]
        cx, cy = r.centerx, r.centery + 4
        pygame.draw.rect(s, (20, 18, 26), r)
        if key == 'nana':
            pygame.draw.rect(s, (236, 222, 186), (cx - 4, cy - 6, 8, 16))
            pygame.draw.rect(s, (200, 184, 146), (cx - 4, cy - 6, 8, 16), 1)
            pygame.draw.line(s, (250, 240, 210), (cx + 2, cy - 6), (cx + 2, cy + 2), 2)      # el goterón
            fl = 1 + int(2 * math.sin(self.t * 6))
            pygame.draw.polygon(s, D['col'], [(cx - 4, cy - 8), (cx, cy - 18 - fl), (cx + 4, cy - 8)])
            pygame.draw.circle(s, (255, 250, 220), (cx, cy - 10), 2)
            for i, (dx, dy) in enumerate(((-12, -10), (11, -14))):                            # dos notas de la nana
                pygame.draw.circle(s, (210, 196, 160), (cx + dx, cy + dy + 6), 2)
                pygame.draw.line(s, (210, 196, 160), (cx + dx + 2, cy + dy + 6), (cx + dx + 2, cy + dy - 1), 1)
            return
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
        for i, key in enumerate(dq[:DN.SLOTS]):
            r = pygame.Rect(x + i * 48, y, 40, 40)
            self.dn_icon(s, key, r)
            cd = me.get('dcd2' if i else 'dcd', 0)
            if cd > 0:
                self.hud_cd(s, r, cd / DN.DONES[key]['cd'], cd)
            pygame.draw.rect(s, GOLDL if cd <= 0 else (70, 66, 70), r, 1)
            self.F.blit(s, 'tiny', DN.KEYS[i], r.x + 3, r.y + 1, (230, 220, 200))

    def dn_pev(self, pe):
        if pe[1] == 'got' and pe[2] in DN.DONES:
            D = DN.DONES[pe[2]]
            self.banner('DON DIVINO', D['n'], 6.0)
            self.sfx.play('grace', 0.9)
            self.sfx.play('bell', 0.6)
            self.parts.burst(self.px, self.py - 30, 50, (255, 236, 170), spd=220, life=1.2, size=4)
            n = len(self.me.get('dn') or []) or 1
            key = DN.KEYS[min(n, DN.SLOTS) - 1]           # el hueco en el que entra (el primero, [G]; el segundo, [Y])
            for text in D['got'] + [f"[{key}] {D['n']}: {D['desc']}"]:
                self.pr_dlg.append(['voz', text, 2.6 + len(text) * 0.05])
            self.notify(f"Don divino: {D['n']}  [{key}]", (255, 230, 160))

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
        elif ev[1] == 'nana':
            # la nana de la Madre: un anillo de luz caliente que se abre despacio, notas que suben, y lo dormido se apaga
            x, y, r = ev[2:5]
            self.jf_fx.append(['spin', x, y, 0.0, r, 0.0, 0.0, 0.9, (250, 214, 150)])
            for i in range(18):
                a = i / 18 * math.tau
                self.parts.add(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5 - 20, math.cos(a) * 40, -50, 1.4, 3,
                               (250, 230, 180) if i % 2 else (230, 200, 140), 1)
            self.sfx.play('grace', 0.5)
            self.sfx.play('bell', 0.3)
        return True
