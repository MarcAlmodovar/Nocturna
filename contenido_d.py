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
    'ahogado_gris': 'La columna que vino a la Cosecha de Aguaclara. Se ahogó en la Calzada en fila de a cuatro, y aún marcha.',
    'buzo': 'Bajan a la Ciudad hundida a buscar lo que se tragó la reina, para que el Gremio de la Bolsa lo subaste.',
    'buzo_ballestero': 'Cubre a los buzos del Gremio desde las azoteas. Cobra aunque los buzos no vuelvan.',
    'capitan_ahogado': 'Ambrosio, el capitán del puerto de Aguaclara. Se ató a su ancla para no dejar su barco. El barco no está.',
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
    rest = [k for k, e in ENEMIES.items() if k not in seen and k not in BESTIARY_SKIP and e['ai'] not in ('minion', 'dummy', 'flee')]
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
    # modo historia (server_fauna.py): lo que dejan los animales que cazas
    'carne': ('Carne de caza', 'Recuperas un 30 % de la vida poco a poco durante 10 s.', (196, 110, 90), 8, 1, False),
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

# --------------------------------------------------------------------------- catacumbas y trampas (D3)
# clase: (periodo, ventana activa al final del periodo)
TRAP_TIMING = {'pinchos': (2.6, 0.7), 'flechas': (2.2, 0.0), 'llamas': (3.4, 0.0)}

# --------------------------------------------------------------------------- zonas especiales (D4)
ZONE_INFO = {
    'coliseo': ('Coliseo olvidado', 'Pisa el centro de la arena para empezar la prueba: tres oleadas de campeones.', (230, 190, 110)),
    'torre': ('Torre del mago', 'Rompe los tres cristales y vence al hechicero para romper el sello del tesoro.', (170, 140, 255)),
    'hundida': ('Ciudad hundida', 'Los ahogados no dejan de levantarse mientras estés en sus aguas. Saquea las islas.', (90, 170, 200)),
    'setas': ('Bosque de setas', 'Las setas gigantes sueltan esporas venenosas si te acercas. Las doradas curan.', (200, 120, 230)),
}
COLISEO_POOL = ['caballero_maldito', 'templario', 'espadachin', 'capitan', 'golem_magma', 'yeti', 'inquisidor', 'caballero_ceniza',
                'guardia_norte', 'jabali', 'esq_arquero', 'ballestero', 'bruja']

