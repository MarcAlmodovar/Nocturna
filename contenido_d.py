# -*- coding: utf-8 -*-
"""Datos de la fase D: rasgos de élite, postura, eventos del mundo, pactos, niveles de Noche, herrero, bestiario..."""

# --------------------------------------------------------------------------- élites con rasgos (D9)
# código de una letra (viaja en la instantánea), nombre, color, descripción
AFFIXES = {
    'veloz': ('v', 'Veloz', (120, 230, 255), 'Se mueve y ataca mucho más rápido.'),
    'gigante': ('g', 'Gigante', (230, 190, 120), 'Más grande, más vida y no retrocede.'),
    'explosivo': ('x', 'Explosivo', (255, 140, 60), 'Al morir estalla tras un instante.'),
    'escarcha': ('e', 'Escudo de escarcha', (170, 220, 255), 'Un escudo de hielo absorbe el daño y se regenera.'),
    'vampirico': ('m', 'Vampírico', (230, 60, 90), 'Se cura con el daño que te hace.'),
    'teleporta': ('t', 'Errático', (200, 140, 255), 'Aparece de golpe a tu espalda.'),
    'invocador': ('i', 'Invocador', (150, 255, 170), 'Llama a sus secuaces cada poco.'),
    'ardiente': ('a', 'Ardiente', (255, 110, 40), 'Deja un rastro de fuego al moverse.'),
    'espinoso': ('s', 'Espinoso', (200, 200, 120), 'Devuelve parte del daño cuerpo a cuerpo.'),
}
AFFIX_BY_CODE = {v[0]: k for k, v in AFFIXES.items()}
ELITE_MINIONS = {'fuego': 'diablillo', 'hielo': 'lobo_escarcha', 'veneno': 'limito', '': 'duende', 'sagrado': 'esqueleto',
                 'cristal': 'polilla', 'rayo': 'polilla', 'sangrado': 'esqueleto'}

# --------------------------------------------------------------------------- postura (D10)
POSTURE_NORMAL = 0.40     # fracción de la vida máxima
POSTURE_BOSS = 0.11
POSTURE_DELAY = 2.4       # segundos sin golpes antes de recuperarse
BREAK_STUN = 2.2
BREAK_STUN_BOSS = 3.4
RIPOSTE_MULT = 2.6
RIPOSTE_MULT_BOSS = 2.0

# --------------------------------------------------------------------------- eventos del mundo (D1)
# clave: (título del cartel, subtítulo, color, peso)
WORLD_EVENTS = {
    'luna': ('LUNA DE SANGRE', 'Las runas valen el doble... y los enemigos golpean más fuerte', (230, 50, 60), 14),
    'meteoro': ('LLUVIA DE ESTRELLAS', 'Un meteorito caerá pronto: su núcleo guarda tesoros', (255, 160, 70), 22),
    'caravana': ('CARAVANA ASEDIADA', 'Defiende la caravana de los bandidos: los mercaderes te lo pagarán', (255, 210, 90), 20),
    'errante': ('UN JEFE ERRANTE', 'Un enemigo poderoso vaga por la isla', (255, 70, 70), 18),
    'grieta': ('GRIETA DEL VACÍO', 'Cierra la grieta resistiendo tres oleadas', (180, 110, 255), 20),
}
EVENT_NAMES = {'luna': 'Luna de sangre', 'meteoro': 'Meteorito', 'caravana': 'Caravana asediada', 'errante': 'Jefe errante',
               'grieta': 'Grieta del vacío'}
CARAVAN_FOES = ['bandido', 'bandido', 'arquero', 'espadachin', 'ballestero', 'capitan']
METEOR_FOES = ['brasa', 'diablillo', 'salamandra']

