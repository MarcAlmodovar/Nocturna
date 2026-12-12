# -*- coding: utf-8 -*-
"""Música y ambientes generados por código (bucles sin corte).

`render(clave)` devuelve un array('h') mono a `sintesis.RATE`. Lo llama `sfx.py` en un proceso
aparte la primera vez y lo guarda en caché; así el juego no se frena componiendo.

Temas: menu, bastion, dia, noche, jefe, final; de la historia: cuartel, espigal, aldren, pueblo, heraldo, santa.
Ambientes: viento, bosque, cienaga, desierto, nieve, volcan, cristal, necro, mar, lluvia, tormenta,
hoguera, cripta.
"""
import math
import random

import sintesis as S
from sintesis import midi, secs

CH = {'m': (0, 3, 7), 'M': (0, 4, 7), 'm7': (0, 3, 7, 10), 'sus': (0, 5, 7)}


def _tones(root, kind, octs=2):
    iv = CH[kind]
    return [root + o * 12 + i for o in range(octs) for i in iv] + [root + octs * 12]


def _finish(buf, L, wet=((0.31, 0.28), (0.47, 0.18))):
    x = S.fold_tail(buf, L)
    x = S.echo(x, wet, wrap=True)
    return S.to_pcm(x, 0.85)


# ================================================================== temas
def mus_bastion(seed=11, bpm=68, prog=((57, 'm'), (53, 'M'), (48, 'M'), (55, 'M')), choir_pad=False):
    """Tranquilo y cálido: acordes, arpa y alguna campana."""
    r = random.Random(seed)
    beat = 60 / bpm
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(4))
    pat = [0, 1, 2, 3, 4, 3, 2, 1, 0, 2, 3, 5, 4, 3, 2, 1]
    cache = {}
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        freqs = [midi(root + 12 + i) for i in CH[kind]]
        if choir_pad:
            seg = S.choir(freqs, clen + 1.6, 1.2, 1.6, seed + ci)
        else:
            seg = S.pad(freqs, clen + 1.6, S.WARM, 1.0, 1.6, 0.005, seed + ci)
        S.mix_into(buf, seg, secs(t0), 0.55)
        S.mix_into(buf, S.bass(midi(root - 12), clen * 0.55, S.WARM, 1.2), secs(t0), 0.5)
        S.mix_into(buf, S.bass(midi(root - 12), clen * 0.45, S.WARM, 1.6), secs(t0 + clen / 2), 0.35)
        tones = _tones(root + 12, kind)
        for j, pi in enumerate(pat):
            n = tones[pi % len(tones)]
            if n not in cache:
                cache[n] = S.pluck(midi(n), 1.8, 0.997, 0.55, n)
            jit = r.uniform(-0.008, 0.008)
            S.mix_into(buf, cache[n], secs(t0 + j * beat / 2 + jit), 0.26 + 0.06 * (j % 4 == 0))
        if r.random() < 0.8:
            n = tones[r.choice((3, 4, 5))] + 12
            S.mix_into(buf, S.bell(midi(n), 2.6, 0.7, ci), secs(t0 + beat * r.choice((2, 4, 6))), 0.12)
    return _finish(buf, L)


def mus_menu():
    return mus_bastion(seed=5, bpm=60, prog=((50, 'm'), (46, 'M'), (53, 'M'), (48, 'M')), choir_pad=True)


