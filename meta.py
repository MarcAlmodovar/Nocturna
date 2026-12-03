# -*- coding: utf-8 -*-
"""Progresión permanente: guardado local, mejoras del Bastión (roguelike) y logros con desbloqueos."""
import json
import os

SAVE_DIR = os.path.join(os.path.expanduser('~'), '.local', 'share', 'nocturna')
SAVE_PATH = os.path.join(SAVE_DIR, 'progreso.json')
CURRENCY = 'Ecos'

# (clave, nombre, descripción por nivel, costes por nivel)
UPGRADES = [
    ('vigor', 'Vigor eterno', '+6% de vida máxima', [150, 300, 520, 800, 1200]),
    ('filo', 'Filo ancestral', '+5% de daño', [180, 360, 600, 900, 1350]),
    ('aliento', 'Aliento inagotable', '+8% de aguante y su regeneración', [140, 320, 600]),
    ('frascos', 'Lágrimas guardadas', '+1 frasco de lágrimas al empezar', [400, 1000]),
    ('herencia', 'Herencia de runas', 'Empiezas cada expedición con +400 runas', [200, 450, 800]),
    ('veterania', 'Veteranía', 'Empiezas la expedición un nivel más alto', [600, 1500]),
    ('forja', 'Forja del Bastión', 'Tu arma inicial sube un grado de rareza', [500, 1300]),
    ('fortuna', 'Fortuna del saqueador', 'Mejor rareza en cofres y botín', [300, 700, 1300]),
    ('saqueo', 'Ojo del recaudador', '+12% de runas obtenidas', [250, 550, 1000]),
    ('llama', 'Llama interior', '+12% de carga de la habilidad definitiva', [250, 600, 1100]),
    ('montura', 'Corcel espectral', 'Tu caballo aguanta +50% y vuelve antes', [200, 500]),
    ('segundo', 'Segundo aliento', 'Una vez por expedición, te levantas solo al caer', [1500]),
]
UPG = {k: (n, d, c) for k, n, d, c in UPGRADES}

START_CHARS = ['vanguardia', 'cazadora', 'piromante', 'sombra']
START_FINALS = ['nocturnus']