# --------------------------------------------------------------------------- pactos (D2)
# clave: (nombre, descripción, % de ecos extra, modificadores)
PACTS = {
    'fragil': ('Carne frágil', 'Tu vida máxima baja un 30 %.', 20, {'php': 0.70}),
    'sed': ('Sed eterna', 'Empiezas con un frasco menos y curan un 20 % menos.', 15, {'flasks': -1, 'fheal': 0.8}),
    'fieras': ('Bestias fieras', 'Los enemigos hacen un 30 % más de daño.', 25, {'edmg': 1.3}),
    'hierro': ('Pieles de hierro', 'Los enemigos tienen un 40 % más de vida.', 25, {'ehp': 1.4}),
    'marcados': ('Los marcados', 'Más élites, y con un rasgo más.', 20, {'elite': 0.08, 'aff': 1}),
    'prisa': ('Lluvia impaciente', 'El día dura un 20 % menos.', 20, {'phase': 0.8}),
    'bolsa': ('Bolsa rota', 'Ganas un 40 % menos de runas.', 15, {'runes': 0.6}),
    'ciego': ('Ceguera', 'Sin minimapa (el mapa grande sigue funcionando).', 10, {'blind': 1}),
    'colera': ('Señores coléricos', 'Los jefes tienen un 25 % más de vida y daño.', 30, {'bhp': 1.25, 'bdmg': 1.25}),
}
PACT_ORDER = list(PACTS)

# --------------------------------------------------------------------------- niveles de Noche (D15)
# cada nivel incluye los anteriores; +10 % de ecos por nivel
NOCHE_LEVELS = [
    ('Noche I', 'Los enemigos tienen un 10 % más de vida.', {'ehp': 1.1}),
    ('Noche II', 'Los frascos curan un 15 % menos.', {'fheal': 0.85}),
    ('Noche III', 'Aparecen más élites.', {'elite': 0.05}),
    ('Noche IV', 'Los enemigos hacen un 10 % más de daño.', {'edmg': 1.1}),
    ('Noche V', 'Los jefes tienen un 15 % más de vida.', {'bhp': 1.15}),
    ('Noche VI', 'El día dura un 10 % menos.', {'phase': 0.9}),
    ('Noche VII', 'Los enemigos tienen otro 15 % más de vida.', {'ehp': 1.15}),
    ('Noche VIII', 'Empiezas con un frasco menos.', {'flasks': -1}),
    ('Noche IX', 'Los enemigos hacen otro 15 % más de daño.', {'edmg': 1.15}),
    ('Noche X', 'Los jefes hacen un 20 % más de daño y las élites tienen un rasgo más.', {'bdmg': 1.2, 'aff': 1}),
]
NOCHE_MAX = len(NOCHE_LEVELS)
ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X']


def run_mods(pacts, nl):
    """Combina pactos y nivel de Noche en un diccionario de modificadores."""
    m = {'php': 1.0, 'flasks': 0, 'fheal': 1.0, 'edmg': 1.0, 'ehp': 1.0, 'elite': 0.0, 'aff': 0, 'phase': 1.0,
         'runes': 1.0, 'blind': 0, 'bhp': 1.0, 'bdmg': 1.0}
    srcs = [PACTS[k][3] for k in pacts if k in PACTS] + [NOCHE_LEVELS[i][2] for i in range(max(0, min(NOCHE_MAX, nl)))]
    for d in srcs:
        for k, v in d.items():
            if k in ('flasks', 'aff', 'blind'):
                m[k] += v
            elif k == 'elite':
                m[k] += v
            else:
                m[k] *= v
    return m


def ecos_mult(pacts, nl):
    return 1 + sum(PACTS[k][2] for k in pacts if k in PACTS) / 100 + 0.1 * max(0, min(NOCHE_MAX, nl))

# --------------------------------------------------------------------------- herrero (D5)
SMITH_COUNT = 4
SMITH_LINES = ['«El acero recuerda cada golpe. Dámelo y lo haré recordar más.»',
               '«Dos hojas iguales valen menos que una mejor. Fundámoslas.»',
               '«La llama de mi fragua no se apaga ni bajo la Noche Eterna.»']

