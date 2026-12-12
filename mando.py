# -*- coding: utf-8 -*-
"""Soporte de mando (paso 4 del plan, 2026-12-07). Mandos con el mapeo estándar de SDL (Xbox, PlayStation, Switch Pro...).

El mando se traduce a las mismas teclas que ya usa el juego, así todo lo que funciona con teclado (también los menús,
que se navegan con flechas e Intro) funciona con mando sin tocar cada pantalla. El movimiento y la puntería son
analógicos: el cliente los lee de `PAD.move` y `PAD.aim`.

En el juego (como en los Souls):
    RB ataque · RT ataque fuerte · LB habilidad Q · LT habilidad R
    A interactuar (E) · B voltereta · X frasco · Y arte [C]
    cruceta: ↑ cambiar hechizo (X) · ↓ consumible (4) · ← cambiar consumible (5) · → frasco azul (B)
    Start pausa · Back inventario · L3 montar · R3 mapa
    LT mantenido + LB: el Don divino (G, modo historia)
    stick izquierdo: andar · stick derecho: apuntar (si no, apuntas hacia donde andas)
En los menús:
    A aceptar (Intro) · B volver (Esc) · cruceta y stick izquierdo: moverse · Back pestaña (Tab) · LB/RB ←/→
    Y en el mapa: el Diario (las misiones); Y otra vez lo cierra
"""
import math
import time

import pygame

try:
    from pygame._sdl2 import controller as _C
except Exception:          # pygame sin SDL2 o sin el módulo de mandos
    _C = None

DEAD = 0.24          # zona muerta de los sticks
TRIG = 0.5           # gatillo pulsado a partir de aquí
REP0, REP = 0.34, 0.11

B = {}
if _C is not None:
    B = {'a': pygame.CONTROLLER_BUTTON_A, 'b': pygame.CONTROLLER_BUTTON_B, 'x': pygame.CONTROLLER_BUTTON_X,
         'y': pygame.CONTROLLER_BUTTON_Y, 'lb': pygame.CONTROLLER_BUTTON_LEFTSHOULDER,
         'rb': pygame.CONTROLLER_BUTTON_RIGHTSHOULDER, 'back': pygame.CONTROLLER_BUTTON_BACK,
         'start': pygame.CONTROLLER_BUTTON_START, 'ls': pygame.CONTROLLER_BUTTON_LEFTSTICK,
         'rs': pygame.CONTROLLER_BUTTON_RIGHTSTICK, 'up': pygame.CONTROLLER_BUTTON_DPAD_UP,
         'down': pygame.CONTROLLER_BUTTON_DPAD_DOWN, 'left': pygame.CONTROLLER_BUTTON_DPAD_LEFT,
         'right': pygame.CONTROLLER_BUTTON_DPAD_RIGHT}
NAME = {v: k for k, v in B.items()}

GAME = {'a': pygame.K_e, 'b': pygame.K_SPACE, 'x': pygame.K_f, 'y': pygame.K_c, 'lb': pygame.K_q, 'lt': pygame.K_r,
        'up': pygame.K_x, 'down': pygame.K_4, 'left': pygame.K_5, 'right': pygame.K_b,
        'start': pygame.K_ESCAPE, 'back': pygame.K_TAB, 'ls': pygame.K_v, 'rs': pygame.K_m}
MENU = {'a': pygame.K_RETURN, 'b': pygame.K_ESCAPE, 'start': pygame.K_ESCAPE, 'back': pygame.K_TAB,
        'up': pygame.K_UP, 'down': pygame.K_DOWN, 'left': pygame.K_LEFT, 'right': pygame.K_RIGHT,
        'lb': pygame.K_LEFT, 'rb': pygame.K_RIGHT, 'x': pygame.K_e, 'y': pygame.K_j}
REPEAT = {'up', 'down', 'left', 'right', 'lb', 'rb'}


def _key(t, k):
    return pygame.event.Event(t, key=k, mod=0, unicode='', scancode=0, window=None)


