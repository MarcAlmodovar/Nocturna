# -*- coding: utf-8 -*-
"""Datos del juego: constantes, biomas, personajes, armas, enemigos y jefes."""
import random

TILE = 32
MAP_W = MAP_H = 432
CHUNK = 16
TICK = 1 / 30
PORT = 5555
DISCOVERY_PORT = 5556
VERSION = 1

# ---------------------------------------------------------------- tiles
(T_DEEP, T_SHALLOW, T_SAND, T_GRASS, T_FOREST, T_SWAMP, T_DESERT, T_SNOW, T_ICE,
 T_ASH, T_LAVA, T_CRYSTAL, T_CURSED, T_ROCK, T_ROAD, T_FLOOR, T_WALL, T_BRIDGE) = range(18)
# 2026-12-09, montañas que se suben (mundo.py): acantilado o reborde de un escalón (macizo) y escalones tallados en la roca
T_CLIFF, T_STAIRS = 18, 19
# 2026-12-09, plantas (plantas.py): lo que no es nada, alrededor de los interiores que hay bajo el mundo
T_VOID = 20

SOLID_TILES = {T_DEEP, T_ROCK, T_WALL, T_CLIFF, T_VOID}
TILE_SPEED = {T_SHALLOW: 0.62, T_SWAMP: 0.85, T_SNOW: 0.92, T_LAVA: 0.7, T_ROAD: 1.12, T_BRIDGE: 1.1, T_FLOOR: 1.05, T_STAIRS: 0.8}
TILE_COLORS = {
    T_DEEP: (20, 44, 86), T_SHALLOW: (44, 96, 138), T_SAND: (204, 186, 134), T_GRASS: (84, 138, 62),
    T_FOREST: (44, 92, 48), T_SWAMP: (66, 80, 50), T_DESERT: (214, 174, 108), T_SNOW: (224, 230, 238),
    T_ICE: (168, 208, 232), T_ASH: (70, 60, 58), T_LAVA: (232, 92, 24), T_CRYSTAL: (84, 66, 126),
    T_CURSED: (56, 50, 60), T_ROCK: (104, 98, 92), T_ROAD: (146, 124, 92), T_FLOOR: (118, 112, 104),
    T_WALL: (74, 70, 66), T_BRIDGE: (124, 88, 56), T_CLIFF: (96, 90, 84), T_STAIRS: (134, 126, 114),
    T_VOID: (6, 6, 9),
}

# ---------------------------------------------------------------- decor
(D_NONE, D_TREE, D_PINE, D_DEADTREE, D_PALM, D_CACTUS, D_ROCK, D_BOULDER, D_CRYSTAL, D_TOMB,
 D_MUSHROOM, D_BUSH, D_FLOWERS, D_TUFT, D_BONES, D_REEDS, D_ICESPIKE, D_OBSIDIAN, D_TENT,
 D_CAMPFIRE, D_PILLAR, D_STATUE, D_BIGTREE, D_SNOWPINE, D_GLOWSHROOM) = range(25)
D_STUMP, D_RUBBLE = 25, 26
# piezas de los pueblos (modo historia; las dibuja gfx_pueblo.py)
(D_FENCE_H, D_FENCE_V, D_WELL, D_STALL, D_BARREL, D_CRATES, D_HAY, D_CART, D_LAMP, D_BENCH, D_SIGN, D_ANVIL, D_HERBS,
 D_CROPS) = range(27, 41)
VILLAGE_DECOR = set(range(27, 41)) | set(range(43, 57))
D_MILLBASE = 41        # el pie de una torre (molino, faro) o de un barco en la grada: macizo e invisible (client_casas.py)
D_COBBLE, D_FOUNTAIN = 42, 43       # empedrado de las calles de ciudad (suelo) y fuente de plaza
D_DUMMY, D_RACK, D_JARS = 44, 45, 46  # muñeco de entrenamiento, armero y tinajas (Arena Eterna)
D_BED, D_TABLE, D_HEARTH, D_SHELF, D_PEDESTAL, D_ALTAR = 47, 48, 49, 50, 51, 52   # muebles de la casa (casas.py)
D_PORTCULLIS, D_GALLOWS, D_LEVER, D_BARS = 53, 54, 55, 56     # el Castillo Gris (castillo.py): rastrillo, horca, palanca, reja
# 2026-12-09, el mundo nuevo: árbol gigante (copa de 4–5 casillas, solo el tronco estorba), tronco caído y helechos
D_GIANTTREE, D_LOG, D_FERN = 57, 58, 59
# 2026-12-09, plantas: escalera que baja (boca oscura) y que sube (peldaños contra el muro); se pisan para cambiar de planta
D_STAIR_DN, D_STAIR_UP = 60, 61
# el Salón de los Cuervos (castillo.py): la alfombra de la Castellana (suelo, se pisa) y las perchas de sus cuervos
D_RUG, D_PERCH = 62, 63
VILLAGE_DECOR |= {D_PERCH}
# Acto II, el Embarcadero de los Sanguijuela (sitios.py): la barca blanca de la Catedral y las estacas de la Ciénaga
D_BOAT, D_STAKE = 64, 65
VILLAGE_DECOR |= {D_BOAT, D_STAKE}
# el mundo podrido (corrupcion.py, 2026-12-11): bultos y raíces de carne donde la tierra está reventada o cayó un Resquicio
D_FLESH = 66
# Acto II, la Catedral de la Llama Velada (catedral.py): los santos de cera (niños sellados en cera, de pie, con una vela
# entre las manos) y los cirios de la Iglesia (un candelabro de hierro con velas que no se apagan)
D_WAX, D_CANDLES = 67, 68
VILLAGE_DECOR |= {D_WAX, D_CANDLES}
# la Catedral grande (2026-12-11): el órgano del Coro Alto y las campanas del Campanario
D_ORGAN, D_BELL = 69, 70
VILLAGE_DECOR |= {D_ORGAN, D_BELL}
# el laboratorio de santos (II-e2): la tina de cera caliente, con su polea, y el molde roto (el de Ébano: se rajó)
D_VAT, D_MOLD = 71, 72
VILLAGE_DECOR |= {D_VAT, D_MOLD}
# la Ciudad hundida (II-g, hundida.py): el tejado de una casa de Aguaclara que asoma del agua
D_ROOF = 73
VILLAGE_DECOR |= {D_ROOF}
# Acto III, el Desierto de Ceniza Dorada (III-a): un santo de cera derretido por el sol, las costillas (izquierda y derecha)
# y la calavera del Devorador muerto, y las dunas pequeñas (esas se pisan)
D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_DUNE = 74, 75, 76, 77, 78
D_STORM = 79      # el muro de tormenta de la Garganta (III-b): no se pasa; lo que se ve lo dibuja client_zahir.py
VILLAGE_DECOR |= {D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_DUNE, D_STORM}
# vida de los elementos destructibles y en qué se convierten al romperse
DECOR_HP = {D_TREE: 60, D_BIGTREE: 170, D_GIANTTREE: 400, D_LOG: 90, D_PINE: 55, D_SNOWPINE: 55, D_DEADTREE: 25, D_PALM: 45, D_CACTUS: 30, D_BOULDER: 110,
            D_CRYSTAL: 80, D_TOMB: 60, D_ICESPIKE: 45, D_OBSIDIAN: 130, D_TENT: 35, D_PILLAR: 200, D_STATUE: 200, D_BUSH: 4,
            D_MUSHROOM: 4, D_GLOWSHROOM: 4, D_REEDS: 2, D_ROCK: 18}
DECOR_BREAK = {D_TREE: D_STUMP, D_BIGTREE: D_STUMP, D_GIANTTREE: D_STUMP, D_LOG: D_NONE, D_PINE: D_STUMP, D_SNOWPINE: D_STUMP, D_PALM: D_STUMP, D_DEADTREE: D_NONE,
               D_BOULDER: D_RUBBLE, D_OBSIDIAN: D_RUBBLE, D_PILLAR: D_RUBBLE, D_STATUE: D_RUBBLE, D_TOMB: D_RUBBLE, D_CRYSTAL: D_RUBBLE,
               D_ICESPIKE: D_NONE, D_TENT: D_NONE}
DECOR_MAT = {D_TREE: 'madera', D_BIGTREE: 'madera', D_GIANTTREE: 'madera', D_LOG: 'madera', D_FERN: 'planta', D_PINE: 'madera', D_SNOWPINE: 'madera', D_DEADTREE: 'madera', D_PALM: 'madera',
             D_TENT: 'tela', D_CACTUS: 'planta', D_BUSH: 'planta', D_MUSHROOM: 'planta', D_GLOWSHROOM: 'planta', D_REEDS: 'planta',
             D_CRYSTAL: 'cristal', D_ICESPIKE: 'hielo'}
SOLID_DECOR = {D_TREE, D_PINE, D_DEADTREE, D_PALM, D_CACTUS, D_BOULDER, D_CRYSTAL, D_TOMB, D_ICESPIKE,
               D_OBSIDIAN, D_TENT, D_PILLAR, D_STATUE, D_BIGTREE, D_SNOWPINE, D_GIANTTREE, D_LOG,
               D_FENCE_H, D_FENCE_V, D_WELL, D_STALL, D_BARREL, D_CRATES, D_HAY, D_CART, D_LAMP, D_SIGN, D_ANVIL, D_MILLBASE, D_FOUNTAIN, D_DUMMY, D_RACK, D_JARS,
               D_BED, D_TABLE, D_HEARTH, D_SHELF, D_PEDESTAL, D_ALTAR, D_PORTCULLIS, D_GALLOWS, D_LEVER, D_BARS, D_PERCH,
               D_BOAT, D_STAKE, D_WAX, D_CANDLES, D_ORGAN, D_BELL, D_VAT, D_MOLD, D_ROOF, D_MELT, D_RIB_L, D_RIB_R, D_SKULL, D_STORM}

# ---------------------------------------------------------------- biomas
(B_OCEAN, B_BEACH, B_PLAINS, B_FOREST, B_SWAMP, B_DESERT, B_SNOW, B_VOLCANO, B_CRYSTAL, B_CURSED,
 B_MOUNTAIN) = range(11)

BIOMES = {
    B_OCEAN: dict(name='Mar Sombrío', tier=1, ground=T_DEEP, weather=None, enemies={}),
    B_BEACH: dict(name='Costa', tier=1, ground=T_SAND, weather=None, enemies={'lobo': 3, 'bandido': 2}),
    B_PLAINS: dict(name='Praderas de Limhaven', tier=1, ground=T_GRASS, weather='polen',
                   enemies={'lobo': 4, 'bandido': 3, 'arquero': 2, 'jabali': 3, 'capitan': 1, 'espadachin': 2, 'ballestero': 2, 'comandante': 1},
                   decor=[(D_TUFT, .10), (D_FLOWERS, .05), (D_TREE, .025), (D_BUSH, .03), (D_ROCK, .01), (D_BOULDER, .004)]),
    B_FOREST: dict(name='Bosque Umbrío', tier=1, ground=T_FOREST, weather='luciernagas',
                   enemies={'arana': 3, 'treant': 2, 'hongo': 3, 'duende': 4, 'druida': 1, 'acechador': 2, 'ballestero': 1},
                   decor=[(D_TREE, .022), (D_BIGTREE, .006), (D_BUSH, .05), (D_FERN, .09), (D_MUSHROOM, .012), (D_TUFT, .07),
                          (D_FLOWERS, .012), (D_LOG, .003), (D_ROCK, .006)]),
    B_SWAMP: dict(name='Ciénaga Podrida', tier=2, ground=T_SWAMP, weather='esporas',
                  enemies={'limo': 3, 'ahogado': 3, 'sapo': 2, 'bruja': 1, 'mosquitos': 3, 'hereje': 2, 'acechador': 1},
                  decor=[(D_REEDS, .10), (D_DEADTREE, .04), (D_MUSHROOM, .03), (D_GLOWSHROOM, .015), (D_TUFT, .05)]),
    B_DESERT: dict(name='Desierto de Ceniza Dorada', tier=2, ground=T_DESERT, weather='arena',
                   enemies={'escorpion': 3, 'gusano': 2, 'momia': 3, 'nomada': 2, 'sacerdote_sol': 1, 'danzarin': 2, 'acechador': 1},
                   decor=[(D_CACTUS, .025), (D_ROCK, .03), (D_BONES, .015), (D_BOULDER, .008), (D_PALM, .004), (D_DUNE, .012)]),
    B_SNOW: dict(name='Cumbres Gélidas', tier=2, ground=T_SNOW, weather='nieve',
                 enemies={'lobo_escarcha': 4, 'yeti': 2, 'mago_hielo': 2, 'totem_hielo': 1, 'espiritu_nieve': 2, 'guardia_norte': 2, 'ballestero': 1},
                 decor=[(D_SNOWPINE, .05), (D_ICESPIKE, .012), (D_ROCK, .02), (D_BOULDER, .006)]),
    B_VOLCANO: dict(name='Fauces del Volcán', tier=3, ground=T_ASH, weather='brasas',
                    enemies={'diablillo': 3, 'golem_magma': 2, 'salamandra': 2, 'brasa': 3, 'cultista': 1, 'caballero_ceniza': 2, 'piro_renegado': 2},
                    decor=[(D_OBSIDIAN, .03), (D_ROCK, .03), (D_DEADTREE, .02), (D_BONES, .01)]),
    B_CRYSTAL: dict(name='Bosque Cristalino', tier=3, ground=T_CRYSTAL, weather='destellos',
                    enemies={'golem_cristal': 2, 'centinela': 1, 'fantasma_prisma': 2, 'polilla': 4, 'escarabajo': 2, 'monje': 3},
                    decor=[(D_CRYSTAL, .07), (D_GLOWSHROOM, .03), (D_TUFT, .04), (D_ROCK, .01)]),
    B_CURSED: dict(name='Necrópolis Maldita', tier=3, ground=T_CURSED, weather='niebla',
                   enemies={'esqueleto': 4, 'esq_arquero': 2, 'nigromante': 1, 'espectro': 2, 'caballero_maldito': 1, 'templario': 2, 'inquisidor': 2},
                   decor=[(D_TOMB, .035), (D_DEADTREE, .03), (D_BONES, .03), (D_TUFT, .03), (D_STATUE, .004)]),
    B_MOUNTAIN: dict(name='Montañas', tier=2, ground=T_ROCK, weather=None, enemies={}),
}

# ---------------------------------------------------------------- rarezas
RARITY_NAMES = ['Común', 'Poco común', 'Rara', 'Épica', 'Legendaria']
RARITY_COLORS = [(200, 200, 200), (90, 220, 110), (80, 150, 255), (190, 90, 255), (255, 190, 50)]
RARITY_MULT = [1.0, 1.2, 1.45, 1.75, 2.15]