# --------------------------------------------------------------------------- enemigos nuevos por bioma (D11)
# 'trait': rasgo propio que aplica server_d (caparazon, drenar, furia, rastro, estallido, ralentiza)
# 'bio': {bioma: peso} para meterlos en las tablas de BIOMES
ENEMIES_D = {
    # Costa (1)
    'cangrejo': dict(n='Cangrejo acorazado', hp=110, dmg=14, spd=120, r=16, ai='melee', shape='scorpion', col=(190, 80, 60), col2=(240, 200, 170),
                     rng=42, cd=1.5, wu=0.4, runes=26, trait='caparazon', bio={1: 3}),
    'pirata': dict(n='Pirata naufragado', hp=62, dmg=12, spd=150, r=14, ai='ranged', shape='humanoid', style='bandido', col=(60, 80, 120),
                   col2=(150, 40, 40), wpn='daga', proj='cuchillo', pspd=480, keep=230, rng=380, cd=1.9, wu=0.45, runes=24, bio={1: 2}),
    # Praderas (2)
    'cuervo': dict(n='Bandada de cuervos', hp=22, dmg=6, spd=270, r=12, ai='swarm', shape='flyer', style='polilla', col=(40, 40, 50),
                   col2=(20, 20, 26), rng=22, cd=0.7, wu=0.05, runes=10, trait='ralentiza', bio={2: 2, 9: 1}),
    'lancero': dict(n='Lancero de la marca', hp=95, dmg=19, spd=140, r=15, ai='charger', shape='humanoid', style='caballero', col=(150, 140, 110),
                    col2=(60, 90, 140), wpn='lanza', rng=340, cd=3.2, wu=0.8, cspd=620, runes=34, bio={2: 2}),
    # Bosque (3)
    'oso': dict(n='Oso del bosque', hp=260, dmg=24, spd=120, r=21, ai='tank', shape='quad', style='jabali', col=(80, 56, 40), rng=70, cd=2.2,
                wu=0.7, slam=90, runes=62, trait='furia', bio={3: 2, 6: 1}),
    'enredadera': dict(n='Enredadera estranguladora', hp=120, dmg=11, spd=0, r=16, ai='turret', shape='turret', style='cristal', col=(60, 120, 50),
                       col2=(150, 200, 80), proj='espina', pspd=440, np=3, spread=0.4, aim=True, rng=400, cd=1.9, wu=0.5, elem='veneno',
                       runes=30, trait='ralentiza', bio={3: 2}),
    # Ciénaga (4)
    'sanguijuela': dict(n='Sanguijuela gigante', hp=70, dmg=10, spd=150, r=14, ai='burrower', shape='worm', col=(80, 50, 60), rng=50,
                        cd=1.6, wu=0.4, aoe=60, runes=26, trait='drenar', bio={4: 3}),
    'golem_lodo': dict(n='Gólem de lodo', hp=280, dmg=22, spd=85, r=23, ai='tank', shape='big', style='treant', col=(70, 80, 50),
                       col2=(120, 150, 60), rng=80, cd=2.6, wu=1.0, slam=100, elem='veneno', runes=70, trait='rastro', bio={4: 2}),
    # Desierto (5)
    'chacal': dict(n='Chacal de las dunas', hp=40, dmg=9, spd=225, r=13, ai='melee', shape='quad', style='lobo', col=(190, 150, 90), rng=34,
                   cd=1.0, wu=0.25, runes=15, bio={5: 3}),
    'djinn': dict(n='Djinn de arena', hp=90, dmg=16, spd=170, r=14, ai='caster', shape='ghost', col=(230, 190, 110), col2=(255, 230, 160),
                  keep=300, rng=420, cd=2.4, wu=0.5, aoe=85, elem='rayo', runes=44, bio={5: 2}),
    # Cumbres (6)
    'arpia_hielo': dict(n='Arpía de escarcha', hp=58, dmg=11, spd=210, r=13, ai='ranged', shape='flyer', style='imp', col=(150, 200, 240),
                        col2=(60, 90, 140), proj='hielo', pspd=500, keep=260, rng=420, cd=1.7, wu=0.35, elem='hielo', runes=34,
                        trait='ralentiza', bio={6: 2}),
    'mamut': dict(n='Mamut de las cumbres', hp=420, dmg=32, spd=90, r=27, ai='charger', shape='big', style='yeti', col=(110, 90, 80),
                  col2=(230, 230, 220), rng=360, cd=4.0, wu=1.0, cspd=520, runes=110, trait='furia', bio={6: 1}),
    # Volcán (7)
    'perro_infernal': dict(n='Perro infernal', hp=60, dmg=14, spd=215, r=14, ai='melee', shape='quad', style='lobo', col=(80, 30, 26),
                           col2=(255, 120, 30), rng=36, cd=1.1, wu=0.3, elem='fuego', glow=True, runes=26, trait='estallido', bio={7: 3}),
    'fundidor': dict(n='Fundidor de escoria', hp=140, dmg=20, spd=110, r=16, ai='ranged', shape='humanoid', style='armadura', col=(70, 50, 44),
                     col2=(255, 130, 40), wpn='martillo', proj='bolafuego', pspd=360, keep=300, rng=420, cd=2.6, wu=0.7, elem='fuego',
                     runes=48, trait='rastro', bio={7: 2}),
    # Cristal (8)
    'prisma_vivo': dict(n='Prisma vivo', hp=96, dmg=12, spd=110, r=17, ai='splitter', shape='blob', col=(200, 150, 255), rng=34, cd=1.4,
                        wu=0.4, split='polilla', nsplit=2, glow=True, runes=30, trait='caparazon', bio={8: 2}),
    'arquero_cristal': dict(n='Arquero de cuarzo', hp=64, dmg=12, spd=140, r=13, ai='ranged', shape='humanoid', style='cristal',
                            col=(180, 160, 240), col2=(240, 220, 255), wpn='arco', proj='cristal', pspd=560, np=3, spread=0.25, keep=300,
                            rng=440, cd=2.0, wu=0.5, runes=36, bio={8: 2}),
    # Necrópolis (9)
    'gul': dict(n='Gul famélico', hp=66, dmg=13, spd=200, r=13, ai='melee', shape='humanoid', style='zombi', col=(110, 120, 100),
                col2=(60, 40, 40), wpn='punos', rng=36, cd=1.0, wu=0.25, undead=True, runes=26, trait='drenar', bio={9: 3}),
    'banshee': dict(n='Banshee', hp=80, dmg=15, spd=160, r=13, ai='caster', shape='ghost', col=(200, 220, 240), col2=(120, 140, 200),
                    keep=300, rng=420, cd=2.5, wu=0.5, aoe=90, elem='sombra', undead=True, runes=42, trait='ralentiza', bio={9: 2}),
}
TRAIT_NAMES = {'caparazon': 'Caparazón: el daño de frente se reduce mucho; rodéalo.',
               'drenar': 'Se cura con cada golpe que te da.',
               'furia': 'Con poca vida entra en furia: más rápido y más fuerte.',
               'rastro': 'Deja un rastro dañino por donde pasa.',
               'estallido': 'Estalla al morir; apártate.',
               'ralentiza': 'Sus golpes te ralentizan.'}
