# -*- coding: utf-8 -*-
"""Piezas básicas para generar sonido por código (sin archivos ni numpy).

Todo trabaja con listas de floats mono (-1..1) a la frecuencia `RATE`, que fija quien lo usa
(`sfx.py` la pone igual que el mezclador). Las funciones están pensadas para ser rápidas en
Python puro: tablas de onda en vez de muchos `math.sin`, y bucles simples.
"""
import math
import random
import array

RATE = 22050
TAU = math.tau
WT = 2048            # tamaño de las tablas de onda
WM = WT - 1


def _table(harm):
    """Tabla de onda con los armónicos dados [(n, amplitud)], normalizada."""
    t = [sum(a * math.sin(TAU * n * i / WT) for n, a in harm) for i in range(WT)]
    m = max(abs(v) for v in t) or 1.0
    return [v / m for v in t]


SINE = _table([(1, 1.0)])
WARM = _table([(1, 1.0), (2, 0.45), (3, 0.22), (4, 0.08)])
SAW = _table([(n, 1.0 / n) for n in range(1, 12)])
SQUARE = _table([(n, 1.0 / n) for n in range(1, 12, 2)])
CHOIR = _table([(1, 0.6), (2, 0.5), (3, 0.9), (4, 0.7), (5, 0.35), (6, 0.15), (8, 0.08)])
GLASS = _table([(1, 1.0), (3, 0.3), (5, 0.12), (7, 0.05)])

_NOISE = None


def noise(n, seed=1):
    """Ruido blanco reproducible."""
    r = random.Random(seed)
    u = r.uniform
    return [u(-1.0, 1.0) for _ in range(n)]


def secs(t):
    return int(RATE * t)


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


# ------------------------------------------------------------------ osciladores
def osc(f, dur, table=SINE, phase=0.0):
    n = secs(dur)
    st = f * WT / RATE
    p = phase * WT
    return [table[int(p + k * st) & WM] for k in range(n)]


def osc_sweep(f0, f1, dur, table=SINE, curve=1.0):
    """Oscilador cuya frecuencia va de f0 a f1 (curve>1: cae rápido al principio)."""
    n = secs(dur)
    out = [0.0] * n
    ph = 0.0
    k0 = WT / RATE
    for k in range(n):
        p = k / n
        f = f1 + (f0 - f1) * (1 - p) ** curve
        ph += f * k0
        out[k] = table[int(ph) & WM]
    return out


def osc_vib(f, dur, table=SINE, rate=5.0, depth=0.006, seed=0):
    """Oscilador con vibrato suave (voces, coros, cuerdas)."""
    n = secs(dur)
    out = [0.0] * n
    ph = random.Random(seed).random() * WT
    k0 = f * WT / RATE
    w = TAU * rate / RATE
    for k in range(n):
        ph += k0 * (1 + depth * math.sin(w * k))
        out[k] = table[int(ph) & WM]
    return out


# ------------------------------------------------------------------ envolventes y mezcla
def env_adsr(x, a=0.01, d=0.1, s=0.7, r=0.2):
    n = len(x)
    na, nd, nr = max(1, secs(a)), max(1, secs(d)), max(1, secs(r))
    ns = max(0, n - na - nd - nr)
    out = [0.0] * n
    k = 0
    for i in range(min(na, n)):
        out[k] = x[k] * (i / na)
        k += 1
    for i in range(nd):
        if k >= n:
            break
        out[k] = x[k] * (1 - (1 - s) * i / nd)
        k += 1
    for i in range(ns):
        if k >= n:
            break
        out[k] = x[k] * s
        k += 1
    rem = n - k
    for i in range(rem):
        out[k] = x[k] * s * (1 - i / max(1, rem))
        k += 1
    return out


def env_exp(x, decay=6.0, attack=0.003):
    """Ataque corto y caída exponencial (decay: veces por segundo)."""
    n = len(x)
    na = max(1, secs(attack))
    c = math.exp(-decay / RATE)
    out = [0.0] * n
    g = 1.0
    for k in range(n):
        out[k] = x[k] * g * (k / na if k < na else 1.0)
        g *= c
    return out