# (id, nombre, descripción, recompensa, desbloqueo (tipo, clave) o None, condición)
ACHIEVEMENTS = [
    ('primera', 'Primera expedición', 'Termina una expedición.', 100, None, lambda T: T['runs'] >= 1),
    ('cazador', 'Cazador', 'Mata 100 enemigos en total.', 150, None, lambda T: T['kills'] >= 100),
    ('carnicero', 'Carnicero', 'Mata 500 enemigos en total.', 400, ('char', 'berserker'), lambda T: T['kills'] >= 500),
    ('matagigantes', 'Matagigantes', 'Derrota 5 jefes de campo.', 300, ('char', 'invocadora'), lambda T: T['bosses'] >= 5),
    ('superviviente', 'Superviviente', 'Sobrevive a la primera noche.', 250, ('char', 'tempestad'), lambda T: T['nights'] >= 1),
    ('profundidades', 'Las profundidades', 'Derrota al guardián de una mazmorra.', 300, ('char', 'guardiana'), lambda T: T['dbosses'] >= 1),
    ('dia3', 'El tercer día', 'Llega con vida al tercer día.', 400, None, lambda T: T['maxday'] >= 3),
    ('alba', 'Fin de la Noche Eterna', 'Derrota a Nocturnus.', 1000, ('final', 'rey_empalado'), lambda T: T['fk'].get('nocturnus', 0) >= 1),
    ('regicida', 'Regicida', 'Derrota a Valdrak, el Rey Empalado.', 1200, ('final', 'madre_abismo'), lambda T: T['fk'].get('rey_empalado', 0) >= 1),
    ('ojo', 'Cerrar el ojo', 'Derrota a Ysolde, Madre del Abismo.', 1200, ('final', 'bestia_eclipse'), lambda T: T['fk'].get('madre_abismo', 0) >= 1),
    ('eclipse', 'El sol regresa', 'Derrota a Gharok, la Bestia que Devora el Sol.', 1500, None, lambda T: T['fk'].get('bestia_eclipse', 0) >= 1),
    ('senores', 'Señor de Señores', 'Derrota a los cuatro Señores de la Noche.', 3000, None, lambda T: len(T['fk']) >= 4),
    ('pesadillas', 'Cazapesadillas', 'Derrota 5 pesadillas nocturnas.', 600, None, lambda T: T['nights'] >= 5),
    ('exterminador', 'Exterminador', 'Derrota 25 jefes de campo.', 800, None, lambda T: T['bosses'] >= 25),
    ('coleccionista', 'Coleccionista', 'Consigue 3 armas únicas distintas.', 400, None, lambda T: len(T['uniq']) >= 3),
    ('armeria', 'Armería legendaria', 'Consigue las 8 armas únicas.', 1500, None, lambda T: len(T['uniq']) >= 8),
    ('despertar', 'Despertar', 'Activa la transformación de un personaje.', 200, None, lambda T: T['tf'] >= 1),
    ('despertares', 'Mil despertares', 'Transfórmate 15 veces.', 600, None, lambda T: T['tf'] >= 15),
    ('saqueador', 'Saqueador', 'Abre 50 cofres.', 300, None, lambda T: T['chests'] >= 50),
    ('jinete', 'Jinete espectral', 'Invoca a tu caballo.', 100, None, lambda T: T['horse'] >= 1),
    ('veterano', 'Veterano', 'Completa 10 expediciones.', 500, None, lambda T: T['runs'] >= 10),
    ('invicto', 'Invicto', 'Gana una expedición sin caer ni una vez.', 1000, None, lambda T: T['flawless'] >= 1),
    ('versatil', 'Versátil', 'Gana con 4 personajes distintos.', 2000, None, lambda T: len(T['winchars']) >= 4),
    ('duelista', 'Duelista', 'Gana una partida JcJ.', 300, None, lambda T: T['pvpwins'] >= 1),
    ('luna_llena', 'Luna llena', 'Despierta 5 veces el poder de un personaje.', 400, ('char', 'licantropa'), lambda T: T['tf'] >= 5),
    ('dragones', 'Matadragones', 'Derrota 10 jefes de campo.', 500, ('char', 'dracona'), lambda T: T['bosses'] >= 10),
    ('viajero', 'Viajero del tiempo', 'Completa 3 expediciones.', 300, ('char', 'cronomante'), lambda T: T['runs'] >= 3),
    ('hilos', 'Hilos del destino', 'Consigue 2 armas únicas distintas.', 400, ('char', 'titiritera'), lambda T: len(T['uniq']) >= 2),
    ('transmutar', 'Transmutación', 'Abre 30 cofres.', 400, ('char', 'alquimista'), lambda T: T['chests'] >= 30),
    ('cosecha', 'La gran cosecha', 'Mata 1000 enemigos en total.', 700, ('char', 'segador'), lambda T: T['kills'] >= 1000),
    ('juglar_u', 'Balada de la victoria', 'Gana una expedición.', 600, ('char', 'juglar'), lambda T: T.get('wins', 0) >= 1),
    ('noches10', 'Insomne', 'Derrota 10 pesadillas nocturnas.', 900, None, lambda T: T['nights'] >= 10),
    ('mazmorras5', 'Espeleólogo', 'Derrota a 5 guardianes de mazmorra.', 700, None, lambda T: T['dbosses'] >= 5),
    ('ricos', 'Coleccionista de aspectos', 'Desbloquea 10 aspectos.', 500, None, lambda T: T.get('nskins', 0) >= 10),
    ('reliquiario', 'Reliquiario', 'Desbloquea 8 reliquias.', 600, None, lambda T: T.get('nrelics', 0) >= 8),
]
ACH = {a[0]: a for a in ACHIEVEMENTS}


def default_save():
    return {'ecos': 0, 'up': {}, 'ach': [], 'chars': list(START_CHARS), 'finals': list(START_FINALS), 'uniq': [],
            'weapons': [], 'skins': [], 'relics': [], 'skin': {}, 'relic_eq': [],
            'tot': {'runs': 0, 'kills': 0, 'bosses': 0, 'dbosses': 0, 'nights': 0, 'maxday': 1, 'fk': {}, 'tf': 0, 'chests': 0, 'horse': 0,
                    'flawless': 0, 'winchars': [], 'pvpwins': 0, 'wins': 0}, 'last': None}


def load():
    s = default_save()
    try:
        with open(SAVE_PATH, encoding='utf-8') as f:
            d = json.load(f)
        for k, v in d.items():
            if k == 'tot':
                s['tot'].update(v)
            else:
                s[k] = v
    except (OSError, ValueError):
        pass
    for c in START_CHARS:
        if c not in s['chars']:
            s['chars'].append(c)
    sync_unlocks(s)
    return s