def mus_dia(seed=21):
    """Exploración: melodía pulsada, bajo y un pulso suave."""
    r = random.Random(seed)
    bpm = 88
    beat = 60 / bpm
    prog = ((50, 'm'), (48, 'M'), (55, 'M'), (50, 'm'))
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(4))
    scale = [62, 64, 65, 67, 69, 71, 72, 74, 76, 77]
    cache = {}
    idx = 4
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        S.mix_into(buf, S.pad([midi(root + 12 + i) for i in CH[kind]], clen + 1.2, S.SINE, 0.8, 1.2, 0.004, ci), secs(t0), 0.3)
        for b in (0, 2, 4, 6):
            S.mix_into(buf, S.bass(midi(root - 12 + (7 if b == 6 else 0)), beat * 1.6, S.WARM, 3.0), secs(t0 + b * beat), 0.42)
        for e in range(16):
            S.mix_into(buf, S.hat(0.05, e), secs(t0 + e * beat / 2), 0.05 if e % 2 else 0.08)
        t = 0.0
        while t < 8 - 1e-6:
            d = r.choice((0.5, 0.5, 1.0, 1.0, 1.5, 2.0))
            if r.random() < 0.18 and t > 0:
                t += d
                continue
            idx = max(0, min(len(scale) - 1, idx + r.choice((-2, -1, -1, 0, 1, 1, 2))))
            n = scale[idx]
            if t == 0:
                ch = [root + 24 + i for i in CH[kind]]
                n = min(ch, key=lambda c: abs(c - n))
            if n not in cache:
                cache[n] = S.pluck(midi(n), 1.3, 0.995, 0.75, n)
            S.mix_into(buf, cache[n], secs(t0 + t * beat), 0.3)
            t += d
    return _finish(buf, L, ((0.34, 0.22), (0.51, 0.12)))


def mus_noche(seed=31):
    """Noche: dron grave, latido y campanas lejanas."""
    r = random.Random(seed)
    bpm = 54
    beat = 60 / bpm
    prog = ((52, 'm'), (53, 'M'), (52, 'm'), (50, 'm'))
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(5))
    S.mix_into(buf, S.choir([midi(40), midi(47)], clen * len(prog) + 3.0, 2.0, 2.0, seed), 0, 0.3)
    k1, k2 = S.kick(0.4, 90, 38), S.kick(0.35, 80, 36)
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        S.mix_into(buf, S.pad([midi(root + i) for i in CH[kind]], clen + 1.8, S.SINE, 1.6, 1.8, 0.003, ci), secs(t0), 0.42)
        S.mix_into(buf, S.tom(midi(root - 24), 1.2), secs(t0), 0.22)
        for bar in range(2):
            tb = t0 + bar * beat * 4
            S.mix_into(buf, k1, secs(tb), 0.5)
            S.mix_into(buf, k2, secs(tb + 0.28), 0.36)
        for _ in range(2):
            if r.random() < 0.75:
                n = root + 24 + r.choice(CH[kind]) + r.choice((0, 12))
                S.mix_into(buf, S.bell(midi(n), 3.0, 0.6, n), secs(t0 + r.uniform(0.5, clen - 1)), 0.09)
    return _finish(buf, L, ((0.43, 0.32), (0.71, 0.2)))


def mus_jefe(seed=41):
    """Combate contra jefe: bajo en corcheas, tambores, golpes de acorde y coro."""
    r = random.Random(seed)
    bpm = 140
    beat = 60 / bpm
    prog = ((48, 'm'), (44, 'M'), (46, 'M'), (43, 'M'))
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(3))
    kk, sn = S.kick(0.3, 140, 45), S.snare(0.2)
    pat = [0, 0, 12, 0, 0, 12, 0, 7]
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        S.mix_into(buf, S.choir([midi(root + i) for i in CH[kind]], clen + 0.8, 0.5, 0.8, ci), secs(t0), 0.3)
        b_cache = {}
        for e in range(16):
            n = root - 12 + pat[e % 8]
            if n not in b_cache:
                b_cache[n] = S.lowpass(S.bass(midi(n), beat * 0.5, S.SAW, 7.0), 0.3)
            S.mix_into(buf, b_cache[n], secs(t0 + e * beat / 2), 0.55)
            S.mix_into(buf, S.hat(0.04, e), secs(t0 + e * beat / 2), 0.05 + 0.03 * (e % 2 == 0))
        for b in range(8):
            if b % 2 == 0:
                S.mix_into(buf, kk, secs(t0 + b * beat), 0.6)
            else:
                S.mix_into(buf, sn, secs(t0 + b * beat), 0.3)
        st = S.stab([midi(root + 12 + i) for i in CH[kind]], 0.28)
        for b in (1.5, 3.5, 5.5, 6.5):
            S.mix_into(buf, st, secs(t0 + b * beat), 0.32)
        for j, f in enumerate((140, 110, 85)):
            S.mix_into(buf, S.tom(f, 0.4), secs(t0 + 7 * beat + j * beat / 3), 0.35)
    return _finish(buf, L, ((0.21, 0.18),))


