# -*- coding: utf-8 -*-
"""Guardado del modo historia.

historia.json (lo escribe el servidor): cambios del mundo (árboles talados...) y el estado de cada jugador por nombre.
historia_mapa.json (lo escribe cada cliente): qué partes del mapa ha descubierto.
"""
import json
import os
from meta import SAVE_DIR

PATH = os.path.join(SAVE_DIR, 'historia.json')
MAP_PATH = os.path.join(SAVE_DIR, 'historia_mapa.json')
SAVE_VERSION = 1
P_KEYS = ('char', 'lvl', 'runes', 'weapons', 'slot', 'tals', 'mflasks')


def _read(path):
    try:
        with open(path, encoding='utf-8') as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _write(path, d):
    try:
        os.makedirs(SAVE_DIR, exist_ok=True)
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
        os.replace(tmp, path)
    except OSError:
        pass


def load():
    d = _read(PATH)
    if d.get('v') != SAVE_VERSION:
        d = {'v': SAVE_VERSION}
    mods = {}
    for it in d.get('mods', []):
        try:
            x, y, v = int(it[0]), int(it[1]), int(it[2])
            mods[(x, y)] = v
        except (TypeError, ValueError, IndexError):
            pass
    d['mods'] = mods
    d.setdefault('players', {})
    return d


def save(world):
    """Guarda el mundo y los jugadores conectados."""
    sv = getattr(world, 'st_save', None) or {'v': SAVE_VERSION, 'players': {}}
    players = dict(sv.get('players', {}))
    for p in world.players.values():
        if not p.name:
            continue
        e = {k: getattr(p, k) for k in P_KEYS}
        e['pos'] = [round(p.x), round(p.y)]
        g = getattr(p, 'st_grace', None)
        e['grace'] = list(g) if g else None
        players[p.name] = e
    out = {'v': SAVE_VERSION, 'mods': [[x, y, v] for (x, y), v in world.gm.mods.items()], 'players': players,
           'opened': sorted(world.opened),
           'time': round(world.time + sv.get('time', 0))}
    _write(PATH, out)
    sv['players'] = players


def restore_player(world, p):
    """Devuelve True si el jugador tenía partida guardada (y la aplica)."""
    sv = getattr(world, 'st_save', None) or {}
    e = sv.get('players', {}).get(p.name)
    if not e:
        return False
    try:
        for k in P_KEYS:
            if k in e and k != 'char':
                setattr(p, k, e[k])
        p.slot = max(0, min(2, int(p.slot)))
        p.flasks = p.mflasks
        if e.get('grace'):
            p.st_grace = tuple(e['grace'])
        x, y = e.get('pos') or world.gm.spawn
        return float(x), float(y)
    except (TypeError, ValueError):
        return False


def load_map():
    d = _read(MAP_PATH)
    return d if d.get('v') == SAVE_VERSION else {'v': SAVE_VERSION}


def save_map(d):
    d['v'] = SAVE_VERSION
    _write(MAP_PATH, d)


def delete():
    for p in (PATH, MAP_PATH):
        try:
            os.remove(p)
        except OSError:
            pass
