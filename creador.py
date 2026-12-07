# -*- coding: utf-8 -*-
"""Modo historia (H2): pantalla de ranuras de guardado y creador de personajes.

slots(app) -> ('nueva' | 'seguir', ranura, personaje) o None si se vuelve al título.
"""
import math
import random
import pygame
import ui
import heroe
import personaje as pj
import historia_guardado as hg
from ui import GOLD

W, H = 1280, 720
TEXT = (230, 222, 205)
DIM = (165, 158, 148)
TABS = ['Origen', 'Cuerpo', 'Cara', 'Pelo', 'Marcas', 'Recuerdo']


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
class Creator:
    def __init__(self, app):
        self.app = app
        self.tab = 0
        self.origin = 'caballero'
        self.memento = 'nada'
        self.look = dict(heroe.DEFAULT_LOOK)
        self.name = ui_text = app.name if getattr(app, 'name', '') else 'Sinnombre'
        self.name = ui_text[:16]
        self.name_on = False
        self.sel = 0
        self.t = 0.0
        self.face = math.pi / 2
        self.spin = True

    def rows(self):
        """Filas de la pestaña actual: (clave, etiqueta, opciones)."""
        tab = TABS[self.tab]
        if tab == 'Origen':
            return [('origin', o) for o in pj.ORIGIN_ORDER]
        if tab == 'Recuerdo':
            return [('memento', m) for m in pj.MEMENTO_ORDER]
        return [('look', k) for k, lab, opts, t in heroe.LOOK if t == tab]

    def change(self, row, d):
        kind, k = row
        if kind == 'origin':
            self.origin = k
        elif kind == 'memento':
            self.memento = k
        else:
            n = len(heroe.LOOK_BY_KEY[k][1])
            self.look[k] = (heroe.get(self.look, k) + d) % n
        self.app.sfx.play('ui', 0.3)

    def result(self):
        return pj.clean_sc({'origin': self.origin, 'name': self.name.strip() or 'Sinnombre', 'look': self.look, 'memento': self.memento})

    def event(self, ev, hit):
        rows = self.rows()
        if ev.type == pygame.KEYDOWN:
            if self.name_on:
                if ev.key == pygame.K_BACKSPACE:
                    self.name = self.name[:-1]
                elif ev.key in (pygame.K_RETURN, pygame.K_TAB, pygame.K_ESCAPE):
                    self.name_on = False
                return None
            if ev.key == pygame.K_ESCAPE:
                return 'back'
            if ev.key == pygame.K_TAB or ev.key == pygame.K_e:
                self.tab = (self.tab + 1) % len(TABS)
                self.sel = 0
            elif ev.key == pygame.K_q:
                self.tab = (self.tab - 1) % len(TABS)
                self.sel = 0
            elif ev.key in (pygame.K_UP, pygame.K_w):
                self.sel = (self.sel - 1) % len(rows)
                if rows[self.sel][0] != 'look':
                    self.change(rows[self.sel], 0)
            elif ev.key in (pygame.K_DOWN, pygame.K_s):
                self.sel = (self.sel + 1) % len(rows)
                if rows[self.sel][0] != 'look':
                    self.change(rows[self.sel], 0)
            elif ev.key in (pygame.K_LEFT, pygame.K_a, pygame.K_RIGHT, pygame.K_d) and rows[self.sel][0] == 'look':
                self.change(rows[self.sel], -1 if ev.key in (pygame.K_LEFT, pygame.K_a) else 1)
            elif ev.key == pygame.K_r:
                return 'random'
            elif ev.key == pygame.K_RETURN:
                return 'ok'
        elif ev.type == pygame.TEXTINPUT and self.name_on:
            if len(self.name) < 16:
                self.name += ev.text
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.name_on = False
            for r, a in reversed(hit):
                if pygame.Rect(r).collidepoint(ev.pos):
                    return a
        elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button in (4, 5):
            mx, my = ev.pos
            if 560 < mx < 900:
                self.face += 0.35 if ev.button == 4 else -0.35
                self.spin = False
        return None

    def draw(self, s, dt):
        F = self.app.F
        self.t += dt
        if self.spin:
            self.face += dt * 0.7
        hit = []
        mpos = pygame.mouse.get_pos()
        self.app.bg.draw(s, dt)
        ui.dim(s, 150)
        F.blit(s, 'big', 'Nuevo personaje', W / 2, 14, (245, 225, 170), 'tc')
        # pestañas
        tw = 77
        x = 30
        for i, tb in enumerate(TABS):
            r = pygame.Rect(x + i * (tw + 5.6), 64, tw, 32)
            on = i == self.tab
            pygame.draw.rect(s, (44, 36, 30) if on else (20, 17, 24), r, border_radius=4)
            pygame.draw.rect(s, GOLD if on else ui._shade(GOLD, 0.45 if not r.collidepoint(mpos) else 0.8), r, 1, border_radius=4)
            F.blit(s, 'uib' if on else 'small', tb, r.centerx, r.centery, ui.HOVER if on else TEXT, 'c')
            hit.append((r, ('tab', i)))
        # panel de opciones
        px, py, pw, ph = 30, 108, 734 - 30 - 214, 520
        ui.panel(s, (px, py, pw, ph), 215)
        rows = self.rows()
        self.sel = min(self.sel, len(rows) - 1)
        tab = TABS[self.tab]
        yy = py + 14
        if tab == 'Origen':
            r = pygame.Rect(px + 16, yy + 20, pw - 32, 34)
            F.blit(s, 'small', 'Nombre', r.x, yy, DIM)
            pygame.draw.rect(s, (16, 14, 22), r, border_radius=4)
            pygame.draw.rect(s, (255, 220, 150) if self.name_on else ui._shade(GOLD, 0.6), r, 1 + self.name_on, border_radius=4)
            cur = '|' if self.name_on and int(self.t * 2) % 2 else ''
            F.blit(s, 'ui', self.name + cur, r.x + 10, r.centery, (240, 235, 225), 'ml')
            hit.append((r, ('name', 0)))
            yy += 66
        for i, row in enumerate(rows):
            kind, k = row
            if kind in ('origin', 'memento'):
                r = pygame.Rect(px + 16, yy, pw - 32, 50 if kind == 'origin' else 62)
                chosen = (self.origin if kind == 'origin' else self.memento) == k
                sel = chosen or r.collidepoint(mpos)
                pygame.draw.rect(s, (50, 40, 30) if chosen else (30, 26, 32) if sel else (20, 18, 24), r, border_radius=4)
                pygame.draw.rect(s, (255, 220, 150) if chosen else ui._shade(GOLD, 0.6 if sel else 0.35), r, 1 + chosen, border_radius=4)
                if kind == 'origin':
                    o = pj.ORIGINS[k]
                    pygame.draw.circle(s, o['col'], (r.x + 22, r.centery), 12)
                    pygame.draw.circle(s, o['col2'], (r.x + 22, r.centery), 12, 2)
                    F.blit(s, 'uib', o['name'], r.x + 44, r.y + 6, (250, 235, 200))
                    F.blit(s, 'tiny', f"Nivel {pj.level_of(o['attrs'])}  ·  {o['weapon'].capitalize()}", r.x + 44, r.y + 28, DIM)
                else:
                    nm, desc = pj.MEMENTOS[k]
                    F.blit(s, 'uib', nm, r.x + 14, r.y + 8, (250, 235, 200))
                    F.blit(s, 'small', desc, r.x + 14, r.y + 34, DIM)
                hit.append((r, ('pick', i)))
                yy += r.h + 6
                continue
            lab, opts, _ = heroe.LOOK_BY_KEY[k]
            r = pygame.Rect(px + 16, yy, pw - 32, 54)
            sel = self.sel == i
            if r.collidepoint(mpos):
                sel = True
            pygame.draw.rect(s, (34, 30, 30) if sel else (20, 18, 24), r, border_radius=4)
            if sel:
                pygame.draw.rect(s, ui._shade(GOLD, 0.7), r, 1, border_radius=4)
            F.blit(s, 'small', lab, r.x + 12, r.y + 4, DIM)
            v = heroe.get(self.look, k)
            if isinstance(opts[0], tuple):
                n = len(opts)
                sw = min(28, (r.w - 24) // n - 3)
                for j, c in enumerate(opts):
                    q = pygame.Rect(r.x + 12 + j * (sw + 3), r.y + 24, sw, 22)
                    pygame.draw.rect(s, c, q, border_radius=3)
                    pygame.draw.rect(s, (255, 240, 200) if j == v else (40, 36, 40), q, 2 if j == v else 1, border_radius=3)
                    hit.append((q, ('set', i, j)))
            else:
                a = pygame.Rect(r.x + 12, r.y + 24, 28, 24)
                b = pygame.Rect(r.right - 40, r.y + 24, 28, 24)
                _btn(s, F, a, '<', hit, ('step', i, -1), font='uib')
                _btn(s, F, b, '>', hit, ('step', i, 1), font='uib')
                F.blit(s, 'ui', opts[v], r.centerx, r.y + 36, (245, 238, 220), 'c')
                F.blit(s, 'tiny', f"{v + 1}/{len(opts)}", b.x - 8, r.y + 6, DIM, 'tr')
            hit.append((pygame.Rect(r.x, r.y, r.w, 22), ('row', i)))
            yy += 60
        # retrato y figura
        cx = 520 + 200
        pr = pygame.Rect(cx - 150, 64, 300, 360)
        heroe.draw_portrait(s, pr, self.look, self.origin, self.t)
        pygame.draw.rect(s, GOLD, pr, 2)
        fr = pygame.Rect(cx - 150, 432, 300, 196)
        ui.panel(s, fr, 200)
        pygame.draw.ellipse(s, (30, 26, 24), (cx - 60, fr.bottom - 38, 120, 24))
        o = pj.ORIGINS[self.origin]
        heroe.draw_hero(s, cx, fr.bottom - 26, self.face, self.look, self.origin, self.t, 3.0, o['weapon'], moving=False)
        F.blit(s, 'tiny', 'rueda: girar', fr.right - 8, fr.y + 6, DIM, 'tr')
        # ficha del origen
        rx, ry, rw = 890, 64, 360
        ui.panel(s, (rx, ry, rw, 564), 215)
        F.blit(s, 'med', self.name.strip() or 'Sinnombre', rx + 16, ry + 10, (250, 235, 200))
        F.blit(s, 'uib', o['name'], rx + 16, ry + 46, o['col2'] if sum(o['col2']) > 250 else (210, 200, 230))
        y2 = ry + 72
        from client import wrap
        for ln in wrap(o['desc'], F.f['small'], rw - 32):
            F.blit(s, 'small', ln, rx + 16, y2, TEXT)
            y2 += 18
        y2 += 8
        F.blit(s, 'ui', f"Nivel {pj.level_of(o['attrs'])}", rx + 16, y2, (255, 215, 140))
        y2 += 28
        for a in pj.ATTRS:
            v = o['attrs'][a]
            F.blit(s, 'small', pj.ATTR_NAMES[a], rx + 20, y2, TEXT)
            pygame.draw.rect(s, (30, 26, 30), (rx + 130, y2 + 4, 170, 10))
            pygame.draw.rect(s, ui._shade(o['col'], 1.4), (rx + 130, y2 + 4, int(170 * v / 20), 10))
            F.blit(s, 'small', str(v), rx + rw - 20, y2, (245, 238, 220), 'tr')
            y2 += 22
        y2 += 10
        F.blit(s, 'ui', 'Arma inicial', rx + 16, y2, (255, 215, 140))
        y2 += 24
        sc_ = pj.scaling(o['weapon'])
        F.blit(s, 'small', f"{o['weapon'].capitalize()}  ·  escala con " + ', '.join(f"{pj.ATTR_NAMES[a]} {g}" for a, g in sc_.items()),
               rx + 20, y2, TEXT)
        y2 += 30
        F.blit(s, 'ui', 'Recuerdo', rx + 16, y2, (255, 215, 140))
        y2 += 24
        F.blit(s, 'small', pj.MEMENTOS[self.memento][0], rx + 20, y2, TEXT)
        y2 += 30
        F.blit(s, 'ui', 'Voz', rx + 16, y2, (255, 215, 140))
        F.blit(s, 'small', heroe.VOICES[heroe.get(self.look, 'voice')], rx + 80, y2 + 2, TEXT)
        # botones de abajo
        _btn(s, F, (30, H - 70, 150, 42), 'Volver', hit, ('back',))
        _btn(s, F, (196, H - 70, 170, 42), 'Aleatorio  [R]', hit, ('random',))
        _btn(s, F, (W - 290, H - 70, 260, 42), 'Despertar  [Enter]', hit, ('ok',), sel=True)
        F.blit(s, 'tiny', '[Tab] / [Q] [E] pestañas   ↑↓ elegir   ←→ cambiar', W / 2 + 60, H - 22, DIM, 'tc')
        return hit


def creator(app):
    c = Creator(app)
    hit = []
    while True:
        dt, evs = app.frame()
        for ev in evs:
            a = c.event(ev, hit)
            if a is None:
                continue
            a = a if isinstance(a, tuple) else (a,)
            k = a[0]
            if k == 'back':
                return None
            if k == 'ok':
                app.sfx.play('grace', 0.7)
                return c.result()
            if k == 'random':
                c.look = heroe.random_look(random.Random())
                app.sfx.play('ui')
            elif k == 'tab':
                c.tab, c.sel = a[1], 0
                app.sfx.play('ui', 0.4)
            elif k == 'name':
                c.name_on = True
            elif k == 'pick':
                c.sel = a[1]
                c.change(c.rows()[a[1]], 0)
            elif k == 'row':
                c.sel = a[1]
            elif k == 'step':
                c.sel = a[1]
                c.change(c.rows()[a[1]], a[2])
            elif k == 'set':
                c.sel = a[1]
                c.look[c.rows()[a[1]][1]] = a[2]
                app.sfx.play('ui', 0.3)
        hit = c.draw(app.screen, dt)
        pygame.display.flip()