def mus_final(seed=51):
    """Jefe final: coro grande, timbales y campanas."""
    r = random.Random(seed)
    bpm = 92
    beat = 60 / bpm
    prog = ((50, 'm'), (46, 'M'), (43, 'm'), (45, 'M'))
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(4))
    motif = [0, 2, 1, 0, 4, 2]
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        voc = [midi(root + 12 + i) for i in CH[kind]] + [midi(root + 24)]
        S.mix_into(buf, S.choir(voc, clen + 1.2, 0.4, 1.2, ci), secs(t0), 0.55)
        S.mix_into(buf, S.lowpass(S.bass(midi(root - 12), clen, S.SAW, 0.6), 0.2), secs(t0), 0.35)
        tim = S.tom(midi(root - 24) * 2, 0.9)
        for b in (0, 2, 4, 6):
            S.mix_into(buf, tim, secs(t0 + b * beat), 0.55 if b % 4 == 0 else 0.4)
        if ci == len(prog) - 1:
            for e in range(8):
                S.mix_into(buf, tim, secs(t0 + 6 * beat + e * beat / 4), 0.15 + e * 0.04)
        tones = _tones(root + 24, kind)
        for j, m in enumerate(motif):
            n = tones[m % len(tones)]
            S.mix_into(buf, S.bell(midi(n), 2.0, 0.9, n + j), secs(t0 + j * beat * 1.25 + 0.01), 0.14)
    return _finish(buf, L, ((0.33, 0.3), (0.55, 0.2)))


# ================================================================== temas de la historia (prólogo y pueblos)
def _horn(f, dur, seed=0):
    """Una trompa apagada: diente de sierra con vibrato, filtrada y con ataque lento."""
    x = S.osc_vib(f, dur, S.SAW, 4.8, 0.004, seed)
    x = S.lowpass(S.lowpass(x, 0.12), 0.18)
    return S.env_adsr(x, 0.12, 0.2, 0.75, 0.35)


def mus_heraldo(seed=91):
    """La cinemática de Sir Gaspar: el motivo de la Guardia Gris (el del cuartel, las cuatro notas que bajan) muy
    despacio, roto por la trompa; una campana grave que dobla, un bordón y un coro que va subiendo. Gaspar es tu
    comandante: suena a la Guardia, pero a funeral."""
    r = random.Random(seed)
    bpm = 54
    beat = 60 / bpm
    prog = ((50, 'm'), (46, 'M'), (43, 'm'), (45, 'M'))
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(5))
    motif = [(0, 7, 2.0), (2, 5, 1.0), (3, 3, 1.5), (4.5, 2, 1.0), (5.5, 0, 2.5)]
    toll = S.bell(midi(38), 5.0, 0.7, 3)
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        S.mix_into(buf, S.lowpass(S.bass(midi(root - 12), clen + 0.6, S.SAW, 0.5), 0.14), secs(t0), 0.34)
        S.mix_into(buf, S.choir([midi(root + 12 + i) for i in CH[kind]], clen + 1.4, 0.6, 1.6, ci), secs(t0),
                   0.16 + 0.08 * ci)
        S.mix_into(buf, toll, secs(t0), 0.3)
        S.mix_into(buf, toll, secs(t0 + 4 * beat), 0.18)
        if ci != 2:
            for (tt, iv, d) in motif:
                S.mix_into(buf, _horn(midi(root + 12 + iv), d * beat + 0.4, ci), secs(t0 + tt * beat), 0.26)
        tim = S.tom(midi(root - 24) * 2, 1.1)
        for b in (0, 6, 7):
            S.mix_into(buf, tim, secs(t0 + b * beat + r.uniform(-0.01, 0.01)), 0.3 if b == 0 else 0.18)
    return _finish(buf, L, ((0.37, 0.3), (0.61, 0.2)))


def _organ(freqs, dur, seed=0):
    """El órgano de la Catedral: tubos (cuadrada suave con su octava) que entran despacio, sin vibrato."""
    fs = list(freqs) + [f * 2 for f in freqs[:2]]
    x = S.pad(fs, dur, S.SQUARE, 0.5, 1.4, 0.0015, seed)
    return S.lowpass(S.lowpass(x, 0.16), 0.22)