ELEMENTS = ['fuego', 'hielo', 'veneno', 'sangrado', 'rayo', 'sagrado']
ELEM_NAMES = {'fuego': 'Fuego', 'hielo': 'Escarcha', 'veneno': 'Veneno', 'sangrado': 'Sangrado', 'rayo': 'Rayo', 'sagrado': 'Sagrado'}
ELEM_COLORS = {'': (255, 255, 255), None: (255, 255, 255), 'fuego': (255, 130, 40), 'hielo': (130, 210, 255),
               'veneno': (140, 220, 60), 'sangrado': (220, 30, 50), 'rayo': (250, 240, 110), 'sagrado': (255, 230, 160),
               'sombra': (160, 90, 220), 'cristal': (230, 140, 255), 'alma': (120, 230, 220)}
ELEM_SUFFIX = {'fuego': 'de las Llamas', 'hielo': 'de Escarcha', 'veneno': 'de Ponzoña', 'sangrado': 'de Sangre',
               'rayo': 'del Trueno', 'sagrado': 'de la Luz'}

# ---------------------------------------------------------------- armas
# Cada arma tiene: combo (ataques ligeros encadenados), heavy (ataque fuerte) y art (arte del arma, tecla C).
# Tipos de movimiento: arc, thrust, spin, slam, multi, wave, dash, leap, whirl, parry, boomerang, proj, cone,
# chain, strikes, rain, spikes, beam, orbit, field, mines, warcry, pull, yank, quake, uppercut, bash, reflect
def A(**k):
    return k


WEAPON_CATS = {
    'espada': dict(name='Espada', kind='melee', dmg=15, cd=0.42, st=10, kb=140,
                   combo=[A(t='arc', rng=74, arc=110, cd=0.36, n='Tajo'), A(t='arc', rng=74, arc=110, dir=-1, cd=0.36, n='Revés'),
                          A(t='thrust', rng=104, w=30, m=1.4, lunge=70, cd=0.5, n='Estocada')],
                   heavy=A(t='wave', m=1.5, spd=640, life=0.55, w=34, np=1, cd=0.75, st=18, n='Onda de acero'),
                   art=A(t='dash', dist=270, m=2.2, acd=6, st=15, n='Embate')),
    'mandoble': dict(name='Mandoble', kind='melee', dmg=31, cd=0.86, st=20, kb=280,
                     combo=[A(t='arc', rng=102, arc=150, cd=0.75, n='Barrido'), A(t='arc', rng=102, arc=150, dir=-1, cd=0.75, n='Contrabarrido'),
                            A(t='slam', off=70, aoe=96, m=1.5, cd=1.0, n='Golpe descendente')],
                     heavy=A(t='leap', dist=230, aoe=120, m=2.2, cd=1.1, st=26, n='Salto del verdugo'),
                     art=A(t='whirl', dur=1.6, r=112, tick=0.2, m=0.55, acd=8, st=20, n='Torbellino')),
    'daga': dict(name='Daga', kind='melee', dmg=8, cd=0.21, st=6, kb=40, crit=0.2,
                 combo=[A(t='arc', rng=52, arc=70, cd=0.2, n='Corte'), A(t='arc', rng=52, arc=70, dir=-1, cd=0.2, n='Corte'),
                        A(t='multi', hits=4, iv=0.06, rng=58, arc=60, m=0.6, cd=0.42, n='Ráfaga')],
                 heavy=A(t='proj', proj='cuchillo', np=3, spread=0.35, spd=820, m=1.3, life=0.6, cd=0.5, st=10, n='Cuchillos'),
                 art=A(t='dash', dist=230, m=2.6, crit=1, acd=5, n='Paso de sombra')),
    'lanza': dict(name='Lanza', kind='melee', dmg=17, cd=0.5, st=11, kb=160,
                  combo=[A(t='thrust', rng=132, w=26, cd=0.45, n='Estocada'), A(t='thrust', rng=132, w=26, cd=0.45, n='Estocada'),
                         A(t='arc', rng=118, arc=160, m=1.1, cd=0.6, n='Barrido de asta')],
                  heavy=A(t='dash', dist=320, m=2.0, cd=1.0, st=20, n='Carga'),
                  art=A(t='spikes', n=8, sp=55, r=44, m=1.8, acd=7, n_='', n2='Lanzas de tierra')),
    'martillo': dict(name='Martillo', kind='melee', dmg=35, cd=1.0, st=22, kb=320,
                     combo=[A(t='slam', off=70, aoe=82, cd=0.95, n='Machaque'), A(t='slam', off=70, aoe=82, cd=0.95, n='Machaque'),
                            A(t='spin', r=96, m=1.1, cd=1.0, n='Giro pesado')],
                     heavy=A(t='leap', dist=260, aoe=130, m=2.4, cd=1.2, st=28, n='Meteoro de hierro'),
                     art=A(t='quake', n=3, m=1.2, acd=9, n2='Terremoto')),
    'katana': dict(name='Katana', kind='melee', dmg=16, cd=0.4, st=10, kb=100, elem='sangrado',
                   combo=[A(t='arc', rng=84, arc=120, cd=0.36, n='Tajo'), A(t='arc', rng=84, arc=120, dir=-1, cd=0.36, n='Tajo'),
                          A(t='arc', rng=94, arc=150, m=1.25, cd=0.5, n='Tajo lunar')],
                   heavy=A(t='dash', dist=250, m=2.4, cd=1.0, st=18, n='Iaido'),
                   art=A(t='parry', win=0.55, m=4.0, acd=4, st=10, n='Contraataque')),
    'hacha': dict(name='Hacha', kind='melee', dmg=21, cd=0.58, st=13, kb=180,
                  combo=[A(t='arc', rng=76, arc=115, cd=0.55, n='Hachazo'), A(t='arc', rng=76, arc=115, dir=-1, cd=0.55, n='Hachazo'),
                         A(t='spin', r=90, m=1.3, cd=0.8, n='Remolino')],
                  heavy=A(t='boomerang', proj='hacha_v', dist=380, spd=620, m=1.8, np=1, cd=0.9, st=16, n='Hacha arrojadiza'),
                  art=A(t='warcry', acd=14, st=0, n='Grito de guerra')),
    'guadana': dict(name='Guadaña', kind='melee', dmg=20, cd=0.76, st=16, kb=160,
                    combo=[A(t='spin', r=98, cd=0.7, n='Siega'), A(t='arc', rng=114, arc=210, m=1.2, cd=0.75, n='Media luna')],
                    heavy=A(t='wave', np=3, spread=0.5, m=1.1, spd=560, life=0.6, w=30, cd=1.0, st=22, n='Lunas segadoras'),
                    art=A(t='pull', r=290, m=2.2, acd=8, n='Cosecha')),
    'latigo': dict(name='Látigo', kind='melee', dmg=12, cd=0.55, st=9, kb=60,
                   combo=[A(t='arc', rng=168, arc=55, cd=0.5, n='Latigazo'), A(t='arc', rng=168, arc=55, dir=-1, cd=0.5, n='Latigazo')],
                   heavy=A(t='yank', len=310, w=60, m=1.5, cd=0.9, st=14, n='Tirón'),
                   art=A(t='whirl', r=178, dur=1.4, m=0.5, tick=0.25, acd=8, n='Danza de espinas')),
    'punos': dict(name='Garras', kind='melee', dmg=7, cd=0.17, st=5, kb=50, crit=0.1,
                  combo=[A(t='arc', rng=48, arc=80, cd=0.16, n='Golpe'), A(t='arc', rng=48, arc=80, dir=-1, cd=0.16, n='Golpe'),
                         A(t='arc', rng=48, arc=80, cd=0.16, n='Golpe'), A(t='multi', hits=5, iv=0.05, rng=54, arc=70, m=0.5, cd=0.4, n='Ráfaga de puños')],
                  heavy=A(t='dash', dist=190, m=1.6, cd=0.7, st=12, n='Embestida'),
                  art=A(t='uppercut', r=128, m=2.6, acd=6, n='Puño sísmico')),
    'arco': dict(name='Arco', kind='ranged', dmg=13, cd=0.47, st=8, kb=60,
                 combo=[A(t='proj', proj='flecha', spd=780, np=1, cd=0.47, n='Disparo')],
                 heavy=A(t='proj', proj='flecha_p', spd=1050, np=1, pierce=6, m=2.3, cd=0.75, n='Disparo perforante'),
                 art=A(t='rain', r=135, dur=2.6, dps=3.6, acd=9, n='Lluvia de flechas')),
    'ballesta': dict(name='Ballesta', kind='ranged', dmg=30, cd=1.0, st=12, kb=120,
                     combo=[A(t='proj', proj='virote', spd=960, np=1, pierce=3, cd=1.0, n='Virote')],
                     heavy=A(t='proj', proj='virote', spd=960, np=3, spread=0.3, pierce=2, cd=1.3, n='Triple virote'),
                     art=A(t='proj', proj='virote_x', spd=900, np=1, boom=125, m=3.0, acd=6, n='Virote explosivo')),
    'baston': dict(name='Bastón', kind='ranged', dmg=17, cd=0.6, st=12, kb=100,
                   combo=[A(t='proj', proj='orbe', spd=500, np=1, boom=58, cd=0.6, n='Orbe arcano')],
                   heavy=A(t='beam', len=440, w=26, dur=1.0, tick=0.1, m=0.45, cd=1.2, st=22, n='Rayo arcano'),
                   art=A(t='orbit', np=4, r=74, dur=8, m=0.7, vis='orbe', acd=12, n='Orbes guardianes')),
    'sello': dict(name='Sello sagrado', kind='ranged', dmg=7, cd=0.74, st=12, kb=60,
                  combo=[A(t='proj', proj='luz', spd=430, np=3, spread=0.5, homing=1, life=2.2, cd=0.74, n='Luces')],
                  heavy=A(t='proj', proj='luz', spd=430, np=10, spread=6.3, homing=1, life=2.2, m=1.2, cd=1.1, n='Nova sagrada'),
                  art=A(t='field', kind='sagrado', r=140, dur=5, dps=0.8, heal=0.06, at='self', acd=14, n='Santuario')),
    'tomo': dict(name='Grimorio del trueno', kind='ranged', dmg=12, cd=0.55, st=10, kb=40, elem='rayo',
                 combo=[A(t='chain', jumps=3, cd=0.55, n='Rayo encadenado')],
                 heavy=A(t='strikes', np=3, r=66, m=1.8, cd=1.1, st=18, n='Juicio del trueno'),
                 art=A(t='field', kind='rayos', r=190, dur=5, m=1.6, at='aim', acd=12, n='Tormenta arcana')),
    'chakram': dict(name='Chakram', kind='ranged', dmg=14, cd=0.5, st=9, kb=80,
                    combo=[A(t='boomerang', proj='chakram', dist=330, spd=700, np=1, cd=0.5, n='Lanzamiento')],
                    heavy=A(t='boomerang', proj='chakram', dist=300, spd=700, np=3, spread=0.5, cd=0.9, st=16, n='Triple chakram'),
                    art=A(t='orbit', np=3, r=60, dur=6, m=0.8, vis='chakram', acd=10, n='Cuchillas orbitales')),
    'cuchillos': dict(name='Cuchillos arrojadizos', kind='ranged', dmg=6, cd=0.33, st=6, kb=40, crit=0.15,
                      combo=[A(t='proj', proj='cuchillo', spd=900, np=3, spread=0.3, life=0.55, cd=0.33, n='Abanico')],
                      heavy=A(t='proj', proj='cuchillo', spd=760, np=12, spread=6.3, life=0.6, m=1.1, cd=0.9, n='Corona de acero'),
                      art=A(t='mines', np=3, m=3.0, acd=10, n='Trampas')),
    'vara': dict(name='Vara ígnea', kind='ranged', dmg=5, cd=0.1, st=2.5, kb=20, elem='fuego',
                 combo=[A(t='cone', np=4, spread=0.42, spd=430, life=0.32, m=0.7, cd=0.1, st=2.5, n='Aliento ígneo')],
                 heavy=A(t='proj', proj='bolafuego', spd=520, np=1, boom=95, m=3.0, cd=1.0, st=16, n='Bola de fuego'),
                 art=A(t='field', kind='anillo', r=165, dur=5, dps=2.5, at='follow', acd=11, n='Anillo de fuego')),
    'rodela': dict(name='Espada y escudo', kind='melee', dmg=13, cd=0.4, st=9, kb=130, innate={'dr': 12},
                   combo=[A(t='arc', rng=70, arc=100, cd=0.38, n='Tajo'), A(t='arc', rng=70, arc=100, dir=-1, cd=0.38, n='Tajo'),
                          A(t='thrust', rng=92, w=28, m=1.3, cd=0.45, n='Estocada')],
                   heavy=A(t='bash', dist=110, m=1.3, cd=0.8, st=14, n='Golpe de escudo'),
                   art=A(t='reflect', dur=1.6, acd=6, n='Muro reflectante')),
    'mangual': dict(name='Mangual', kind='melee', dmg=26, cd=0.7, st=17, kb=240,
                    combo=[A(t='arc', rng=114, arc=140, cd=0.7, n='Volteo'), A(t='spin', r=114, m=1.1, cd=0.8, n='Molinete')],
                    heavy=A(t='slam', off=135, aoe=95, m=2.2, cd=1.1, st=24, n='Impacto lejano'),
                    art=A(t='whirl', r=126, dur=2.0, m=0.55, tick=0.2, acd=9, n='Huracán de hierro')),
}
# nombres de artes con clave n2 (para evitar choque con el parámetro n de cantidad)
for _c in WEAPON_CATS.values():
    for _mv in [_c['heavy'], _c['art']] + _c['combo']:
        if 'n2' in _mv:
            _mv['n'] = _mv.pop('n2')
            _mv.pop('n_', None)
            if _mv['t'] in ('spikes', 'quake'):
                _mv['cnt'] = _mv.get('cnt', 8 if _mv['t'] == 'spikes' else 3)
