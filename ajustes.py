# -*- coding: utf-8 -*-
"""Ajustes del jugador (se guardan en ~/.nocturna.json junto al nombre, la IP, etc.).

Cualquier módulo puede leerlos con `ajustes.get('clave')`. El menú de opciones (`OptionsMenu`)
se usa desde la pantalla de título y desde la pausa.
"""
import json
import os

import pygame

import ui

CFG = os.path.join(os.path.expanduser('~'), '.nocturna.json')

DEFAULTS = {
    'vol': 0.8,          # volumen de efectos 0..1
    'mus': 0.55,         # volumen de la música 0..1
    'amb': 0.7,          # volumen del ambiente (viento, lluvia...) 0..1
    'fullscreen': 0,
    'shake': 1.0,        # intensidad del temblor de pantalla 0..1
    'dmgnum': 1,         # números de daño
    'fx': 1,             # efectos de suelo (manchas, huellas, nubes): 0 bajo, 1 alto
    'fps': 0,            # mostrar FPS
}

_data = {}


def _load():
    global _data
    try:
        with open(CFG) as f:
            _data = json.load(f)
    except (OSError, ValueError):
        _data = {}


def get(k):
    if not _data:
        _load()
    return _data.get(k, DEFAULTS.get(k))


def set(k, v):
    if not _data:
        _load()
    _data[k] = v


def save():
    try:
        cur = {}
        try:
            with open(CFG) as f:
                cur = json.load(f)
        except (OSError, ValueError):
            pass
        cur.update({k: _data[k] for k in DEFAULTS if k in _data})
        with open(CFG, 'w') as f:
            json.dump(cur, f)
    except OSError:
        pass


def apply(sfx=None):
    """Aplica lo que afecta a sistemas externos (volumen, pantalla completa)."""
    if sfx is not None:
        sfx.fx_vol = get('vol')
        sfx.mus_vol = get('mus')
        sfx.amb_vol = get('amb')
    try:
        surf = pygame.display.get_surface()
        if surf is not None:
            full = bool(surf.get_flags() & pygame.FULLSCREEN)
            if full != bool(get('fullscreen')):
                pygame.display.toggle_fullscreen()
    except pygame.error:
        pass


class OptionsMenu:
    """Panel de opciones. `event(ev)` devuelve 'close' al salir; `draw(s, F, dt)` lo pinta."""

    W, H = 620, 570

    def __init__(self, sfx=None, screen_size=(1280, 720)):
        self.sfx = sfx
        sw, sh = screen_size
        self.x0, self.y0 = sw / 2 - self.W / 2, sh / 2 - self.H / 2
        x, y, w = self.x0 + 40, self.y0 + 84, self.W - 80
        self.items = [
            ui.Slider((x, y, w, 40), 'Volumen de efectos', get('vol')),
            ui.Slider((x, y + 50, w, 40), 'Volumen de la música', get('mus')),
            ui.Slider((x, y + 100, w, 40), 'Volumen del ambiente', get('amb')),
            ui.Toggle((x, y + 150, w, 40), 'Pantalla completa', int(get('fullscreen'))),
            ui.Slider((x, y + 200, w, 40), 'Temblor de pantalla', get('shake')),
            ui.Toggle((x, y + 250, w, 40), 'Números de daño', int(get('dmgnum'))),
            ui.Toggle((x, y + 300, w, 40), 'Efectos de suelo y nubes', int(get('fx')), ('Bajos', 'Altos')),
            ui.Toggle((x, y + 350, w, 40), 'Mostrar FPS', int(get('fps'))),
        ]
        self.keys = ['vol', 'mus', 'amb', 'fullscreen', 'shake', 'dmgnum', 'fx', 'fps']
        self.back = ui.Button((sw / 2 - 110, self.y0 + self.H - 70, 220, 42), 'Volver')
        self.nav = ui.MenuNav(len(self.items) + 1)
        self.t = 0.0

    def _commit(self, i):
        it = self.items[i]
        v = it.value
        if isinstance(it, ui.Toggle):
            v = int(v)
        set(self.keys[i], v)
        apply(self.sfx)
        if self.keys[i] == 'vol' and self.sfx:
            self.sfx.play('ui', 1.0)

    def close(self):
        save()
        return 'close'

    def event(self, ev):
        if ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE:
            return self.close()
        if self.back.hit(ev):
            return self.close()
        for i, it in enumerate(self.items):
            if it.handle(ev):
                self._commit(i)
        a = self.nav.handle(ev)
        s = self.nav.sel
        if a in ('left', 'right') and 0 <= s < len(self.items):
            self.items[s].nudge(-1 if a == 'left' else 1)
            self._commit(s)
        elif a == 'ok':
            if s == len(self.items):
                return self.close()
            if 0 <= s < len(self.items) and isinstance(self.items[s], ui.Toggle):
                self.items[s].nudge(1)
                self._commit(s)
        if ev.type == pygame.MOUSEMOTION:
            for i, it in enumerate(self.items):
                if it.rect.collidepoint(ev.pos):
                    self.nav.sel = i
            if self.back.rect.collidepoint(ev.pos):
                self.nav.sel = len(self.items)
        return None

    def draw(self, s, F, dt=1 / 60):
        self.t += dt
        ui.vignette_dim(s, 170)

        def content(surf):
            ui.panel(surf, (self.x0, self.y0, self.W, self.H), 245, title='Opciones', F=F)
            for i, it in enumerate(self.items):
                it.draw(surf, F, selected=self.nav.sel == i)
            F.blit(surf, 'tiny', '↑ ↓ elegir  ·  ← → cambiar  ·  Esc volver', self.x0 + self.W / 2, self.y0 + self.H - 22, ui.DIM, 'tc')
            self.back.draw(surf, F, selected=self.nav.sel == len(self.items), dt=dt)
        ui.open_anim(s, content, self.t)