def _grant(s, unl):
    kind, key = unl
    lst = {'char': 'chars', 'final': 'finals', 'weapon': 'weapons', 'skin': 'skins', 'relic': 'relics'}[kind]
    if key not in s[lst]:
        s[lst].append(key)
        return True
    return False


def ach_rewards(aid):
    """Todo lo que desbloquea un logro: su desbloqueo principal y armas, aspectos o reliquias ligados a él."""
    from data import WEAPON_UNLOCK, SKINS, RELICS
    out = []
    a = ACH.get(aid)
    if a and a[4]:
        out.append(a[4])
    for k, v in WEAPON_UNLOCK.items():
        if isinstance(v, tuple) and v[0] == aid:
            out.append(('weapon', k))
    for k, v in SKINS.items():
        if v.get('ach') == aid:
            out.append(('skin', k))
    for k, v in RELICS.items():
        if v.get('ach') == aid:
            out.append(('relic', k))
    return out


def sync_unlocks(s):
    for aid in s['ach']:
        for u in ach_rewards(aid):
            _grant(s, u)
    s['tot']['nskins'] = len(s['skins'])
    s['tot']['nrelics'] = len(s['relics'])


def buy_item(s, kind, key):
    """Compra un arma ('weapon'), aspecto ('skin') o reliquia ('relic') con Ecos."""
    from data import WEAPON_UNLOCK, SKINS, RELICS
    cost = {'weapon': lambda: WEAPON_UNLOCK.get(key), 'skin': lambda: SKINS[key]['cost'] or None,
            'relic': lambda: RELICS[key]['cost']}[kind]()
    if not isinstance(cost, int) or s['ecos'] < cost:
        return False
    if not _grant(s, (kind, key)):
        return False
    s['ecos'] -= cost
    sync_unlocks(s)
    check_new_achievements(s)
    save(s)
    return True


def check_new_achievements(s):
    T = s['tot']
    T['uniq'] = s['uniq']
    new = []
    for aid, name, desc, rew, unl, cond in ACHIEVEMENTS:
        if aid in s['ach']:
            continue
        try:
            ok = cond(T)
        except (KeyError, TypeError):
            ok = False
        if ok:
            s['ach'].append(aid)
            s['ecos'] += rew
            new.append(aid)
            for u in ach_rewards(aid):
                _grant(s, u)
    T.pop('uniq', None)
    return new


def weapon_unlocked(s, cat):
    from data import WEAPON_UNLOCK
    return cat not in WEAPON_UNLOCK or cat in s['weapons']


def item_hint(kind, key):
    """Cómo se consigue algo bloqueado."""
    from data import WEAPON_UNLOCK, SKINS, RELICS
    if kind == 'weapon':
        v = WEAPON_UNLOCK.get(key)
    elif kind == 'skin':
        v = SKINS[key]['cost'] or (SKINS[key]['ach'],)
    else:
        v = RELICS[key]['cost'] or (RELICS[key]['ach'],)
    if isinstance(v, int):
        return f'{v} {CURRENCY}'
    a = ACH.get(v[0])
    return f'Logro «{a[1]}»: {a[2]}' if a else ''


def save(s):
    try:
        os.makedirs(SAVE_DIR, exist_ok=True)
        tmp = SAVE_PATH + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            json.dump(s, f, ensure_ascii=False, indent=1)
        os.replace(tmp, SAVE_PATH)
    except OSError:
        pass


def up_level(s, key):
    return int(s['up'].get(key, 0))


def up_cost(s, key):
    lv = up_level(s, key)
    costs = UPG[key][2]
    return costs[lv] if lv < len(costs) else None


def buy(s, key):
    c = up_cost(s, key)
    if c is None or s['ecos'] < c:
        return False
    s['ecos'] -= c
    s['up'][key] = up_level(s, key) + 1
    save(s)
    return True


def refund_all(s):
    total = 0
    for k, lv in s['up'].items():
        total += sum(UPG[k][2][:lv]) if k in UPG else 0
    s['ecos'] += total
    s['up'] = {}
    save(s)
    return total


def run_reward(rs):
    """Ecos que da una expedición según lo conseguido."""
    e = rs.get('kills', 0) * 2 + rs.get('bosses', 0) * 45 + rs.get('dbosses', 0) * 90 + rs.get('nights', 0) * 160
    e += (rs.get('day', 1) - 1) * 110 + len(rs.get('uniq', [])) * 60
    if rs.get('win'):
        e += 700
    if rs.get('final'):
        e += 300
    e += rs.get('elites', 0) * 8 + rs.get('wev', 0) * 60 + rs.get('zones', 0) * 80 + rs.get('quests', 0) * 40
    return int(e * rs.get('em', 1.0))