# ---------------------------------------------------------------- armas únicas de mazmorra (movimientos propios)
UNIQUE_CATS = {
    'u_solnegro': dict(name='Espadón del Sol Negro', kind='melee', dmg=40, cd=0.8, st=20, kb=300, unique=True, look='mandoble', ucol=(255, 90, 30),
                       elem='fuego', upass='explosivo', udesc='Forjado en el corazón de una estrella muerta. Sus heridas no dejan de arder.',
                       combo=[A(t='arc', rng=116, arc=160, cd=0.72, trail='fuego', n='Tajo solar'),
                              A(t='arc', rng=116, arc=160, dir=-1, cd=0.72, trail='fuego', n='Revés solar'),
                              A(t='slam', off=80, aoe=120, m=1.7, cd=0.95, trail='fuego', n='Caída del astro')],
                       heavy=A(t='crescent', proj='media_luna', spd=560, life=0.9, w=150, m=2.6, cd=1.25, st=30, fire=1, n='Corte del Sol Poniente'),
                       art=A(t='blackfire', r=290, dur=7.0, dps=1.5, m=4.0, acd=22, st=35, n='Pira de Fuego Negro')),
    'u_tormenta': dict(name='Lanza del Cielo Partido', kind='melee', dmg=24, cd=0.48, st=12, kb=170, unique=True, look='lanza', ucol=(250, 240, 110),
                       elem='rayo', upass='trueno', udesc='Arrancada del rayo que partió la montaña en dos.',
                       combo=[A(t='thrust', rng=150, w=28, cd=0.42, n='Estocada voltaica'), A(t='thrust', rng=150, w=28, cd=0.42, n='Estocada voltaica'),
                              A(t='arc', rng=128, arc=200, m=1.2, cd=0.6, n='Barrido de trueno')],
                       heavy=A(t='proj', proj='lanza_rayo', spd=980, m=2.4, life=0.7, pierce=4, boom=120, cd=1.0, st=24, n='Lanzamiento del cielo'),
                       art=A(t='storm', r=330, strikes=16, dur=3.2, m=1.8, acd=18, st=30, n='Ira del Firmamento')),
    'u_luna': dict(name='Hoja de la Luna Creciente', kind='melee', dmg=21, cd=0.38, st=10, kb=120, unique=True, look='katana', ucol=(170, 200, 255),
                   elem='hielo', upass='eco', udesc='Solo se desenvaina bajo la luna. Corta incluso el reflejo de su víctima.',
                   combo=[A(t='arc', rng=96, arc=130, cd=0.32, n='Luz de luna'), A(t='arc', rng=96, arc=130, dir=-1, cd=0.32, n='Luz de luna'),
                          A(t='multi', hits=3, iv=0.07, rng=104, arc=120, m=0.8, cd=0.5, n='Fases lunares')],
                   heavy=A(t='crescent', proj='luna', np=3, spread=0.5, spd=700, life=0.75, w=70, m=1.6, cd=0.8, st=20, n='Tres lunas'),
                   art=A(t='omnislash', hits=10, r=520, m=1.9, acd=16, st=30, n='Eclipse de mil cortes')),
    'u_glaciar': dict(name='Martillo del Invierno Eterno', kind='melee', dmg=36, cd=0.82, st=19, kb=300, unique=True, look='martillo', ucol=(140, 220, 255),
                      elem='hielo', upass='ejecutor', udesc='Cada golpe trae consigo un invierno que no termina.',
                      combo=[A(t='arc', rng=96, arc=140, cd=0.75, n='Golpe helado'), A(t='slam', off=70, aoe=110, m=1.5, cd=0.95, n='Impacto glacial')],
                      heavy=A(t='icefan', lines=5, cnt=9, sp=48, r=40, m=1.7, cd=1.2, st=26, n='Abanico de hielo'),
                      art=A(t='glacier', r=270, delay=1.6, m=4.2, acd=20, st=35, n='Era Glacial')),
    'u_carmesi': dict(name='Guadaña de la Luna Roja', kind='melee', dmg=26, cd=0.55, st=14, kb=150, unique=True, look='guadana', ucol=(230, 30, 60),
                      elem='sangrado', upass='vampiro', udesc='Bebe la sangre de los que siega. Nunca está saciada.',
                      combo=[A(t='arc', rng=118, arc=220, cd=0.5, n='Siega'), A(t='arc', rng=118, arc=220, dir=-1, cd=0.5, n='Siega'),
                             A(t='spin', r=130, m=1.3, cd=0.7, n='Danza carmesí')],
                      heavy=A(t='boomerang', proj='guadana_s', spd=620, dist=380, m=1.9, np=2, spread=0.6, cd=1.0, st=22, n='Hoces gemelas'),
                      art=A(t='bloodmoon', r=420, delay=1.2, m=3.6, heal=0.04, acd=18, st=30, n='Luna de Sangre')),
    'u_cometa': dict(name='Báculo del Cometa', kind='ranged', dmg=22, cd=0.42, st=8, kb=90, unique=True, look='baston', ucol=(140, 170, 255),
                     elem='fuego', upass='explosivo', udesc='Guarda en su cristal el último cometa que cruzó el cielo.',
                     combo=[A(t='proj', proj='estrella', spd=760, m=1.0, life=1.0, homing=2.5, cd=0.32, n='Estrella fugaz'),
                            A(t='proj', proj='estrella', np=3, spread=0.3, spd=760, m=0.7, life=1.0, homing=2.5, cd=0.45, n='Constelación')],
                     heavy=A(t='meteors', np=1, r=150, spread=0, delay=0.9, m=4.0, cd=1.4, st=24, n='Cometa'),
                     art=A(t='meteors', np=16, r=95, spread=260, delay=0.8, iv=0.12, m=2.6, acd=20, st=30, n='Lluvia de estrellas')),
    'u_vacio': dict(name='Colmillos del Vacío', kind='melee', dmg=12, cd=0.2, st=6, kb=40, crit=0.3, unique=True, look='daga', ucol=(170, 80, 255),
                    elem='', upass='frenesi', udesc='Dos dagas que muerden la realidad. Donde cortan, queda un agujero.',
                    combo=[A(t='arc', rng=62, arc=80, cd=0.17, n='Mordisco'), A(t='arc', rng=62, arc=80, dir=-1, cd=0.17, n='Mordisco'),
                           A(t='multi', hits=5, iv=0.05, rng=66, arc=70, m=0.55, cd=0.4, n='Desgarro')],
                    heavy=A(t='blink', r=420, m=3.2, cd=0.9, st=18, n='Paso por el vacío'),
                    art=A(t='blackhole', r=260, dur=3.2, m=4.5, acd=20, st=30, n='Singularidad')),
    'u_dragon': dict(name='Arco del Dragón Ancestral', kind='ranged', dmg=20, cd=0.5, st=8, kb=80, unique=True, look='arco', ucol=(255, 140, 50),
                     elem='fuego', upass='eco', udesc='Tensado con el tendón del último dragón. Sus flechas rugen.',
                     combo=[A(t='proj', proj='flecha_d', spd=1050, m=1.0, life=0.8, pierce=1, cd=0.42, n='Flecha dracónica')],
                     heavy=A(t='proj', proj='flecha_dx', spd=900, m=2.8, life=0.9, boom=140, cd=1.0, st=20, n='Colmillo explosivo'),
                     art=A(t='beam', len=640, w=96, dur=2.4, tick=0.12, m=0.75, acd=18, st=30, n='Aliento del Dragón')),
}
WEAPON_CATS.update(UNIQUE_CATS)
RANDOM_CATS = [k for k, v in WEAPON_CATS.items() if not v.get('unique')]
UNIQUE_ORDER = list(UNIQUE_CATS)
# armas únicas del modo historia (las dejan los jefes; no salen al azar en Expedición)
STORY_UNIQUE = {
    'u_hoces': dict(name='Hoces del Cosechador', kind='melee', dmg=20, cd=0.42, st=12, kb=140, unique=True, story=True, look='hoces',
                    ucol=(190, 60, 50), elem='sangrado', upass='frenesi', udesc='Las hoces gemelas con las que Ulric segaba a los elegidos de la Cosecha.',
                    combo=[A(t='arc', rng=90, arc=140, lunge=46, cd=0.4, n='Tajo del verdugo'),
                           A(t='arc', rng=90, arc=140, dir=-1, lunge=46, cd=0.4, n='Revés del verdugo'),
                           A(t='multi', hits=2, iv=0.12, rng=96, arc=110, m=1.0, cd=0.6, n='Corte en cruz')],
                    heavy=A(t='whirl', dur=0.62, r=112, tick=0.2, m=0.75, cd=0.9, st=22, n='La Siega'),
                    art=A(t='harvest', dist=270, aoe=118, m=1.6, acd=8, st=24, n='Salto de la Cosecha')),
    'u_martillo_heraldo': dict(name='Martillo de luz del Heraldo', kind='melee', dmg=31, cd=0.9, st=19, kb=300, unique=True, story=True,
                               look='martillo', ucol=(255, 214, 110), elem='sagrado', upass='eco',
                               udesc='Forjado con la luz que el Rey le dio a Sir Gaspar. Golpea tarde, cuando ya creías que no iba a caer.',
                               combo=[A(t='slam', off=70, aoe=84, cd=0.85, n='Machaque'),
                                      A(t='arc', rng=98, arc=150, dir=-1, cd=0.8, n='Barrido'),
                                      A(t='delayed', hold=0.42, off=76, aoe=100, m=1.7, cd=1.1, n='Martillazo retrasado')],
                               heavy=A(t='goldslam', off=84, aoe=104, m=1.8, r2=210, m2=0.8, cd=1.25, st=28, n='Martillo de luz'),
                               art=A(t='pdaggers', cnt=3, m=0.75, acd=9, st=16, n='Dagas de luz')),
    'u_daga_heraldo': dict(name='Daga de luz del Heraldo', kind='melee', dmg=14, cd=0.24, st=7, kb=60, crit=0.2, unique=True, story=True,
                           look='daga', ucol=(255, 220, 120), elem='sagrado', upass='eco',
                           udesc='Se le cayó a Sir Gaspar al retirarse. Aún brilla con la luz que el Rey le concedió.',
                           combo=[A(t='arc', rng=64, arc=80, cd=0.2, n='Corte'), A(t='arc', rng=64, arc=80, dir=-1, cd=0.2, n='Corte'),
                                  A(t='multi', hits=4, iv=0.06, rng=68, arc=70, m=0.6, cd=0.42, n='Ráfaga de luz')],
                           heavy=A(t='proj', proj='cuchillo', np=3, spread=0.3, spd=820, m=1.3, life=0.6, cd=0.6, st=12, n='Dagas de luz'),
                           art=A(t='dash', dist=260, m=2.8, crit=1, acd=6, st=16, n='Paso del Heraldo')),
    'u_garras': dict(name='Garras de la Bestia', kind='melee', dmg=17, cd=0.3, st=9, kb=110, unique=True, story=True,
                     look='punos', ucol=(150, 40, 30), elem='sangrado', upass='frenesi',
                     udesc='Lo que quedó de las manos de Ruperto cuando volvió a ser hombre. Todavía tienen hambre.',
                     combo=[A(t='arc', rng=70, arc=120, lunge=34, cd=0.26, n='Zarpazo'),
                            A(t='arc', rng=70, arc=120, dir=-1, lunge=34, cd=0.26, n='Zarpazo'),
                            A(t='multi', hits=3, iv=0.08, rng=74, arc=100, m=0.8, cd=0.5, n='Destrozar')],
                     heavy=A(t='leap', dist=220, aoe=110, m=2.0, cd=1.0, st=24, n='Aplastar'),
                     art=A(t='warcry', acd=14, st=0, n='Rugido del molino')),
    # H4d: el estoque de Lady Corvina. Estocadas rápidas; el arte te deshace en plumas y te deja a un paso, con el golpe listo.
    'u_estoque': dict(name='Estoque de la Castellana', kind='melee', dmg=15, cd=0.26, st=8, kb=70, crit=0.18, unique=True, story=True,
                      look='espada', ucol=(150, 30, 60), elem='sangrado', upass='frenesi',
                      udesc='El estoque con el que Lady Corvina enseñaba esgrima a los hijos de los nobles. Lo limpiaba con plumas.',
                      combo=[A(t='thrust', rng=110, w=22, lunge=40, cd=0.26, n='Estocada'),
                             A(t='thrust', rng=110, w=22, lunge=40, cd=0.26, n='Estocada'),
                             A(t='multi', hits=3, iv=0.07, rng=104, arc=50, m=0.7, cd=0.45, n='Picotazos')],
                      heavy=A(t='thrust', rng=150, w=26, m=1.9, lunge=120, cd=0.8, st=18, n='Estocada a fondo'),
                      art=A(t='dash', dist=280, m=2.6, crit=1, acd=6, st=16, n='Paso del cuervo')),
    # H4f: la cadena que ataba a Lisandro al poste del foso, con su collar de oro en la punta. Llega muy lejos.
    'u_cadena': dict(name='Cadena del Lobo', kind='melee', dmg=19, cd=0.5, st=10, kb=200, unique=True, story=True,
                     look='mangual', ucol=(210, 176, 80), elem='', upass='frenesi',
                     udesc='La cadena que ataba a Lisandro al poste del foso, con el collar de oro del Rey en la punta. Mil años de eslabones.',
                     combo=[A(t='arc', rng=150, arc=60, cd=0.46, n='Latigazo'),
                            A(t='arc', rng=150, arc=60, dir=-1, cd=0.46, n='Latigazo'),
                            A(t='whirl', dur=0.45, r=150, tick=0.15, m=0.6, cd=0.7, n='Molinete')],
                     heavy=A(t='leap', dist=240, aoe=110, m=1.9, cd=1.0, st=22, n='Salto del lobo'),
                     art=A(t='howl', r=360, dur=3.0, slow=0.5, m=0.6, acd=12, st=10, n='Aullido')),
    # H4e: una lanza hecha con un asta del Ciervo de Musgo; el musgo le sigue creciendo. El arte hace salir raíces del suelo.
    'u_asta': dict(name='Asta del Ciervo de Musgo', kind='melee', dmg=20, cd=0.46, st=11, kb=180, unique=True, story=True,
                   look='lanza', ucol=(120, 170, 80), elem='veneno', upass='eco',
                   udesc='Un asta del Ciervo de Musgo, larga como una lanza. El musgo le sigue creciendo, aunque la cortes.',
                   combo=[A(t='thrust', rng=126, w=24, lunge=30, cd=0.42, n='Cornada'),
                          A(t='arc', rng=112, arc=150, dir=-1, cd=0.48, n='Barrido de asta'),
                          A(t='thrust', rng=140, w=28, m=1.3, lunge=60, cd=0.6, n='Cornada a fondo')],
                   heavy=A(t='dash', dist=230, m=2.0, cd=1.0, st=22, n='Embestida'),
                   art=A(t='spikes', cnt=8, sp=40, r=40, m=1.2, acd=9, st=18, root=1, n='Raíces del claro')),
    # II-b: el garfio de barquero de Abdón Sanguijuela. Llega muy lejos; el arte engancha y arrastra lo que tienes delante.
    'u_garfio': dict(name='Garfio del Barquero', kind='melee', dmg=22, cd=0.52, st=12, kb=220, unique=True, story=True,
                     look='lanza', ucol=(120, 120, 128), elem='', upass='frenesi',
                     udesc='El garfio con el que Abdón Sanguijuela amarraba las barcas blancas... y sacaba a los niños del agua '
                           'cuando saltaban. La pértiga aún huele a Ciénaga.',
                     combo=[A(t='thrust', rng=150, w=22, lunge=20, cd=0.48, n='Pértiga'),
                            A(t='arc', rng=140, arc=140, dir=-1, cd=0.52, n='Barrido de garfio'),
                            A(t='thrust', rng=160, w=26, m=1.3, lunge=50, cd=0.62, n='Enganche')],
                     heavy=A(t='thrust', rng=190, w=30, m=2.0, lunge=90, cd=0.9, st=22, n='Garfio a fondo'),
                     art=A(t='dash', dist=260, m=2.2, acd=7, st=16, n='Remada')),
    # II-d: la pala de Osric, el Sepulturero Mayor. Lenta y pesada; el arte hace girar el ataúd con la cadena.
    'u_pala': dict(name='Pala del Sepulturero', kind='melee', dmg=29, cd=0.85, st=18, kb=320, unique=True, story=True,
                   look='martillo', ucol=(120, 120, 128), elem='', upass='ejecutor',
                   udesc='La pala con la que Osric cavó cuatrocientas doce fosas pequeñas. El mango está gastado donde ponía '
                         'las manos, siempre en el mismo sitio.',
                   combo=[A(t='slam', off=70, aoe=84, cd=0.85, n='Palada'),
                          A(t='arc', rng=110, arc=150, dir=-1, cd=0.8, n='Tajo de pala'),
                          A(t='slam', off=80, aoe=96, m=1.4, cd=1.0, n='Clavar la pala')],
                   heavy=A(t='slam', off=84, aoe=112, m=1.9, cd=1.2, st=26, n='Cavar'),
                   art=A(t='whirl', dur=1.2, r=130, tick=0.25, m=0.6, acd=9, st=20, n='El ataúd')),
    # II-e1: el mangual del Hermano Bastian. Lento y largo; los golpes fuertes queman, y el arte enciende una hoguera.
    'u_mangual': dict(name='Mangual del Inquisidor', kind='melee', dmg=28, cd=0.78, st=18, kb=300, unique=True, story=True,
                      look='mangual', ucol=(170, 40, 30), elem='fuego', upass='explosivo',
                      udesc='El mangual con el que el Hermano Bastian guardaba la nave de la Catedral. La bola tiene la '
                            'llama de la Iglesia grabada en cada pincho, y huele a cera quemada.',
                      combo=[A(t='arc', rng=124, arc=150, cd=0.78, n='Volteo de cadena'),
                             A(t='slam', off=96, aoe=86, m=1.2, cd=0.85, n='Bola de hierro'),
                             A(t='spin', r=124, m=1.15, cd=0.9, n='Molinete')],
                      heavy=A(t='slam', off=120, aoe=100, m=2.0, cd=1.15, st=26, n='Castigo'),
                      art=A(t='whirl', dur=1.4, r=136, tick=0.22, m=0.6, acd=10, st=22, n='Auto de fe')),
    # II-g2: el cántaro de bronce de la Reina Ahogada, el de la estatua de la Plaza de Aguaclara. Pesa como un yunque, y lo
    # que golpea lo vuelve a golpear el agua que lleva dentro
    'u_cantaro': dict(name='Cántaro de Aguaclara', kind='melee', dmg=27, cd=0.7, st=17, kb=320, unique=True, story=True,
                      look='martillo', ucol=(170, 120, 64), elem='hielo', upass='eco',
                      udesc='El cántaro de bronce con el que la reina de Aguaclara le daba de beber a su ciudad. Por dentro '
                            'nunca se seca: siempre lleva el agua fría del lago, y se oye moverse.',
                      combo=[A(t='arc', rng=118, arc=150, cd=0.7, n='Cantarazo'),
                             A(t='arc', rng=118, arc=150, dir=-1, cd=0.7, n='Revés del cántaro'),
                             A(t='slam', off=94, aoe=88, m=1.25, cd=0.85, n='Salpicón')],
                      heavy=A(t='slam', off=110, aoe=108, m=1.9, cd=1.15, st=25, n='Volcar el cántaro'),
                      art=A(t='whirl', dur=1.3, r=134, tick=0.24, m=0.55, acd=10, st=21, n='Remolino')),
    # II-e3: el cirial de la Madre Ilse, el candelero alto con el que alumbraba el coro. Largo y pesado; quema, y lo que
    # tumba estalla como sus velas.
    'u_cirial': dict(name='Cirial de la Santa', kind='melee', dmg=26, cd=0.62, st=15, kb=240, unique=True, story=True,
                     look='lanza', ucol=(255, 214, 140), elem='fuego', upass='explosivo',
                     udesc='El candelero alto con el que la Madre Ilse alumbraba el coro de cera. La vela de arriba no se '
                           'apaga, ni con agua ni con viento, y gotea sobre la mano que lo lleva sin quemarla.',
                     combo=[A(t='thrust', rng=132, w=26, lunge=30, cd=0.55, n='Alumbrar'),
                            A(t='arc', rng=122, arc=160, dir=-1, cd=0.6, n='Barrido del cirial'),
                            A(t='slam', off=100, aoe=88, m=1.3, cd=0.8, n='Gota de cera')],
                     heavy=A(t='slam', off=110, aoe=104, m=1.9, cd=1.1, st=24, n='La vela que estalla'),
                     art=A(t='whirl', dur=1.2, r=132, tick=0.24, m=0.55, acd=10, st=20, n='Corona de velas')),
    # III-b: la lanza de Zahir, la que usaba para tantear las dunas y abrir camino a la caravana. Muy larga y ligera; el
    # arte es su carga, pero a pie.
    'u_lanza_guia': dict(name='Lanza del Guía', kind='melee', dmg=22, cd=0.5, st=13, kb=200, unique=True, story=True,
                         look='lanza', ucol=(206, 168, 104), elem='', upass='frenesi',
                         udesc='La lanza con la que Zahir tanteaba las dunas para que la caravana no pisara en falso. Lleva '
                               'atado un cordón rojo, de los que se ponen a los niños para no perderlos en una tormenta.',
                         combo=[A(t='thrust', rng=164, w=22, lunge=26, cd=0.46, n='Tantear la duna'),
                                A(t='arc', rng=148, arc=150, dir=-1, cd=0.5, n='Abrir camino'),
                                A(t='thrust', rng=172, w=26, m=1.35, lunge=60, cd=0.6, n='Lanzazo de jinete')],
                         heavy=A(t='thrust', rng=200, w=30, m=2.0, lunge=110, cd=0.9, st=22, n='A fondo'),
                         art=A(t='dash', dist=330, m=2.3, acd=8, st=18, n='Carga del Simún')),
}
WEAPON_CATS.update(STORY_UNIQUE)
import magia as _magia     # catalizadores de la historia (bastones y sellos con potencia y requisitos)
WEAPON_CATS.update(_magia.catalyst_cats())
import armas_historia as _ah     # armas de la historia: fijas, cada una con su facción, su historia y sus ataques
WEAPON_CATS.update(_ah.weapon_cats())
MELEE_CATS = [k for k, v in WEAPON_CATS.items() if v['kind'] == 'melee' and not v.get('unique')]