# --------------------------------------------------------------------------- bestiario (D13)
# debilidad elemental según el elemento del enemigo (x1,3) y resistencia a su propio elemento (x0,6)
WEAKNESS = {'fuego': 'hielo', 'hielo': 'fuego', 'veneno': 'sagrado', 'cristal': 'rayo', 'sagrado': 'sangrado', 'rayo': 'veneno'}
BESTIARY_LORE_KILLS = 10       # bajas para leer la historia y la debilidad
BESTIARY_PAGE_ECOS = 250       # ecos por completar una página
BESTIARY_SKIP = {'espiritu', 'caballero_espectral', 'titere_gigante', 'lobo_espectral', 'muneco', 'sombra_clon'}
BESTIARY_EXTRA = {'limito': 4}
ENEMY_LORE = {
    'lobo': 'Cazan en manada por las praderas. Solos huyen; juntos rodean a su presa.',
    'bandido': 'Desertores y ladrones que asaltan a los peregrinos que llegan a la isla.',
    'arquero': 'Disparan desde lejos y retroceden si te acercas. Ciérrales el paso.',
    'jabali': 'Embiste en línea recta. Esquiva a un lado y castiga su espalda.',
    'capitan': 'Viejo soldado con escudo. Su guardia frontal aguanta casi todo: rodéalo.',
    'espadachin': 'Duelista errante con un combo de tres tajos. Espera al final y responde.',
    'ballestero': 'Mercenario de virotes pesados que atraviesan a varios a la vez.',
    'comandante': 'Señor de la guerra que grita órdenes y golpea con un mandoble enorme.',
    'arana': 'Teje redes heladas desde las copas. Su veneno ralentiza.',
    'treant': 'Árbol joven despertado por la Noche. Lento, pero cada golpe aplasta.',
    'hongo': 'Se hincha y estalla en una nube venenosa. Mátalo de lejos.',
    'duende': 'Diablillos del bosque que atacan en enjambre y huyen riendo.',
    'druida': 'Cura a sus aliados con raíces brillantes. Siempre el primero en caer.',
    'acechador': 'Se oculta entre las sombras y golpea por la espalda.',
    'limo': 'Masa de lodo podrido que se divide al morir en limitos.',
    'limito': 'Fragmento de un limo mayor. Débil, pero nunca viene solo.',
    'ahogado': 'Los que la ciénaga se tragó y nunca soltó. Arrastran los pies… hasta que no.',
    'sapo': 'Salta sobre ti desde lejos y escupe veneno al caer.',
    'bruja': 'Lanza maldiciones de ponzoña desde detrás de sus siervos.',
    'mosquitos': 'Nube zumbante que pica a la vez. El fuego la dispersa.',
    'hereje': 'Monje expulsado que reza a la podredumbre. Sus cánticos envenenan.',
    'escorpion': 'Coraza dura y aguijón rápido. Cuidado con su cola.',
    'gusano': 'Viaja bajo la arena y emerge debajo de ti. Muévete cuando tiemble el suelo.',
    'momia': 'Guardianes de tumbas olvidadas. Aguantan golpes que matarían a un vivo.',
    'nomada': 'Lanceros del desierto, rápidos y de gran alcance.',
    'sacerdote_sol': 'Invoca rayos de un sol que ya no ilumina a nadie.',
    'danzarin': 'Gira entre las dunas con dos cimitarras. Imposible de leer.',
    'lobo_escarcha': 'Lobos de pelaje helado. Su mordisco congela.',
    'yeti': 'Bestia de las cumbres que arroja bloques de hielo.',
    'mago_hielo': 'Hechicero que lanza esquirlas heladas en abanico.',
    'totem_hielo': 'Tótem glacial que dispara sin descanso. Rómpelo primero.',
    'espiritu_nieve': 'Aparece y desaparece con la ventisca.',
    'guardia_norte': 'Soldados del Norte con hachas y escudos de hielo.',
    'diablillo': 'Pequeño demonio ígneo que lanza bolas de fuego.',
    'golem_magma': 'Roca fundida con voluntad propia. Deja charcos ardientes.',
    'salamandra': 'Carga envuelta en llamas a una velocidad terrible.',
    'brasa': 'Ascua viviente que estalla al acercarse.',
    'cultista': 'Adorador de la llama que invoca diablillos.',
    'caballero_ceniza': 'Caballero calcinado que aún recuerda su esgrima.',
    'piro_renegado': 'Piromante que traicionó a su orden. Lanza ráfagas de fuego.',
    'golem_cristal': 'Coloso de cristal que refleja la luz en rayos cortantes.',
    'centinela': 'Torre prismática que dispara haces de luz.',
    'fantasma_prisma': 'Espectro refractado que salta de un lado a otro.',
    'polilla': 'Polillas lunares atraídas por cualquier luz… incluida la tuya.',
    'escarabajo': 'Escarabajo de cuarzo que embiste con la cabeza.',
    'monje': 'Monje prismático de puños veloces y guardia perfecta.',
    'esqueleto': 'Huesos animados por la Noche Eterna. La luz sagrada los deshace.',
    'esq_arquero': 'Arquero esquelético. Sus flechas nunca se acaban.',
    'nigromante': 'Levanta a los muertos sin parar. Ve a por él primero.',
    'espectro': 'Alma en pena que atraviesa paredes para alcanzarte.',
    'caballero_maldito': 'Caballero condenado a servir a la Noche para siempre.',
    'templario': 'Templario caído que aún blande la luz… contra ti.',
    'inquisidor': 'Juzga y castiga con fuego sagrado.',
}
ENEMY_TIPS = {
    'melee': 'Combate cuerpo a cuerpo: retrocede tras su golpe y contraataca.',
    'ranged': 'Ataca a distancia: acércate rápido o cúbrete.',
    'tank': 'Mucha vida y defensa: rompe su postura con golpes fuertes.',
    'charger': 'Embiste: esquiva hacia un lado en el último momento.',
    'swarm': 'Ataca en grupo: usa golpes en área.',
    'teleporter': 'Se teletransporta: espera a que aparezca para golpear.',
    'exploder': 'Explota: mantén la distancia o acaba con él de lejos.',
    'caster': 'Lanza hechizos: interrúmpelo con aturdimientos.',
    'turret': 'Inmóvil: rodéalo para evitar sus disparos.',
    'summoner': 'Invoca aliados: mátalo antes que a ellos.',
    'healer': 'Cura a otros: es tu primer objetivo.',
    'splitter': 'Se divide al morir: prepárate para los fragmentos.',
    'burrower': 'Se esconde bajo tierra: muévete cuando tiemble el suelo.',
    'pattern': 'Sigue una secuencia de ataques: apréndela y castiga el final.',
}