def bestiary_update(s, rs):
    """Suma las bajas por tipo al bestiario. Devuelve los ecos por páginas completadas por primera vez."""
    from contenido_d import bestiary_pages, BESTIARY_LORE_KILLS, BESTIARY_PAGE_ECOS
    B = s.setdefault('best', {})
    for k, n in (rs.get('kk') or {}).items():
        if isinstance(n, int) and n > 0:
            B[k] = B.get(k, 0) + n
    done = s.setdefault('bpages', [])
    e = 0
    for title, ks in bestiary_pages():
        if title not in done and all(B.get(k, 0) >= BESTIARY_LORE_KILLS for k in ks):
            done.append(title)
            e += BESTIARY_PAGE_ECOS
    return e


def apply_run(s, rs):
    """Suma las estadísticas de la expedición al guardado. Devuelve (ecos ganados, logros nuevos)."""
    T = s['tot']
    T['runs'] += 1
    for k in ('kills', 'bosses', 'dbosses', 'nights', 'tf', 'chests', 'horse', 'elites', 'crush', 'wev', 'zones', 'quests'):
        T[k] = T.get(k, 0) + int(rs.get(k, 0))
    T['maxday'] = max(T.get('maxday', 1), int(rs.get('day', 1)))
    NQ = s.setdefault('npcs', {})
    for k in rs.get('npcq', []) or []:
        if isinstance(k, str):
            NQ[k] = NQ.get(k, 0) + 1
    for u in rs.get('uniq', []):
        if u not in s['uniq']:
            s['uniq'].append(u)
    T['uniq'] = s['uniq']
    if rs.get('final'):
        T['fk'][rs['final']] = T['fk'].get(rs['final'], 0) + 1
    if rs.get('win'):
        T['wins'] = T.get('wins', 0) + 1
        if rs.get('char') and rs['char'] not in T['winchars']:
            T['winchars'].append(rs['char'])
        if rs.get('deaths', 0) == 0:
            T['flawless'] = T.get('flawless', 0) + 1
        nl = int(rs.get('nl', 0))
        if nl >= s.get('noche_max', 0):
            s['noche_max'] = min(10, nl + 1)
    if rs.get('pvpwin'):
        T['pvpwins'] = T.get('pvpwins', 0) + 1
    gained = run_reward(rs) + bestiary_update(s, rs)
    if rs.get('daily'):
        D = s.setdefault('daily', {})
        score = run_reward(rs)
        prev = D.get(rs['daily'], 0)
        D[rs['daily']] = max(prev, score)
        for k in sorted(D)[:-30]:
            del D[k]
        s['last_daily'] = [rs['daily'], score, prev]
    T.pop('uniq', None)
    before = s['ecos']
    new = check_new_achievements(s)
    gained += s['ecos'] - before
    s['ecos'] = before + gained
    s['last'] = {'gain': gained, 'new': new}
    sync_unlocks(s)
    save(s)
    return gained, new


def unlock_text(unl, aid=None):
    from data import CHARACTERS, BOSSES, WEAPON_CATS, SKINS, RELICS
    items = ach_rewards(aid) if aid else ([unl] if unl else [])
    out = []
    for k, key in items:
        if k == 'char':
            out.append(CHARACTERS[key]['name'])
        elif k == 'final':
            out.append(BOSSES[key]['n'] + ', ' + BOSSES[key]['t'])
        elif k == 'weapon':
            out.append('arma ' + WEAPON_CATS[key]['name'])
        elif k == 'skin':
            out.append('aspecto ' + SKINS[key]['name'])
        elif k == 'relic':
            out.append('reliquia ' + RELICS[key]['n'])
    return ('Desbloquea: ' + ', '.join(out)) if out else ''


def char_unlock_hint(ch):
    for aid, name, desc, rew, unl, cond in ACHIEVEMENTS:
        if unl == ('char', ch):
            return f'Logro «{name}»: {desc}'
    return ''


def final_unlock_hint(k):
    for aid, name, desc, rew, unl, cond in ACHIEVEMENTS:
        if unl == ('final', k):
            return f'Logro «{name}»: {desc}'
    return ''