ENEMY_LORE.update({
    'cangrejo': 'Los náufragos dicen que se comen los cascos hundidos para hacerse el caparazón.',
    'pirata': 'Su barco se hundió hace siglos. Él aún no se ha dado cuenta.',
    'cuervo': 'Siguen a las expediciones esperando a que alguien caiga.',
    'lancero': 'Guardias de la antigua marca de Limhaven. Su carga atraviesa escudos.',
    'oso': 'Duerme entre los ents. Despertarlo es mala idea; enfurecerlo, peor.',
    'enredadera': 'Raíces que han aprendido a escupir espinas.',
    'sanguijuela': 'Bajo el barro, esperando sangre caliente.',
    'golem_lodo': 'La ciénaga, harta de que la pisen, se levantó.',
    'chacal': 'Cazan en grupo y nunca persiguen solos.',
    'djinn': 'Un deseo mal formulado, atado a la arena para siempre.',
    'arpia_hielo': 'Anidan en las cumbres y caen sobre los viajeros con la ventisca.',
    'mamut': 'La montaña tiembla cuando carga.',
    'perro_infernal': 'Las brasas de su interior no aguantan dentro cuando muere.',
    'fundidor': 'Cultistas que se fundieron con su propia armadura.',
    'prisma_vivo': 'Si lo partes, la luz que guarda sale volando.',
    'arquero_cristal': 'Sus flechas se astillan en tres al salir del arco.',
    'gul': 'Nunca está lleno.',
    'banshee': 'Su lamento hiela la sangre y las piernas.',
})
# la guarnición del Castillo Gris (modo historia, castillo.py)
ENEMY_LORE.update({
    'gris_soldado': 'Se criaron en el orfanato de la Guardia, como tú. A ellos nadie les dijo que podían bajar el arma.',
    'gris_ballestero': 'Desde las almenas del Castillo Gris se ve todo el camino de Brezal. Ellos lo miran todo el día.',
    'gris_lancero': 'Escoltan los carros de la Cosecha hasta Solmeria. Nunca miran dentro.',
    'cazarrecompensas': 'Llevan tu cartel doblado en el cinto. Cien coronas: el Rey paga bien y no pregunta.',
    'cazarrecompensas_arco': 'Prefieren no acercarse. El cartel no dice si te quieren entero.',
    'sabueso_rey': 'Perros de caza de la Perrera Real, con collar de oro. Comen lo que sobra en el foso. Siempre sobra algo.',
    'gris_montero': 'Ilario lleva la Perrera desde hace treinta Cosechas. Apunta en un libro lo que come el perro del Rey. Tiene buena letra.',
    'gris_carcelero': 'Bodo guarda las llaves de los calabozos desde hace veinte Cosechas. Le gusta oír llorar a los niños: dice que así sabe que siguen vivos.',
    # 2026-12-12, el Castillo Gris entero (castillo.py, CASTILLO.md)
    'gris_carretero': 'Llevan los carros de la Cosecha a Solmeria. Cobran cuatro reales por cada niño que llega vivo; por eso les dan de comer.',
    'gris_sargento': 'Ivo cuenta a los niños de la Cosecha con tiza en una tablilla. Lo que no cabe en la tablilla no existe.',
    'gris_cuervero': 'Tobías cuida los cuervos de la castellana desde que era un niño de la Cosecha. Es lo único que ella le ha dejado querer.',
    'gris_caballero': 'La guardia de la castellana: capa de plumas negras y un cuervo de hierro en el yelmo. No suben al patio de abajo.',
})
ENEMY_TIPS.update({k: TRAIT_NAMES[v['trait']] for k, v in ENEMIES_D.items() if v.get('trait')})

