# -*- coding: utf-8 -*-
"""Menús de la partida: pausa con resumen de la expedición, opciones, controles y pantalla final."""
import math
import pygame

import ui
import ajustes
from data import *
import gfx

W_, H_ = 1280, 720


def ui_wrap(text, font, maxw):
    words, lines, cur = text.split(), [], ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if font.size(t)[0] > maxw and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = t
    return lines + ([cur] if cur else [])

CONTROLS = [
    ('Movimiento', [(['W', 'A', 'S', 'D'], 'Moverse'), (['Espacio'], 'Rodar (invulnerable)'), (['V'], 'Llamar / bajar del caballo')]),
    ('Combate', [(['Clic izq.'], 'Ataque ligero (mantener)'), (['Clic der.'], 'Ataque cargado'), (['C'], 'Arte del arma'),
                 (['Q'], 'Habilidad'), (['R'], 'Definitiva'), (['1', '2', '3'], 'Cambiar de arma'), (['X'], 'Soltar arma')]),
    ('Mundo', [(['E'], 'Interactuar · recoger · reanimar'), (['F'], 'Beber frasco'), (['M'], 'Mapa'), (['Tab'], 'Inventario'),
               (['H'], 'Esta ayuda'), (['Esc'], 'Pausa'), (['F11'], 'Pantalla completa')]),
]

TIPS = ['Rodar te hace invulnerable un instante: úsalo para atravesar los ataques de los jefes.',
        'Sube de nivel en los Lugares de Gracia; las iglesias te dan un frasco más.',
        'Cuando la lluvia nocturna se cierre, entra en la zona segura: al caer la noche aparecerá un jefe.',
        'Cada mazmorra (▼ morado) guarda un jefe propio y su arma única.',
        'Las armas únicas tienen un arte [C] propio. Pruébalas todas.',
        'En cooperativo, mantén E sobre un aliado caído para reanimarlo.',
        'Si mueres, recuperas la mitad de tus runas volviendo a donde caíste.']


def draw_controls_panel(s, F, t=1.0, clock=0.0):
    """Panel de controles (también lo usa la pantalla de título)."""
    w, h = 900, 470
    x0, y0 = W_ / 2 - w / 2, H_ / 2 - h / 2

    def content(surf):
        ui.panel(surf, (x0, y0, w, h), 245, title='Controles', F=F)
        for ci, (grp, rows) in enumerate(CONTROLS):
            cx = x0 + 30 + ci * 290
            F.blit(surf, 'uib', grp, cx, y0 + 76, (255, 215, 140))
            ui._hline(surf, cx, cx + 260, y0 + 100, ui._shade(ui.GOLD, 0.7), fade=False)
            yy = y0 + 112
            for keys, desc in rows:
                kx = cx
                for k_ in keys:
                    kx += ui.keycap(surf, F, k_, kx, yy) + 4
                lines = ui_wrap(desc, F.f['small'], cx + 268 - kx - 6)
                for li, ln in enumerate(lines):
                    F.blit(surf, 'small', ln, kx + 6, yy + 3 + li * 16, ui.TEXT)
                yy += 38 + 16 * (len(lines) - 1)
        tip = TIPS[int(clock / 9) % len(TIPS)]
        F.blit(surf, 'small', 'Consejo: ' + tip, W_ / 2, y0 + h - 46, (190, 180, 160), 'tc')
        F.blit(surf, 'tiny', '[H] o [Esc] cerrar', W_ / 2, y0 + h - 22, ui.DIM, 'tc')
    ui.open_anim(s, content, t)