def mus_santa(seed=113):
    """La cinemática de la Madre Ilse: el órgano de la Catedral, muy bajo y lento, y encima la nana que les canta a los
    niños para que se duerman, cantada por niños, en tres por cuatro; una campanilla de altar y un bordón. Suena dulce y
    está mal: la última frase no vuelve a casa (se queda en el acorde de La, sin resolver)."""
    bpm = 66
    beat = 60 / bpm
    prog = ((50, 'm'), (46, 'M'), (43, 'm'), (45, 'M'), (50, 'm'), (46, 'M'), (45, 'sus'), (45, 'M'))
    clen = beat * 6                     # dos compases de tres por acorde
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(5))
    # la nana (en re menor): (pulso dentro del acorde, nota, pulsos)
    nana = [[(0, 69, 2), (2, 70, 1), (3, 69, 2), (5, 65, 1)], [(0, 65, 3), (3, 62, 3)],
            [(0, 67, 1), (1, 69, 1), (2, 70, 1), (3, 69, 2), (5, 67, 1)], [(0, 64, 3), (3, 61, 3)],
            [(0, 69, 2), (2, 70, 1), (3, 69, 2), (5, 65, 1)], [(0, 65, 1), (1, 67, 1), (2, 65, 1), (3, 62, 3)],
            [(0, 64, 2), (2, 62, 1), (3, 64, 3)], [(0, 61, 6)]]
    tink = S.bell(midi(86), 2.2, 0.5, 4)
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        S.mix_into(buf, _organ([midi(root - 12)] + [midi(root + i) for i in CH[kind]], clen + 1.2, ci), secs(t0), 0.42)
        S.mix_into(buf, S.lowpass(S.bass(midi(38), clen + 0.4, S.WARM, 0.4), 0.1), secs(t0), 0.26)      # el bordón
        for (tt, n, d) in nana[ci]:
            S.mix_into(buf, S.choir([midi(n + 12)], d * beat + 0.35, 0.12, 0.45, ci * 7 + int(tt)), secs(t0 + tt * beat),
                       0.3)
        if ci % 2 == 1:
            S.mix_into(buf, tink, secs(t0 + 3 * beat), 0.16)
    return _finish(buf, L, ((0.43, 0.34), (0.71, 0.24)))


def mus_cuartel(seed=61):
    """El cuartel de la Guardia Gris (prólogo): marcha lenta de caja, bajo firme y una trompa que no sonríe.
    Es el sitio donde te criaste y también el que te va a traicionar: suena ordenado, frío y un poco triste."""
    r = random.Random(seed)
    bpm = 84
    beat = 60 / bpm
    prog = ((50, 'm'), (46, 'M'), (48, 'M'), (45, 'M'))
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(4))
    sn, sg = S.snare(0.2, 7), S.snare(0.12, 9)
    k = S.kick(0.42, 110, 40)
    # el motivo de la Guardia: cuatro notas que bajan, siempre las mismas (como una orden)
    motif = [(0, 7, 1.5), (1.5, 5, 0.5), (2, 3, 1.0), (3, 2, 1.0), (4, 0, 3.0)]
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        S.mix_into(buf, S.pad([midi(root + i) for i in CH[kind]], clen + 1.4, S.WARM, 0.6, 1.4, 0.004, ci), secs(t0), 0.34)
        for b in range(8):
            S.mix_into(buf, S.bass(midi(root - 12), beat * 0.9, S.WARM, 3.5), secs(t0 + b * beat), 0.36 if b % 2 == 0 else 0.22)
        for bar in range(2):
            tb = t0 + bar * beat * 4
            S.mix_into(buf, k, secs(tb), 0.42)
            S.mix_into(buf, k, secs(tb + 2 * beat), 0.3)
            # caja de marcha: tan, tan, ta-ra-ran
            for tt, g in ((1, 0.34), (3, 0.34), (3.5, 0.18), (3.75, 0.22)):
                S.mix_into(buf, sn if g > 0.3 else sg, secs(tb + tt * beat), g)
        if ci % 2 == 0:
            base = root + 12
            for (tt, iv, d) in motif:
                S.mix_into(buf, _horn(midi(base + iv), d * beat + 0.3, ci), secs(t0 + tt * beat), 0.3)
        elif r.random() < 0.7:
            S.mix_into(buf, S.bell(midi(root + 24 + CH[kind][2]), 2.4, 0.5, ci), secs(t0 + 4 * beat), 0.08)
    return _finish(buf, L, ((0.29, 0.26), (0.43, 0.16)))