# --------------------------------------------------------------------------- personajes y encargos (D18)
# Cada isla tiene 4 de estos personajes. Sus encargos se eligen al azar entre los tipos que admiten.
# 'lines': saludo la primera vez; 'known': saludo cuando ya te conoce (encargos cumplidos en otras expediciones).
NPCS = {
    'irina': dict(name='Irina', title='la cartógrafa', col=(70, 110, 140), col2=(220, 200, 150), style='nomada', wpn='vara',
                  lines=['¿Otra expedición? Bien. Necesito ojos donde mis mapas se quedan en blanco.',
                         'Esta isla cambia cada noche. Yo la dibujo igual.'],
                  known=['¡Mi explorador favorito! Tengo un hueco en el mapa con tu nombre.',
                         'Tus notas de la última vez me valieron tres mapas nuevos.'],
                  quests=['zona', 'entrega', 'cofres'], thanks='Perfecto. Esto va directo al atlas.'),
    'odo': dict(name='Hermano Odo', title='el penitente', col=(90, 80, 70), col2=(200, 180, 140), style='monje', wpn='baston',
                lines=['La Noche no perdona, pero a veces escucha. Ayúdame a apaciguar esta tierra.',
                       'Rezo por los que cayeron aquí. Y por los que caerán.'],
                known=['Has vuelto. La Llama aún te guarda, entonces.',
                       'Mis rezos te acompañaron. Parece que funcionaron.'],
                quests=['caza', 'elite', 'entrega'], thanks='Que la Llama te lo pague. Yo solo tengo esto.'),
    'vex': dict(name='Vex', title='la cazarrecompensas', col=(60, 50, 50), col2=(170, 40, 40), style='asesino', wpn='daga',
                lines=['Hay precio sobre ciertas cabezas. Yo no tengo tiempo para todas. ¿Tú?',
                       'Trabajo limpio, pago limpio. Sin preguntas.'],
                known=['Mira quién sigue vivo. Tengo trabajo para gente que sigue viva.',
                       'La última recompensa la cobraste rápido. Repetimos.'],
                quests=['elite', 'caza', 'caza'], thanks='Buen trabajo. Tu parte, como acordamos.'),
    'mirla': dict(name='Mirla', title='la herbolaria', col=(80, 120, 60), col2=(220, 190, 120), style='druida', wpn='vara',
                  lines=['Las plantas de esta isla curan y matan a partes iguales. Me falta material.',
                         'Si ves algo raro creciendo, tráemelo. Sin lamerlo.'],
                  known=['¡Mis manos de confianza! Las pociones de la última vez salieron estupendas.',
                         'Te he guardado una infusión. Bueno, la mitad.'],
                  quests=['entrega', 'cofres', 'caza'], thanks='Maravilloso. Toma, para el camino.'),
    'aldren': dict(name='Sir Aldren', title='el caballero caído', col=(110, 110, 120), col2=(60, 80, 140), style='caballero', wpn='espada',
                   lines=['Juré proteger esta isla y fallé. Quizá contigo aún pueda cumplirlo.',
                          'Mi escudo está roto, pero mi palabra no.'],
                   known=['Compañero. Es un honor volver a luchar a tu lado.',
                          'He contado a todos lo que hiciste. Nadie me cree.'],
                   quests=['zona', 'elite', 'caza'], thanks='Has hecho lo que yo no pude. Acepta esto.'),
    'pim': dict(name='Pim', title='el buhonero', col=(140, 100, 60), col2=(90, 60, 40), style='bandido', wpn=None,
                lines=['¡Psst! Se me ha caído un paquete. Bueno, me lo robaron. Bueno, lo perdí jugando.',
                       'Si me haces un favor, te hago un precio. Uno bueno. Casi.'],
                known=['¡Mi cliente preferido! No le digas a los demás que tengo preferidos.',
                       'He oído que eres bueno encontrando cosas. Yo soy bueno perdiéndolas.'],
                quests=['entrega', 'cofres', 'zona'], thanks='¡Eres un sol! Esto es para ti, de verdad, gratis. Casi.'),
}
NPC_ORDER = list(NPCS)
QUEST_DESC = {
    'caza': 'Elimina {n} × {target}',
    'elite': 'Derrota a {n} enemigo{pl} de élite',
    'zona': 'Supera {target}',
    'cofres': 'Abre {n} cofres',
    'entrega': 'Recupera {target} y tráelo',
}
QUEST_ITEMS = ['el paquete de Pim', 'un mapa antiguo', 'un relicario', 'una seta lunar', 'un diario empapado', 'una brújula rota']
QUEST_ITEM_FOR = {'pim': 'el paquete de Pim', 'irina': 'un mapa antiguo', 'odo': 'un relicario', 'mirla': 'una seta lunar'}
QUEST_ECOS = 40