class MenusUI:
    def menus_init(self):
        self.pmenu = 'main'
        self.pause_t = 0.0
        self.opts = None
        self.pbuttons = []
        self.pnav = ui.MenuNav(4)
        self.end_t = None
        self.fps_acc = [0.0, 0, 0.0]
        self.menu_t = {}

    # ------------------------------------------------------------------ pausa
    def _pause_buttons(self):
        x, y = 120, 250
        labels = [('Continuar', 'resume', False), ('Opciones', 'opts', False), ('Controles', 'help', False),
                  ('Salir al menú principal', 'quit', True)]
        if not self.pbuttons:
            self.pbuttons = [ui.Button((x, y + i * 58, 300, 46), t, k, danger=d) for i, (t, k, d) in enumerate(labels)]
        return self.pbuttons

    def pause_event(self, ev):
        """Gestiona los eventos con la pausa abierta. Devuelve True si los ha consumido."""
        if self.pmenu == 'opts' and self.opts:
            if self.opts.event(ev) == 'close':
                self.pmenu = 'main'
                self.opts = None
            return True
        if self.pmenu == 'help':
            if ev.type == pygame.KEYDOWN and ev.key in (pygame.K_ESCAPE, pygame.K_h, pygame.K_RETURN) or \
                    ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.pmenu = 'main'
            return True
        bts = self._pause_buttons()
        act = None
        if ev.type == pygame.KEYDOWN:
            if ev.key == pygame.K_ESCAPE:
                act = 'resume'
            elif ev.key == pygame.K_q:
                act = 'quit'
        a = self.pnav.handle(ev)
        if a == 'ok' and 0 <= self.pnav.sel < len(bts):
            act = bts[self.pnav.sel].key
        elif a in ('up', 'down'):
            self.sfx.play('ui', 0.3)
        if ev.type == pygame.MOUSEMOTION:
            for i, b in enumerate(bts):
                if b.rect.collidepoint(ev.pos) and self.pnav.sel != i:
                    self.pnav.sel = i
                    self.sfx.play('ui', 0.25)
        for b in bts:
            if b.hit(ev):
                act = b.key
        if act:
            self.sfx.play('ui', 0.7)
            if act == 'resume':
                self.set_pause(False)
            elif act == 'opts':
                self.pmenu = 'opts'
                self.opts = ajustes.OptionsMenu(self.sfx, (W_, H_))
            elif act == 'help':
                self.pmenu = 'help'
            elif act == 'quit':
                self.exit = True
        return True

    def on_pause_open(self):
        self.pmenu = 'main'
        self.opts = None
        self.pause_t = 0.0
        self.pnav.sel = 0

    def draw_pause(self, s):
        dt = 1 / 60
        self.pause_t += dt
        if self.pmenu == 'opts' and self.opts:
            self.opts.draw(s, self.F, dt)
            return
        if self.pmenu == 'help':
            ui.vignette_dim(s, 200)
            self.draw_controls(s, self.pause_t)
            return
        ui.dim(s, 90)
        ui.vignette_dim(s, 210)
        F = self.F
        p = ui.ease_out(self.pause_t / 0.25)
        # columna izquierda
        x = 120 - 40 * (1 - p)
        ui.glow_text(s, F, 'title', 'Pausa', x + 150, 150, (245, 225, 175), (110, 60, 170), 'c', self.t, shine=False)
        ui._hline(s, x, x + 300, 196, ui.GOLD)
        if self.srv_paused:
            msg, col = 'El mundo está congelado' + (' para todos' if len(self.others) > 1 else ''), (160, 220, 160)
        else:
            msg, col = 'La partida sigue: solo el anfitrión congela el mundo', (235, 170, 150)
        F.blit(s, 'small', msg, x + 150, 206, col, 'tc')
        for i, b in enumerate(self._pause_buttons()):
            b.rect.x = int(x)
            b.draw(s, F, selected=self.pnav.sel == i, dt=dt)
        # columna derecha: resumen de la expedición
        self.draw_run_summary(s, 520 + 60 * (1 - p), 110, p)
        tip = TIPS[int(self.t / 9) % len(TIPS)]
        F.blit(s, 'small', 'Consejo: ' + tip, W_ / 2, H_ - 40, (190, 180, 160), 'tc')

    def draw_run_summary(self, s, x, y, alpha_p=1.0):
        F = self.F
        me = self.me
        w, h = 640, 440
        ui.panel(s, (x, y, w, h), 240)
        char = me.get('char') or 'vanguardia'
        c = CHARACTERS.get(char, {})
        por = getattr(self, '_por_cache', {}).get(char)
        if por is None:
            por = gfx.char_portrait(char, 84)
            self._por_cache = getattr(self, '_por_cache', {})
            self._por_cache[char] = por
        s.blit(por, (x + 24, y + 22))
        F.blit(s, 'big', c.get('name', char), x + 124, y + 22, (250, 225, 165))
        F.blit(s, 'sub', c.get('title', ''), x + 126, y + 62, (200, 190, 175))
        sm = self.storm
        if self.hub:
            where = 'Bastión del Crepúsculo'
        else:
            dg = self.cur_dungeon() if hasattr(self, 'cur_dungeon') else None
            where = dg['name'] if dg else BIOMES[self.gm.biome_at(self.px, self.py)]['name']
        ui._hline(s, x + 20, x + w - 20, y + 120, ui.GOLD)
        rows = [('Lugar', where), ('Día', '—' if self.hub else str(sm[11])), ('Nivel', str(me.get('lvl', 1))),
                ('Runas', str(me.get('ru', 0))), ('Bajas', str(me.get('k', 0))),
                ('Vida', f"{int(me.get('hp', 0))}/{me.get('mhp', 0)}"), ('Frascos', f"{me.get('fl', 0)}/{me.get('mfl', 0)}")]
        for i, (k, v) in enumerate(rows):
            col_x = x + 30 + (i % 2) * 300
            yy = y + 136 + (i // 2) * 30
            F.blit(s, 'small', k, col_x, yy + 2, ui.DIM)
            F.blit(s, 'uib', v, col_x + 90, yy, ui.TEXT)
        yy = y + 136 + 4 * 30 + 6
        F.blit(s, 'uib', 'Armas', x + 30, yy, (255, 215, 140))
        yy += 26
        for i, wp in enumerate(me.get('ws', [])[:3]):
            if not wp:
                F.blit(s, 'small', f'{i + 1}.  —', x + 40, yy, (110, 100, 95))
            else:
                cat = WEAPON_CATS.get(wp.get('c'), {})
                F.blit(s, 'ui', f"{i + 1}.  {wp.get('n', '')}", x + 40, yy - 1, RARITY_COLORS[wp.get('r', 0)])
                F.blit(s, 'tiny', cat.get('name', ''), x + w - 30, yy + 2, ui.DIM, 'tr')
            yy += 24
        tals = [t_ for t_ in me.get('ta', []) if t_]
        rel = me.get('rel', [])
        yy += 8
        F.blit(s, 'uib', 'Talismanes', x + 30, yy, (255, 215, 140))
        F.blit(s, 'small', ', '.join(t_.get('n', '?') for t_ in tals) if tals else 'Ninguno', x + 150, yy + 2, ui.TEXT if tals else (110, 100, 95))
        yy += 28
        if rel:
            F.blit(s, 'uib', 'Reliquias', x + 30, yy, (255, 215, 140))
            try:
                from contenido import RELICS
                names = [RELICS[r_]['n'] if r_ in RELICS else str(r_) for r_ in rel]
            except Exception:
                names = [str(r_) for r_ in rel]
            F.blit(s, 'small', ', '.join(names), x + 150, yy + 2, ui.TEXT)

    # ------------------------------------------------------------------ controles
    def draw_controls(self, s, t=1.0):
        draw_controls_panel(s, self.F, t, self.t)

    # ------------------------------------------------------------------ pantalla final
    def draw_end(self, s):
        o = self.over
        if self.end_t is None:
            self.end_t = self.t
        et = self.t - self.end_t
        F = self.F
        res = o['res']
        col = {'victoria': (255, 220, 120), 'derrota': (225, 70, 60), 'pvp': (255, 170, 140)}[res]
        glow = {'victoria': (160, 120, 40), 'derrota': (120, 20, 20), 'pvp': (140, 70, 50)}[res]
        ui.vignette_dim(s, int(225 * min(1.0, et / 0.8)))
        if res == 'victoria':
            for i in range(26):
                a = i / 26 * math.tau + self.t * 0.05
                L = 600
                pygame.draw.line(s, (60, 48, 24), (W_ / 2, 130), (W_ / 2 + math.cos(a) * L, 130 + math.sin(a) * L), 3)
        title = {'victoria': 'VICTORIA', 'derrota': 'DERROTA', 'pvp': 'FIN DE LA PARTIDA'}[res]
        sub = {'victoria': 'La Noche Eterna ha terminado. Limhaven vuelve a ver el sol.', 'derrota': 'La noche os ha devorado...',
               'pvp': 'Clasificación final'}[res]
        p = ui.ease_out(et / 0.7)
        ty = 130 - 40 * (1 - p)
        if p > 0.02:
            ui.glow_text(s, F, 'title', title, W_ / 2, ty, col, glow, 'c', self.t)
        if et > 0.4:
            F.blit(s, 'sub', sub, W_ / 2, 186, (220, 210, 200), 'tc', alpha=255 * min(1.0, (et - 0.4) / 0.4))
        ui._hline(s, W_ / 2 - 260, W_ / 2 + 260, 222, ui.GOLD)
        stats = sorted(o['stats'], key=lambda q: -q[6]) if res == 'pvp' else o['stats']
        n = max(1, len(stats))
        cw = min(270, (W_ - 120) / n - 16)
        x0 = W_ / 2 - (n * (cw + 16) - 16) / 2
        best_k = max((r[3] for r in stats), default=0)
        best_d = max((r[4] for r in stats), default=0)
        for j, row in enumerate(stats):
            ap = ui.ease_out((et - 0.6 - j * 0.15) / 0.4)
            if ap <= 0:
                continue
            x = x0 + j * (cw + 16)
            y = 240 + 30 * (1 - ap)
            ui.panel(s, (x, y, cw, 150), int(230 * ap))
            ch = row[1]
            por = getattr(self, '_por_cache', {}).get(ch)
            if por is None:
                por = gfx.char_portrait(ch, 56)
                self._por_cache = getattr(self, '_por_cache', {})
                self._por_cache[ch] = por
            s.blit(por, (x + 12, y + 12))
            F.blit(s, 'uib', str(row[0])[:16], x + 78, y + 14, (250, 230, 190))
            F.blit(s, 'small', f"{CHARACTERS[ch]['name']} · Nv {row[2]}", x + 78, y + 38, ui.DIM)
            k = min(1.0, max(0.0, (et - 1.0) / 1.0))
            vals = [('Bajas', int(row[3] * k)), ('Daño', int(row[4] * k)), ('Muertes', row[5])]
            if res == 'pvp':
                vals.append(('Puntos', int(row[6] * k)))
            for i, (lb, v) in enumerate(vals):
                xx = x + 16 + i * ((cw - 20) / len(vals))
                F.blit(s, 'tiny', lb, xx, y + 84, ui.DIM)
                F.blit(s, 'uib', str(v), xx, y + 102, ui.TEXT)
            tags = []
            if n > 1 and row[3] == best_k and best_k > 0:
                tags.append('Más bajas')
            if n > 1 and row[4] == best_d and best_d > 0:
                tags.append('Más daño')
            if tags:
                F.blit(s, 'tiny', ' · '.join(tags), x + cw / 2, y + 132, (255, 210, 120), 'tc')
        if et > 1.4:
            self.draw_reward(s)
        F.blit(s, 'ui', f"Tiempo de la expedición: {o['time'] // 60}:{o['time'] % 60:02d}", W_ / 2, H_ - 116, (200, 195, 185), 'c')
        if self.over_wait:
            F.blit(s, 'ui', 'Esperando al resto' + '.' * (int(self.t * 2) % 4), W_ / 2, H_ - 72, (255, 240, 200), 'c')
        elif et > 1.0:
            x = W_ / 2
            w1 = ui.keycap(s, F, 'Enter', x - 250, H_ - 84)
            F.blit(s, 'ui', 'volver al santuario', x - 250 + w1 + 8, H_ - 83, (255, 240, 200))
            w2 = ui.keycap(s, F, 'Esc', x + 60, H_ - 84)
            F.blit(s, 'ui', 'salir al menú', x + 60 + w2 + 8, H_ - 83, (255, 240, 200))

    # ------------------------------------------------------------------ utilidades
    def menus_overlay_dim(self, s):
        """Oscurece el mundo detrás de los menús grandes."""
        big = (self.show_map or self.show_inv or self.show_help or self.grace_menu or self.table_menu or self.metashop or
               self.journal or self.vestidor or self.caliz or self.arsenal or self.shop)
        if big and not self.pause:
            ui.dim(s, 135)

    def draw_fps(self, s, dt):
        a = self.fps_acc
        a[0] += dt
        a[1] += 1
        if a[0] >= 0.5:
            a[2] = a[1] / a[0]
            a[0], a[1] = 0.0, 0
        if ajustes.get('fps'):
            self.F.blit(s, 'tiny', f'{a[2]:.0f} FPS', W_ - 8, H_ - 18, (180, 220, 180), 'tr')