WEAPON_NAMES = {
    'espada': ['Espada larga', 'Espada bastarda', 'Cimitarra', 'Hoja de caballero', 'Espada ancha'],
    'mandoble': ['Mandoble', 'Claymore', 'Gran espada de verdugo', 'Matadragones', 'Zweihänder'],
    'daga': ['Daga', 'Puñal curvo', 'Misericordia', 'Estilete', 'Cuchillo de ritual'],
    'lanza': ['Lanza', 'Pica', 'Partesana', 'Lanza de caballería', 'Tridente'],
    'martillo': ['Martillo de guerra', 'Maza estrellada', 'Gran martillo', 'Lucero del alba', 'Mazo de piedra'],
    'katana': ['Katana', 'Uchigatana', 'Nodachi', 'Hoja de luna', 'Tachi'],
    'hacha': ['Hacha de batalla', 'Hacha doble', 'Hacha de leñador', 'Bardiche', 'Hacha rúnica'],
    'guadana': ['Guadaña', 'Hoz del segador', 'Guadaña de cosecha', 'Hoja creciente', 'Segadora'],
    'latigo': ['Látigo', 'Látigo de espinas', 'Flagelo', 'Látigo de cadena', 'Azote'],
    'punos': ['Garras', 'Puños de hierro', 'Cestus', 'Garras de bestia', 'Nudilleras'],
    'arco': ['Arco corto', 'Arco largo', 'Arco compuesto', 'Arco de cuerno', 'Arco de tejo'],
    'ballesta': ['Ballesta', 'Ballesta pesada', 'Arbalesta', 'Ballesta de repetición', 'Ballesta de asedio'],
    'baston': ['Bastón de mago', 'Bastón de cristal', 'Vara de ébano', 'Cetro astral', 'Bastón de hueso'],
    'sello': ['Sello sagrado', 'Talismán de plegaria', 'Sello del juramento', 'Sello dorado', 'Relicario'],
    'tomo': ['Grimorio del trueno', 'Libro de tormentas', 'Tomo crepitante', 'Códice celeste', 'Grimorio rúnico'],
    'chakram': ['Chakram', 'Anillo de guerra', 'Disco afilado', 'Chakram lunar', 'Aro de cuchillas'],
    'cuchillos': ['Cuchillos arrojadizos', 'Dagas de lanzar', 'Estrellas de acero', 'Kunais', 'Agujas de asesino'],
    'vara': ['Vara ígnea', 'Vara de brasas', 'Cetro del volcán', 'Vara de la pira', 'Rama ardiente'],
    'rodela': ['Espada y escudo', 'Rodela y hoja', 'Escudo de torre', 'Égida y espada', 'Broquel y sable'],
    'mangual': ['Mangual', 'Mangual de pinchos', 'Lucero de cadena', 'Mangual doble', 'Bola de hierro'],
}
LEGENDARY_NAMES = {
    'espada': ['Hoja de la Aurora', 'Juramento del Rey Caído'], 'mandoble': ['Devoradora de Noches', 'Espadón del Eclipse'],
    'daga': ['Colmillo de la Sombra', 'Susurro Final'], 'lanza': ['Lanza del Relámpago Eterno', 'Aguja del Cielo'],
    'martillo': ['Martillo del Titán', 'Rompemontañas'], 'katana': ['Luna Sangrienta', 'Filo del Ocaso'],
    'hacha': ['Hacha del Berserker Rojo', 'Partecráneos'], 'guadana': ['Segadora de Almas', 'Media Luna Negra'],
    'latigo': ['Látigo de Espinas Áureas', 'Cola del Wyrm'], 'punos': ['Puños del Dios Bestia', 'Garras del Trueno'],
    'arco': ['Arco de Ojo de Halcón', 'Arco del Viento Errante'], 'ballesta': ['Ballesta del Juicio', 'Perforaestrellas'],
    'baston': ['Bastón de la Estrella Fugaz', 'Cetro del Archimago'], 'sello': ['Sello del Árbol Áureo', 'Lágrima de la Diosa'],
    'tomo': ['Evangelio de la Tempestad', 'Libro del Cielo Roto'], 'chakram': ['Halo del Verdugo', 'Sol Giratorio'],
    'cuchillos': ['Lluvia de Mil Agujas', 'Colmillos del Cuervo'], 'vara': ['Corazón del Volcán', 'Vara de la Primera Llama'],
    'rodela': ['Égida del Amanecer', 'Baluarte Inquebrantable'], 'mangual': ['Estrella de la Mañana', 'Péndulo del Juicio'],
}
EPIC_SUFFIX = ['del Alba', 'del Ocaso', 'del Eclipse', 'del Vacío', 'del Peregrino', 'del Rey Caído', 'del Dragón', 'del Abismo', 'de la Luna']

# afijos / estadísticas (claves comunes a armas y talismanes)
STAT_NAMES = {
    'dmg': '% daño', 'aspd': '% vel. de ataque', 'crit': '% prob. crítico', 'ls': '% robo de vida', 'hp': '% vida máx.',
    'spd': '% vel. de movimiento', 'runes': '% runas obtenidas', 'st': '% aguante máx.', 'flask': '% curación de frasco',
    'dr': '% reducción de daño', 'cdr': '% reducción de enfriamiento', 'ult': '% carga de definitiva', 'stregen': '% regen. aguante',
}
WEAPON_AFFIXES = {'dmg': 6, 'aspd': 6, 'crit': 5, 'ls': 2, 'hp': 6, 'spd': 4, 'runes': 10, 'ult': 10}

TALISMANS = {
    'jabali':   dict(name='Talismán del Jabalí', stat='hp', val=12),
    'garra':    dict(name='Talismán de la Garra', stat='dmg', val=8),
    'pluma':    dict(name='Pluma del Cuervo', stat='spd', val=6),
    'colmillo': dict(name='Colmillo Sangriento', stat='ls', val=3),
    'ojo':      dict(name='Ojo del Halcón', stat='crit', val=6),
    'reloj':    dict(name='Reloj de Arena Roto', stat='cdr', val=10),
    'escudo':   dict(name='Medallón del Escudo', stat='dr', val=6),
    'lagrima':  dict(name='Lágrima Carmesí', stat='flask', val=20),
    'oro':      dict(name='Moneda del Avaro', stat='runes', val=15),
    'viento':   dict(name='Amuleto del Viento', stat='aspd', val=8),
    'tortuga':  dict(name='Caparazón de Tortuga', stat='stregen', val=20),
    'corazon':  dict(name='Corazón de Furia', stat='ult', val=20),
    'roble':    dict(name='Raíz de Roble', stat='st', val=15),
}

