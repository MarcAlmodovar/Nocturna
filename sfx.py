# -*- coding: utf-8 -*-
"""Sonido del juego: efectos, música y ambientes, todo generado por código (sin archivos externos).

- Efectos: `play(nombre, vol)`. Muchos tienen 3 variantes para que no suenen siempre igual.
  Si se da posición (`x`, `y`) o hay un contexto (`at(x, y)`), el volumen baja con la distancia al
  oyente (`listener`) y se reparte entre izquierda y derecha.
- Música: `music('dia')`, con fundido entre temas. Ambiente: `ambient('bosque', 'lluvia')` (bioma + clima).
- Todo lo generado se guarda en ~/.local/share/nocturna/sonido/ para arrancar rápido la próxima vez.
  La música y los ambientes se generan la primera vez en un proceso aparte (tarda ~20 s) y empiezan a
  sonar cuando están listos.
"""
import array
import math
import os
import random
import time

import pygame

import sintesis as S
from sintesis import secs

RATE = 22050
VERSION = 4
MUS_CH = 2          # canales reservados: 2 música + 2 ambiente bioma + 2 ambiente clima
AMB_CH = 4


def cache_dir(rate):
    d = os.path.join(os.path.expanduser('~'), '.local', 'share', 'nocturna', 'sonido', f'v{VERSION}_{rate}')
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        pass
    return d


def _bg_render(d, rate, keys):
    """Proceso aparte: genera música y ambientes y los deja en la caché."""
    try:
        os.nice(10)
    except (OSError, AttributeError):
        pass
    import sintesis
    import musica
    sintesis.RATE = rate
    for k in keys:
        path = os.path.join(d, k + '.pcm')
        if os.path.exists(path):
            continue
        try:
            data = musica.render(k)
            tmp = path + '.tmp'
            with open(tmp, 'wb') as f:
                f.write(data.tobytes())
            os.replace(tmp, path)
        except Exception:
            pass