def fade(x, fin=0.005, fout=0.02):
    n = len(x)
    a, b = max(1, secs(fin)), max(1, secs(fout))
    out = list(x)
    for k in range(min(a, n)):
        out[k] *= k / a
    for k in range(min(b, n)):
        out[n - 1 - k] *= k / b
    return out


def gain(x, g):
    return [v * g for v in x]


def add(*xs):
    n = max(len(x) for x in xs)
    out = [0.0] * n
    for x in xs:
        out[:len(x)] = [a + b for a, b in zip(out, x)]
    return out


def mix_into(buf, seg, off, g=1.0, wrap=False):
    """Suma `seg` dentro de `buf` desde `off`. Con wrap, lo que sobra vuelve al principio (bucles)."""
    L = len(buf)
    if off >= L:
        if not wrap:
            return
        off %= L
    n = min(len(seg), L - off)
    if n > 0:
        if g == 1.0:
            buf[off:off + n] = [a + b for a, b in zip(buf[off:off + n], seg)]
        else:
            buf[off:off + n] = [a + b * g for a, b in zip(buf[off:off + n], seg)]
    if wrap and len(seg) > n:
        mix_into(buf, seg[n:], 0, g, True)


# ------------------------------------------------------------------ filtros
def lowpass(x, cut):
    """Paso bajo de un polo. cut: 0..1 (más alto = más agudos)."""
    y = 0.0
    out = [0.0] * len(x)
    for k, v in enumerate(x):
        y += (v - y) * cut
        out[k] = y
    return out


def highpass(x, cut):
    y = 0.0
    out = [0.0] * len(x)
    for k, v in enumerate(x):
        y += (v - y) * cut
        out[k] = v - y
    return out


def bandpass(x, f, q=2.0, fmod=None):
    """Filtro de estado variable (paso banda). fmod: lista opcional de multiplicadores de frecuencia (cada 64 muestras)."""
    lo = bp = 0.0
    out = [0.0] * len(x)
    damp = 1.0 / q
    fc = 2 * math.sin(math.pi * min(0.24, f / RATE))
    for k, v in enumerate(x):
        if fmod is not None and k & 63 == 0:
            fc = 2 * math.sin(math.pi * min(0.24, f * fmod[k >> 6] / RATE))
        hi = v - lo - damp * bp
        bp += fc * hi
        lo += fc * bp
        out[k] = bp
    return out


def echo(x, delays=((0.23, 0.32), (0.37, 0.22)), wrap=False):
    """Eco con realimentación. Con wrap, la cola del eco da la vuelta (para bucles)."""
    n = len(x)
    out = list(x)
    taps = [(secs(d), g) for d, g in delays]
    passes = 2 if wrap else 1
    for _ in range(passes):
        for k in range(n):
            acc = out[k]
            for d, g in taps:
                j = k - d
                if j >= 0:
                    acc += out[j] * g
                elif wrap:
                    acc += out[j + n] * g * 0.5
            out[k] = acc
        if not wrap:
            break
    return out


def soft_clip(x, drive=1.0):
    return [math.tanh(v * drive) for v in x]


def normalize(x, peak=0.9):
    m = max((abs(v) for v in x), default=0.0)
    if m < 1e-9:
        return list(x)
    k = peak / m
    return [v * k for v in x]