# ---------------------------------------------------------------- personajes
CHARACTERS = {
    'vanguardia': dict(
        name='Vanguardia', title='El Bastión Inquebrantable', hp=170, st=100, spd=178,
        col=(64, 104, 186), col2=(206, 208, 220), weapon='espada', icon='escudo',
        passive=('Baluarte', 'Recibes un 22% menos de daño. Los aliados cercanos reciben un 10% menos.'),
        skill=('Embestida de escudo', 'Cargas hacia delante, aturdiendo y apartando a los enemigos.', 7.0),
        ult=('Muralla sagrada', 'Cúpula de luz: los aliados dentro reciben un 70% menos de daño y bloquea proyectiles.')),
    'cazadora': dict(
        name='Cazadora', title='Ojo de Halcón', hp=105, st=110, spd=214,
        col=(62, 128, 72), col2=(150, 110, 70), weapon='arco', icon='arco',
        passive=('Depredadora', '+25% de daño a enemigos lejanos. Ves los cofres en el mapa.'),
        skill=('Flecha marcadora', 'Flecha perforante que marca: los enemigos marcados reciben +30% de daño.', 6.0),
        ult=('Lluvia de flechas', 'Una tormenta de flechas cae sobre la zona apuntada durante 4 s.')),
    'piromante': dict(
        name='Piromante', title='Hija de la Llama', hp=88, st=100, spd=196,
        col=(170, 44, 40), col2=(250, 170, 60), weapon='baston', icon='fuego',
        passive=('Combustión', 'Todos tus golpes queman. Los enemigos que mueren ardiendo explotan.'),
        skill=('Bola de fuego', 'Lanza una gran bola de fuego que estalla al impactar.', 4.5),
        ult=('Meteoro', 'Invoca un meteoro devastador que deja el suelo en llamas.')),
    'sombra': dict(
        name='Sombra', title='La Cuchilla Silenciosa', hp=92, st=120, spd=236,
        col=(70, 48, 104), col2=(30, 26, 40), weapon='daga', icon='daga',
        passive=('Puñalada trapera', 'Los golpes por la espalda son críticos x2.2. Tras rodar, tu siguiente golpe es crítico.'),
        skill=('Paso sombrío', 'Te teletransportas al cursor y te vuelves invisible 3 s.', 8.0),
        ult=('Danza de cuchillas', 'Saltas entre hasta 8 enemigos cercanos asestando tajos invulnerable.')),
    'berserker': dict(
        name='Berserker', title='La Furia del Norte', hp=145, st=105, spd=200,
        col=(150, 60, 40), col2=(120, 90, 60), weapon='hacha', icon='hacha',
        passive=('Sed de sangre', 'Hasta +60% de daño cuanto menos vida tengas. Cada muerte te cura un 5%.'),
        skill=('Salto devastador', 'Saltas hacia el cursor y aplastas el suelo al caer.', 7.0),
        ult=('Furia', 'Durante 10 s: +50% vel. de ataque, +30% de daño y 15% de robo de vida.')),
    'invocadora': dict(
        name='Invocadora', title='Voz de los Muertos', hp=96, st=100, spd=200,
        col=(50, 120, 130), col2=(170, 240, 230), weapon='sello', icon='alma',
        passive=('Lazos espectrales', 'Los enemigos que matas pueden alzarse como espíritus aliados (25%).'),
        skill=('Espíritus vengativos', 'Liberas 4 espíritus que persiguen a los enemigos.', 8.0),
        ult=('Ejército de almas', 'Invoca 2 caballeros espectrales durante 18 s y cura a los aliados.')),
    'tempestad': dict(
        name='Tempestad', title='El Monje del Trueno', hp=112, st=115, spd=222,
        col=(60, 80, 140), col2=(250, 230, 110), weapon='punos', icon='rayo',
        passive=('Estática', 'Cada 4.º golpe desata un rayo encadenado entre enemigos.'),
        skill=('Paso del relámpago', 'Te lanzas como un rayo dañando todo a tu paso.', 5.5),
        ult=('Ojo de la tormenta', 'Durante 7 s caen rayos constantes sobre los enemigos cercanos.')),
    'guardiana': dict(
        name='Guardiana', title='Luz del Alba', hp=120, st=100, spd=196,
        col=(200, 170, 90), col2=(250, 245, 220), weapon='martillo', icon='sagrado',
        passive=('Aura sanadora', 'Tú y tus aliados cercanos regeneráis vida. Reanimas el doble de rápido.'),
        skill=('Sello sagrado', 'Círculo sagrado que cura a los aliados y quema a los enemigos.', 10.0),
        ult=('Juicio del alba', 'Pilares de luz arrasan la zona; reanima y cura a los aliados cercanos.')),
}
CHAR_ORDER = ['vanguardia', 'cazadora', 'piromante', 'sombra', 'berserker', 'invocadora', 'tempestad', 'guardiana']

# ---------------------------------------------------------------- enemigos
# ai: melee, charger, ranged, caster, summoner, exploder, burrower, teleporter, turret, swarm, tank, healer
E = dict
ENEMIES = {
    # Praderas
    'lobo': E(n='Lobo gris', hp=36, dmg=8, spd=205, r=13, ai='melee', shape='quad', style='lobo', col=(118, 116, 120), rng=34, cd=1.1, wu=0.3, runes=14),
    'bandido': E(n='Bandido', hp=56, dmg=11, spd=150, r=14, ai='melee', shape='humanoid', style='bandido', col=(128, 92, 60), col2=(70, 50, 40), wpn='espada', rng=40, cd=1.4, wu=0.4, runes=18),
    'arquero': E(n='Arquero bandido', hp=40, dmg=9, spd=145, r=13, ai='ranged', shape='humanoid', style='bandido', col=(96, 110, 60), col2=(70, 50, 40), wpn='arco', proj='flecha', pspd=520, keep=270, rng=420, cd=1.8, wu=0.5, runes=18),
    'jabali': E(n='Jabalí salvaje', hp=72, dmg=16, spd=130, r=16, ai='charger', shape='quad', style='jabali', col=(96, 70, 52), rng=330, cd=3.0, wu=0.7, cspd=560, runes=22),
    'capitan': E(n='Capitán bandido', hp=190, dmg=22, spd=128, r=18, ai='tank', shape='humanoid', style='armadura', col=(140, 120, 90), col2=(160, 40, 40), wpn='hacha', rng=70, cd=2.6, wu=0.9, slam=95, runes=80, elite=True),
    # Bosque
    'arana': E(n='Araña tejedora', hp=46, dmg=8, spd=175, r=14, ai='ranged', shape='spider', col=(60, 50, 44), col2=(170, 40, 40), proj='telarana', pspd=380, keep=200, rng=360, cd=2.2, wu=0.4, elem='hielo', runes=20),
    'treant': E(n='Ent joven', hp=230, dmg=21, spd=68, r=22, ai='tank', shape='big', style='treant', col=(84, 64, 40), col2=(70, 130, 50), rng=80, cd=2.8, wu=1.0, slam=105, runes=60),
    'hongo': E(n='Hongo estallante', hp=30, dmg=26, spd=165, r=12, ai='exploder', shape='mushroom', col=(190, 60, 60), col2=(240, 230, 200), boom=85, elem='veneno', rng=40, cd=1, wu=0.6, runes=16),
    'duende': E(n='Duende del bosque', hp=24, dmg=6, spd=235, r=10, ai='swarm', shape='humanoid', style='duende', col=(90, 160, 70), col2=(110, 70, 40), wpn='daga', rng=26, cd=0.8, wu=0.1, runes=10),
    'druida': E(n='Druida corrupto', hp=64, dmg=9, spd=140, r=14, ai='healer', shape='humanoid', style='druida', col=(60, 100, 50), col2=(140, 110, 70), wpn='baston', proj='espina', pspd=420, keep=260, rng=380, cd=2.0, wu=0.5, runes=30),
    # Ciénaga
    'limo': E(n='Limo del pantano', hp=84, dmg=10, spd=105, r=17, ai='splitter', shape='blob', col=(90, 160, 60), rng=34, cd=1.5, wu=0.4, split='limito', nsplit=3, elem='veneno', runes=22),
    'limito': E(n='Limito', hp=24, dmg=6, spd=160, r=9, ai='melee', shape='blob', col=(120, 190, 80), rng=24, cd=1.0, wu=0.25, elem='veneno', runes=5),
    'ahogado': E(n='Ahogado', hp=96, dmg=14, spd=96, r=15, ai='melee', shape='humanoid', style='zombi', col=(90, 120, 120), col2=(50, 70, 70), rng=40, cd=1.6, wu=0.55, undead=True, runes=24),
    'sapo': E(n='Sapo gigante', hp=105, dmg=15, spd=110, r=18, ai='charger', shape='quad', style='sapo', col=(100, 130, 50), rng=300, cd=2.6, wu=0.6, cspd=480, elem='veneno', runes=30),
    'bruja': E(n='Bruja del pantano', hp=60, dmg=16, spd=130, r=13, ai='caster', shape='humanoid', style='bruja', col=(90, 60, 110), col2=(60, 40, 70), wpn='baston', keep=280, rng=400, cd=2.6, wu=0.5, aoe=80, elem='veneno', runes=34),
    'mosquitos': E(n='Enjambre de mosquitos', hp=18, dmg=4, spd=250, r=12, ai='swarm', shape='swarm', col=(60, 60, 50), rng=22, cd=0.6, wu=0.05, runes=8),
    # Desierto
    'escorpion': E(n='Escorpión gigante', hp=88, dmg=13, spd=165, r=16, ai='melee', shape='scorpion', col=(170, 120, 60), rng=44, cd=1.3, wu=0.35, elem='veneno', runes=28),
    'gusano': E(n='Gusano de arena', hp=125, dmg=22, spd=150, r=18, ai='burrower', shape='worm', col=(180, 140, 100), rng=60, cd=1.8, wu=0.4, aoe=75, runes=40),
    'momia': E(n='Momia', hp=135, dmg=15, spd=86, r=15, ai='melee', shape='humanoid', style='momia', col=(200, 190, 150), col2=(150, 130, 90), rng=40, cd=1.7, wu=0.6, undead=True, runes=30),
    'nomada': E(n='Lancero nómada', hp=72, dmg=14, spd=168, r=14, ai='melee', shape='humanoid', style='nomada', col=(180, 80, 60), col2=(230, 210, 170), wpn='lanza', rng=70, cd=1.4, wu=0.45, runes=28),
    'sacerdote_sol': E(n='Sacerdote del sol', hp=66, dmg=18, spd=130, r=13, ai='caster', shape='humanoid', style='sacerdote', col=(220, 180, 60), col2=(240, 230, 200), wpn='sello', keep=300, rng=420, cd=2.5, wu=0.5, aoe=85, elem='fuego', runes=36),
    # Nieve
    'lobo_escarcha': E(n='Lobo de escarcha', hp=48, dmg=10, spd=215, r=14, ai='melee', shape='quad', style='lobo', col=(210, 225, 240), rng=36, cd=1.1, wu=0.3, elem='hielo', runes=20),
    'yeti': E(n='Yeti', hp=260, dmg=24, spd=95, r=23, ai='tank', shape='big', style='yeti', col=(230, 235, 240), col2=(120, 160, 200), rng=80, cd=2.4, wu=0.85, slam=105, elem='hielo', runes=70),
    'mago_hielo': E(n='Mago de hielo', hp=58, dmg=10, spd=135, r=13, ai='ranged', shape='humanoid', style='mago', col=(80, 140, 210), col2=(220, 240, 255), wpn='baston', proj='hielo', pspd=460, np=3, spread=0.35, keep=280, rng=420, cd=2.2, wu=0.6, elem='hielo', runes=32),
    'totem_hielo': E(n='Tótem glacial', hp=150, dmg=9, spd=0, r=18, ai='turret', shape='turret', style='hielo', col=(150, 200, 240), proj='hielo', pspd=320, np=10, rng=380, cd=2.4, wu=0.6, elem='hielo', runes=40),
    'espiritu_nieve': E(n='Espíritu de ventisca', hp=54, dmg=12, spd=175, r=13, ai='teleporter', shape='ghost', col=(200, 230, 255), rng=40, cd=1.6, wu=0.35, elem='hielo', runes=30),
    # Volcán
    'diablillo': E(n='Diablillo ígneo', hp=50, dmg=13, spd=190, r=12, ai='ranged', shape='flyer', style='imp', col=(200, 60, 40), col2=(60, 30, 30), proj='fuego', pspd=480, keep=240, rng=400, cd=1.8, wu=0.4, elem='fuego', runes=32),
    'golem_magma': E(n='Gólem de magma', hp=320, dmg=28, spd=80, r=25, ai='tank', shape='big', style='magma', col=(60, 44, 40), col2=(255, 120, 30), rng=85, cd=2.6, wu=1.0, slam=115, elem='fuego', runes=90),
    'salamandra': E(n='Salamandra', hp=95, dmg=18, spd=170, r=15, ai='charger', shape='quad', style='salamandra', col=(230, 100, 40), rng=320, cd=2.5, wu=0.55, cspd=600, elem='fuego', runes=36),
    'brasa': E(n='Brasa viviente', hp=36, dmg=30, spd=185, r=12, ai='exploder', shape='blob', col=(255, 120, 30), boom=90, elem='fuego', rng=40, cd=1, wu=0.55, glow=True, runes=20),
    'cultista': E(n='Cultista de la llama', hp=80, dmg=12, spd=130, r=14, ai='summoner', shape='humanoid', style='cultista', col=(140, 30, 30), col2=(30, 20, 20), wpn='sello', proj='fuego', pspd=420, keep=300, rng=420, cd=2.2, wu=0.5, summon='brasa', scd=7, runes=44),
    # Cristal
    'golem_cristal': E(n='Gólem de cristal', hp=340, dmg=26, spd=82, r=24, ai='tank', shape='big', style='cristal', col=(140, 110, 200), col2=(230, 180, 255), rng=85, cd=2.4, wu=0.9, slam=110, elem='cristal', runes=95),
    'centinela': E(n='Centinela prismático', hp=170, dmg=12, spd=0, r=17, ai='turret', shape='turret', style='cristal', col=(200, 140, 255), proj='cristal', pspd=520, np=5, spread=0.5, aim=True, rng=460, cd=1.7, wu=0.5, runes=48),
    'fantasma_prisma': E(n='Espectro prismático', hp=70, dmg=17, spd=180, r=13, ai='teleporter', shape='ghost', col=(230, 160, 255), rng=40, cd=1.4, wu=0.3, runes=40),
    'polilla': E(n='Polilla lunar', hp=34, dmg=9, spd=240, r=12, ai='swarm', shape='flyer', style='polilla', col=(200, 200, 255), col2=(120, 110, 200), rng=24, cd=0.7, wu=0.05, glow=True, runes=18),
    'escarabajo': E(n='Escarabajo de cuarzo', hp=120, dmg=20, spd=120, r=16, ai='charger', shape='scorpion', style='escarabajo', col=(170, 130, 230), rng=320, cd=2.6, wu=0.6, cspd=560, runes=40),
    # Necrópolis
    'esqueleto': E(n='Esqueleto', hp=58, dmg=14, spd=150, r=13, ai='melee', shape='humanoid', style='esqueleto', col=(220, 215, 200), col2=(120, 110, 100), wpn='espada', rng=40, cd=1.3, wu=0.4, undead=True, runes=26),
    'esq_arquero': E(n='Arquero esquelético', hp=46, dmg=13, spd=140, r=13, ai='ranged', shape='humanoid', style='esqueleto', col=(210, 205, 190), col2=(90, 80, 70), wpn='arco', proj='hueso', pspd=540, keep=280, rng=440, cd=1.7, wu=0.5, undead=True, runes=28),
    'nigromante': E(n='Nigromante', hp=90, dmg=14, spd=125, r=14, ai='summoner', shape='humanoid', style='nigromante', col=(50, 40, 60), col2=(140, 255, 160), wpn='baston', proj='alma', pspd=380, keep=320, rng=420, cd=2.3, wu=0.5, summon='esqueleto', scd=8, undead=True, runes=55),
    'espectro': E(n='Espectro', hp=70, dmg=18, spd=170, r=13, ai='teleporter', shape='ghost', col=(140, 255, 200), rng=40, cd=1.5, wu=0.35, undead=True, runes=38),
    'caballero_maldito': E(n='Caballero maldito', hp=300, dmg=30, spd=120, r=18, ai='melee', shape='humanoid', style='armadura', col=(70, 70, 80), col2=(140, 30, 200), wpn='mandoble', rng=70, cd=1.6, wu=0.6, undead=True, elite=True, runes=110),
    # Aliados invocados
    'muneco': E(n='Muñeco de entrenamiento', hp=4000, dmg=0, spd=0, r=16, ai='dummy', shape='dummy', col=(170, 140, 80), col2=(200, 60, 50), rng=0, cd=99, wu=1, runes=0),
    # --- Humanos y humanoides con patrones complejos (ai='pattern') ---
    'espadachin': E(n='Espadachín errante', hp=80, dmg=12, spd=180, r=13, ai='pattern', move='duel', shape='humanoid', style='duelista', col=(150, 40, 50),
                    col2=(235, 225, 205), wpn='espada', pats=['combo3', 'sidestep', 'lunge', 'guard'], cd=1.1, rng=40, wu=0.3, runes=42, human=True),
    'ballestero': E(n='Ballestero mercenario', hp=55, dmg=24, spd=140, r=13, ai='pattern', move='kite', keep=340, shape='humanoid', style='ballestero',
                    col=(90, 100, 70), col2=(170, 140, 100), wpn='ballesta', pats=['snipe', 'retreat_shot'], cd=1.6, rng=40, wu=0.3, runes=38, human=True),
    'acechador': E(n='Acechador', hp=58, dmg=16, spd=225, r=12, ai='pattern', move='flank', shape='humanoid', style='asesino', col=(40, 40, 50),
                   col2=(160, 30, 50), wpn='daga', pats=['vanish_stab', 'knives', 'smoke'], cd=1.3, rng=40, wu=0.3, runes=44, human=True),
    'guardia_norte': E(n='Guardia del Norte', hp=150, dmg=18, spd=120, r=15, ai='pattern', move='advance', shape='humanoid', style='caballero',
                       col=(110, 120, 140), col2=(200, 200, 215), wpn='espada', shield=True, pats=['shield_bash', 'overhead', 'guard'], cd=1.3, rng=40,
                       wu=0.3, elem='hielo', runes=55, human=True),
    'hereje': E(n='Hereje de la ciénaga', hp=68, dmg=14, spd=130, r=13, ai='pattern', move='kite', keep=300, shape='humanoid', style='brujo',
                col=(70, 90, 60), col2=(160, 220, 90), wpn='baston', pats=['orb_ring', 'curse_lines', 'blink'], cd=1.8, rng=40, wu=0.3, elem='veneno',
                runes=46, human=True),
    'comandante': E(n='Señor de la guerra', hp=240, dmg=20, spd=140, r=17, ai='pattern', move='advance', shape='humanoid', style='comandante',
                    col=(120, 40, 40), col2=(230, 190, 90), wpn='lanza', pats=['banner', 'spear_combo', 'call_volley', 'lunge'], cd=1.4, rng=40, wu=0.3,
                    elite=True, runes=120, human=True),
    'monje': E(n='Monje prismático', hp=88, dmg=11, spd=215, r=13, ai='pattern', move='duel', shape='humanoid', style='monje', col=(210, 170, 230),
               col2=(250, 240, 250), wpn='punos', pats=['palm_flurry', 'sidestep', 'kick_wave'], cd=1.0, rng=40, wu=0.3, runes=46, human=True),
    'templario': E(n='Templario caído', hp=190, dmg=22, spd=125, r=16, ai='pattern', move='advance', shape='humanoid', style='templario',
                   col=(80, 76, 90), col2=(220, 200, 140), wpn='mandoble', pats=['holy_slam', 'sweep', 'judgement'], cd=1.5, rng=40, wu=0.3,
                   elem='sagrado', undead=True, runes=70, human=True),
    'danzarin': E(n='Danzarín de las dunas', hp=74, dmg=12, spd=205, r=13, ai='pattern', move='duel', shape='humanoid', style='danzarin',
                  col=(200, 110, 50), col2=(240, 220, 170), wpn='katana', pats=['whirl_dance', 'combo3', 'sidestep'], cd=1.1, rng=40, wu=0.3, runes=44,
                  human=True),
    'caballero_ceniza': E(n='Caballero de ceniza', hp=175, dmg=22, spd=120, r=16, ai='pattern', move='advance', shape='humanoid', style='caballero',
                          col=(60, 50, 50), col2=(255, 120, 40), wpn='hacha', shield=True, pats=['shield_bash', 'overhead', 'fire_trail', 'guard'],
                          cd=1.4, rng=40, wu=0.3, elem='fuego', runes=62, human=True),
    'piro_renegado': E(n='Piromante renegado', hp=64, dmg=16, spd=135, r=13, ai='pattern', move='kite', keep=300, shape='humanoid', style='brujo',
                       col=(150, 40, 30), col2=(255, 150, 60), wpn='vara', pats=['curse_lines', 'orb_ring', 'blink'], cd=1.7, rng=40, wu=0.3,
                       elem='fuego', runes=48, human=True),
    'inquisidor': E(n='Inquisidor', hp=84, dmg=15, spd=130, r=14, ai='pattern', move='kite', keep=280, shape='humanoid', style='inquisidor',
                    col=(180, 170, 150), col2=(200, 40, 40), wpn='sello', pats=['judgement', 'orb_ring', 'blink'], cd=1.6, rng=40, wu=0.3,
                    elem='sagrado', runes=52, human=True),
    'sombra_clon': E(n='Reflejo de sombra', hp=260, dmg=14, spd=200, r=16, ai='pattern', move='kite', keep=260, shape='ghost', col=(120, 60, 200),
                     pats=['knives', 'blink', 'curse_lines'], cd=1.3, rng=40, wu=0.3, runes=0),
    'espiritu': E(n='Espíritu aliado', hp=60, dmg=12, spd=230, r=11, ai='minion', shape='ghost', col=(120, 230, 220), rng=34, cd=0.9, wu=0.15, runes=0),
    'caballero_espectral': E(n='Caballero espectral', hp=400, dmg=26, spd=200, r=17, ai='minion', shape='humanoid', style='espectral', col=(110, 220, 210), col2=(200, 255, 250), wpn='mandoble', rng=70, cd=1.1, wu=0.25, runes=0),
}