# ======================================================================= recetas de efectos
def _swing(r, v, f=900, q=1.4, dur=0.18, g=1.0):
    n = secs(dur)
    fm = [0.6 + 0.9 * math.sin(math.pi * i / (n / 64 + 1)) for i in range(n // 64 + 2)]
    x = S.bandpass(S.noise(n, 10 + v), f * r.uniform(0.9, 1.1), q, fm)
    env = [math.sin(math.pi * k / n) ** 1.5 for k in range(n)]
    return [a * b * 3 * g for a, b in zip(x, env)]


def _thud(r, v, f=110, dur=0.16, nz=0.6, cut=0.4):
    a = S.env_exp(S.osc_sweep(f * 1.8, f, dur, S.SINE, 2.0), 14.0, 0.001)
    b = S.env_exp(S.lowpass(S.noise(secs(dur), 20 + v), cut), 30.0, 0.001)
    return [p + q * nz for p, q in zip(a, b)]


def _metal(r, v, f=900, dur=0.5, g=1.0):
    parts = ((1.0, 1.0, 9), (2.41, 0.6, 12), (3.87, 0.4, 16), (5.3, 0.25, 22))
    f *= r.uniform(0.95, 1.05)
    out = None
    for m, a, d in parts:
        x = S.gain(S.env_exp(S.osc(f * m, dur, S.SINE), d, 0.001), a)
        out = x if out is None else [p + q for p, q in zip(out, x)]
    click = S.env_exp(S.highpass(S.noise(secs(dur), 30 + v), 0.3), 80.0, 0.0005)
    return [(p + q * 0.8) * g for p, q in zip(out, click)]


def _chime(fs, dur=0.6, dec=5.0, tbl=S.GLASS, stagger=0.0):
    out = [0.0] * secs(dur + stagger * len(fs))
    for i, f in enumerate(fs):
        S.mix_into(out, S.env_exp(S.osc(f, dur, tbl), dec, 0.002), secs(i * stagger))
    return out


def _step(r, v, cut=0.3, hp=0.0, dur=0.07, dec=45.0, tone=0.0):
    x = S.noise(secs(dur), 40 + v * 7)
    x = S.lowpass(x, cut * r.uniform(0.8, 1.2))
    if hp:
        x = S.highpass(x, hp)
    x = S.env_exp(x, dec, 0.003)
    if tone:
        x = [a + b for a, b in zip(x, S.env_exp(S.osc(tone * r.uniform(0.9, 1.1), dur), dec * 1.5, 0.002))]
    return x


def sfx_recipe(name, v, r):
    """Devuelve (floats, volumen) del efecto `name`, variante `v`."""
    p = [1.0, 0.92, 1.09][v % 3]
    if name == 'ui':
        return S.env_exp(S.osc(1250 * p, 0.06, S.GLASS), 50.0, 0.001), 0.25
    if name == 'ui_hover':
        return S.env_exp(S.osc(1900 * p, 0.03, S.SINE), 90.0, 0.001), 0.1
    if name == 'ui_open':
        return S.fade(_swing(r, v, 1500, 2.0, 0.22, 0.6) + [0.0] * 10, 0.01, 0.05), 0.25
    if name == 'ui_err':
        a = S.env_exp(S.osc(180, 0.09, S.SQUARE), 20.0)
        return S.lowpass(a + [0.0] * secs(0.03) + a, 0.3), 0.25
    if name == 'swing':
        return _swing(r, v, 900 * p, 1.4, 0.18), 0.32
    if name == 'swing_heavy':
        return [a + b * 0.5 for a, b in zip(_swing(r, v, 420 * p, 1.1, 0.32), S.env_exp(S.osc_sweep(90, 55, 0.32), 6.0, 0.05))], 0.4
    if name == 'swing_light':
        return _swing(r, v, 1800 * p, 2.2, 0.11), 0.26
    if name == 'hit':
        return _thud(r, v, 110 * p, 0.16), 0.5
    if name == 'hit_metal':
        return [a * 0.6 + b for a, b in zip(_thud(r, v, 140 * p, 0.3), _metal(r, v, 1100 * p, 0.3, 0.5))], 0.4
    if name == 'hit_bone':
        x = S.env_exp(S.bandpass(S.noise(secs(0.12), 50 + v), 1800 * p, 3.0), 35.0, 0.0005)
        return [a * 3 + b * 0.5 for a, b in zip(x, _thud(r, v, 200, 0.12))], 0.4
    if name == 'crit':
        a = _thud(r, v, 90 * p, 0.25, 0.8)
        b = S.env_exp(S.osc_sweep(1700 * p, 900, 0.25, S.GLASS), 9.0, 0.001)
        return [x + y * 0.5 for x, y in zip(a, b)], 0.45
    if name == 'hurt':
        a = S.env_exp(S.osc_sweep(260 * p, 120, 0.25, S.WARM), 8.0, 0.002)
        return [x + y * 0.7 for x, y in zip(a, _thud(r, v, 80, 0.25, 0.8, 0.2))], 0.45
    if name == 'block':
        return _metal(r, v, 700 * p, 0.45, 1.0), 0.35
    if name == 'parry':
        return [a + b for a, b in zip(_metal(r, v, 1500 * p, 0.7, 0.7), _chime([2200 * p, 3300 * p], 0.7, 4.0))], 0.35
    if name == 'break':
        crack = S.env_exp(S.highpass(S.noise(secs(0.5), 60 + v), 0.2), 12.0, 0.0005)
        boom = S.env_exp(S.osc_sweep(160, 45, 0.5), 5.0, 0.002)
        return [a * 0.8 + b for a, b in zip(crack, boom)], 0.5
    if name == 'crush':
        a = _thud(r, v, 70 * p, 0.45, 1.2, 0.25)
        b = _metal(r, v, 600, 0.45, 0.5)
        return [x + y for x, y in zip(a, b)], 0.55
    if name == 'roll':
        return S.fade(S.lowpass(_swing(r, v, 500 * p, 0.8, 0.24), 0.5), 0.01, 0.05), 0.3
    if name == 'arrow':
        tw = S.env_exp(S.osc(220 * p, 0.25, S.SAW), 14.0, 0.001)
        return [a * 0.4 + b for a, b in zip(S.lowpass(tw, 0.3), _swing(r, v, 2500, 3.0, 0.25, 0.6))], 0.3
    if name == 'cast':
        a = S.env_adsr(S.osc_vib(500 * p, 0.35, S.GLASS, 9.0, 0.03, v), 0.02, 0.1, 0.5, 0.2)
        return [x + y for x, y in zip(a, _swing(r, v, 2000, 2.0, 0.35, 0.4))], 0.28
    if name == 'magic':
        n = secs(0.45)
        ph = 0.0
        out = [0.0] * n
        for k in range(n):
            q = k / n
            ph += (400 + 600 * q) * p * S.WT / S.RATE * (1 + 0.15 * math.sin(k * 0.004))
            out[k] = S.GLASS[int(ph) & S.WM] * (1 - q) * min(1, q * 20)
        return [a + b * 0.3 for a, b in zip(out, _chime([1800 * p, 2700 * p], 0.45, 6.0))], 0.3
    if name == 'bolt':
        x = S.highpass(S.noise(secs(0.35), 70 + v), 0.25)
        gate = [1.0 if r.random() < 0.55 else 0.15 for _ in range(len(x) // 80 + 1)]
        return S.env_exp([a * gate[k // 80] for k, a in enumerate(x)], 9.0, 0.001), 0.4
    if name == 'thunder':
        crack = S.env_exp(S.highpass(S.noise(secs(1.8), 80 + v), 0.2), 6.0, 0.001)
        rumble = S.env_exp(S.lowpass(S.noise(secs(1.8), 81 + v), 0.012), 1.8, 0.05)
        return [a * 0.6 + b * 7 for a, b in zip(crack, rumble)], 0.6
    if name == 'boom':
        a = S.env_exp(S.lowpass(S.noise(secs(0.8), 90 + v), 0.05), 4.0, 0.002)
        b = S.env_exp(S.osc_sweep(80 * p, 35, 0.8), 4.5, 0.002)
        return [x * 4 + y for x, y in zip(a, b)], 0.6
    if name == 'fire':
        roar = S.env_adsr(S.lowpass(S.noise(secs(0.5), 100 + v), 0.12), 0.03, 0.1, 0.6, 0.3)
        out = [x * 2.5 for x in roar]
        for _ in range(10):
            S.mix_into(out, S.env_exp(S.noise(secs(0.006), r.randrange(999)), 300.0), r.randrange(len(out) - 200), 0.5)
        return out, 0.4
    if name == 'ice':
        crack = S.env_exp(S.bandpass(S.noise(secs(0.3), 110 + v), 3000 * p, 4.0), 18.0, 0.0005)
        return [a * 3 + b * 0.4 for a, b in zip(crack, _chime([2600 * p, 3900 * p, 5200 * p], 0.3, 10.0))], 0.35
    if name == 'poison':
        out = [0.0] * secs(0.4)
        for i in range(5):
            S.mix_into(out, S.fade(S.osc_sweep(300 + 80 * i, 800 + 100 * i, 0.06, S.SINE, 0.5), 0.003, 0.02), secs(i * 0.06 + r.uniform(0, 0.03)), 0.6)
        return S.lowpass(out, 0.4), 0.35
    if name == 'holy':
        return _chime([midi_f(76) * p, midi_f(83) * p, midi_f(88) * p], 1.0, 3.0, S.GLASS, 0.05), 0.3
    if name == 'blood':
        x = S.env_exp(S.lowpass(S.noise(secs(0.25), 120 + v), 0.08), 14.0, 0.003)
        return [a * 4 + b * 0.5 for a, b in zip(x, S.env_exp(S.osc_sweep(200, 70, 0.25), 12.0))], 0.4
    if name == 'shadow':
        n = secs(0.6)
        x = S.bandpass(S.noise(n, 130 + v), 500 * p, 3.0)
        return [a * 3 * (k / n) ** 2 * (1 - (k / n) ** 8) for k, a in enumerate(x)], 0.35
    if name == 'roar':
        n = secs(1.1)
        base = S.osc_vib(85 * p, 1.1, S.SAW, 11.0, 0.05, v)
        gr = S.lowpass(S.noise(n, 140 + v), 0.06)
        env = [math.sin(math.pi / 2 * min(1, k / n * 6)) * (1 - k / n) for k in range(n)]
        return S.lowpass([(a * 0.6 + b * 3) * e for a, b, e in zip(base, gr, env)], 0.25), 0.55
    if name == 'roar_big':
        n = secs(1.8)
        base = S.osc_vib(55 * p, 1.8, S.SAW, 7.0, 0.06, v)
        gr = S.lowpass(S.noise(n, 150 + v), 0.04)
        env = [math.sin(math.pi / 2 * min(1, k / n * 5)) * (1 - k / n) ** 0.7 for k in range(n)]
        return S.lowpass([(a * 0.7 + b * 4) * e for a, b, e in zip(base, gr, env)], 0.2), 0.65
    if name == 'screech':
        n = secs(0.45)
        x = S.osc_vib(900 * p, 0.45, S.SAW, 30.0, 0.04, v)
        return S.bandpass([a * math.sin(math.pi * k / n) for k, a in enumerate(x)], 1400, 2.0), 0.3
    if name == 'death':
        a = S.env_exp(S.osc_sweep(300 * p, 80, 0.45, S.WARM), 5.0, 0.003)
        return [x + y * 0.6 for x, y in zip(a, _thud(r, v, 70, 0.45, 0.6, 0.15))], 0.38
    if name == 'death_big':
        a = S.env_exp(S.osc_sweep(140 * p, 40, 1.0, S.SAW), 3.0, 0.003)
        return [x * 0.5 + y for x, y in zip(S.lowpass(a, 0.2), _thud(r, v, 50, 1.0, 1.5, 0.08))], 0.55
    if name == 'death_ghost':
        n = secs(0.8)
        x = S.osc_vib(700 * p, 0.8, S.SINE, 6.0, 0.08, v)
        sw = [a * (1 - k / n) * math.sin(math.pi / 2 * min(1, k / n * 8)) for k, a in enumerate(x)]
        return [a + b for a, b in zip(sw, S.gain(_swing(r, v, 1200, 2.0, 0.8), 0.3))], 0.3
    if name == 'death_bone':
        out = [0.0] * secs(0.5)
        for i in range(6):
            S.mix_into(out, S.env_exp(S.bandpass(S.noise(secs(0.05), 160 + i + v), r.uniform(1500, 2600), 3.0), 60.0),
                       secs(i * 0.06 + r.uniform(0, 0.03)), 2.5)
        return out, 0.35
    if name == 'pickup':
        return _chime([1320 * p, 1760 * p], 0.25, 9.0, S.GLASS, 0.06), 0.3
    if name == 'coin':
        return _chime([2093 * p, 2637 * p, 3136 * p], 0.3, 12.0, S.GLASS, 0.035), 0.22
    if name == 'lvl':
        return _chime([midi_f(72), midi_f(76), midi_f(79), midi_f(84)], 0.9, 2.5, S.WARM, 0.09), 0.38
    if name == 'heal':
        a = S.env_adsr(S.add(S.osc(660, 0.6, S.GLASS), S.osc(990, 0.6, S.SINE)), 0.15, 0.2, 0.6, 0.25)
        return [x * 0.5 for x in a], 0.33
    if name == 'chest':
        thump = _thud(r, v, 120, 0.25, 0.5)
        return S.add(thump, [0.0] * secs(0.12) + _chime([midi_f(79), midi_f(84), midi_f(88)], 0.6, 4.0, S.GLASS, 0.06)), 0.4
    if name == 'bell':
        return S.bell(220 * p, 2.0, 0.8, v), 0.5
    if name == 'grace':
        return S.choir([midi_f(64), midi_f(68), midi_f(71)], 2.0, 0.3, 1.2, v), 0.4
    if name == 'stone':
        n = secs(0.8)
        x = S.lowpass(S.noise(n, 170 + v), 0.05)
        am = [0.6 + 0.4 * math.sin(k * 0.012) * math.sin(k * 0.0031) for k in range(n)]
        return S.fade([a * b * 5 for a, b in zip(x, am)], 0.05, 0.2), 0.4
    if name == 'spike':
        return S.add(_metal(r, v, 1300 * p, 0.25, 0.6), _swing(r, v, 3000, 3.0, 0.12, 0.6)), 0.35
    if name == 'flame':
        return S.env_adsr(S.lowpass(S.noise(secs(0.7), 180 + v), 0.2), 0.05, 0.1, 0.8, 0.3), 0.4
    if name == 'splash':
        x = S.env_exp(S.bandpass(S.noise(secs(0.3), 190 + v), 1200 * p, 0.8), 10.0, 0.005)
        return [a * 2.5 for a in x], 0.3
    if name == 'portal':
        n = secs(1.2)
        a = S.osc_vib(220 * p, 1.2, S.CHOIR, 3.0, 0.08, v)
        b = S.osc_vib(331 * p, 1.2, S.GLASS, 5.0, 0.05, v + 1)
        return [(x + y * 0.5) * math.sin(math.pi * k / n) for k, (x, y) in enumerate(zip(a, b))], 0.35
    if name == 'meteor':
        n = secs(1.2)
        x = S.bandpass(S.noise(n, 200 + v), 600, 1.5, [2.5 - 2 * i / (n / 64 + 2) for i in range(n // 64 + 2)])
        return [a * 3 * (k / n) ** 1.5 for k, a in enumerate(x)], 0.45
    if name == 'whistle':
        return S.env_adsr(S.osc_sweep(1800, 2400, 0.35, S.SINE, 0.7), 0.02, 0.05, 0.8, 0.1), 0.25
    if name == 'step_grass':
        return _step(r, v, 0.25, 0.05, 0.08, 40.0), 0.16
    if name == 'step_stone':
        return _step(r, v, 0.5, 0.1, 0.05, 70.0, 180), 0.18
    if name == 'step_sand':
        return _step(r, v, 0.6, 0.2, 0.1, 30.0), 0.14
    if name == 'step_snow':
        return _step(r, v, 0.15, 0.0, 0.12, 22.0), 0.2
    if name == 'step_water':
        x = S.env_exp(S.bandpass(S.noise(secs(0.12), 210 + v), 900 * p, 1.2), 25.0, 0.005)
        return [a * 2 for a in x], 0.2
    if name == 'step_wood':
        return _step(r, v, 0.35, 0.05, 0.07, 50.0, 140), 0.2
    return None


def midi_f(m):
    return 440.0 * 2 ** ((m - 69) / 12)


SFX_VARIANTS = {
    'ui': 3, 'ui_hover': 1, 'ui_open': 1, 'ui_err': 1,
    'swing': 3, 'swing_heavy': 3, 'swing_light': 3, 'hit': 3, 'hit_metal': 3, 'hit_bone': 3, 'crit': 2, 'hurt': 3,
    'block': 2, 'parry': 2, 'break': 1, 'crush': 1, 'roll': 2, 'arrow': 3, 'cast': 3, 'magic': 3, 'bolt': 2, 'thunder': 2,
    'boom': 3, 'fire': 2, 'ice': 2, 'poison': 2, 'holy': 2, 'blood': 2, 'shadow': 2,
    'roar': 3, 'roar_big': 2, 'screech': 2, 'death': 3, 'death_big': 2, 'death_ghost': 2, 'death_bone': 2,
    'pickup': 2, 'coin': 2, 'lvl': 1, 'heal': 1, 'chest': 1, 'bell': 1, 'grace': 1, 'stone': 1, 'spike': 2, 'flame': 2,
    'splash': 2, 'portal': 1, 'meteor': 1, 'whistle': 1,
    'step_grass': 3, 'step_stone': 3, 'step_sand': 3, 'step_snow': 3, 'step_water': 3, 'step_wood': 3,
}
# sonido de impacto según el elemento
ELEM_SFX = {'fuego': 'fire', 'hielo': 'ice', 'rayo': 'bolt', 'veneno': 'poison', 'sagrado': 'holy', 'sangrado': 'blood',
            'sombra': 'shadow', 'cristal': 'ice'}


class Sfx:
    def __init__(self, volume=0.5):
        self.ok = False
        self.master = 1.0
        self.fx_vol = 0.8
        self.mus_vol = 0.6
        self.amb_vol = 0.7
        self.sounds = {}
        self.last = {}
        self.volume = 1.0
        self.listener = None
        self.ctx = None
        self.loops = {}
        self.music_key = None
        self.amb_keys = (None, None)
        self.layers = {}
        self.proc = None
        self.check_t = 0.0
        try:
            if pygame.mixer.get_init():
                pygame.mixer.quit()
            pygame.mixer.init(RATE, -16, 2, 512)
            pygame.mixer.set_num_channels(32)
            pygame.mixer.set_reserved(MUS_CH + AMB_CH)
            init = pygame.mixer.get_init()
            self.rate, _, self.channels = init
            self.ok = True
        except Exception:
            return
        S.RATE = self.rate
        self.dir = cache_dir(self.rate)
        self.rnd = random.Random()
        self.build()
        # capas de bucle: (canal A, canal B) para fundir
        self.layers = {
            'mus': [pygame.mixer.Channel(0), pygame.mixer.Channel(1)],
            'amb': [pygame.mixer.Channel(2), pygame.mixer.Channel(3)],
            'wx': [pygame.mixer.Channel(4), pygame.mixer.Channel(5)],
        }
        self.lstate = {k: {'key': None, 'cur': 0, 'g': [0.0, 0.0], 'want': None, 'vol': 1.0} for k in self.layers}
        self.start_bg()

    # ------------------------------------------------------------------ PCM y caché
    def _sound(self, pcm_bytes):
        mono = array.array('h')
        mono.frombytes(pcm_bytes)
        if self.channels == 1:
            return pygame.mixer.Sound(buffer=mono.tobytes())
        st = array.array('h', bytes(len(mono) * 2 * self.channels))
        for c in range(self.channels):
            st[c::self.channels] = mono
        return pygame.mixer.Sound(buffer=st.tobytes())

    def build(self):
        t0 = time.time()
        for name, nv in SFX_VARIANTS.items():
            lst = []
            for v in range(nv):
                path = os.path.join(self.dir, f'sfx_{name}_{v}.pcm')
                data = None
                try:
                    with open(path, 'rb') as f:
                        data = f.read()
                except OSError:
                    pass
                if not data:
                    res = sfx_recipe(name, v, random.Random(1000 + v * 17 + len(name)))
                    if res is None:
                        continue
                    x, vol = res
                    x = S.fade(x, 0.001, 0.01)
                    pcm = S.normalize(x, 0.95)
                    pcm = array.array('h', [int(max(-1.0, min(1.0, s * vol)) * 32000) for s in pcm])
                    data = pcm.tobytes()
                    try:
                        with open(path + '.tmp', 'wb') as f:
                            f.write(data)
                        os.replace(path + '.tmp', path)
                    except OSError:
                        pass
                snd = self._sound(data)
                snd.set_volume(self.volume)
                lst.append(snd)
            if lst:
                self.sounds[name] = lst
        self.build_time = time.time() - t0

    def start_bg(self):
        import musica
        missing = [k for k in musica.keys() if not os.path.exists(os.path.join(self.dir, k + '.pcm'))]
        if not missing or os.environ.get('NOCTURNA_SIN_MUSICA'):
            return
        try:
            import multiprocessing as mp
            self.proc = mp.get_context('spawn' if os.name == 'nt' else 'fork').Process(
                target=_bg_render, args=(self.dir, self.rate, missing), daemon=True)
            self.proc.start()
        except Exception:
            import threading
            self.proc = threading.Thread(target=_bg_render, args=(self.dir, self.rate, missing), daemon=True)
            self.proc.start()

    def loop_sound(self, key):
        if key in self.loops:
            return self.loops[key]
        path = os.path.join(self.dir, key + '.pcm')
        if not os.path.exists(path):
            return None
        try:
            with open(path, 'rb') as f:
                snd = self._sound(f.read())
        except (OSError, pygame.error):
            return None
        self.loops[key] = snd
        return snd

    # ------------------------------------------------------------------ efectos
    def at(self, x, y):
        """Contexto de posición para los `play` siguientes (lo usa el cliente al repartir eventos)."""
        self.ctx = (x, y)

    def play(self, name, vol=1.0, x=None, y=None):
        if not self.ok:
            return
        lst = self.sounds.get(name)
        if not lst:
            return
        now = time.time()
        if now - self.last.get(name, 0) < 0.04:
            return
        if x is None and self.ctx is not None:
            x, y = self.ctx
        lv = rv = 1.0
        if x is not None and self.listener is not None:
            dx, dy = x - self.listener[0], y - self.listener[1]
            d = math.hypot(dx, dy)
            att = max(0.0, 1 - d / 1500) ** 1.4
            if att < 0.03:
                return
            vol *= att
            pan = max(-1.0, min(1.0, dx / 650))
            lv, rv = 1 - max(0.0, pan) * 0.75, 1 + min(0.0, pan) * 0.75
        self.last[name] = now
        snd = lst[self.rnd.randrange(len(lst))]
        ch = snd.play()
        if ch:
            g = max(0.0, min(1.0, vol * self.fx_vol * self.master))
            ch.set_volume(g * lv, g * rv)

    def play_elem(self, elem, vol=1.0, x=None, y=None):
        k = ELEM_SFX.get(elem)
        if k:
            self.play(k, vol, x, y)

    # ------------------------------------------------------------------ música y ambientes
    def music(self, key, vol=1.0):
        """key: 'menu', 'bastion', 'dia', 'noche', 'jefe', 'final' o None para silencio."""
        self._want('mus', ('mus_' + key) if key else None, vol)

    def ambient(self, biome=None, weather=None, vol=1.0, wvol=1.0):
        self._want('amb', ('amb_' + biome) if biome else None, vol)
        self._want('wx', ('amb_' + weather) if weather else None, wvol)

    def _want(self, layer, key, vol):
        if not self.ok or layer not in self.lstate:
            return
        st = self.lstate[layer]
        st['want'] = key
        st['vol'] = vol

    def stop_all(self):
        for layer in self.lstate:
            self._want(layer, None, 1.0)

    def update(self, dt):
        """Llamar cada fotograma: fundidos y carga de lo que vaya terminando el proceso de fondo."""
        if not self.ok or not self.layers:
            return
        lvl = {'mus': self.mus_vol, 'amb': self.amb_vol, 'wx': self.amb_vol}
        for layer, st in self.lstate.items():
            chs = self.layers[layer]
            if st['want'] != st['key']:
                snd = self.loop_sound(st['want']) if st['want'] else None
                if snd is not None or st['want'] is None:
                    st['cur'] = 1 - st['cur']
                    st['key'] = st['want']
                    if snd is not None:
                        chs[st['cur']].play(snd, loops=-1)
                        st['g'][st['cur']] = 0.0
            speed = dt / (2.5 if layer == 'mus' else 1.6)
            for i in (0, 1):
                tgt = 1.0 if (i == st['cur'] and st['key']) else 0.0
                g = st['g'][i]
                g = min(tgt, g + speed) if g < tgt else max(tgt, g - speed)
                st['g'][i] = g
                if g <= 0.0 and chs[i].get_busy() and tgt == 0.0:
                    chs[i].stop()
                else:
                    chs[i].set_volume(max(0.0, min(1.0, g * st['vol'] * lvl[layer] * self.master)))

    def ready(self, key):
        return os.path.exists(os.path.join(self.dir, key + '.pcm'))