def bestiary_pages():
    """[(título, [tipos de enemigo])] agrupados por bioma (cada enemigo en el primer bioma donde aparece)."""
    from data import BIOMES, ENEMIES
    seen = set()
    pages = []
    for b in (2, 3, 4, 5, 6, 7, 8, 9, 1):
        ks = [k for k in BIOMES[b]['enemies'] if k not in seen and k not in BESTIARY_SKIP]
        ks += [k for k, bb in BESTIARY_EXTRA.items() if bb == b and k not in seen]
        if ks:
            seen.update(ks)
            pages.append((BIOMES[b]['name'], ks))
    rest = [k for k, e in ENEMIES.items() if k not in seen and k not in BESTIARY_SKIP and e['ai'] not in ('minion', 'dummy')]
    if rest:
        pages.append(('Errantes', rest))
    return pages

# --------------------------------------------------------------------------- señales y gestos (D19)
# clase: (texto, color, duración)
PINGS = {
    'aqui': ('Aquí', (255, 235, 150), 6.0),
    'enemigo': ('¡Enemigo!', (255, 90, 80), 6.0),
    'botin': ('Botín', (130, 220, 255), 6.0),
    'ayuda': ('¡Ayuda!', (255, 120, 200), 8.0),
    'vamos': ('¡Vamos!', (160, 255, 150), 2.5),
    'marca': ('Marca', (120, 255, 200), 120.0),
}