def loop_seam(x, L, xf=0.25):
    """Convierte un trozo de L + cola en un bucle de L muestras sin corte (fundido de la cola sobre el inicio)."""
    X = min(secs(xf), len(x) - L, L // 2)
    out = x[:L]
    for i in range(X):
        a = i / X
        out[i] = out[i] * a + x[L + i] * (1 - a)
    return out


def fold_tail(x, L):
    """Suma lo que pasa de L al principio (las notas que suenan al cerrar el bucle siguen al volver a empezar)."""
    out = x[:L]
    tail = x[L:]
    for i in range(0, len(tail), L):
        mix_into(out, tail[i:i + L], 0)
    return out


def to_pcm(x, peak=0.9, do_norm=True):
    """Floats -> array('h') mono."""
    if do_norm:
        x = normalize(x, peak)
    return array.array('h', [int(max(-1.0, min(1.0, v)) * 32000) for v in x])


# ------------------------------------------------------------------ instrumentos
def pluck(f, dur=1.4, damp=0.996, bright=0.6, seed=0):
    """Cuerda pulsada (Karplus-Strong): arpa, laúd, guitarra."""
    n = secs(dur)
    p = max(2, int(RATE / f))
    r = random.Random(seed or int(f * 7))
    b = [r.uniform(-1, 1) for _ in range(p)]
    for _ in range(int((1 - bright) * 4)):
        b = [(b[i] + b[i - 1]) * 0.5 for i in range(p)]
    out = [0.0] * n
    h = damp * 0.5
    for k in range(n):
        j = k % p
        v = b[j]
        out[k] = v
        b[j] = (v + b[(j + 1) % p]) * h
    return fade(out, 0.0, 0.05)


def bell(f, dur=2.5, bright=1.0, seed=0):
    parts = [(1.0, 1.0, 1.6), (2.76, 0.55 * bright, 2.6), (5.4, 0.35 * bright, 4.0), (8.93, 0.18 * bright, 6.0), (0.5, 0.25, 1.1)]
    out = None
    for m, a, dec in parts:
        x = env_exp(osc(f * m, dur, SINE, (seed * 0.37 + m) % 1), dec, 0.002)
        x = gain(x, a)
        out = x if out is None else [p + q for p, q in zip(out, x)]
    return fade(out, 0.0, 0.1)


def pad(freqs, dur, table=WARM, att=1.2, rel=1.5, det=0.005, seed=0):
    """Acorde sostenido con voces ligeramente desafinadas."""
    n = secs(dur)
    out = [0.0] * n
    r = random.Random(seed)
    for f in freqs:
        for d in (1 - det, 1 + det):
            st = f * d * WT / RATE
            ph = r.random() * WT
            out = [o + table[int(ph + k * st) & WM] for k, o in enumerate(out)]
    out = env_adsr(out, att, 0.3, 0.85, rel)
    return gain(out, 1.0 / (2 * max(1, len(freqs))))


def choir(freqs, dur, att=1.5, rel=1.8, seed=0):
    n = secs(dur)
    out = [0.0] * n
    for i, f in enumerate(freqs):
        for j, d in enumerate((0.997, 1.0, 1.004)):
            v = osc_vib(f * d, dur, CHOIR, 4.6 + j * 0.4 + i * 0.2, 0.007, seed + i * 3 + j)
            out = [a + b for a, b in zip(out, v)]
    out = lowpass(out, 0.35)
    out = env_adsr(out, att, 0.4, 0.9, rel)
    return gain(out, 1.0 / (3 * max(1, len(freqs))))


def bass(f, dur, table=WARM, decay=2.5):
    x = osc(f, dur, table)
    x = env_exp(x, decay, 0.006)
    return fade(x, 0.0, 0.03)


def kick(dur=0.38, f0=130, f1=42):
    x = osc_sweep(f0, f1, dur, SINE, 3.0)
    return fade(env_exp(x, 9.0, 0.001), 0.0, 0.02)


def tom(f=90, dur=0.55):
    x = osc_sweep(f * 1.6, f, dur, SINE, 2.5)
    c = env_exp(lowpass(noise(secs(dur), int(f)), 0.3), 40.0)
    return fade([a + b * 0.3 for a, b in zip(env_exp(x, 6.0, 0.001), c)], 0.0, 0.03)


def hat(dur=0.06, seed=3):
    return env_exp(highpass(noise(secs(dur), seed), 0.4), 60.0, 0.001)


def snare(dur=0.22, seed=5):
    nz = env_exp(highpass(noise(secs(dur), seed), 0.15), 18.0, 0.001)
    tn = env_exp(osc_sweep(260, 180, dur, SINE, 2.0), 20.0, 0.001)
    return [a * 0.8 + b * 0.5 for a, b in zip(nz, tn)]


def stab(freqs, dur=0.25, table=SAW):
    """Acorde corto y agresivo (metales/cuerdas en los temas de jefe)."""
    n = secs(dur)
    out = [0.0] * n
    for f in freqs:
        for d in (0.996, 1.004):
            st = f * d * WT / RATE
            out = [o + table[int(k * st) & WM] for k, o in enumerate(out)]
    out = lowpass(out, 0.25)
    return gain(env_exp(out, 7.0, 0.005), 1.0 / (2 * len(freqs)))
