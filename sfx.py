# -*- coding: utf-8 -*-
"""Efectos de sonido sintetizados en tiempo de carga (sin archivos externos)."""
import math
import random
import array
import time
import pygame

RATE = 22050


class Sfx:
    def __init__(self, volume=0.5):
        self.ok = False
        self.master = 1.0
        self.sounds = {}
        self.last = {}
        self.volume = volume
        try:
            pygame.mixer.pre_init(RATE, -16, 1, 512)
            pygame.mixer.init(RATE, -16, 1, 512)
            pygame.mixer.set_num_channels(24)
            init = pygame.mixer.get_init()
            self.rate, _, self.channels = init
            self.ok = True
        except Exception:
            return
        self.rnd = random.Random(7)
        self.build()

    def _make(self, dur, fn, vol=0.5):
        n = int(self.rate * dur)
        data = array.array('h')
        lp = 0.0
        for i in range(n):
            t = i / self.rate
            v = fn(t, i / n)
            v = max(-1.0, min(1.0, v)) * vol
            s = int(v * 32000)
            for _ in range(self.channels):
                data.append(s)
        snd = pygame.mixer.Sound(buffer=data.tobytes())
        snd.set_volume(self.volume)
        return snd

    def build(self):
        R = self.rnd
        noise = [R.uniform(-1, 1) for _ in range(self.rate)]
        nz = lambda t: noise[int(t * self.rate) % len(noise)]

        def lowpass_noise(cut):
            st = {'y': 0.0}

            def f(t):
                st['y'] += (nz(t) - st['y']) * cut
                return st['y']
            return f

        ln = lowpass_noise(0.25)
        self.sounds['swing'] = self._make(0.18, lambda t, p: ln(t) * math.sin(math.pi * p) * 1.6, 0.35)
        ln2 = lowpass_noise(0.5)
        self.sounds['hit'] = self._make(0.14, lambda t, p: (ln2(t) * 0.7 + math.sin(t * 2 * math.pi * 110) * 0.8) * (1 - p) ** 2, 0.55)
        self.sounds['crit'] = self._make(0.22, lambda t, p: (nz(t) * 0.4 * (1 - p) ** 3 + math.sin(t * 2 * math.pi * (1400 - 600 * p)) * 0.5) * (1 - p) ** 1.5, 0.45)
        self.sounds['hurt'] = self._make(0.25, lambda t, p: (math.sin(t * 2 * math.pi * (220 - 120 * p)) * 0.8 + nz(t) * 0.3) * (1 - p) ** 2, 0.5)
        ln3 = lowpass_noise(0.08)
        self.sounds['boom'] = self._make(0.7, lambda t, p: (ln3(t) * 2.2 + math.sin(t * 2 * math.pi * (60 - 30 * p)) * 0.8) * (1 - p) ** 2.2, 0.6)
        self.sounds['pickup'] = self._make(0.25, lambda t, p: math.sin(t * 2 * math.pi * (880 if p < 0.4 else 1320)) * (1 - p) * 0.8, 0.35)
        notes = [523, 659, 784, 1046]
        self.sounds['lvl'] = self._make(0.8, lambda t, p: sum(math.sin(t * 2 * math.pi * f) for f in notes[:1 + int(p * 4)]) * 0.3 * (1 - p) ** 0.7, 0.4)
        ln4 = lowpass_noise(0.15)
        self.sounds['roll'] = self._make(0.22, lambda t, p: ln4(t) * math.sin(math.pi * p) * 1.4, 0.3)
        self.sounds['magic'] = self._make(0.4, lambda t, p: math.sin(t * 2 * math.pi * (400 + 500 * p) + math.sin(t * 40) * 2) * (1 - p) * 0.7, 0.35)
        self.sounds['bolt'] = self._make(0.3, lambda t, p: (nz(t) if R.random() < 0.6 else 0) * (1 - p) ** 1.5 * 1.2, 0.4)
        ln5 = lowpass_noise(0.05)
        self.sounds['roar'] = self._make(1.1, lambda t, p: ((((t * (90 - 30 * p)) % 1) * 2 - 1) * 0.6 + ln5(t) * 2) * math.sin(math.pi * min(1, p * 3)) * (1 - p), 0.55)
        self.sounds['chest'] = self._make(0.5, lambda t, p: (math.sin(t * 2 * math.pi * 120) * 0.5 * (1 - p) ** 4 + math.sin(t * 2 * math.pi * 1568) * 0.4 * (p > 0.3) * (1 - p)), 0.4)
        self.sounds['ui'] = self._make(0.06, lambda t, p: math.sin(t * 2 * math.pi * 1200) * (1 - p), 0.25)
        self.sounds['arrow'] = self._make(0.12, lambda t, p: (math.sin(t * 2 * math.pi * (500 - 200 * p)) * 0.5 + nz(t) * 0.3) * (1 - p) ** 2, 0.3)
        self.sounds['death'] = self._make(0.5, lambda t, p: (math.sin(t * 2 * math.pi * (300 - 220 * p)) * 0.6 + nz(t) * 0.2) * (1 - p), 0.4)
        self.sounds['heal'] = self._make(0.5, lambda t, p: (math.sin(t * 2 * math.pi * 660) + math.sin(t * 2 * math.pi * 990)) * 0.35 * math.sin(math.pi * p), 0.35)
        self.sounds['bell'] = self._make(1.6, lambda t, p: (math.sin(t * 2 * math.pi * 220) + 0.5 * math.sin(t * 2 * math.pi * 440 * 1.01) + 0.3 * math.sin(t * 2 * math.pi * 660)) * (1 - p) ** 2 * 0.5, 0.5)

    def play(self, name, vol=1.0):
        if not self.ok:
            return
        s = self.sounds.get(name)
        if not s:
            return
        now = time.time()
        if now - self.last.get(name, 0) < 0.045:
            return
        self.last[name] = now
        ch = s.play()
        if ch:
            ch.set_volume(max(0.0, min(1.0, vol * self.master)))