# --------------------------------------------------------------------------- consumibles (D6) e invocaciones (D8)
# clave: (nombre, descripción, color, máximo, rareza, invocación)
CONSUMABLES = {
    'bomba': ('Bomba de fuego', 'Se lanza al cursor y estalla en llamas.', (255, 130, 50), 6, 1, False),
    'cuchillos': ('Cuchillos arrojadizos', 'Tres cuchillos en abanico que hacen sangrar.', (200, 200, 210), 9, 1, False),
    'aceite_fuego': ('Aceite ígneo', 'Tus golpes queman durante 40 s.', (255, 110, 40), 4, 1, False),
    'aceite_hielo': ('Aceite de escarcha', 'Tus golpes congelan durante 40 s.', (140, 210, 255), 4, 1, False),
    'aceite_rayo': ('Aceite de tormenta', 'Tus golpes electrizan durante 40 s.', (255, 240, 120), 4, 1, False),
    'furia': ('Poción de furia', '+25 % de daño durante 20 s.', (230, 60, 60), 3, 2, False),
    'piedra': ('Poción de piedra', 'Reduce el daño recibido un 30 % durante 15 s.', (170, 160, 140), 3, 2, False),
    'viento': ('Poción de viento', '+30 % de velocidad durante 15 s.', (150, 255, 200), 3, 2, False),
    'ceniza_lobos': ('Cenizas de la manada', 'Invoca tres lobos espectrales (35 s). Recarga 90 s.', (120, 220, 255), 1, 3, True),
    'ceniza_caballero': ('Cenizas del caballero', 'Invoca a un caballero espectral (45 s). Recarga 100 s.', (180, 200, 255), 1, 3, True),
    'ceniza_titere': ('Cenizas del gran títere', 'Invoca al gran títere (30 s). Recarga 120 s.', (230, 180, 255), 1, 4, True),
}
CONS_ORDER = list(CONSUMABLES)
SUMMONS = {'ceniza_lobos': ('lobo_espectral', 3, 35.0, 90.0), 'ceniza_caballero': ('caballero_espectral', 1, 45.0, 100.0),
           'ceniza_titere': ('titere_gigante', 1, 30.0, 120.0)}

# --------------------------------------------------------------------------- familias de talismanes (D7)
# familia: (nombre, color, texto de la pareja, bonificaciones {stat: valor en las unidades de calc_stats})
TAL_FAMILIES = {
    'bestia': ('Bestias', (230, 140, 80), '+10 % daño y +2 % robo de vida', {'dmg': 0.10, 'ls': 0.02}),
    'cielo': ('Cielo', (140, 220, 255), '+10 % velocidad y +8 % vel. de ataque', {'spd': 0.10, 'aspd': 0.08}),
    'tiempo': ('Tiempo', (200, 170, 255), '+12 % enfriamiento y +15 % carga de definitiva', {'cdr': 0.12, 'ult': 0.15}),
    'fortaleza': ('Fortaleza', (190, 190, 200), '+8 % reducción de daño y +20 % regen. de aguante', {'dr': 0.08, 'stregen': 0.20}),
    'sangre': ('Sangre', (230, 60, 80), '+20 % curación de frasco y +3 % robo de vida', {'flask': 0.20, 'ls': 0.03}),
    'fortuna': ('Fortuna', (255, 215, 90), '+25 % runas y +5 % prob. de crítico', {'runes': 0.25, 'crit': 0.05}),
    'sombra': ('Sombra', (150, 120, 200), '+10 % prob. de crítico y +6 % velocidad', {'crit': 0.10, 'spd': 0.06}),
}
TAL_FAMILY = {'jabali': 'bestia', 'garra': 'bestia', 'colmillo': 'sangre', 'pluma': 'cielo', 'ojo': 'cielo', 'viento': 'cielo',
              'reloj': 'tiempo', 'corazon': 'tiempo', 'escudo': 'fortaleza', 'tortuga': 'fortaleza', 'roble': 'fortaleza',
              'lagrima': 'sangre', 'oro': 'fortuna'}
