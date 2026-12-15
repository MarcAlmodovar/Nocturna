# -*- coding: utf-8 -*-
"""Guardado del modo historia, por ranuras (como en Elden Ring: cada ranura es un personaje con su mundo).

historia_<n>.json (lo escribe el servidor): el personaje creado, cambios del mundo y el estado de cada jugador por nombre.
historia_mapa_<n>.json (lo escribe cada cliente): qué partes del mapa ha descubierto.
"""
import json
import os
from meta import SAVE_DIR

SLOTS = 5
SAVE_VERSION = 1
SLOT = 1
PATH = MAP_PATH = ''


def slot_paths(n):
    return os.path.join(SAVE_DIR, f'historia_{n}.json'), os.path.join(SAVE_DIR, f'historia_mapa_{n}.json')


def use_slot(n):
    """Elige la ranura con la que se lee y escribe a partir de ahora."""
    global SLOT, PATH, MAP_PATH
    SLOT = n
    PATH, MAP_PATH = slot_paths(n)


use_slot(1)


def list_slots():
    """Resumen de cada ranura: None si está vacía."""
    out = []
    for n in range(1, SLOTS + 1):
        d = _read(slot_paths(n)[0])
        out.append(d.get('pj') if d.get('v') == SAVE_VERSION and isinstance(d.get('pj'), dict) else None)
    return out


def new_slot(n, sc):
    """Crea una ranura nueva con el personaje recién creado (borra lo que hubiera)."""
    delete(n)
    _write(slot_paths(n)[0], {'v': SAVE_VERSION, 'pj': {'name': sc.get('name', ''), 'origin': sc['origin'], 'lvl': 0,
                                                      'place': '', 'time': 0, 'sc': sc}, 'players': {}})
P_KEYS = ('char', 'lvl', 'runes', 'weapons', 'slot', 'tals', 'mflasks', 'armor', 'arm_bag', 'spells', 'att', 'spi', 'souls', 'fl_blue',
          'bflasks', 'w_bag', 'fp', 'mats', 'st_deaths', 'dones', 'don_eq')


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
        e = {k: getattr(p, k) for k in P_KEYS if hasattr(p, k)}
        e['pos'] = [round(p.x), round(p.y)]
        g = getattr(p, 'st_grace', None)
        e['grace'] = list(g) if g else None
        e['graces'] = sorted(p.st_graces)
        st = [l for l in world.loot.values() if l['k'] == 's' and l['owner'] == p.id]
        e['stain'] = [round(st[0]['x']), round(st[0]['y']), int(st[0]['amount'])] if st else None
        if p.sc is not None:
            e['sc'] = p.sc
        players[p.name] = e
    t = round(world.time + sv.get('time0', sv.get('time', 0)))
    sv.setdefault('time0', sv.get('time', 0))
    pj = dict(sv.get('pj') or {})
    host = world.players.get(world.host_pid) or next(iter(world.players.values()), None)
    if host is not None and host.sc is not None:
        pj.update({'name': host.sc.get('name') or host.name, 'origin': host.sc['origin'], 'lvl': host.lvl, 'sc': host.sc,
                   'place': world.gm.region_name(host.x, host.y), 'time': t})
    out = {'v': SAVE_VERSION, 'pj': pj, 'mods': [[x, y, v] for (x, y), v in world.gm.mods.items()], 'players': players,
           'opened': sorted(world.opened), 'time': t, 'bosses': sorted(getattr(world, 'j_done', ())),
           'jseen': sorted(getattr(world, 'j_seen', ())),
           'picked': sorted(getattr(world, 'mg_picked', ()))}
    out.update(world.pr_save() if hasattr(world, 'pr_save') else {})
    out.update(world.ca_save() if hasattr(world, 'ca_save') else {})
    out.update(world.mol_save() if hasattr(world, 'mol_save') else {})
    out.update(world.a2_save() if hasattr(world, 'a2') else {})
    out.update(world.cg_save() if hasattr(world, 'cg') else {})
    out.update(world.pe_save() if hasattr(world, 'pe_open') else {})
    out.update(world.at_save() if hasattr(world, 'at_open') else {})
    out.update(world.ct_save() if hasattr(world, 'ct_open') else {})
    out.update(world.hu_save() if hasattr(world, 'hu_open') else {})
    out.update(world.de_save() if hasattr(world, 'de') else {})
    out.update(world.pu_save() if hasattr(world, 'st_dead') else {})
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
        import armaduras
        arm = p.armor if isinstance(p.armor, dict) else {}
        p.armor = {sl: (arm.get(sl) if armaduras.valid(arm.get(sl)) and arm[sl]['sl'] == sl else None) for sl in armaduras.SLOTS}
        p.arm_bag = [it for it in (p.arm_bag if isinstance(p.arm_bag, list) else []) if armaduras.valid(it)]
        p.flasks = p.mflasks
        if e.get('grace'):
            p.st_grace = tuple(e['grace'])
        p.st_graces = set(int(i) for i in e.get('graces', []) if isinstance(i, int))
        if isinstance(e.get('sc'), dict):
            import personaje
            sc = personaje.clean_sc(e['sc'])
            if sc:
                p.sc = sc
        if e.get('stain'):
            sx, sy, amt = (int(v) for v in e['stain'])
            if amt > 0:
                world.add_loot(float(sx), float(sy), None, kind='s', owner=p.id, amount=amt)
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


def delete(n=None):
    for p in (slot_paths(n) if n else (PATH, MAP_PATH)):
        try:
            os.remove(p)
        except OSError:
            pass