def mus_espigal(seed=71):
    """La noche de Espigal (prólogo: la orden, las casas, la traición, la plaza, la huida): un dron que no se resuelve,
    un latido que se acelera, cuerdas en trémolo y la campana del pueblo tocando a rebato, desafinada."""
    r = random.Random(seed)
    bpm = 108
    beat = 60 / bpm
    prog = ((52, 'm'), (53, 'M'), (52, 'm'), (51, 'M'))
    clen = beat * 8
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(5))
    S.mix_into(buf, S.choir([midi(40), midi(46)], clen * len(prog) + 3.0, 2.5, 2.5, seed), 0, 0.32)   # tritono
    k1, k2 = S.kick(0.32, 100, 38), S.kick(0.28, 90, 36)
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        # trémolo: el acorde repetido en semicorcheas, cada vez más fuerte
        st = S.lowpass(S.stab([midi(root + i) for i in CH[kind]], beat / 4 * 0.9, S.SAW), 0.25)
        for e in range(32):
            S.mix_into(buf, st, secs(t0 + e * beat / 4), 0.06 + 0.05 * (e / 32))
        # latido
        for b in range(0, 8, 2):
            S.mix_into(buf, k1, secs(t0 + b * beat), 0.5)
            S.mix_into(buf, k2, secs(t0 + b * beat + 0.24), 0.36)
        S.mix_into(buf, S.tom(midi(root - 24), 1.0), secs(t0 + 7 * beat), 0.3)
        # la campana a rebato: tres golpes, un semitono por debajo de donde debería
        for j in range(3):
            S.mix_into(buf, S.bell(midi(root + 23), 2.2, 0.8, ci * 3 + j), secs(t0 + beat * (1 + j * 0.75)), 0.1)
        if r.random() < 0.6:
            S.mix_into(buf, S.bell(midi(root + 30), 3.0, 0.5, ci + 40), secs(t0 + 5.5 * beat), 0.06)
    return _finish(buf, L, ((0.37, 0.3), (0.61, 0.2)))


def mus_aldren(seed=81):
    """La hoguera del caballero sin blasón (prólogo, después del torrente): una guitarra sola, despacio, y un acorde
    largo debajo. Es la primera vez en toda la noche que alguien no te quiere matar."""
    r = random.Random(seed)
    bpm = 62
    beat = 60 / bpm
    prog = ((50, 'm'), (53, 'M'), (46, 'M'), (45, 'sus'), (50, 'm'), (53, 'M'), (55, 'm'), (45, 'M'))
    clen = beat * 4
    L = secs(clen * len(prog))
    buf = [0.0] * (L + secs(4))
    pat = [0, 2, 4, 3, 5, 3, 4, 2]
    cache = {}
    for ci, (root, kind) in enumerate(prog):
        t0 = ci * clen
        S.mix_into(buf, S.pad([midi(root + i) for i in CH[kind]], clen + 1.8, S.SINE, 1.4, 1.8, 0.003, ci), secs(t0), 0.22)
        S.mix_into(buf, S.bass(midi(root - 12), clen * 0.8, S.WARM, 1.0), secs(t0), 0.3)
        tones = _tones(root, kind)
        for j, pi in enumerate(pat):
            n = tones[pi % len(tones)] + 12
            if n not in cache:
                cache[n] = S.pluck(midi(n), 2.2, 0.998, 0.45, n)
            S.mix_into(buf, cache[n], secs(t0 + j * beat / 2 + r.uniform(-0.012, 0.012)), 0.3 - 0.04 * (j % 2))
    return _finish(buf, L, ((0.41, 0.26), (0.67, 0.14)))


def mus_pueblo():
    """Los pueblos y ciudades de la historia (Brezal, el Puerto...): arpa y acordes cálidos, en mayor, más lenta que el
    Bastión de la Expedición: aquí la gente vive, no solo se esconde."""
    return mus_bastion(seed=17, bpm=74, prog=((55, 'M'), (52, 'm'), (48, 'M'), (50, 'M')))


