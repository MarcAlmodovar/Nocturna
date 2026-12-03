# -*- coding: utf-8 -*-
"""Mazmorras únicas: cada arma única tiene su propio dominio, una sola arena y un jefe que solo vive allí.

Al entrar en la mazmorra apareces directamente en la arena. El jefe duerme hasta que te acercas,
despierta con una cinemática propia, y a mitad de combate transforma el escenario (fase 2).
Al vencerlo suelta su arma única.
"""

# Tiles (copiados de data para no crear importaciones circulares)
(T_DEEP, T_SHALLOW, T_SAND, T_GRASS, T_FOREST, T_SWAMP, T_DESERT, T_SNOW, T_ICE,
 T_ASH, T_LAVA, T_CRYSTAL, T_CURSED, T_ROCK, T_ROAD, T_FLOOR, T_WALL, T_BRIDGE) = range(18)
(D_NONE, D_TREE, D_PINE, D_DEADTREE, D_PALM, D_CACTUS, D_ROCK, D_BOULDER, D_CRYSTAL, D_TOMB,
 D_MUSHROOM, D_BUSH, D_FLOWERS, D_TUFT, D_BONES, D_REEDS, D_ICESPIKE, D_OBSIDIAN, D_TENT,
 D_CAMPFIRE, D_PILLAR, D_STATUE, D_BIGTREE, D_SNOWPINE, D_GLOWSHROOM) = range(25)

# --------------------------------------------------------------------------- jefes
DBOSSES = {
    'rey_ceniza': dict(n='Azhrak', t='El Rey Ceniza', hp=7400, dmg=31, spd=170, r=36, shape='dboss', col=(46, 38, 40), col2=(255, 96, 30),
                       elem='fuego', proj='fuego', summon='brasa', atks=['combo', 'jump', 'sweep', 'chase', 'shockwave'], dboss=1, runes=6000),
    'dragon_trueno': dict(n='Vyrnax', t='El Dragón del Cielo Partido', hp=7800, dmg=30, spd=210, r=50, shape='dboss', col=(60, 66, 92),
                          col2=(250, 240, 110), elem='rayo', proj='rayo', summon='polilla', atks=['breath', 'charge', 'sweep', 'nova'], dboss=1,
                          runes=6000),
    'kagetsu': dict(n='Kagetsu', t='El Maestro de los Mil Cortes', hp=6200, dmg=28, spd=270, r=20, shape='dboss', col=(40, 44, 60),
                    col2=(170, 200, 255), elem='hielo', proj='luna', summon='espectro', atks=['combo', 'chase', 'feint', 'sweep'], dboss=1,
                    runes=6000),
    'reina_glacial': dict(n='Hrima', t='La Reina del Invierno Eterno', hp=7200, dmg=29, spd=150, r=30, shape='dboss', col=(190, 220, 245),
                          col2=(120, 210, 255), elem='hielo', proj='hielo', summon='lobo_escarcha', atks=['spiral', 'rain', 'nova', 'wall', 'ringtrap'],
                          dboss=1, runes=6000),
    'conde_carmesi': dict(n='Conde Vaelor', t='El Señor de la Catedral Carmesí', hp=7000, dmg=30, spd=220, r=24, shape='dboss',
                          col=(40, 20, 30), col2=(230, 30, 60), elem='sangrado', proj='sangre', summon='espectro',
                          atks=['combo', 'teleport', 'cross', 'chase', 'feint'], dboss=1, runes=6000),
    'astrologo': dict(n='Orrevan', t='El Astrólogo Caído', hp=6800, dmg=28, spd=120, r=30, shape='dboss', col=(40, 40, 90), col2=(140, 170, 255),
                      elem='cristal', proj='estrella', summon='polilla', atks=['spiral', 'teleport', 'grid', 'cross', 'beam'], dboss=1, runes=6000),
    'devoradora': dict(n='Nhal', t='La Que Devora la Luz', hp=7600, dmg=30, spd=150, r=44, shape='dboss', col=(16, 10, 26), col2=(170, 80, 255),
                       elem='', proj='sombra', summon='espectro', atks=['spiral', 'nova', 'ringtrap', 'cross', 'wall'], dboss=1, runes=6000),
    'dragon_ancestral': dict(n='Ignareth', t='El Primer Dragón', hp=8200, dmg=32, spd=190, r=56, shape='dboss', col=(110, 40, 30),
                             col2=(255, 150, 50), elem='fuego', proj='fuego', summon='brasa', atks=['breath', 'charge', 'rain', 'shockwave'],
                             dboss=1, runes=6000),
}