TALISMAN_EXTRA = {
    'lobo': ('Colmillo de Lobo', 'aspd', 7, 'bestia'),
    'oso': ('Garra de Oso', 'hp', 14, 'bestia'),
    'cuerno': ('Cuerno de Uro', 'dmg', 7, 'bestia'),
    'nube': ('Lágrima de Nube', 'stregen', 18, 'cielo'),
    'trueno': ('Pluma del Trueno', 'crit', 5, 'cielo'),
    'luna': ('Medalla Lunar', 'ult', 18, 'tiempo'),
    'sol': ('Disco Solar', 'cdr', 8, 'tiempo'),
    'arena': ('Ampolla de Arena', 'aspd', 6, 'tiempo'),
    'muralla': ('Piedra de la Muralla', 'dr', 5, 'fortaleza'),
    'yunque': ('Yunque Diminuto', 'st', 14, 'fortaleza'),
    'caliz': ('Cáliz Agrietado', 'flask', 18, 'sangre'),
    'rubi': ('Rubí Sediento', 'ls', 3, 'sangre'),
    'trebol': ('Trébol de Cuatro Hojas', 'crit', 5, 'fortuna'),
    'dado': ('Dado Cargado', 'runes', 12, 'fortuna'),
    'herradura': ('Herradura de Plata', 'spd', 5, 'fortuna'),
    'mascara': ('Máscara sin Rostro', 'crit', 6, 'sombra'),
    'velo': ('Velo Nocturno', 'spd', 6, 'sombra'),
    'daga': ('Daga Ceremonial', 'dmg', 7, 'sombra'),
}
for _k, (_n, _s, _v, _f) in TALISMAN_EXTRA.items():
    TAL_FAMILY[_k] = _f


def tal_pair(tals):
    """Familia activa si los dos talismanes equipados son de la misma familia (o None)."""
    ks = [t['k'] for t in tals if t and t.get('t') == 't']
    if len(ks) == 2 and TAL_FAMILY.get(ks[0]) and TAL_FAMILY.get(ks[0]) == TAL_FAMILY.get(ks[1]):
        return TAL_FAMILY[ks[0]]
    return None

# --------------------------------------------------------------------------- clima (D17)
# clave: (nombre, aviso al empezar, efecto (texto del HUD), peso)
WEATHERS = {
    'despejado': ('Despejado', 'El cielo se despeja', '', 40),
    'lluvia': ('Lluvia', 'Empieza a llover', 'Fuego -25 %  ·  Rayo +20 %', 25),
    'tormenta': ('Tormenta', 'Se desata una tormenta: ¡cuidado con los rayos!', 'Fuego -25 %  ·  Rayo +20 %  ·  Caen rayos', 15),
    'niebla': ('Niebla', 'Una niebla espesa cubre la isla', 'Poca visibilidad  ·  Crítico +8 %', 20),
}
# variantes según el bioma en el que estás cuando llueve
WX_BIOME = {6: ('ventisca', 'Ventisca', 'Velocidad -12 %  ·  Regen. de aguante -20 %'),
            5: ('arena', 'Tormenta de arena', 'Velocidad -10 %  ·  Poca visibilidad'),
            7: ('ceniza', 'Lluvia de ceniza', 'Fuego +25 %')}