# ================================================================== ambientes
AMB_LEN = 10.0


def _lfo(n, periods, amp, base=1.0, seed=0):
    """Multiplicadores cada 64 muestras; periodos en vueltas por bucle (enteros -> sin corte)."""
    r = random.Random(seed)
    m = n // 64 + 2
    ph = [r.random() * S.TAU for _ in periods]
    return [base + amp * sum(math.sin(S.TAU * p * i / (m - 2) + q) for p, q in zip(periods, ph)) / len(periods) for i in range(m)]


def _wind(n, f=500, q=1.4, depth=0.45, gust=(1, 3), seed=1, g=1.0):
    nz = S.noise(n, seed)
    fm = _lfo(n, gust, depth, 1.0, seed)
    x = S.bandpass(nz, f, q, fm)
    am = _lfo(n, (1, 2), 0.35, 0.75, seed + 5)
    return [v * am[k >> 6] * g for k, v in enumerate(x)]


def _events(buf, n_ev, make, seed, gmin=0.4, gmax=1.0):
    r = random.Random(seed)
    for i in range(n_ev):
        S.mix_into(buf, make(r, i), r.randrange(len(buf)), r.uniform(gmin, gmax), wrap=True)


def _amb(builder, seed=0):
    L = secs(AMB_LEN)
    n = L + secs(0.6)
    x = builder(n, seed)
    x = S.loop_seam(x, L, 0.5)
    return S.to_pcm(x, 0.8)


def chirp(r, i):
    f = r.uniform(2400, 3800)
    seg = []
    for _ in range(r.randint(2, 4)):
        s = S.osc_sweep(f * 0.8, f * r.uniform(1.05, 1.3), r.uniform(0.05, 0.09), S.SINE, 0.6)
        seg += S.fade(s, 0.005, 0.02) + [0.0] * secs(r.uniform(0.03, 0.08))
    return seg


def croak(r, i):
    d = r.uniform(0.18, 0.32)
    x = S.osc(r.uniform(140, 220), d, S.SQUARE)
    am = [0.5 + 0.5 * math.sin(S.TAU * 28 * k / S.RATE) for k in range(len(x))]
    return S.fade(S.lowpass([a * b for a, b in zip(x, am)], 0.15), 0.01, 0.05)


def bubble(r, i):
    return S.fade(S.osc_sweep(r.uniform(250, 400), r.uniform(700, 1100), 0.06, S.SINE, 0.5), 0.002, 0.02)


def click(r, i):
    return S.env_exp(S.noise(secs(0.004), i), 300.0)


def drip(r, i):
    f = r.uniform(900, 1500)
    return S.env_exp(S.osc_sweep(f * 1.4, f, 0.08, S.SINE, 2.0), 30.0)


def chime(r, i):
    return S.bell(r.uniform(1800, 3600), 1.6, 0.4, i)


def amb_viento(n, seed):
    return _wind(n, 420, 1.3, 0.5, (1, 3), seed + 1)


def amb_bosque(n, seed):
    x = _wind(n, 650, 0.9, 0.35, (1, 2), seed + 2, 3.0)
    _events(x, 7, chirp, seed + 3, 0.12, 0.3)
    return x


def amb_cienaga(n, seed):
    x = S.lowpass(S.noise(n, seed + 4), 0.03)
    x = [v * 3 for v in x]
    _events(x, 9, croak, seed + 5, 0.4, 0.9)
    _events(x, 14, bubble, seed + 6, 0.15, 0.4)
    return x


def amb_desierto(n, seed):
    return [a + b for a, b in zip(_wind(n, 1400, 2.5, 0.6, (1, 2, 5), seed + 7, 0.7), _wind(n, 300, 1.2, 0.3, (1,), seed + 8, 0.6))]


def amb_nieve(n, seed):
    a = _wind(n, 700, 6.0, 0.6, (1, 3), seed + 9, 1.0)
    b = _wind(n, 300, 1.0, 0.4, (2,), seed + 10, 0.7)
    return [p + q for p, q in zip(a, b)]


