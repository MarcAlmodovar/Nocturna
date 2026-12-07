# -*- coding: utf-8 -*-
"""Modo historia: la pantalla de muerte en el cliente (mixin de GameClient). Datos y frases en muerte.py.

Por orden, durante los segundos hasta reaparecer:
1. el mundo se apaga, con un borde rojo;
2. la luna de Nocturna se tiñe de sangre y la va tapando una sombra;
3. «HAS MUERTO» se escribe letra a letra, muy separado;
4. la frase de quién o qué te ha matado;
5. las cuentas: quién fue, las runas que se quedan en el suelo, dónde despiertas y cuántas van.
"""
import math
import pygame

W, H = 1280, 720


class MuerteUI:
    def md_init(self):
        self.md = None
        self._md_vig = None

    def md_pev(self, pe):
        _, name, lost, where, wake, n, ep = (pe + [''] * 7)[:7]
        self.md = {'t': 0.0, 'name': name, 'lost': int(lost or 0), 'where': where, 'wake': wake, 'n': int(n or 0), 'ep': ep}

    def md_update(self, dt):
        if self.md is None:
            return
        if not self.me.get('dead'):
            self.md = None
            return
        self.md['t'] += dt

    def _md_vignette(self):
        if self._md_vig is None:
            v = pygame.Surface((W // 4, H // 4), pygame.SRCALPHA)
            cx, cy = W / 8, H / 8
            for y in range(H // 4):
                for x in range(W // 4):
                    d = math.hypot((x - cx) / cx, (y - cy) / cy)
                    a = max(0.0, min(1.0, (d - 0.45) / 0.75))
                    v.set_at((x, y), (90, 0, 6, int(220 * a * a)))
            self._md_vig = pygame.transform.smoothscale(v, (W, H))
        return self._md_vig

    def md_draw(self, s):
        m = self.md
        if m is None:
            return False
        t, F = m['t'], self.F
        # 1. el mundo se apaga
        dark = pygame.Surface((W, H), pygame.SRCALPHA)
        dark.fill((6, 4, 8, int(200 * min(1.0, t / 2.2))))
        s.blit(dark, (0, 0))
        vig = self._md_vignette()
        vig.set_alpha(int(255 * min(1.0, t / 1.4)))
        s.blit(vig, (0, 0))
        # 2. la luna, que se tiñe y se eclipsa
        mx, my, r = W // 2, H // 2 - 196, 44
        if t > 0.3:
            a = min(1.0, (t - 0.3) / 1.2)
            red = min(1.0, max(0.0, (t - 0.6) / 2.0))
            moon = pygame.Surface((r * 4, r * 4), pygame.SRCALPHA)
            c = (int(236 - 60 * red), int(228 - 170 * red), int(210 - 170 * red))
            for k in range(6, 0, -1):     # halo
                pygame.draw.circle(moon, (*c, int(14 * k * a)), (r * 2, r * 2), r + k * 5)
            pygame.draw.circle(moon, (*c, int(255 * a)), (r * 2, r * 2), r)
            # la sombra que la va tapando, de derecha a izquierda (queda una luna menguante, como la del HUD)
            off = r * 2.2 - min(1.0, max(0.0, (t - 0.8) / 2.4)) * r * 1.45
            pygame.draw.circle(moon, (12, 4, 8, int(240 * a)), (int(r * 2 + off), r * 2 - 6), int(r * 1.02))
            s.blit(moon, (mx - r * 2, my - r * 2))
        # 3. HAS MUERTO, letra a letra
        title = 'HAS MUERTO'
        fnt = F.f['big']
        sp = 18
        widths = [fnt.size(ch)[0] for ch in title]
        total = sum(widths) + sp * (len(title) - 1)
        x = W / 2 - total / 2
        ty = H / 2 - 92
        for i, ch in enumerate(title):
            a = min(1.0, max(0.0, (t - 0.9 - i * 0.07) / 0.35))
            if a > 0 and ch != ' ':
                F.blit(s, 'big', ch, x + widths[i] / 2 + 3, ty + 3, (20, 0, 0), 'c', alpha=200 * a)
                F.blit(s, 'big', ch, x + widths[i] / 2, ty, (196, 34, 30), 'c', alpha=255 * a)
            x += widths[i] + sp
        la = min(1.0, max(0.0, (t - 1.6) / 0.8))
        if la > 0:
            hw = (total / 2 + 30) * la
            pygame.draw.line(s, (150, 40, 34), (W / 2 - hw, ty + 34), (W / 2 + hw, ty + 34), 1)
            pygame.draw.polygon(s, (190, 60, 50), [(W / 2, ty + 29), (W / 2 + 5, ty + 34), (W / 2, ty + 39), (W / 2 - 5, ty + 34)])
        # 4. la frase
        ea = min(1.0, max(0.0, (t - 2.1) / 0.9))
        y = ty + 62
        if ea > 0 and m['ep']:
            for row in self._md_wrap(m['ep'], 'sub', 820):
                F.blit(s, 'sub', row, W / 2, y, (226, 214, 198), 'c', alpha=255 * ea)
                y += 30
        # 5. las cuentas
        ca = min(1.0, max(0.0, (t - 3.1) / 0.8))
        if ca > 0:
            y += 22
            rows = []
            if m['name']:
                rows.append((f"Te mató: {m['name']}", (210, 180, 170)))
            if m['lost'] > 0:
                rows.append((f"◈ {m['lost']} runas se quedan en {m['where']}. Ve a por ellas antes de volver a caer.", (255, 206, 120)))
            else:
                rows.append(('No llevabas runas encima. Algo bueno tenía que tener.', (200, 190, 180)))
            if m['wake']:
                rows.append((f"Despertarás en {m['wake']}.", (200, 210, 225)))
            for txt, col in rows:
                F.blit(s, 'ui', txt, W / 2, y, col, 'c', alpha=255 * ca)
                y += 26
            rt = self.me.get('rt', 0)
            foot = f"Muerte nº {m['n']}" + (f"   ·   {math.ceil(rt)}" if rt and rt > 0 else '')
            F.blit(s, 'small', foot, W / 2, H - 70, (150, 130, 130), 'c', alpha=255 * ca)
        return True

    def _md_wrap(self, text, font, width):
        f = self.F.f[font]
        rows, line = [], ''
        for w in text.split():
            t = (line + ' ' + w).strip()
            if f.size(t)[0] > width and line:
                rows.append(line)
                line = w
            else:
                line = t
        if line:
            rows.append(line)
        return rows