# ---------------------------------------------------------------- jefes
BOSSES = {
    'rey_colmillo': dict(n='Rey Colmillo', t='Señor de la Manada', hp=2600, dmg=22, spd=175, r=40, shape='quad', style='lobo_rey', col=(80, 76, 90), col2=(220, 40, 50),
                         elem='sangrado', proj='sangre', summon='lobo', atks=['combo', 'charge', 'shockwave', 'summon', 'volley'], biome=[B_PLAINS], runes=2500),
    'ent_ancestral': dict(n='Ent Ancestral', t='Corazón del Bosque', hp=3400, dmg=24, spd=70, r=48, shape='big', style='treant', col=(76, 56, 36), col2=(80, 150, 60),
                          elem='veneno', proj='espina', summon='hongo', atks=['spikes', 'summon', 'slam', 'volley', 'nova'], biome=[B_FOREST], runes=2800),
    'matriarca': dict(n='Matriarca Arácnida', t='Reina de las Telarañas', hp=3000, dmg=22, spd=150, r=42, shape='spider', col=(50, 30, 40), col2=(200, 30, 60),
                      elem='veneno', proj='telarana', summon='arana', atks=['volley', 'summon', 'charge', 'rain', 'spiral'], biome=[B_FOREST, B_SWAMP], runes=2800),
    'hidra': dict(n='Hidra de la Ciénaga', t='Las Tres Fauces', hp=3800, dmg=24, spd=80, r=46, shape='hydra', col=(70, 110, 70), col2=(200, 220, 120),
                  elem='veneno', proj='veneno', summon='limo', atks=['breath', 'volley', 'spikes', 'nova', 'rain'], biome=[B_SWAMP], runes=3400),
    'gusano_colosal': dict(n='Devorador de Arena', t='El Hambre del Desierto', hp=3800, dmg=28, spd=190, r=44, shape='worm', col=(170, 130, 90), col2=(220, 90, 80),
                           elem='', proj='roca', summon='escorpion', atks=['burrow', 'nova', 'spikes', 'charge', 'burrow'], biome=[B_DESERT], runes=3400),
    'faraon': dict(n='Faraón Sin Nombre', t='El Que No Muere', hp=3600, dmg=24, spd=130, r=30, shape='humanoid', style='faraon', col=(230, 190, 70), col2=(40, 90, 160),
                   elem='fuego', proj='fuego', summon='momia', atks=['teleport', 'beam', 'summon', 'spiral', 'rain'], biome=[B_DESERT], runes=3400),
    'wyrm': dict(n='Wyrm de Escarcha', t='Aliento del Invierno', hp=4000, dmg=26, spd=165, r=46, shape='dragon', col=(190, 220, 245), col2=(80, 150, 220),
                 elem='hielo', proj='hielo', summon='lobo_escarcha', atks=['breath', 'rain', 'shockwave', 'charge', 'nova'], biome=[B_SNOW], runes=3600),
    'senor_magma': dict(n='Señor del Magma', t='Furia del Volcán', hp=4600, dmg=30, spd=95, r=48, shape='big', style='magma', col=(50, 36, 34), col2=(255, 110, 20),
                        elem='fuego', proj='fuego', summon='brasa', atks=['rain', 'slam', 'nova', 'spikes', 'shockwave'], biome=[B_VOLCANO], runes=4400),
    'coloso': dict(n='Coloso de Cristal', t='El Prisma Viviente', hp=4800, dmg=28, spd=85, r=48, shape='big', style='cristal', col=(140, 100, 210), col2=(240, 190, 255),
                   elem='cristal', proj='cristal', summon='polilla', atks=['beam', 'spiral', 'slam', 'shockwave', 'nova'], biome=[B_CRYSTAL], runes=4400),
    'caballero_errante': dict(n='Caballero Errante', t='Juramento Roto', hp=4200, dmg=30, spd=190, r=26, shape='humanoid', style='errante', col=(60, 60, 70), col2=(230, 200, 120),
                              elem='sagrado', proj='sombra', summon='esqueleto', wpn='mandoble', atks=['combo', 'charge', 'spikes', 'teleport', 'volley'], biome=[B_CURSED, B_PLAINS], runes=4400),
    'lich': dict(n='Rey Lich', t='Señor de los Huesos', hp=4400, dmg=26, spd=110, r=30, shape='humanoid', style='lich', col=(40, 30, 50), col2=(120, 255, 170),
                 elem='', proj='alma', summon='esqueleto', wpn='baston', atks=['spiral', 'summon', 'teleport', 'rain', 'beam'], biome=[B_CURSED], runes=4400),
    # Jefes nocturnos
    'bestia_bicefala': dict(n='Gemelos Voraces', t='Pesadilla de la Primera Noche', hp=8500, dmg=30, spd=190, r=54, shape='quad', style='bicefala', col=(40, 30, 36), col2=(255, 80, 40),
                            elem='fuego', proj='fuego', summon='diablillo', atks=['combo', 'charge', 'shockwave', 'breath', 'nova', 'rain'], night=1, runes=9000),
    'tejedora': dict(n='Tejedora del Vacío', t='Pesadilla de la Noche', hp=8000, dmg=28, spd=160, r=50, shape='spider', col=(26, 20, 40), col2=(160, 90, 255),
                     elem='', proj='sombra', summon='arana', atks=['summon', 'volley', 'beam', 'rain', 'spiral', 'charge'], night=1, runes=9000),
    'dragon_ceniza': dict(n='Dragón de Ceniza', t='Pesadilla de la Segunda Noche', hp=11000, dmg=34, spd=180, r=58, shape='dragon', col=(56, 48, 50), col2=(255, 120, 40),
                          elem='fuego', proj='fuego', summon='brasa', atks=['breath', 'rain', 'charge', 'nova', 'shockwave', 'spikes'], night=2, runes=14000),
    'centinela_alba': dict(n='Heraldo del Eclipse', t='Pesadilla de la Segunda Noche', hp=10500, dmg=32, spd=150, r=34, shape='humanoid', style='heraldo', col=(240, 230, 200), col2=(255, 200, 80),
                           elem='sagrado', proj='sagrado', summon='espectro', wpn='lanza', atks=['beam', 'combo', 'teleport', 'spiral', 'rain', 'spikes'], night=2, runes=14000),
    # Final
    'nocturnus': dict(n='Nocturnus', t='Señor de la Noche Eterna', hp=26000, dmg=36, spd=170, r=52, shape='nightlord', col=(20, 14, 30), col2=(190, 60, 255),
                      elem='', proj='sombra', summon='espectro', atks=['spiral', 'beam', 'rain', 'summon', 'teleport', 'pull', 'nova', 'combo', 'spikes'], night=3, runes=0),
}
BOSSES.update({
    'rey_empalado': dict(n='Valdrak', t='El Rey Empalado', hp=25000, dmg=36, spd=200, r=40, shape='impaled', col=(58, 54, 64), col2=(220, 24, 44),
                         elem='sangrado', proj='sangre', summon='esqueleto', atks=['combo', 'jump', 'chase', 'sweep', 'feint', 'spikes'], night=3, runes=0),
    'madre_abismo': dict(n='Ysolde', t='Madre del Abismo', hp=27000, dmg=33, spd=75, r=58, shape='abyss', col=(18, 26, 34), col2=(70, 255, 200),
                         elem='veneno', proj='sombra', summon='limo', atks=['spiral', 'rain', 'summon', 'nova', 'ringtrap', 'grid', 'wall', 'cross'],
                         night=3, runes=0),
    'bestia_eclipse': dict(n='Gharok', t='La Bestia que Devora el Sol', hp=24000, dmg=38, spd=240, r=54, shape='sunbeast', col=(34, 24, 26),
                           col2=(255, 150, 40), elem='fuego', proj='fuego', summon='lobo', atks=['charge', 'combo', 'jump', 'chase', 'sweep', 'shockwave',
                                                                                              'breath', 'rain'], night=3, runes=0),
})
FINALS = ['nocturnus', 'rey_empalado', 'madre_abismo', 'bestia_eclipse']
FINAL_SPECIAL = {
    'nocturnus': (['cover', 'meteorfield', 'eclipsebeam', 'shadowdash'], ['cover', 'eclipsebeam', 'shadowdash', 'eclipse']),
    'rey_empalado': (['bloodwave', 'impale', 'bloodchain', 'execution'], ['kneel', 'execution', 'bloodwave', 'impale']),
    'madre_abismo': (['tentacles', 'gaze', 'inkflood', 'abyssrise', 'eyes'], ['gaze', 'tentacles', 'abyssrise', 'eyes']),
    'bestia_eclipse': (['pounce', 'clawcombo', 'howl', 'sundevour', 'firecharge'], ['pounce', 'sundevour', 'clawcombo', 'firecharge']),
}
FINTRO_DUR = {'nocturnus': 6.4, 'rey_empalado': 6.8, 'madre_abismo': 6.6, 'bestia_eclipse': 6.6}
FINAL_INFO = {
    'nocturnus': dict(lore='El Señor de la Noche Eterna desciende desde un sol negro.', phases='Sol Negro · Lluvia de estrellas · Grietas del Eclipse'),
    'rey_empalado': dict(lore='Un rey que se atravesó con su propia espada para no morir jamás. Al arrancársela, despierta.',
                         phases='Lluvia de sangre · Círculo de espadas'),
    'madre_abismo': dict(lore='Algo enorme duerme bajo un charco de oscuridad en el centro de la arena. Tiene un solo ojo.',
                         phases='Marea de tinta · Oscuridad total'),
    'bestia_eclipse': dict(lore='La bestia que cae del cielo y se traga el sol para que la noche no termine nunca.',
                           phases='Anillo de fuego · Eclipse'),
}
BOSS_EXTRA = {
    'rey_colmillo': ['chase', 'sweep', 'ringtrap'], 'ent_ancestral': ['grid', 'wall', 'ringtrap'], 'matriarca': ['ringtrap', 'wall', 'jump'],
    'hidra': ['grid', 'sweep', 'wall'], 'gusano_colosal': ['jump', 'grid', 'chase'], 'faraon': ['cross', 'ringtrap', 'wall'],
    'wyrm': ['jump', 'sweep', 'wall'], 'senor_magma': ['grid', 'jump', 'ringtrap'], 'coloso': ['cross', 'grid', 'wall'],
    'caballero_errante': ['chase', 'feint', 'sweep', 'jump'], 'lich': ['ringtrap', 'cross', 'wall', 'clones'],
    'bestia_bicefala': ['chase', 'sweep', 'grid', 'jump'], 'tejedora': ['ringtrap', 'cross', 'clones', 'wall'],
    'dragon_ceniza': ['jump', 'grid', 'sweep', 'chase'], 'centinela_alba': ['cross', 'feint', 'ringtrap', 'chase'],
    'nocturnus': ['ringtrap', 'grid', 'cross', 'chase', 'clones', 'wall', 'jump', 'sweep', 'feint'],
    'rey_empalado': ['ringtrap', 'clones'], 'madre_abismo': ['clones'], 'bestia_eclipse': ['ringtrap', 'feint'],
}
for _k, _ex in BOSS_EXTRA.items():
    BOSSES[_k]['atks'] = BOSSES[_k]['atks'] + _ex
