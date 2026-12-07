# -*- coding: utf-8 -*-
"""Modo historia (H2): pantalla de ranuras de guardado y creador de personajes (cuerpo, rostro, ojos, nariz y boca, pelo, barba y marcas).

slots(app) -> ('nueva' | 'seguir', ranura, personaje) o None si se vuelve al título.
"""
import math
import random
import pygame
import ui
import heroe
import personaje as pj
import historia_guardado as hg
import aspecto as A
from ui import GOLD

W, H = 1280, 720
TEXT = (230, 222, 205)
DIM = (165, 158, 148)


def _fmt_time(t):
    t = int(t or 0)
    return f"{t // 3600}h {t % 3600 // 60:02d}m"


def _btn(s, F, r, text, hit, act, sel=False, on=True, font='ui'):
    r = pygame.Rect(r)
    hov = r.collidepoint(pygame.mouse.get_pos()) and on
    pygame.draw.rect(s, (0, 0, 0), r.move(0, 3), border_radius=4)
    pygame.draw.rect(s, (54, 44, 30) if hov or sel else (20, 17, 24), r, border_radius=4)
    pygame.draw.rect(s, (255, 220, 150) if hov or sel else ui._shade(GOLD, 0.6), r, 1 + int(hov or sel), border_radius=4)
    F.blit(s, font, text, r.centerx, r.centery, (250, 240, 215) if on else (110, 100, 95), 'c')
    if on:
        hit.append((r, act))


# =================================================================== ranuras
def slots(app):
    sel = 0
    confirm = None
    while True:
        dt, evs = app.frame()
        info = hg.list_slots()
        hit = []
        s = app.screen
        app.bg.draw(s, dt)
        ui.dim(s, 120)
        F = app.F
        F.blit(s, 'big', 'Nocturna: Sons of God', W / 2, 40, (245, 225, 170), 'tc')
        F.blit(s, 'small', 'Elige una ranura. Cada ranura es un personaje con su propio mundo.', W / 2, 88, DIM, 'tc')
        for i, d in enumerate(info):
            r = pygame.Rect(W / 2 - 380, 124 + i * 100, 760, 88)
            on = sel == i or r.collidepoint(pygame.mouse.get_pos())
            if r.collidepoint(pygame.mouse.get_pos()):
                sel = i
            ui.panel(s, r, 220 if on else 170, GOLD if on else ui._shade(GOLD, 0.5))
            F.blit(s, 'small', f'Ranura {i + 1}', r.x + 14, r.y + 8, DIM)
            if d is None:
                F.blit(s, 'med', 'Vacía  ·  Crear personaje', r.centerx, r.centery, (200, 190, 170) if on else (140, 132, 120), 'c')
                hit.append((r, ('nueva', i + 1)))
                continue
            sc = d.get('sc') or {}
            img = pygame.Surface((70, 80), pygame.SRCALPHA)
            heroe.draw_portrait(img, (0, 0, 70, 80), sc.get('look', {}), d.get('origin', 'caballero'), app.bg.t)
            s.blit(img, (r.x + 90, r.y + 4))
            pygame.draw.rect(s, ui._shade(GOLD, 0.7), (r.x + 90, r.y + 4, 70, 80), 1)
            o = pj.ORIGINS.get(d.get('origin'), pj.ORIGINS['caballero'])
            F.blit(s, 'med', d.get('name') or '¿?', r.x + 180, r.y + 10, (250, 235, 200))
            F.blit(s, 'ui', f"{o['name']}  ·  Nivel {d.get('lvl', 0) or pj.level_of(o['attrs'])}", r.x + 180, r.y + 44, TEXT)
            F.blit(s, 'small', d.get('place') or 'Sin explorar', r.x + 180, r.y + 66, DIM)
            F.blit(s, 'small', _fmt_time(d.get('time')), r.right - 150, r.y + 12, DIM, 'tr')
            hit.append((pygame.Rect(r.x, r.y, r.w - 140, r.h), ('seguir', i + 1)))
            lab = '¿Seguro?' if confirm == i + 1 else 'Borrar'
            _btn(s, F, (r.right - 124, r.y + 46, 110, 32), lab, hit, ('borrar', i + 1), sel=confirm == i + 1, font='small')
        _btn(s, F, (W / 2 - 100, H - 80, 200, 40), 'Volver', hit, ('volver', 0))
        F.blit(s, 'tiny', '↑↓ elegir   [Enter] jugar   [Supr] borrar   [Esc] volver', W / 2, H - 12, DIM, 'bc')
        act = None
        for ev in evs:
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    return None
                if ev.key in (pygame.K_UP, pygame.K_w):
                    sel = (sel - 1) % hg.SLOTS
                    confirm = None
                elif ev.key in (pygame.K_DOWN, pygame.K_s):
                    sel = (sel + 1) % hg.SLOTS
                    confirm = None
                elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    act = ('nueva' if info[sel] is None else 'seguir', sel + 1)
                elif ev.key == pygame.K_DELETE and info[sel] is not None:
                    act = ('borrar', sel + 1)
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                for r, a in reversed(hit):
                    if r.collidepoint(ev.pos):
                        act = a
                        break
        if act:
            app.sfx.play('ui')
            k, n = act
            if k == 'volver':
                return None
            if k == 'borrar':
                if confirm == n:
                    hg.delete(n)
                    confirm = None
                else:
                    confirm = n
                continue
            confirm = None
            if k == 'seguir':
                d = info[n - 1]
                return ('seguir', n, pj.clean_sc(d.get('sc')) or pj.clean_sc({'origin': d.get('origin', 'caballero'), 'name': d.get('name', '')}))
            sc = creator(app)
            if sc:
                hg.new_slot(n, sc)
                return ('nueva', n, sc)
        pygame.display.flip()