def amb_volcan(n, seed):
    x = S.lowpass(S.noise(n, seed + 11), 0.012)
    am = _lfo(n, (1, 2, 3), 0.4, 1.0, seed)
    x = [v * 6 * am[k >> 6] for k, v in enumerate(x)]
    _events(x, 160, click, seed + 12, 0.1, 0.5)
    _events(x, 10, bubble, seed + 13, 0.2, 0.5)
    return x


def amb_cristal(n, seed):
    x = _wind(n, 900, 2.0, 0.3, (1,), seed + 14, 0.25)
    _events(x, 9, chime, seed + 15, 0.05, 0.14)
    return x


def amb_necro(n, seed):
    x = _wind(n, 260, 1.5, 0.4, (1, 2), seed + 16, 0.8)
    w = _wind(n, 1700, 7.0, 0.2, (3,), seed + 17, 0.18)
    x = [a + b for a, b in zip(x, w)]
    S.mix_into(x, S.bell(110, 4.0, 0.5, 1), secs(2.0), 0.12, True)
    return x


def amb_mar(n, seed):
    nz = S.lowpass(S.noise(n, seed + 18), 0.08)
    sw = _lfo(n, (2, 3), 0.9, 0.9, seed + 19)
    return [v * 3 * max(0.3, sw[k >> 6]) ** 1.5 for k, v in enumerate(nz)]


def amb_lluvia(n, seed):
    x = S.highpass(S.noise(n, seed + 20), 0.25)
    x = S.lowpass(x, 0.45)
    x = [v * 0.9 for v in x]
    _events(x, 260, click, seed + 21, 0.1, 0.6)
    return x


def amb_tormenta(n, seed):
    x = amb_lluvia(n, seed + 1)
    r = S.lowpass(S.noise(n, seed + 22), 0.01)
    am = _lfo(n, (1, 2), 0.7, 0.8, seed + 23)
    return [a * 1.3 + b * 8 * max(0.0, am[k >> 6]) for k, (a, b) in enumerate(zip(x, r))]


def amb_hoguera(n, seed):
    x = [v * 2 for v in S.lowpass(S.noise(n, seed + 24), 0.02)]
    _events(x, 90, click, seed + 25, 0.15, 0.7)
    return [a + b for a, b in zip(x, _wind(n, 350, 1.0, 0.2, (1,), seed + 26, 0.2))]


def amb_cripta(n, seed):
    x = S.osc(55, n / S.RATE, S.WARM)
    x = [v * 0.12 for v in x]
    x = [a + b for a, b in zip(x, _wind(n, 200, 1.2, 0.3, (1,), seed + 27, 0.4))]
    _events(x, 6, drip, seed + 28, 0.2, 0.5)
    return S.echo(x, ((0.19, 0.3),))


MUSIC = {'menu': mus_menu, 'bastion': mus_bastion, 'dia': mus_dia, 'noche': mus_noche, 'jefe': mus_jefe, 'final': mus_final,
         'cuartel': mus_cuartel, 'espigal': mus_espigal, 'aldren': mus_aldren, 'pueblo': mus_pueblo,
         'heraldo': mus_heraldo, 'santa': mus_santa}
AMBIENT = {'viento': amb_viento, 'bosque': amb_bosque, 'cienaga': amb_cienaga, 'desierto': amb_desierto, 'nieve': amb_nieve,
           'volcan': amb_volcan, 'cristal': amb_cristal, 'necro': amb_necro, 'mar': amb_mar, 'lluvia': amb_lluvia,
           'tormenta': amb_tormenta, 'hoguera': amb_hoguera, 'cripta': amb_cripta}


def keys():
    """Orden de generación: primero lo que suena antes (menú, Bastión) y lo más corto."""
    return (['mus_menu', 'mus_bastion', 'amb_hoguera', 'amb_viento', 'mus_dia'] +
            ['amb_' + k for k in AMBIENT if k not in ('hoguera', 'viento')] + ['mus_noche', 'mus_jefe', 'mus_final'] +
            ['mus_cuartel', 'mus_espigal', 'mus_aldren', 'mus_pueblo', 'mus_heraldo', 'mus_santa'])


def render(key):
    kind, name = key.split('_', 1)
    if kind == 'mus':
        return MUSIC[name]()
    return _amb(AMBIENT[name], sum(map(ord, name)))