FIELD_BOSSES = [k for k, v in BOSSES.items() if 'biome' in v]
NIGHT1 = ['bestia_bicefala', 'tejedora']
NIGHT2 = ['dragon_ceniza', 'centinela_alba']


def lvl_cost(lvl):
    return int(160 * lvl ** 1.55)


MAX_LEVEL = 15


# ---------------------------------------------------------------- generación de botín
def roll_rarity(rnd, tier=1, bonus=0.0):
    w = [60, 26, 10, 3.5, 0.8]
    shift = (tier - 1) * 0.6 + bonus
    w = [w[0] / (1 + shift * 1.4), w[1] * (1 + shift * 0.2), w[2] * (1 + shift * 0.8), w[3] * (1 + shift * 1.5), w[4] * (1 + shift * 2.2)]
    t = rnd.random() * sum(w)
    for i, x in enumerate(w):
        t -= x
        if t <= 0:
            return i
    return 0


def make_weapon(rnd, rarity, cat=None, power=1.0):
    cat = cat or rnd.choice(RANDOM_CATS + EXTRA_DROP)
    c = WEAPON_CATS[cat]
    if c.get('cat') or c.get('hw'):
        # armas de la historia (y catalizadores): fijas, sin versiones al azar
        return _ah.make(cat)
    dmg = round(c['dmg'] * RARITY_MULT[rarity] * rnd.uniform(0.92, 1.08) * power, 1)
    elem = c.get('elem', '')
    if not elem and rnd.random() < [0.08, 0.22, 0.4, 0.6, 0.85][rarity]:
        elem = rnd.choice(ELEMENTS)
    naff = [0, 1, 1, 2, 3][rarity]
    aff = []
    keys = rnd.sample(list(WEAPON_AFFIXES), naff)
    for k in keys:
        aff.append([k, round(WEAPON_AFFIXES[k] * (1 + 0.45 * rarity) * rnd.uniform(0.8, 1.2))])
    if rarity == 4:
        name = rnd.choice(LEGENDARY_NAMES[cat])
    else:
        name = rnd.choice(WEAPON_NAMES[cat])
        if elem:
            name += ' ' + ELEM_SUFFIX[elem]
        elif rarity == 3:
            name += ' ' + rnd.choice(EPIC_SUFFIX)
    return {'t': 'w', 'c': cat, 'n': name, 'r': rarity, 'd': dmg, 'e': elem, 'a': aff}


def make_talisman(rnd, rarity, key=None):
    key = key or rnd.choice(list(TALISMANS))
    t = TALISMANS[key]
    val = round(t['val'] * (1 + 0.5 * rarity))
    return {'t': 't', 'k': key, 'n': t['name'], 'r': rarity, 's': t['stat'], 'v': val}


# ---------------------------------------------------------------- armas únicas (mazmorras)
UPASS_DESC = {'vampiro': 'Robas un 10% del daño infligido como vida.', 'trueno': 'Cada golpe desata un rayo encadenado.',
              'eco': 'Cada impacto se repite un instante después.', 'ejecutor': 'Doble daño a enemigos por debajo del 30% de vida.',
              'explosivo': 'Tus golpes pueden provocar explosiones.', 'frenesi': 'Cada golpe acelera tus ataques (hasta +60%).'}


def make_unique(rnd, idx, power=1.0):
    cat = UNIQUE_ORDER[idx % len(UNIQUE_ORDER)] if isinstance(idx, int) else idx
    c = WEAPON_CATS[cat]
    return {'t': 'w', 'c': cat, 'n': c['name'], 'r': 4, 'd': round(c['dmg'] * 2.2 * power, 1), 'e': c.get('elem', ''),
            'a': [['dmg', 15], ['crit', 8]], 'u': c['upass'], 'ud': UPASS_DESC[c['upass']]}


# ---------------------------------------------------------------- despertar de los personajes (transformaciones)
# (nombre, condición, meta, duración)
CHAR_TF = {
    'vanguardia': ('Avatar de Acero', 'Absorbe 600 de daño', 600, 10),
    'cazadora': ('Ojo del Cielo', 'Mata 6 enemigos desde lejos', 6, 10),
    'piromante': ('Avatar Ígneo', 'Mata 8 enemigos que estén ardiendo', 8, 12),
    'sombra': ('Señor de las Sombras', 'Asesta 8 críticos por la espalda', 8, 10),
    'berserker': ('Bestia Sangrienta', 'Inflige 700 de daño con menos del 35% de vida', 700, 12),
    'invocadora': ('Reina Espectral', 'Ten 4 espíritus aliados a la vez', 4, 12),
    'tempestad': ('Dios del Trueno', 'Asesta 45 golpes sin parar', 45, 10),
    'guardiana': ('Ascensión', 'Cura 500 de vida a ti o a tus aliados', 500, 12),
}
TF_DESC = {
    'vanguardia': '-40% de daño recibido, +30% de daño, inamovible.',
    'cazadora': 'Tus proyectiles se triplican y críticos +40%.',
    'piromante': 'Aura que quema a los enemigos cercanos, +25% de daño.',
    'sombra': 'Invisibilidad permanente y todos los golpes son críticos.',
    'berserker': '+30% robo de vida, +50% vel. de ataque, +20% de daño.',
    'invocadora': 'Invoca 3 espíritus y tus aliados invocados hacen el doble de daño.',
    'tempestad': 'Cada golpe encadena rayos y +30% de velocidad.',
    'guardiana': 'Aura sagrada que cura el triple y quema a los enemigos.',
}

DUNGEON_THEMES = {
    B_CURSED: ('Catacumbas Olvidadas', T_FLOOR, T_WALL), B_SNOW: ('Cripta de Escarcha', T_ICE, T_ROCK),
    B_VOLCANO: ('Forja Sumergida', T_ASH, T_ROCK), B_CRYSTAL: ('Geoda Resonante', T_CRYSTAL, T_ROCK),
    B_DESERT: ('Tumba del Faraón Rojo', T_DESERT, T_WALL), B_SWAMP: ('Gruta Fúngica', T_SWAMP, T_ROCK),
    B_FOREST: ('Raíces del Mundo', T_FOREST, T_ROCK), B_PLAINS: ('Madriguera Antigua', T_FLOOR, T_ROCK),
}


def make_loot(rnd, tier=1, bonus=0.0, power=1.0):
    r = roll_rarity(rnd, tier, bonus)
    if rnd.random() < 0.72:
        return make_weapon(rnd, r, power=power)
    return make_talisman(rnd, r)


def starting_weapon(char):
    cat = CHARACTERS[char]['weapon']
    rnd = random.Random(hash(char) & 0xffff)
    w = make_weapon(rnd, 0, cat)
    w['d'] = WEAPON_CATS[cat]['dmg']
    w['e'] = WEAPON_CATS[cat].get('elem', '')
    masc = cat in ('mandoble', 'martillo', 'latigo', 'arco', 'baston', 'sello', 'tomo', 'chakram', 'mangual')
    plural = {'punos': 'Garras gastadas', 'cuchillos': 'Cuchillos arrojadizos gastados', 'rodela': 'Espada y escudo gastados'}
    w['n'] = plural.get(cat) or WEAPON_NAMES[cat][0] + (' gastado' if masc else ' gastada')
    w['a'] = []
    return w


def move_names(cat):
    c = WEAPON_CATS[cat]
    names = []
    for m in c['combo']:
        if not names or names[-1] != m['n']:
            names.append(m['n'])
    return ' › '.join(names), c['heavy']['n'], c['art']['n']


def item_lines(it):
    """Texto descriptivo de un objeto (para la interfaz)."""
    lines = []
    if it['t'] == 'w':
        c = WEAPON_CATS[it['c']]
        lines.append(f"{c['name']}  ·  Daño {it['d']:.0f}  ·  {'Cuerpo a cuerpo' if c['kind'] == 'melee' else 'A distancia'}")
        combo, heavy, art = move_names(it['c'])
        lines.append(f"Combo: {combo}")
        lines.append(f"Fuerte: {heavy}")
        lines.append(f"Arte [C]: {art}  ({c['art']['acd']:.0f}s)")
        if c.get('innate'):
            for k, v in c['innate'].items():
                lines.append(f"Innato: +{v}{STAT_NAMES[k]}")
        if c.get('hw') or c.get('cat') or it.get('fx'):
            import personaje as _pj
            req = _ah.req_of(it['c'])
            if req:
                lines.append('Requisitos: ' + '  '.join(f"{_pj.ATTR_NAMES[a_]} {v}" for a_, v in req.items()))
            lines.append('Escalado: ' + '  '.join(f"{_pj.ATTR_NAMES[a_]} {g}" for a_, g in _pj.scaling(it['c']).items()))
        if it.get('u'):
            lines.append(f"ÚNICA: {it.get('ud', '')}")
            if c.get('udesc'):
                lines.append(f"«{c['udesc']}»")
        if it['e']:
            lines.append(f"Elemento: {ELEM_NAMES[it['e']]}")
        for k, v in it['a']:
            lines.append(f"+{v}{STAT_NAMES[k]}")
    elif it['t'] == 'a':
        import armaduras
        lines.append(f"Armadura  ·  {armaduras.SLOT_NAMES[it['sl']]}  ·  Defensa {it['d'] * 100:.1f}%  ·  Peso {it['w']:.1f}")
        lines.append(armaduras.SETS[it['set']]['who'])
    elif it['t'] == 'm':
        lines.append(f"Material de mejora  ·  x{it.get('q', 1)}  ·  lo usa Anselmo, el herrero de Brezal")
        lines.append(_ah.MATS[it['k']]['story'])
    elif it['t'] == 'c':
        from contenido_d import CONSUMABLES
        c = CONSUMABLES[it['k']]
        lines.append('Invocación' if c[5] else f"Consumible  ·  x{it.get('q', 1)}  (máx. {c[3]})")
        lines.append(c[1])
        lines.append('[4] usar  ·  [5] cambiar')
    else:
        from contenido_d import TAL_FAMILY, TAL_FAMILIES
        fam = TAL_FAMILY.get(it.get('k'))
        lines.append('Talismán' + (f"  ·  Familia: {TAL_FAMILIES[fam][0]}" if fam else ''))
        lines.append(f"+{it['v']}{STAT_NAMES[it['s']]}")
        if fam:
            lines.append(f"Pareja: {TAL_FAMILIES[fam][2]}")
    return lines


# ---------------------------------------------------------------- contenido desbloqueable (contenido.py)
from contenido import (NEW_CHARS, NEW_CHAR_ORDER, NEW_TF, NEW_TF_DESC, NEW_STYLES, NEW_WEAPONS, NEW_WEAPON_NAMES, NEW_LEGENDARY,
                       FORM_WEAPONS, WEAPON_UNLOCK, SKINS, RELICS, RELIC_ORDER, MAX_RELICS)
CHARACTERS.update(NEW_CHARS)
CHAR_ORDER.extend(NEW_CHAR_ORDER)
CHAR_TF.update(NEW_TF)
TF_DESC.update(NEW_TF_DESC)
WEAPON_CATS.update(NEW_WEAPONS)
WEAPON_NAMES.update(NEW_WEAPON_NAMES)
LEGENDARY_NAMES.update(NEW_LEGENDARY)
WEAPON_CATS.update(FORM_WEAPONS)
NEW_WEAPON_ORDER = list(NEW_WEAPONS)
EXTRA_DROP = []   # armas nuevas que han desbloqueado los jugadores de la partida (las fija el servidor)
ENEMIES['titere_gigante'] = E(n='Gran Títere', hp=900, dmg=34, spd=150, r=26, ai='minion', shape='humanoid', style='titere', col=(140, 100, 60),
                              col2=(200, 170, 120), wpn='martillo', rng=80, cd=1.2, wu=0.35, runes=0)
ENEMIES['lobo_espectral'] = E(n='Lobo espectral', hp=220, dmg=14, spd=260, r=13, ai='minion', shape='quad', style='lobo', col=(90, 210, 200),
                              col2=(200, 255, 250), rng=30, cd=0.8, wu=0.15, runes=0)