class Pad:
    def __init__(self):
        self.pads = {}
        self.ctx = None              # función que devuelve 'game' o 'menu' (la pone el cliente de la partida)
        self.used = False            # lo último que se ha tocado es el mando (si se mueve el ratón, deja de serlo)
        self.move = (0.0, 0.0)
        self.aim = None              # ángulo del stick derecho, o None
        self.lmb = self.rmb = False
        self.held = set()
        self.ax = {}
        self._down = {}              # botón -> (tecla que mandó, momento de la próxima repetición)
        self._trig = {'lt': False, 'rt': False}
        self._stick = None           # dirección del stick izquierdo en los menús
        self.ok = False

    def init(self):
        if _C is None:
            return
        try:
            _C.init()
            for i in range(_C.get_count()):
                self._open(i)
            self.ok = True
        except Exception:
            self.ok = False

    def _open(self, i):
        try:
            if _C.is_controller(i):
                c = _C.Controller(i)
                self.pads[c.as_joystick().get_instance_id()] = c
        except Exception:
            pass

    @property
    def connected(self):
        return bool(self.pads)

    def mode(self):
        try:
            return self.ctx() if self.ctx else 'menu'
        except Exception:
            return 'menu'

    # ------------------------------------------------------------ eventos
    def translate(self, evs):
        """Devuelve los eventos con los del mando convertidos en teclas (los del mando se quitan)."""
        if not self.ok:
            return evs
        out = []
        mode = self.mode()
        now = time.time()
        for ev in evs:
            t = ev.type
            if t == pygame.CONTROLLERDEVICEADDED:
                self._open(ev.device_index)
            elif t == pygame.CONTROLLERDEVICEREMOVED:
                self.pads.pop(ev.instance_id, None)
                self._reset()
            elif t in (pygame.CONTROLLERBUTTONDOWN, pygame.CONTROLLERBUTTONUP):
                self.used = True
                n = NAME.get(ev.button)
                if n:
                    out.extend(self._button(n, t == pygame.CONTROLLERBUTTONDOWN, mode, now))
            elif t == pygame.CONTROLLERAXISMOTION:
                self.used = True
                self.ax[ev.axis] = ev.value / 32767.0
                if ev.axis in (pygame.CONTROLLER_AXIS_TRIGGERLEFT, pygame.CONTROLLER_AXIS_TRIGGERRIGHT):
                    n = 'lt' if ev.axis == pygame.CONTROLLER_AXIS_TRIGGERLEFT else 'rt'
                    on = self.ax[ev.axis] > TRIG
                    if on != self._trig[n]:
                        self._trig[n] = on
                        out.extend(self._button(n, on, mode, now))
            elif t in (pygame.JOYBUTTONDOWN, pygame.JOYBUTTONUP, pygame.JOYAXISMOTION, pygame.JOYHATMOTION,
                       pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
                continue       # ya llegan como eventos de mando
            else:
                if t == pygame.MOUSEMOTION and (abs(ev.rel[0]) + abs(ev.rel[1])) > 2:
                    self.used = False
                elif t in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                    self.used = False
                out.append(ev)
        out.extend(self._sticks(mode, now))
        return out

    def _reset(self):
        self.move, self.aim = (0.0, 0.0), None
        self.lmb = self.rmb = False
        self.held.clear()
        self._down.clear()

    def _button(self, n, down, mode, now):
        evs = []
        if down:
            self.held.add(n)
            if mode == 'game' and n == 'rb' and 'lt' in self.held:
                evs.append(_key(pygame.KEYDOWN, pygame.K_y))     # LT mantenido + RB: el segundo Don
                self._down[n] = (pygame.K_y, 1e18)
                return evs
            if mode == 'game' and n in ('rb', 'rt'):
                if n == 'rb':
                    self.lmb = True
                else:
                    self.rmb = True
                self._down[n] = (None, 1e18)
                return evs
            k = (GAME if mode == 'game' else MENU).get(n)
            if mode == 'game' and n == 'lb' and 'lt' in self.held:
                k = pygame.K_g              # LT mantenido + LB: el Don divino
            if k is not None:
                evs.append(_key(pygame.KEYDOWN, k))
                self._down[n] = (k, now + REP0 if (mode == 'menu' and n in REPEAT) else 1e18)
        else:
            self.held.discard(n)
            if n == 'rb':
                self.lmb = False
            elif n == 'rt':
                self.rmb = False
            k = self._down.pop(n, (None, 0))[0]
            if k is not None:
                evs.append(_key(pygame.KEYUP, k))
        return evs

    def _sticks(self, mode, now):
        evs = []
        lx, ly = self.ax.get(pygame.CONTROLLER_AXIS_LEFTX, 0.0) if self.ok else 0.0, \
            self.ax.get(pygame.CONTROLLER_AXIS_LEFTY, 0.0) if self.ok else 0.0
        m = math.hypot(lx, ly)
        if m < DEAD:
            self.move = (0.0, 0.0)
        else:
            s = min(1.0, (m - DEAD) / (1 - DEAD)) / m
            self.move = (lx * s, ly * s)
        rx, ry = self.ax.get(pygame.CONTROLLER_AXIS_RIGHTX, 0.0), self.ax.get(pygame.CONTROLLER_AXIS_RIGHTY, 0.0)
        self.aim = math.atan2(ry, rx) if math.hypot(rx, ry) > DEAD + 0.1 else None
        # repeticiones de la cruceta en los menús
        for n, (k, nxt) in list(self._down.items()):
            if k is not None and now >= nxt:
                evs.append(_key(pygame.KEYDOWN, k))
                self._down[n] = (k, now + REP)
        # el stick izquierdo en los menús hace de flechas
        if mode == 'menu':
            d = None
            if m > 0.55:
                d = (pygame.K_RIGHT if lx > 0 else pygame.K_LEFT) if abs(lx) > abs(ly) else (pygame.K_DOWN if ly > 0 else pygame.K_UP)
            if d != (self._stick[0] if self._stick else None):
                self._stick = (d, now + REP0) if d else None
                if d:
                    evs.append(_key(pygame.KEYDOWN, d))
            elif d and now >= self._stick[1]:
                evs.append(_key(pygame.KEYDOWN, d))
                self._stick = (d, now + REP)
        else:
            self._stick = None
        return evs


PAD = Pad()