# ataques propios (fase 1, añadidos en fase 2)
DB_SPECIAL = {
    'rey_ceniza': (['ashwave', 'throneslam', 'eruption'], ['blacksunfall', 'flamepillars']),
    'dragon_trueno': (['thunderdive', 'chainbolt', 'stormbreath'], ['tempest', 'thunderdive']),
    'kagetsu': (['iaido', 'mooncrescents', 'petalstorm'], ['thousandcuts', 'clonedance']),
    'reina_glacial': (['icelances', 'iceprison', 'avalanche'], ['frostnova', 'icelances']),
    'conde_carmesi': (['batswarm', 'bloodlance', 'bloodrain'], ['crimsonmoon', 'batswarm']),
    'astrologo': (['orbitstars', 'comet', 'constellation'], ['starfall', 'gravitywell']),
    'devoradora': (['singularity', 'voidrifts', 'swallow'], ['horizon', 'singularity']),
    'dragon_ancestral': (['flamesweep', 'winggust', 'fireballs'], ['skydive', 'inferno']),
}

DB_INTRO_DUR = {'rey_ceniza': 6.4, 'dragon_trueno': 6.4, 'kagetsu': 5.8, 'reina_glacial': 6.2, 'conde_carmesi': 6.2, 'astrologo': 6.2,
                'devoradora': 6.4, 'dragon_ancestral': 6.6}

# --------------------------------------------------------------------------- arenas
# uniq: arma única que guarda. floor/wall: tiles. deco: decoración sólida en anillo. sky: fondo animado del cliente.
DUNGEON_ARENAS = {
    'u_solnegro': dict(boss='rey_ceniza', name='Trono de Ceniza', floor=T_ASH, wall=T_ROCK, deco=D_OBSIDIAN, sky='lava', layout='ring', ndeco=6, soft=[D_BONES],
                       lore='Un rey que se negó a apagarse. Su trono flota sobre un mar de lava.',
                       p2='¡El sol se vuelve negro y la lava sube!', amb=((195, 124, 104), (143, 67, 52))),
    'u_tormenta': dict(boss='dragon_trueno', name='Picos del Cielo Partido', floor=T_FLOOR, wall=T_ROCK, deco=D_BOULDER, sky='nubes', layout='scatter', soft=[D_TUFT],
                       lore='Por encima de las nubes, donde el rayo nace, duerme un dragón enroscado en la montaña.',
                       p2='¡La tormenta se desata sobre la cumbre!', amb=((156, 169, 208), (91, 96, 143))),
    'u_luna': dict(boss='kagetsu', name='Jardín de la Luna Creciente', floor=T_GRASS, wall=T_WALL, deco=D_PILLAR, sky='luna', layout='ring', ndeco=6, soft=[D_FLOWERS, D_FLOWERS, D_TUFT],
                   lore='Un jardín eterno bajo la luna. Un espadachín espera sentado a su último rival.',
                   p2='¡La luna se tiñe de rojo! Los pétalos cortan', amb=((156, 156, 221), (156, 78, 104))),
    'u_glaciar': dict(boss='reina_glacial', name='Lago del Invierno Eterno', floor=T_ICE, wall=T_SNOW, deco=D_ICESPIKE, sky='hielo', layout='scatter',
                      lore='La reina que congeló su propio reino para que nada envejeciera jamás.',
                      p2='¡Ventisca! El hielo se resquebraja', amb=((221, 247, 255), (143, 169, 221))),
    'u_carmesi': dict(boss='conde_carmesi', name='Catedral Carmesí', floor=T_FLOOR, wall=T_WALL, deco=D_PILLAR, sky='catedral', layout='aisle', soft=[D_BONES],
                      lore='Cada noche celebra misa para sus invitados. Nunca sale ninguno.',
                      p2='¡La luna roja se alza! La catedral sangra', amb=((169, 117, 143), (156, 52, 70))),
    'u_cometa': dict(boss='astrologo', name='Observatorio Estelar', floor=T_CRYSTAL, wall=T_WALL, deco=D_CRYSTAL, sky='espacio', layout='ring', ndeco=5,
                     lore='Quiso leer el destino en las estrellas y acabó cayendo entre ellas.',
                     p2='¡Las estrellas caen! El observatorio flota a la deriva', amb=((143, 143, 221), (104, 91, 195))),
    'u_vacio': dict(boss='devoradora', name='Horizonte de Sucesos', floor=T_CURSED, wall=T_WALL, deco=D_OBSIDIAN, sky='agujero', layout='open',
                    lore='Aquí no llega ni la luz. Algo hambriento espera en el centro de todo.',
                    p2='¡El horizonte se cierra! No te alejes del centro', amb=((124, 104, 156), (78, 52, 117))),
    'u_dragon': dict(boss='dragon_ancestral', name='Nido del Primer Dragón', floor=T_SAND, wall=T_ROCK, deco=D_BOULDER, sky='atardecer', layout='scatter', soft=[D_BONES, D_BONES],
                     lore='El primer dragón eligió morir en la cima del mundo. No llegó a morir.',
                     p2='¡El nido arde! Ignareth alza el vuelo', amb=((255, 182, 143), (221, 104, 65))),
}
DUNGEON_ORDER = list(DUNGEON_ARENAS)
DBOSS_TO_UNIQ = {v['boss']: k for k, v in DUNGEON_ARENAS.items()}
ARENA_R = 17          # radio de la arena en casillas
DUNGEON_BOX = 42      # tamaño del recuadro reservado en el mar