# =================================================================== creador
TABS = ['Origen'] + A.LOOK_TABS + ['Recuerdo']
TAB_HINT = {'Origen': 'Quién eras antes de morir', 'Cuerpo': 'Complexión, altura y piel', 'Rostro': 'Forma de la cara y la piel',
            'Ojos': 'Ojos, pestañas y cejas', 'Nariz y boca': 'Nariz, labios y gesto', 'Pelo': 'Peinado, color y canas',
            'Barba': 'Barba y bigote', 'Marcas': 'Cicatrices, pintura y tatuajes', 'Recuerdo': 'Lo único que trajiste contigo'}
PANEL = pygame.Rect(206, 64, 420, 580)          # opciones
PORTRAIT = pygame.Rect(642, 64, 320, 384)       # retrato
FIGURE = pygame.Rect(642, 456, 320, 188)        # figura que gira
INFO = pygame.Rect(978, 64, 278, 580)           # ficha del origen
ROW_H = {A.SL: 50, A.O: 56}
SW = 30                                          # muestra de color


def _row_h(kind, opts):
    if kind == A.COL:
        per = (PANEL.w - 40) // (SW + 4)
        return 30 + ((len(opts) + per - 1) // per) * (SW + 4) + 6
    return ROW_H.get(kind, 56)


class Creator:
    def __init__(self, app):
        self.app = app
        self.tab = 0
        self.origin = 'caballero'
        self.memento = 'nada'
        self.look = dict(A.DEFAULT_LOOK)
        self.name = (app.name if getattr(app, 'name', '') else 'Sinnombre')[:16]
        self.name_on = False
        self.sel = 0
        self.t = 0.0
        self.face = math.pi / 2
        self.spin = True
        self.scroll = 0.0
        self.scroll_to = 0.0
        self.drag = None            # (fila, rect de la barra) mientras se arrastra un deslizador
        self.spin_drag = None
        self.undo = []
        self.flash = 0.0

    # ---------------------------------------------------------------- datos
    def rows(self):
        """Filas de la pestaña actual: ('origin', clave) | ('memento', clave) | ('look', clave)."""
        tab = TABS[self.tab]
        if tab == 'Origen':
            return [('origin', o) for o in pj.ORIGIN_ORDER]
        if tab == 'Recuerdo':
            return [('memento', m) for m in pj.MEMENTO_ORDER]
        return [('look', e[0]) for e in A.LOOK if e[4] == tab]

    def save_undo(self):
        snap = (dict(self.look), self.origin, self.memento)
        if not self.undo or self.undo[-1] != snap:
            self.undo.append(snap)
            del self.undo[:-60]

    def do_undo(self):
        if self.undo:
            self.look, self.origin, self.memento = self.undo.pop()
            self.app.sfx.play('ui', 0.4)

    def set_look(self, k, v, snd=True, undo=True):
        if A.get(self.look, k) == v:
            return
        if undo:
            self.save_undo()
        self.look[k] = v
        if snd:
            self.app.sfx.play('ui', 0.25)

    def change(self, row, d):
        kind, k = row
        if kind == 'origin':
            if self.origin != k:
                self.save_undo()
            self.origin = k
        elif kind == 'memento':
            if self.memento != k:
                self.save_undo()
            self.memento = k
        else:
            e = A.LOOK_BY_KEY[k]
            if e[2] == A.SL:
                self.set_look(k, max(0, min(100, A.get(self.look, k) + d * 5)), False)
            else:
                self.set_look(k, (A.get(self.look, k) + d) % len(e[3]), False)
        self.app.sfx.play('ui', 0.3)

    def randomize(self, tab=None):
        self.save_undo()
        lk = A.random_look(random.Random(), tab)
        for k, v in lk.items():
            if v is not None:
                self.look[k] = v
        self.flash = 0.35
        self.app.sfx.play('ui')

    def reset_tab(self):
        tab = TABS[self.tab]
        self.save_undo()
        for e in A.LOOK:
            if e[4] == tab:
                self.look[e[0]] = e[5]
        self.app.sfx.play('ui', 0.4)

    def result(self):
        return pj.clean_sc({'origin': self.origin, 'name': self.name.strip() or 'Sinnombre', 'look': self.look, 'memento': self.memento})

    def set_tab(self, i):
        self.tab = i % len(TABS)
        self.sel = 0
        self.scroll = self.scroll_to = 0.0
        self.app.sfx.play('ui', 0.4)

    # ---------------------------------------------------------------- entrada
    def slider_at(self, rect, mx):
        return int(round(max(0.0, min(1.0, (mx - rect.x) / rect.w)) * 100))

    def event(self, ev, hit):
        rows = self.rows()
        if ev.type == pygame.KEYDOWN:
            if self.name_on:
                if ev.key == pygame.K_BACKSPACE:
                    self.name = self.name[:-1]
                elif ev.key in (pygame.K_RETURN, pygame.K_TAB, pygame.K_ESCAPE):
                    self.name_on = False
                return None
            mods = pygame.key.get_mods()
            if ev.key == pygame.K_z and mods & pygame.KMOD_CTRL:
                self.do_undo()
            elif ev.key == pygame.K_ESCAPE:
                return 'back'
            elif ev.key in (pygame.K_TAB, pygame.K_e, pygame.K_PAGEDOWN):
                self.set_tab(self.tab + (-1 if mods & pygame.KMOD_SHIFT else 1))
            elif ev.key in (pygame.K_q, pygame.K_PAGEUP):
                self.set_tab(self.tab - 1)
            elif ev.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(rows)
                if rows[self.sel][0] != 'look':
                    self.change(rows[self.sel], 0)
                self.keep_visible()
            elif ev.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(rows)
                if rows[self.sel][0] != 'look':
                    self.change(rows[self.sel], 0)
                self.keep_visible()
            elif ev.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d) and rows[self.sel][0] == 'look':
                d = -1 if ev.key in (pygame.K_LEFT, pygame.K_a) else 1
                k = rows[self.sel][1]
                if A.LOOK_BY_KEY[k][2] == A.SL and mods & pygame.KMOD_SHIFT:
                    self.set_look(k, max(0, min(100, A.get(self.look, k) + d)), False)
                else:
                    self.change(rows[self.sel], d)
            elif ev.key == pygame.K_r:
                return ('random_tab',) if mods & pygame.KMOD_SHIFT else ('random',)
            elif ev.key == pygame.K_RETURN:
                return 'ok'
        elif ev.type == pygame.TEXTINPUT and self.name_on:
            if len(self.name) < 16 and ev.text.isprintable():
                self.name += ev.text
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (1, 3):
            self.name_on = False
            if FIGURE.collidepoint(ev.pos) and ev.button == 1:
                self.spin_drag = (ev.pos[0], self.face)
                self.spin = False
                return None
            for r, a in reversed(hit):
                if pygame.Rect(r).collidepoint(ev.pos):
                    if ev.button == 3:
                        if a[0] in ('slider', 'step', 'set', 'row'):
                            return ('default', a[1])
                        return None
                    return a
        elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            if self.drag:
                self.drag = None
            self.spin_drag = None
        elif ev.type == pygame.MOUSEMOTION:
            if self.drag:
                i, bar = self.drag
                k = rows[i][1] if i < len(rows) else None
                if k:
                    self.set_look(k, self.slider_at(bar, ev.pos[0]), False, False)
            elif self.spin_drag:
                x0, f0 = self.spin_drag
                self.face = f0 - (ev.pos[0] - x0) * 0.02
        elif ev.type == pygame.MOUSEWHEEL:
            mx, my = pygame.mouse.get_pos()
            if PANEL.collidepoint(mx, my):
                self.scroll_to -= ev.y * 60
            elif FIGURE.collidepoint(mx, my) or PORTRAIT.collidepoint(mx, my):
                self.face += 0.35 * ev.y
                self.spin = False
            elif mx < PANEL.x:
                self.set_tab(self.tab - ev.y)
        return None

    def layout(self):
        """Posición (y relativa al panel) y alto de cada fila."""
        out = []
        y = 0
        tab = TABS[self.tab]
        if tab == 'Origen':
            y = 70
        for kind, k in self.rows():
            if kind == 'origin':
                h = 58
            elif kind == 'memento':
                h = 70
            else:
                e = A.LOOK_BY_KEY[k]
                h = _row_h(e[2], e[3])
            out.append((y, h))
            y += h + 6
        return out, y

    def keep_visible(self):
        lay, total = self.layout()
        y, h = lay[self.sel]
        view = PANEL.h - 24
        if y < self.scroll_to:
            self.scroll_to = y
        elif y + h > self.scroll_to + view:
            self.scroll_to = y + h - view

    # ---------------------------------------------------------------- dibujo
    def draw(self, s, dt):
        F = self.app.F
        self.t += dt
        self.flash = max(0.0, self.flash - dt)
        if self.spin:
            self.face += dt * 0.6
        hit = []
        mpos = pygame.mouse.get_pos()
        self.app.bg.draw(s, dt)
        ui.dim(s, 160)
        F.blit(s, 'big', 'Nuevo personaje', 24, 12, (245, 225, 170))
        tab = TABS[self.tab]
        F.blit(s, 'small', '·  ' + TAB_HINT.get(tab, ''), 300, 28, DIM)
        # pestañas en columna
        for i, tb in enumerate(TABS):
            r = pygame.Rect(24, 64 + i * 50, 168, 44)
            on = i == self.tab
            hov = r.collidepoint(mpos)
            pygame.draw.rect(s, (52, 42, 32) if on else (30, 26, 32) if hov else (18, 16, 22), r, border_radius=5)
            pygame.draw.rect(s, GOLD if on else ui._shade(GOLD, 0.8 if hov else 0.4), r, 2 if on else 1, border_radius=5)
            if on:
                pygame.draw.rect(s, GOLD, (r.x, r.y + 8, 4, r.h - 16), border_radius=2)
            F.blit(s, 'uib' if on else 'ui', tb, r.x + 16, r.centery, ui.HOVER if on else TEXT, 'ml')
            hit.append((r, ('tab', i)))
        y0 = 64 + len(TABS) * 50 + 6
        look_tab = tab in A.LOOK_TABS
        _btn(s, F, (24, y0, 168, 34), 'Todo al azar  [R]', hit, ('random',), font='small')
        _btn(s, F, (24, y0 + 40, 168, 34), 'Pestaña al azar', hit, ('random_tab',), on=look_tab, font='small')
        _btn(s, F, (24, y0 + 80, 81, 34), 'Deshacer', hit, ('undo',), on=bool(self.undo), font='small')
        _btn(s, F, (111, y0 + 80, 81, 34), 'Reiniciar', hit, ('reset',), on=look_tab, font='small')
        self.draw_panel(s, F, hit, mpos)
        self.draw_preview(s, F, hit)
        self.draw_info(s, F)
        # botones de abajo
        _btn(s, F, (24, H - 62, 168, 42), 'Volver', hit, ('back',))
        _btn(s, F, (W - 290, H - 62, 266, 42), 'Despertar  [Enter]', hit, ('ok',), sel=True)
        F.blit(s, 'tiny', '[Tab]/[Q][E] pestañas   ↑↓ elegir   ←→ cambiar (Mayús: de 1 en 1)   clic derecho: por defecto   [Ctrl+Z] deshacer',
               (PANEL.x + INFO.right - 290) / 2 + 60, H - 34, DIM, 'tc')
        return hit

    def draw_panel(self, s, F, hit, mpos):
        ui.panel(s, PANEL, 215)
        lay, total = self.layout()
        view = PANEL.h - 24
        self.scroll_to = max(0.0, min(max(0.0, total - view), self.scroll_to))
        self.scroll += (self.scroll_to - self.scroll) * min(1.0, 0.25 * 60 * (1 / 60))
        if abs(self.scroll - self.scroll_to) < 0.5:
            self.scroll = self.scroll_to
        clip = PANEL.inflate(-8, -12)
        old = s.get_clip()
        s.set_clip(clip)
        rows = self.rows()
        self.sel = min(self.sel, len(rows) - 1)
        px = PANEL.x + 14
        pw = PANEL.w - 28 - (8 if total > view else 0)
        top = PANEL.y + 12 - self.scroll

        def vis(r):
            return r.colliderect(clip)
        if TABS[self.tab] == 'Origen':
            r = pygame.Rect(px, top + 22, pw, 36)
            F.blit(s, 'small', 'Nombre', r.x, top, DIM)
            pygame.draw.rect(s, (16, 14, 22), r, border_radius=4)
            pygame.draw.rect(s, (255, 220, 150) if self.name_on else ui._shade(GOLD, 0.6), r, 1 + self.name_on, border_radius=4)
            cur = '|' if self.name_on and int(self.t * 2) % 2 else ''
            F.blit(s, 'ui', self.name + cur, r.x + 10, r.centery, (240, 235, 225), 'ml')
            if not self.name_on:
                F.blit(s, 'tiny', 'clic para escribir', r.right - 8, r.centery, DIM, 'mr')
            if vis(r):
                hit.append((r.clip(clip), ('name', 0)))
        for i, (row, (ry, rh)) in enumerate(zip(rows, lay)):
            kind, k = row
            r = pygame.Rect(px, top + ry, pw, rh)
            if not vis(r):
                continue
            hov = r.collidepoint(mpos) and clip.collidepoint(mpos)
            if kind in ('origin', 'memento'):
                chosen = (self.origin if kind == 'origin' else self.memento) == k
                pygame.draw.rect(s, (54, 44, 32) if chosen else (32, 28, 34) if hov else (20, 18, 24), r, border_radius=5)
                pygame.draw.rect(s, (255, 220, 150) if chosen else ui._shade(GOLD, 0.6 if hov else 0.35), r, 1 + chosen, border_radius=5)
                if kind == 'origin':
                    o = pj.ORIGINS[k]
                    pygame.draw.circle(s, o['col'], (r.x + 26, r.centery), 15)
                    pygame.draw.circle(s, o['col2'], (r.x + 26, r.centery), 15, 3)
                    F.blit(s, 'uib', o['name'], r.x + 52, r.y + 8, (250, 235, 200))
                    F.blit(s, 'tiny', f"Nivel {pj.level_of(o['attrs'])}  ·  {o['weapon'].capitalize()}", r.x + 52, r.y + 34, DIM)
                else:
                    nm, desc = pj.MEMENTOS[k]
                    F.blit(s, 'uib', nm, r.x + 14, r.y + 8, (250, 235, 200))
                    from client import wrap
                    for j, ln in enumerate(wrap(desc, F.f['small'], r.w - 28)[:2]):
                        F.blit(s, 'small', ln, r.x + 14, r.y + 32 + j * 17, DIM)
                hit.append((r.clip(clip), ('pick', i)))
                continue
            e = A.LOOK_BY_KEY[k]
            lab, kd, opts = e[1], e[2], e[3]
            sel = self.sel == i
            pygame.draw.rect(s, (36, 32, 34) if sel else (28, 25, 30) if hov else (20, 18, 24), r, border_radius=5)
            if sel:
                pygame.draw.rect(s, ui._shade(GOLD, 0.75), r, 1, border_radius=5)
                pygame.draw.rect(s, GOLD, (r.x, r.y + 6, 3, r.h - 12), border_radius=2)
            v = A.get(self.look, k)
            F.blit(s, 'small', lab, r.x + 12, r.y + 5, TEXT if sel else DIM)
            if kd == A.SL:
                F.blit(s, 'small', str(v), r.right - 12, r.y + 5, (245, 238, 220), 'tr')
                bar = pygame.Rect(r.x + 14, r.y + 32, r.w - 28, 8)
                pygame.draw.rect(s, (12, 10, 14), bar.inflate(2, 2), border_radius=4)
                fillw = int(bar.w * v / 100)
                pygame.draw.rect(s, ui._shade(GOLD, 0.55), (bar.x, bar.y, fillw, bar.h), border_radius=4)
                dflt = bar.x + bar.w * e[5] / 100
                pygame.draw.line(s, (120, 110, 96), (dflt, bar.y - 3), (dflt, bar.bottom + 2), 1)
                kx = bar.x + fillw
                on = self.drag and self.drag[0] == i
                pygame.draw.circle(s, (20, 16, 14), (kx, bar.centery + 1), 9)
                pygame.draw.circle(s, (255, 226, 160) if on or sel else (220, 196, 140), (kx, bar.centery), 8)
                pygame.draw.circle(s, (120, 96, 60), (kx, bar.centery), 8, 1)
                hit.append((pygame.Rect(bar.x - 10, r.y + 22, bar.w + 20, 28).clip(clip), ('slider', i, bar)))
            elif kd == A.COL:
                per = (r.w - 24) // (SW + 4)
                for j, c in enumerate(opts):
                    q = pygame.Rect(r.x + 12 + (j % per) * (SW + 4), r.y + 28 + (j // per) * (SW + 4), SW, SW)
                    if c is None:       # color natural
                        nat = ui._shade(A.SKINS[A.get(self.look, 'skin')], 0.85)
                        pygame.draw.rect(s, nat, q, border_radius=4)
                        F.blit(s, 'tiny', 'N', q.centerx, q.centery, (40, 30, 30), 'c')
                    else:
                        pygame.draw.rect(s, c, q, border_radius=4)
                        pygame.draw.rect(s, ui._shade(c, 1.25), (q.x + 3, q.y + 3, q.w - 6, 5), border_radius=2)
                    if j == v:
                        pygame.draw.rect(s, (255, 244, 210), q.inflate(4, 4), 2, border_radius=5)
                    else:
                        pygame.draw.rect(s, (10, 8, 12), q, 1, border_radius=4)
                    hit.append((q.clip(clip), ('set', i, j)))
            else:
                a = pygame.Rect(r.x + 12, r.y + 24, 30, 26)
                b = pygame.Rect(r.right - 42, r.y + 24, 30, 26)
                _btn(s, F, a.clip(clip), '<', hit, ('step', i, -1), font='uib')
                _btn(s, F, b.clip(clip), '>', hit, ('step', i, 1), font='uib')
                F.blit(s, 'ui', str(opts[v]), r.centerx, r.y + 37, (245, 238, 220), 'c')
                F.blit(s, 'tiny', f"{v + 1}/{len(opts)}", r.right - 12, r.y + 6, DIM, 'tr')
                hit.append((pygame.Rect(a.right + 4, r.y + 22, b.x - a.right - 8, 30).clip(clip), ('step', i, 1)))
            hit.append((pygame.Rect(r.x, r.y, r.w, 22).clip(clip), ('row', i)))
        s.set_clip(old)
        # barra de desplazamiento
        if total > view:
            tr = pygame.Rect(PANEL.right - 12, PANEL.y + 12, 5, view)
            pygame.draw.rect(s, (12, 10, 14), tr, border_radius=3)
            hh = max(30, tr.h * view / total)
            yy = tr.y + (tr.h - hh) * (self.scroll / max(1, total - view))
            pygame.draw.rect(s, ui._shade(GOLD, 0.6), (tr.x, yy, tr.w, hh), border_radius=3)

    def draw_preview(self, s, F, hit):
        fast = self.drag is not None
        heroe.draw_portrait(s, PORTRAIT, self.look, self.origin, self.t, fast=fast)
        pygame.draw.rect(s, (10, 8, 12), PORTRAIT.inflate(6, 6), 3)
        pygame.draw.rect(s, GOLD, PORTRAIT.inflate(2, 2), 2)
        for cx, cy in (PORTRAIT.topleft, PORTRAIT.topright, PORTRAIT.bottomleft, PORTRAIT.bottomright):
            pygame.draw.rect(s, (255, 226, 160), (cx - 4, cy - 4, 8, 8))
        if self.flash:
            fl = pygame.Surface(PORTRAIT.size, pygame.SRCALPHA)
            fl.fill((255, 240, 210, int(120 * self.flash / 0.35)))
            s.blit(fl, PORTRAIT.topleft)
        ui.panel(s, FIGURE, 200)
        cx = FIGURE.centerx
        floor = FIGURE.bottom - 24
        pygame.draw.ellipse(s, (34, 30, 28), (cx - 70, floor - 14, 140, 28))
        pygame.draw.ellipse(s, (48, 42, 38), (cx - 70, floor - 14, 140, 28), 1)
        o = pj.ORIGINS[self.origin]
        # escala comparada: una marca con la altura media
        heroe.draw_hero(s, cx, floor, self.face, self.look, self.origin, self.t, 3.2, o['weapon'], moving=False)
        F.blit(s, 'tiny', 'arrastra o rueda: girar', FIGURE.right - 8, FIGURE.y + 6, DIM, 'tr')
        hh = A.get(self.look, 'height')
        F.blit(s, 'tiny', f"Altura {['muy baja', 'baja', 'media', 'alta', 'muy alta'][min(4, hh // 20)]}", FIGURE.x + 8, FIGURE.y + 6, DIM)

    def draw_info(self, s, F):
        from client import wrap
        o = pj.ORIGINS[self.origin]
        rx, ry, rw = INFO.x, INFO.y, INFO.w
        ui.panel(s, INFO, 215)
        F.blit(s, 'med', self.name.strip() or 'Sinnombre', rx + 16, ry + 10, (250, 235, 200))
        F.blit(s, 'uib', o['name'], rx + 16, ry + 46, o['col2'] if sum(o['col2']) > 250 else (210, 200, 230))
        y2 = ry + 72
        for ln in wrap(o['desc'], F.f['small'], rw - 32)[:7]:
            F.blit(s, 'small', ln, rx + 16, y2, TEXT)
            y2 += 18
        y2 += 8
        F.blit(s, 'ui', f"Nivel {pj.level_of(o['attrs'])}", rx + 16, y2, (255, 215, 140))
        y2 += 26
        for a in pj.ATTRS:
            v = o['attrs'][a]
            F.blit(s, 'small', pj.ATTR_NAMES[a], rx + 18, y2, TEXT)
            pygame.draw.rect(s, (30, 26, 30), (rx + 118, y2 + 4, 116, 9))
            pygame.draw.rect(s, ui._shade(o['col'], 1.4), (rx + 118, y2 + 4, int(116 * v / 20), 9))
            F.blit(s, 'small', str(v), rx + rw - 16, y2, (245, 238, 220), 'tr')
            y2 += 20
        y2 += 8
        F.blit(s, 'ui', 'Arma inicial', rx + 16, y2, (255, 215, 140))
        y2 += 22
        sc_ = pj.scaling(o['weapon'])
        for ln in wrap(f"{o['weapon'].capitalize()}  ·  escala con " + ', '.join(f"{pj.ATTR_NAMES[a]} {g}" for a, g in sc_.items()),
                       F.f['small'], rw - 36):
            F.blit(s, 'small', ln, rx + 18, y2, TEXT)
            y2 += 18
        y2 += 8
        F.blit(s, 'ui', 'Recuerdo', rx + 16, y2, (255, 215, 140))
        F.blit(s, 'small', pj.MEMENTOS[self.memento][0], rx + 112, y2 + 2, TEXT)
        y2 += 26
        F.blit(s, 'ui', 'Voz', rx + 16, y2, (255, 215, 140))
        F.blit(s, 'small', A.VOICES[A.get(self.look, 'voice')], rx + 112, y2 + 2, TEXT)


def creator(app):
    c = Creator(app)
    hit = []
    pygame.key.start_text_input()
    while True:
        dt, evs = app.frame()
        for ev in evs:
            a = c.event(ev, hit)
            if a is None:
                continue
            a = a if isinstance(a, tuple) else (a,)
            k = a[0]
            rows = c.rows()
            if k == 'back':
                return None
            if k == 'ok':
                app.sfx.play('grace', 0.7)
                return c.result()
            if k == 'random':
                c.randomize()
            elif k == 'random_tab':
                if TABS[c.tab] in A.LOOK_TABS:
                    c.randomize(TABS[c.tab])
            elif k == 'undo':
                c.do_undo()
            elif k == 'reset':
                c.reset_tab()
            elif k == 'tab':
                c.set_tab(a[1])
            elif k == 'name':
                c.name_on = True
            elif k == 'pick':
                c.sel = a[1]
                c.change(rows[a[1]], 0)
            elif k == 'row':
                c.sel = a[1]
            elif k == 'step':
                c.sel = a[1]
                c.change(rows[a[1]], a[2])
            elif k == 'set':
                c.sel = a[1]
                c.set_look(rows[a[1]][1], a[2])
            elif k == 'slider':
                c.sel = a[1]
                c.save_undo()
                c.drag = (a[1], a[2])
                c.set_look(rows[a[1]][1], c.slider_at(a[2], pygame.mouse.get_pos()[0]), False, False)
            elif k == 'default':
                c.sel = a[1]
                if rows[a[1]][0] == 'look':
                    key = rows[a[1]][1]
                    c.set_look(key, A.LOOK_BY_KEY[key][5])
        hit = c.draw(app.screen, dt)
        pygame.display.flip()