# --------------------------------------------------------------------------- cazadores de la noche (D12)
HUNTERS = {
    'cazador_hoja': {'n': 'Cazador de la Noche', 'hp': 420, 'dmg': 17, 'spd': 205, 'r': 14, 'ai': 'pattern', 'move': 'duel',
                     'shape': 'humanoid', 'style': 'duelista', 'col': (40, 30, 50), 'col2': (200, 40, 70), 'wpn': 'katana',
                     'pats': ['combo3', 'sidestep', 'lunge', 'vanish_stab', 'guard'], 'cd': 0.9, 'rng': 40, 'wu': 0.25,
                     'runes': 380, 'human': True, 'hunter': True},
    'cazador_arco': {'n': 'Cazadora de la Noche', 'hp': 330, 'dmg': 20, 'spd': 190, 'r': 14, 'ai': 'pattern', 'move': 'kite',
                     'keep': 320, 'shape': 'humanoid', 'style': 'ballestero', 'col': (36, 40, 46), 'col2': (160, 40, 60),
                     'wpn': 'arco', 'pats': ['snipe', 'retreat_shot', 'knives', 'smoke'], 'cd': 1.1, 'rng': 40, 'wu': 0.25,
                     'runes': 380, 'human': True, 'hunter': True},
    'cazador_brujo': {'n': 'Brujo de la Noche', 'hp': 350, 'dmg': 17, 'spd': 175, 'r': 14, 'ai': 'pattern', 'move': 'kite',
                      'keep': 280, 'shape': 'humanoid', 'style': 'brujo', 'col': (50, 24, 60), 'col2': (230, 80, 120),
                      'wpn': 'vara', 'pats': ['orb_ring', 'curse_lines', 'blink', 'fire_trail'], 'cd': 1.3, 'rng': 40, 'wu': 0.25,
                      'elem': 'fuego', 'runes': 380, 'human': True, 'hunter': True},
}
HUNTER_NAMES = ['Varek el Despiadado', 'Ysolde la Silenciosa', 'Morgath sin Sombra', 'Elric Mano Gris', 'Sira de las Cenizas',
                'Thane el Último', 'Brena Ojos de Lobo', 'Corvin el Paciente']
ENEMY_LORE.update({
    'cazador_hoja': 'Peregrinos que juraron servir a la Noche a cambio de no morir nunca. Cazan a quienes intentan apagarla.',
    'cazador_arco': 'Acecha desde lejos y no falla dos veces. Si la pierdes de vista, ya es tarde.',
    'cazador_brujo': 'Brujos que beben de la Noche Eterna. Aparecen y desaparecen entre llamas negras.',
})
WORLD_EVENTS['cazador'] = ('CAZADOR DE LA NOCHE', 'Alguien te persigue', (255, 60, 90), 0)
EVENT_NAMES['cazador'] = 'Cazador de la noche'

# --------------------------------------------------------------------------- reto diario (D14)


def daily_today():
    import time
    return time.strftime('%Y-%m-%d')


def daily_seed(date):
    import hashlib
    return int(hashlib.sha256(('nocturna-' + date).encode()).hexdigest()[:8], 16) & ((1 << 30) - 1)


def daily_pacts(date):
    import random
    r = random.Random(daily_seed(date))
    return sorted(r.sample([k for k in PACT_ORDER if k != 'ciego'], 2), key=PACT_ORDER.index)

# --------------------------------------------------------------------------- obras del Bastión (D16)
# clave: (nombre, efecto, coste en Ecos, casilla del Bastión donde se dibuja)
OBRAS = {
    'jardin': ('Jardín de lágrimas', 'Los frascos curan un 10 % más.', 600, (69, 33)),
    'taller': ('Taller de la herrera', 'Empiezas cada expedición con 2 bombas y 3 cuchillos.', 800, (22, 40)),
    'establo': ('Establo espectral', 'Tu caballo aguanta un 30 % más.', 700, (70, 54)),
    'capilla': ('Capilla de las cenizas', 'Empiezas cada expedición con unas cenizas de invocación al azar.', 1400, (54, 65)),
    'observatorio': ('Observatorio', 'El mapa muestra los cofres de la isla.', 1000, (60, 19)),
    'biblioteca': ('Biblioteca ampliada', 'El bestiario revela historia y debilidad a las 5 bajas.', 900, (67, 66)),
    'murallas': ('Murallas reforzadas', 'Recibes un 5 % menos de daño.', 1800, (44, 70)),
}
OBRA_ORDER = list(OBRAS)