# ---------------------------------------------------------------- jefes de las mazmorras únicas
from mazmorras import DBOSSES, DB_SPECIAL, DB_INTRO_DUR, DUNGEON_ARENAS, DUNGEON_ORDER  # noqa: E402
BOSSES.update(DBOSSES)
# jefes de la historia (H3): se dibujan y pelean con jefes.py / server_jefes.py / client_jefes.py
BOSSES['ulric'] = dict(n='Ulric, el Cosechador', t='Verdugo de la Guardia Gris', hp=1150, dmg=17, spd=118, r=20, shape='jefe_h',
                       col=(58, 52, 56), col2=(170, 40, 40), elem='', atks=[], runes=900, story=True)
BOSSES['bestia'] = dict(n='Ruperto, la Bestia del Molino', t='El molinero de Brezal', hp=1500, dmg=20, spd=132, r=26, shape='jefe_h',
                        col=(96, 68, 46), col2=(150, 40, 30), elem='', atks=[], runes=1500, story=True)
BOSSES['gaspar'] = dict(n='Sir Gaspar, el Heraldo Cojo', t='Comandante de la Guardia Gris', hp=2050, dmg=24, spd=104, r=21, shape='jefe_h',
                        col=(112, 116, 128), col2=(230, 196, 90), elem='', atks=[], runes=2400, story=True)
BOSSES['lisandro'] = dict(n='Lisandro, el Lobo de la Corona', t='El perro del Rey', hp=2300, dmg=22, spd=190, r=20, shape='jefe_h',
                          col=(96, 92, 100), col2=(210, 176, 80), elem='', atks=[], runes=4000, story=True)
BOSSES['ciervo'] = dict(n='El Ciervo de Musgo', t='Guardián del Bosque Umbrío', hp=1900, dmg=21, spd=170, r=30, shape='jefe_h',
                        col=(70, 92, 52), col2=(150, 200, 110), elem='', atks=[], runes=3000, story=True)
# Acto II (II-b): los Hermanos Sanguijuela pelean juntos en su embarcadero (jefes.ARENAS['embarcadero'], pair)
BOSSES['abdon'] = dict(n='Abdón Sanguijuela, el Barquero', t='Rema las barcas blancas', hp=2000, dmg=23, spd=112, r=24,
                       shape='jefe_h', col=(92, 98, 86), col2=(196, 190, 170), elem='', atks=[], runes=5200, story=True)
BOSSES['senen'] = dict(n='Senén Sanguijuela, el Sangrador', t='Cría las sanguijuelas', hp=1500, dmg=17, spd=168, r=17,
                       shape='jefe_h', col=(110, 40, 44), col2=(214, 200, 176), elem='sangrado', atks=[], runes=0, story=True)
# II-d: Osric, el Sepulturero Mayor, en las Puertas de la Necrópolis (jefes.ARENAS['puertas'], server_osric.py)
BOSSES['osric'] = dict(n='Osric, el Sepulturero Mayor', t='Guarda las Puertas de la Necrópolis', hp=3500, dmg=24, spd=118, r=26,
                       shape='jefe_h', col=(84, 74, 62), col2=(176, 166, 150), elem='', atks=[], runes=6400, story=True)
# II-e1: el Hermano Bastian, el Inquisidor, en la nave de la Catedral (jefes.ARENAS['nave'], server_bastian.py)
BOSSES['bastian'] = dict(n='Hermano Bastian, el Inquisidor', t='Guarda la nave de la Catedral', hp=3800, dmg=25, spd=110,
                         r=24, shape='jefe_h', col=(44, 38, 42), col2=(170, 40, 30), elem='fuego', atks=[], runes=7200,
                         story=True)
# II-e3: Madre Ilse, la Santa de Cera, en el presbiterio de la Catedral (jefes.ARENAS['presbiterio'], server_ilse.py)
BOSSES['ilse'] = dict(n='Madre Ilse, la Santa de Cera', t='La Santa de la Catedral', hp=4700, dmg=27, spd=80, r=34,
                      shape='jefe_h', col=(226, 208, 164), col2=(250, 196, 110), elem='fuego', atks=[], runes=9000,
                      story=True)
# II-g2: la Reina Ahogada, Nerea de Aguaclara, en el Salón del Trono de la Ciudad hundida (jefes.ARENAS['trono'],
# server_reina.py)
BOSSES['reina'] = dict(n='La Reina Ahogada', t='Nerea, reina de Aguaclara', hp=4200, dmg=25, spd=96, r=28,
                       shape='jefe_h', col=(96, 140, 150), col2=(200, 236, 240), elem='hielo', atks=[], runes=7800,
                       story=True)
# III-b: Zahir, el Jinete del Simún, en la Garganta, entre las dunas y Arena Eterna (jefes.ARENAS['garganta'], server_zahir.py)
BOSSES['zahir'] = dict(n='Zahir, el Jinete del Simún', t='El que mira las caras', hp=5000, dmg=28, spd=205, r=28,
                       shape='jefe_h', col=(170, 148, 112), col2=(44, 58, 104), elem='', atks=[], runes=9400,
                       story=True)
BOSSES['corvina'] = dict(n='Lady Corvina, la Castellana Cuervo', t='Señora del Castillo Gris', hp=1750, dmg=19, spd=150, r=18, shape='jefe_h',
                         col=(40, 36, 48), col2=(150, 30, 60), elem='', atks=[], runes=2800, story=True)

# ---------------------------------------------------------------- talismanes nuevos (fase D, familias)
from contenido_d import TALISMAN_EXTRA, TAL_FAMILY, TAL_FAMILIES  # noqa: E402
for _k, (_n, _s, _v, _f) in TALISMAN_EXTRA.items():
    TALISMANS[_k] = dict(name=_n, stat=_s, val=_v)
from contenido_d import HUNTERS  # noqa: E402
ENEMIES.update(HUNTERS)

# ---------------------------------------------------------------- enemigos nuevos por bioma (fase D)
from contenido_d import ENEMIES_D  # noqa: E402
for _k, _d in ENEMIES_D.items():
    ENEMIES[_k] = {kk: vv for kk, vv in _d.items() if kk != 'bio'}
    for _b, _w in _d.get('bio', {}).items():
        BIOMES[_b]['enemies'][_k] = _w


# ---------------------------------------------------------------- la guarnición del Castillo Gris (historia, castillo.py)
# Gris de la Guardia: tabardo gris claro sobre la cota. Solo salen en el castillo (no están en ningún bioma).
def _gris(base, **kw):
    d = dict(ENEMIES[base], **kw)
    d.pop('elem', None)
    d.pop('bio', None)
    return d


ENEMIES['gris_soldado'] = _gris('guardia_norte', n='Soldado de la Guardia Gris', col=(112, 114, 124), col2=(200, 202, 212),
                                hp=120, dmg=15, runes=48)
ENEMIES['gris_ballestero'] = _gris('ballestero', n='Ballestero de la Guardia Gris', col=(104, 106, 116), col2=(190, 190, 198), runes=40)
ENEMIES['gris_lancero'] = _gris('lancero', n='Lancero de la Guardia Gris', col=(118, 120, 130), col2=(70, 72, 82), runes=44)
# H4f: la Perrera Real (perrera.py)
ENEMIES['sabueso_rey'] = _gris('lobo', n='Sabueso del Rey', col=(70, 62, 58), col2=(210, 176, 80), hp=60, dmg=11, spd=225, runes=30)
ENEMIES['gris_montero'] = _gris('ballestero', n='Ilario, el montero mayor', col=(92, 84, 60), col2=(60, 70, 44), hp=280, dmg=20,
                                runes=170, elite=True)
# 2026-12-09, paso 5: los cazarrecompensas del Acto I (server_story.PACKS): el Rey paga por tu cabeza desde la Cosecha
ENEMIES['cazarrecompensas'] = _gris('espadachin', n='Cazarrecompensas', col=(110, 84, 62), col2=(170, 60, 50), runes=34)
ENEMIES['cazarrecompensas_arco'] = _gris('arquero', n='Cazarrecompensas con arco', col=(96, 88, 64), col2=(170, 60, 50), runes=26)
# II-c (2026-12-11): los penitentes de la Llama Velada, la tropa de la Iglesia: hábito blanco con la llama roja en el pecho.
# Cobran el diezmo de cera, guardan los caminos de la Ciénaga y, desde que huyó el Hermano Odo, lo buscan (y en II-e, la
# Catedral).
ENEMIES['llama_penitente'] = _gris('guardia_norte', n='Penitente de la Llama Velada', col=(214, 206, 186), col2=(186, 46, 40),
                                   style='penitente', hp=130, dmg=16, runes=52)
ENEMIES['llama_ballestero'] = _gris('ballestero', n='Ballestero de la Llama Velada', col=(206, 198, 178), col2=(186, 46, 40),
                                    style='penitente_ballestero', runes=44)
# La Catedral grande (2026-12-11, catedral.py): los Hermanos de la Llama, los monjes que viven en la Catedral (rezan,
# cantan, cuidan las velas y pelean a puñetazos como les enseñaron en el claustro), y el Hermano Fabián, el Cerero Mayor:
# hace la cera de la Catedral en la Cerería y vierte los moldes. Maestro del Hermano Cirilo, que se fue; él se quedó.
ENEMIES['llama_hermano'] = _gris('monje', n='Hermano de la Llama', col=(110, 84, 62), col2=(186, 46, 40), style='hermano_llama',
                                 hp=110, dmg=14, runes=50)
# II-e2, el laboratorio de santos: la Hermana Clemencia, la de los Baños. Baja a los niños a la tina con la polea y les
# canta para que no lloren; la sangre de santo se la echa ella a la cera. Lleva el cucharón de la cera caliente.
ENEMIES['banera'] = _gris('inquisidor', n='Hermana Clemencia, la de los Baños', col=(226, 218, 200), col2=(150, 96, 56),
                          style='banera', hp=820, dmg=26, spd=120, r=17, runes=950, elite=True, undead=False)
ENEMIES['cerero_mayor'] = _gris('templario', n='Hermano Fabián, el Cerero Mayor', col=(150, 120, 86), col2=(232, 220, 190),
                                style='cerero', hp=900, dmg=30, spd=110, r=19, runes=900, elite=True, undead=False)
# II-g, la Ciudad hundida (hundida.py): la columna de la Guardia Gris que vino a la Cosecha de Aguaclara, ahogada en la
# Calzada con la armadura puesta; los buzos del Gremio de la Bolsa, que bajan a buscar el Resquicio de la reina para
# subastarlo; y Ambrosio, el capitán del puerto, que se ató a su ancla para no dejar su barco (lleva el ancla a cuestas).
ENEMIES['ahogado_gris'] = _gris('gris_soldado', n='Guardia Gris ahogado', col=(78, 100, 96), col2=(120, 140, 128),
                                style='ahogado_gris', hp=150, dmg=17, spd=92, runes=58, undead=True)
ENEMIES['buzo'] = _gris('bandido', n='Buzo del Gremio', col=(66, 84, 96), col2=(196, 160, 60), style='buzo', hp=92,
                        dmg=14, wpn='daga', runes=42)
ENEMIES['buzo_ballestero'] = _gris('ballestero', n='Ballestero del Gremio', col=(76, 88, 96), col2=(196, 160, 60),
                                   style='buzo_ballestero', runes=46)
ENEMIES['capitan_ahogado'] = _gris('capitan', n='Ambrosio, el capitán del puerto', col=(56, 80, 90), col2=(150, 120, 60),
                                   style='capitan_ahogado', hp=900, dmg=31, spd=96, r=19, wpn='martillo', runes=940,
                                   elite=True, undead=True)
# 2026-12-09, paso 5: la fauna que huye (server_fauna.py). ai 'flee': no atacan; fear = a qué distancia se asustan;
# meat = carne que dejan al cazarlos. Dibujo: gfx34.draw_critter (style). La cierva no lleva cuerna: col2 = col.
_FAUNA = dict(dmg=0, ai='flee', shape='quad', rng=0, cd=99.0, wu=0.0)
ENEMIES['ciervo'] = dict(_FAUNA, n='Ciervo', hp=44, spd=290, r=14, style='ciervo', col=(146, 96, 58), col2=(214, 200, 170),
                         runes=8, fear=340, meat=2)
ENEMIES['cierva'] = dict(_FAUNA, n='Cierva', hp=34, spd=300, r=13, style='ciervo', col=(156, 108, 68), col2=(156, 108, 68),
                         runes=6, fear=320, meat=1)
ENEMIES['conejo'] = dict(_FAUNA, n='Conejo', hp=6, spd=300, r=9, style='conejo', col=(150, 128, 104), runes=2, fear=200, meat=1)
ENEMIES['zorro'] = dict(_FAUNA, n='Zorro', hp=16, spd=290, r=11, style='zorro', col=(196, 104, 46), runes=4, fear=240)
ENEMIES['cabra'] = dict(_FAUNA, n='Cabra montés', hp=30, spd=260, r=13, style='cabra', col=(152, 140, 118), runes=5, fear=300,
                        meat=1)
ENEMIES['oveja'] = dict(_FAUNA, n='Oveja de Brezal', hp=22, spd=130, r=13, style='oveja', col=(226, 222, 208), runes=0,
                        fear=130, meat=1)
ENEMIES['gris_carcelero'] = _gris('capitan', n='Bodo, el carcelero', col=(86, 82, 78), col2=(54, 50, 48), hp=300, dmg=24,
                                  runes=160, elite=True)
# 2026-12-12, el Castillo Gris como escenario entero (castillo.py, CASTILLO.md): los carreteros de la Cosecha, que esperan
# la luna nueva en su real, al pie de la muralla (con los sabuesos que les presta la Perrera); Ivo, el sargento de la
# Cosecha, que cuenta a los niños con tiza y manda los carros; Tobías, el cuervero de la castellana, que suelta a sus
# cuervos y tira el cuchillo de despiezar la carroña; y los Caballeros de la Castellana, que guardan el Patio Alto
ENEMIES['gris_carretero'] = _gris('bandido', n='Carretero de la Cosecha', col=(96, 78, 58), col2=(150, 122, 80),
                                  style='carretero', hp=100, dmg=14, spd=140, wpn='martillo', runes=36)
ENEMIES['gris_sargento'] = _gris('comandante', n='Ivo, el sargento de la Cosecha', col=(112, 114, 124), col2=(228, 228, 232),
                                 style='sargento', hp=760, dmg=27, spd=120, r=18, runes=700, elite=True)
ENEMIES['gris_cuervero'] = _gris('nigromante', n='Tobías, el cuervero', col=(44, 42, 50), col2=(120, 110, 96),
                                 style='cuervero', hp=520, dmg=18, spd=150, r=15, proj='cuchillo', summon='cuervo', scd=6,
                                 undead=False, runes=640, elite=True)
ENEMIES['gris_caballero'] = _gris('guardia_norte', n='Caballero de la Castellana', col=(60, 60, 70), col2=(30, 30, 36),
                                  style='caballero_cuervo', hp=250, dmg=23, spd=128, r=16, runes=90)
