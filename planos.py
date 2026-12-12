# -*- coding: utf-8 -*-
"""Planos de edificios en texto. Cada carácter es una casilla; se «estampan» en el mundo de la historia.

Leyenda:
  #  muro            .  suelo de losas     ,  camino          =  puente        ~  agua poco honda   w  agua honda
  R  roca            (espacio) terreno del bioma sin decoración                `  dejar lo que haya
  P  columna         S  estatua            T  árbol           t  tienda        F  hoguera          B  peñasco
  x  tumba           f  flores             G  Lugar de Gracia (suelo)
  C  cofre (suelo)   M  mercader (suelo)   b  huesos          r  escombros      m  setas
"""
from data import *

PLANOS = {}
ZTIGHT = set()          # planos que ponen ellos su borde con el mundo lineal (mundo.zcover): la Catedral

PLANOS['aldea'] = """
``````  T     T      ,      T      T  ``````
```   ######        ,        ######   ```
``  T #....#   f    ,    f   #....#    ``
`     #....#        ,        #....#     `
    T ##..##  T     ,     T  ##..##  T
               ,,,,,,,,,,,
  ######      ,,.........,,      ######
  #....#     ,,...........,,     #....#
  #....#,,,,,,.....P.P.....,,,,,,#....#
  #.....,    ,......G......,    ,.....#
  ######     ,,....P.F.P...,,    ######
   T          ,,.........,,          T
      f        ,,,,,,,,,,,     f
  T   ######        ,       ######   T
      #....#    t   ,   t   #....#
      #.....,,,,,,,,,,,,,,,,.....#
      ######        ,       ######
`  T        T       ,     T        T    `
``````              ,              ``````
"""

PLANOS['castillo'] = """
````````````````````````````````````````````````
``##########````````````````````````##########``
``#........#########################........#``
``#........#.......................#........#``
``#..P..P..#.......#########.......#..P..P..#``
``#........#.......#.......#.......#........#``
``###....###.......#...S...#.......###....###``
````#....#.........#...G...#.........#....#````
````#....#.........#.......#.........#....#````
````#....#.........####.####.........#....#````
````#....#..P..........................P..#````
````#....#................................#````
````#....#.........x.........x............#````
````#....#..P.................F........P..#````
````#....#................................#````
``###....###..........................###....###
``#........#..P......................P..#......#``
``#........#............................#......#``
``#..P..P..#############....#############..P...#``
``#........#           #....#           #......#``
``##########           #....#           ########``
`                      #,,,,#                  `
`                        ,,                     `
`                        ,,                     `
"""

PLANOS['ruina'] = """
``````````````````````````````````
```  #####    ##   P    ####  ````
``   #...     #.        ...#   ```
`    #.P.  B  #.   x    .P.#     `
     #...         ...    ..#
     ##        P.....P
          ..   .......   B   ##
    P    ...  ...S.G...  ..  #
          ..   .......       #
     #         P.....P      P
     #.. B        ...     ..#
`    #.P.    x     .    .P..#     `
``   ####   ##    ,,    #####    ``
```````````       ,,      ````````
"""

PLANOS['coliseo'] = """
`````````````##################`````````````
``````````####..................####````````
````````###..P....P......P....P...###``````
``````###............................###````
`````##....######################.....##````
````#....###                    ###....#````
```#....##                        ##....#```
``#....##                          ##....#``
``#...##                            ##...#``
`#....#                              #....#`
`#...#                                #...#`
`#...#                                #...#`
#....#                                #....#
#.G...                                ....P#
#....#                                #....#
`#...#                                #...#`
`#...#                                #...#`
`#....#                              #....#`
``#...##                            ##...#``
``#....##                          ##....#``
```#....##                        ##....#```
````#....###                    ###....#````
`````##....#########    #########.....##````
``````###.............................###```
````````###..P....P......P....P...###``````
``````````####......,,,,......####````````
`````````````#######,,,,#######`````````````
                    ,,,,
"""

PLANOS['puerta'] = """
RRRRRRRRRRRRRRRRRR########....########RRRRRRRRRRRRRRRRRR
RRRRRRRRRRRRRRRRRR#......#....#......#RRRRRRRRRRRRRRRRRR
RRRRRRRRRRRRRRRRRR#..P...#....#...P..#RRRRRRRRRRRRRRRRRR
RRRRRRRRRRRRRRRRRR#......#....#......#RRRRRRRRRRRRRRRRRR
RRRRRRRRRRRRRRRRRR###..###....###..###RRRRRRRRRRRRRRRRRR
``````````````````  S    ..G.    S  ``````````````````
``````````````````        ,,,,        ``````````````````
"""


# ------------------------------------------------------------------ sitios pequeños (relleno del mundo)
PLANOS['campamento'] = """
``  t     t  ``
`             `
 t    r    t  
    ,,,,,     
 r ,,,F,,, B  
    ,,,,,     
 t     C   t  
`  r       r `
``   t   t  ``
"""

PLANOS['ruina_peq'] = """
`##### `` ##.#`
`#...   `   .#`
`#.P.    x   #`
 #..         .
    ...C..   P
 P   ...    r#
`##r  ## .##`
"""

PLANOS['torre'] = """
``  ###  ``
` ##...## `
 #.......# 
 #...C...# 
 #.......# 
 ` ##.## ` 
``   ,   ``
"""

PLANOS['cementerio'] = """
 x  x  x  x  x 
               
 x  x  x  x  x 
       S       
 x  x  C  x  x 
               
 x  x     x  x 
       ,       
"""

PLANOS['santuario'] = """
`    P P    `
   P     P   
 P   f f   P 
    f S f    
 P   fCf   P 
   P     P   
`    P,P    `
"""

PLANOS['circulo'] = """
`   B   B   `
  B       B  
 B    m    B 
     mCm     
 B         B 
  B       B  
`   B   B   `
"""

PLANOS['mina'] = """
`RRRRRRRRRRRRR`
RRRRRR...RRRRRR
RRRR.......RRRR
RRR....C....RRR
RRRR.......RRRR
`RRRRR...RRRRR`
``RRRRR.RRRRR``
``````` ```````
"""

PLANOS['mercader'] = """
`  T      `
  t  F  t  
     M     
   ,,,,,   
"""

PLANOS['guarida'] = """
`   b   b   `
  b   r   b  
 b         b 
 r    C    r 
 b         b 
  b   r   b  
`   b   b   `
"""



def _arena(r, ground, rim, extra):
    """Plano redondo de una arena de jefe: suelo `ground` hasta el radio r, anillo `rim` justo fuera y lo que diga `extra`
    ({(dx, dy): carácter} desde el centro)."""
    n = r + 5
    rows = []
    for y in range(-n, n + 1):
        row = ''
        for x in range(-n, n + 1):
            d = (x * x + y * y) ** 0.5
            c = '`'
            if d <= r + 0.4:
                c = ground
            elif d <= r + 2.4:
                c = ' '
            elif d <= r + 4.4:
                c = rim(x, y, d)
            row += extra.get((x, y), c)
        rows.append(row)
    return '\n'.join(rows)


# Plaza de la Cosecha (Solmeria): tierra pisada donde la Guardia Gris reúne a los elegidos. Casas de los segadores alrededor,
# los huesos de los que se resistieron y la hoguera donde Ulric afila sus hoces. Al norte llega el camino de Espigal.
_cos = {(0, 16): ',', (0, 15): ',', (0, 17): ',', (1, 16): ',', (-1, 16): ','}
for (_x, _y) in [(-15, -6), (-16, -5), (-15, -5), (-16, -6), (15, -6), (16, -5), (15, -5), (16, -6), (-15, 7), (-16, 7), (15, 7), (16, 7)]:
    _cos[(_x, _y)] = '#'
_cos.update({(-9, -9): 'b', (8, -10): 'b', (10, 8): 'b', (-7, 10): 'b', (0, -10): 'F', (-11, 0): 'r', (11, 1): 'r'})
PLANOS['plaza_cosecha'] = _arena(13, ',', lambda x, y, d: 'T' if (x * 7 + y * 3) % 11 == 0 else ('f' if (x + y) % 5 == 0 else ' '), _cos)

# Patio del Heraldo: losas ante la Puerta del Castillo Gris (al norte), columnas rotas en el borde, dos estatuas del Rey
# a los lados de la entrada y los escombros del asedio que nadie ha retirado.
_her = {(-3, -18): 'S', (3, -18): 'S', (0, 18): ',', (0, 17): ',', (0, 16): ',', (-1, 17): ',', (1, 17): ','}
for _i in range(-2, 3):
    for _j in range(15, 19):
        _her[(_i, -_j)] = '.'
_her.update({(-8, 6): 'r', (9, -5): 'r', (-6, -9): 'r', (5, 10): 'r'})
import math as _m
for _i in range(18):
    _a = _i / 18 * _m.tau
    if abs(_m.sin(_a) + 1) < 0.08:      # hueco de la puerta (norte)
        continue
    _her.setdefault((round(_m.cos(_a) * 17), round(_m.sin(_a) * 17)), 'P' if _i % 3 else 'r')
PLANOS['patio_heraldo'] = _arena(14, '.', lambda x, y, d: 'r' if (x * 5 + y * 3) % 23 == 0 else ' ', _her)


# Prado del Molino (H4b): el prado al norte del molino de Brezal donde las ovejas ya no quieren pastar. El redil de
# Ambrosio, roto a zarpazos (trozos de valla en el borde); huesos de oveja; los sacos y cajas que Ruperto sacó a rastras del
# molino; la muela de piedra que arrancó y tiró aquí, y la hierba aplastada donde duerme.
_mol = {(-7, -6): 'b', (5, -8): 'b', (8, 4): 'b', (-9, 3): 'b', (-3, 8): 'b', (2, -3): 'b',
        (-5, 5): 'k', (6, 7): 'k', (7, 6): 'u', (-8, -2): 'k', (3, 9): 'h', (-2, -9): 'h',
        (0, 2): 'B', (9, -3): 'r', (-10, -5): 'r', (-4, -1): 'r'}
def _mol_rim(x, y, d):
    a = _m.atan2(y, x)
    k = int((a + _m.pi) / _m.tau * 36)
    if k % 6 in (0, 1, 2):      # lo que queda del redil
        return '-' if abs(y) > abs(x) else '|'
    return 'T' if (x * 7 + y * 5) % 9 == 0 else ('f' if (x + y) % 4 == 0 else ' ')
PLANOS['prado_molino'] = _arena(12, ' ', _mol_rim, _mol)


# Claro del Ciervo (H4e): un claro redondo donde el camino del Castillo Gris entra en el Bosque Umbrío. Siete piedras de los
# Primeros en corro, comidas por el musgo, con setas que brillan a sus pies; la estatua de un ciervo que hicieron ellos, al
# norte; los huesos de los perros de caza del Rey y las lanzas rotas de sus cazadores, de las veces que vinieron a por él.
# El bosque lo cierra todo menos el camino, que entra por el sureste y sale por el noroeste.
_RD = _m.atan2(156, 112)                 # el camino, visto desde el centro (sale hacia el lado contrario)
def _cl_road(x, y, w=2.2):
    ux, uy = _m.cos(_RD), _m.sin(_RD)
    return abs(x * uy - y * ux) < w
_cl = {}
for _i in range(7):
    _a = -_m.pi / 2 + _i / 7 * _m.tau + 0.25
    _x, _y = round(_m.cos(_a) * 9), round(_m.sin(_a) * 9)
    if _cl_road(_x, _y, 3.0):
        continue
    _cl[(_x, _y)] = 'P'
    _cl[(round(_m.cos(_a) * 10.2), round(_m.sin(_a) * 10.2))] = 'm'
_cl.update({(-2, -11): 'S', (-7, 4): 'b', (6, -6): 'b', (-4, 7): 'b', (8, 1): 'b', (-9, -3): 'r', (5, 8): 'r', (2, -8): 'r',
            (-6, -8): 'f', (9, -4): 'f', (-10, 2): 'f', (3, 10): 'f', (-1, 5): 'f'})
for _k in [k for k in _cl if _cl_road(*k)]:
    del _cl[_k]
def _cl_rim(x, y, d):
    if _cl_road(x, y, 2.6):
        return ' '
    return 'T' if (x * 3 + y * 7) % 4 else ('m' if (x + y) % 3 == 0 else 'f')
PLANOS['claro_ciervo'] = _arena(12, ' ', _cl_rim, _cl)


# ---------------------------------------------------------------- prólogo (H4a)
# Marcas del guion (se pisan como terreno o suelo): A salida del jugador, K el capitán Bertrán, H escondite de Marta y Nela,
# y trigal (lo dibuja el cliente), 1 2 3 patrullas de la Guardia, E escondite junto a la plaza, O pozo, L el Salto, N la familia al final, D Aldren, W despertar.

# Espigal: aldea de segadores que cultiva el trigo de Solmeria. El Resquicio cayó en su pozo en primavera. Al norte, el
# campamento de la Guardia Gris (tiendas y hoguera); al sur, el camino a la Plaza de la Cosecha. Trigales entre las casas.
PLANOS['espigal'] = """
````T   T    T   T    T    T    T    T   T    T   T    T````
`  T    t     t    F    t     t        T       T       T  `
      T       t   K   A     t                             
  T              ,,,,,,,,                         T       
      yyyyyyyyy     ,     yyyyyyyyyy   yyyyyyyyy          
  T   yyyyyyyyy     ,     yyyyyyyyyy   yyyyyyyyy      T   
      yyyyyyyyy     ,     yyyyyyyyyy   yyyyyyyyy          
                    ,                                     
  #######   #########,########   #######     #######   T  
  #.....#   #.......#,#......#   #.....#     #.....#      
  #.....#   #........,.......#   #......,,,,,....H.#      
  #.....,,,,,.......#,#......#   #.....#     #.....#      
  ###.###   #########,########   ###.###     #######      
     ,               ,              ,                     
     ,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,        
     ,         1     ,             OO   2    ,            
  #######            ,      r      OO        ,   ######   
  #.....#    yyyyy   ,                yyyyy  ,   #....#   
  #.....,,,,,yyyyy   ,         r      yyyyy  ,,,,.....#   
  #.....#    yyyyy   ,      ######           ,   #....#   
  #######            ,      #....#    T      ,   ######   
     T               ,      #....#           ,         T  
         yyyyyy      ,      ###.##   yyyyyy  ,            
         yyyyyy      ,,,,,,,,,,,,,,,,,,,,,,,,,            
   T     yyyyyy   E         3       yyyyyy        T       
                     ,                                    
     T         T     ,               T        T           
"""

# El Salto del Segador: la cornisa al sur de la plaza donde Ulric tiraba a los que no servían para la Cosecha. Abajo corre el
# torrente que baja al río; al otro lado, una repisa entre las rocas.
PLANOS['salto'] = """
`                           ,                          `
          T          r      ,    N          T           
     T                      ,                    T      
  RRRRRRRRRRRRRRRRRRRRRRRR..L..RRRRRRRRRRRRRRRRRRRRRRRR 
  RRRRRRRRRRRRRRRRRRRRRRRRR...RRRRRRRRRRRRRRRRRRRRRRRRR 
  RRwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwRR 
  RRwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwRR 
  RRwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwRR 
  RRwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwwRR 
  RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR   RRRRRRRRRRRRRRR 
  RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR  D  RRRRRRRRRRRRRR 
  RRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRRR 
"""

# Cuartel de la Guardia Gris (a las afueras de Solmeria): el barracón con los catres de la tropa, el patio de entrenamiento
# con los muñecos y los armeros, las tiendas de los que llegaron ayer y la puerta donde forma la columna.
# Marcas: I tu catre, Z catres, U Tobías, J armero, Y muñeco, Q la sargento Brask, V el capitán Bertrán en la puerta.
PLANOS['cuartel'] = """
``################################################``
``#..............#,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,#``
``#.Z..Z..Z..Z...#,,,J,,,J,,,J,,,,,,,,,,,,,,,,,,#``
``#..............#,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,#``
``#.Z..Z..I..Z...#,,,,,,Y,,,,,Y,,,,,Y,,,,,,,,,,,#``
``#..U...........#,,,,,,,,,,,,,,,,,,,,,,,,,,,,,,#``
``#######...######,,,,,,,,,,Q,,,,,,,,,,,,,,,,,,,#``
``#      ,,,                                    #``
``#   t   ,,,   t     F                  t      #``
``#         ,,,,,,,,,,,,,,,,                    #``
``###################,,,,,,######################``
                   ,,,V,,
                    ,,,,
"""

# Campamento del caballero sin blasón (Limhaven): una tienda vieja, una hoguera y un caballo atado junto al río. Aquí te
# despiertas después del torrente. W donde despiertas, D el caballero.
PLANOS['recodo'] = """
`   T     r       T  `
  r       T     r    
     t      T        
   W    F   D        
  b          r       
      ,,,            
   r     ,,,,,,      
`    T         ,,,,` 
"""

# Puesto de la Guardia en el camino de Brezal: una empalizada, una tienda, la hoguera y el tablón con tu cartel de
# «Se busca» (marca !).
PLANOS['puesto'] = """
`  r  ######  r  `
   ,  #    #     
  ,,,,# t  #  !  
  ,,,,,,,,,,,,,,,
  ,,,,,,F,,,,,,,,
     #      #    
`  r ######   r `
"""


def _parse(txt):
    rows = [r for r in txt.split('\n')]
    while rows and not rows[0].strip('\n'):
        rows.pop(0)
    while rows and not rows[-1].strip():
        rows.pop()
    w = max(len(r) for r in rows)
    return [r.ljust(w, '`') for r in rows]


for _k in list(PLANOS):
    PLANOS[_k] = _parse(PLANOS[_k])

# los pueblos y ciudades, hechos por código (pueblos.py)
from pueblos import PUEBLOS, MARKS
PLANOS.update(PUEBLOS)

# el Castillo Gris (H4c, castillo.py), con sus marcas propias
import castillo as _cg
PLANOS['castillo_gris'] = _cg.PLAN
PLANOS.update(_cg.FLOOR_PLANS)          # sus plantas (plantas.py): los calabozos y los pisos de la torre
# la Perrera Real (H4f, perrera.py)
import perrera as _pe
PLANOS['perrera'] = _pe.PLAN
# la Catedral de la Llama Velada (II-e, catedral.py)
import catedral as _ca
PLANOS['catedral'] = _ca.PLAN

CH_TILE = {'"': T_GRASS, '#': T_WALL, '.': T_FLOOR, ',': T_ROAD, '=': T_BRIDGE, '~': T_SHALLOW, 'w': T_DEEP, 'R': T_ROCK,
           'P': T_FLOOR, 'S': T_FLOOR, 'G': T_FLOOR, 'F': None, 't': None, 'T': None, 'B': None, 'x': None, 'f': None, ' ': None,
           'C': None, 'M': None, 'b': None, 'r': None, 'm': None,
           'A': None, 'K': None, 'E': None, 'N': None, 'D': None, 'W': None, '1': None, '2': None, '3': None,
           'H': T_FLOOR, 'L': T_FLOOR, 'O': T_DEEP, 'y': None,
           'I': T_FLOOR, 'Z': T_FLOOR, 'U': T_FLOOR, 'J': T_ROAD, 'Y': T_ROAD, 'Q': T_ROAD, 'V': T_ROAD, '!': None,
           # pueblos (pueblos.py)
           '-': None, '|': None, 'h': None, 'c': None, 'e': None, 'g': None, 'X': None, 'u': None, 'k': None, 'a': None, '+': None,
           'o': T_ROAD, 'p': T_ROAD, 's': T_ROAD, 'l': T_ROAD, 'n': T_ROAD,
           '4': T_FLOOR, '6': T_FLOOR, '7': T_FLOOR, '5': T_ROAD, '8': T_ROAD, '9': T_ROAD, '^': T_LAVA, 'z': T_ROAD,
           'i': T_ROAD, 'q': T_ROAD, 'v': T_DEEP, 'j': T_ROAD, 'd': T_ROAD,
           '*': None, '$': None, '&': None, ';': None}
CH_DECOR = {'P': D_PILLAR, 'S': D_STATUE, 'T': D_TREE, 't': D_TENT, 'F': D_CAMPFIRE, 'B': D_BOULDER, 'x': D_TOMB, 'f': D_FLOWERS,
            'b': D_BONES, 'r': D_RUBBLE, 'm': D_GLOWSHROOM,
            '-': D_FENCE_H, '|': D_FENCE_V, 'o': D_WELL, 'p': D_STALL, 'u': D_BARREL, 'k': D_CRATES, 'h': D_HAY, 'c': D_CART,
            'l': D_LAMP, 'n': D_BENCH, 's': D_SIGN, 'a': D_ANVIL, 'e': D_HERBS, 'g': D_CROPS, 'z': D_MILLBASE, 'i': D_COBBLE, 'q': D_FOUNTAIN, 'j': D_MILLBASE, 'd': D_MILLBASE,
            '*': D_PALM, '$': D_DUMMY, '&': D_RACK, ';': D_JARS}


# Alturas propias de un plano (2026-12-09, castillos con patios a distintos niveles y adarves): {plano: [filas]} del mismo
# tamaño que el plano; cada carácter es la altura de esa casilla sobre el suelo del sitio ('0'–'4'; lo demás, 0). Donde
# cambia, salen solos los muros de contención (acantilados de sillería); solo se sube por las escaleras del plano.
HEIGHTS = {}
# El suelo de debajo de cada marca de un plano ({plano: [filas]}): las marcas de planos.LOCAL con casilla None (un carro, un
# muñeco, un soldado...) se quedan sobre este suelo (la tierra o el empedrado del patio) en vez de sobre una losa.
GROUND = {}

# Marcas que solo valen en un plano: {plano: {carácter: (casilla, decoración)}} (se miran antes que CH_TILE y CH_DECOR)
LOCAL = {'castillo_gris': {
    'R': (T_FLOOR, D_PORTCULLIS), 'K': (T_FLOOR, D_PORTCULLIS),          # rastrillos: el de la puerta y el de la torre
    'Y': (T_FLOOR, D_GALLOWS), '@': (T_FLOOR, D_LEVER),                  # la horca de Aldric y la palanca de la reja
    'V': (T_FLOOR, D_BARS), 'D': (T_FLOOR, D_BARS), 'W': (T_FLOOR, D_BARS),   # rejas: de las celdas, de la celda de los niños, al patio
    'E': (T_FLOOR, D_BED), 't': (T_FLOOR, D_TABLE), 'H': (T_FLOOR, D_HEARTH),
    'N': (T_FLOOR, 0), '1': (T_FLOOR, 0), '2': (T_FLOOR, 0), '3': (T_FLOOR, 0), '4': (T_FLOOR, 0),
    'k': (T_FLOOR, D_CRATES), 'u': (T_FLOOR, D_BARREL), 'h': (T_FLOOR, D_HAY), 'c': (T_FLOOR, D_CART), 'l': (T_FLOOR, D_LAMP),
    ';': (T_FLOOR, D_JARS), '&': (T_FLOOR, D_RACK), '$': (T_FLOOR, D_DUMMY), 'n': (T_FLOOR, D_BENCH), 'o': (T_FLOOR, D_WELL),
    'F': (T_FLOOR, D_CAMPFIRE), 'b': (T_FLOOR, D_BONES), '!': (T_FLOOR, D_LEVER),
    # 2026-12-12, el castillo como escenario entero: la roca del cerro, las tiendas y el tablón de los carreteros, la
    # barricada de la escalinata (Z), la reja del cuervo del Patio Alto (U), los sillares y cascotes de la obra, la traza
    # del cantero y el cuaderno del cuervero (mesas), el muro de los escudos, lo que rayó Aldric (e) y la guarnición
    '@': (T_ROCK, 0), 'A': (T_FLOOR, D_TENT), 's': (T_FLOOR, D_SIGN), 'Z': (T_FLOOR, D_CART), 'U': (T_FLOOR, D_PORTCULLIS),
    'O': (T_FLOOR, D_BOULDER), 'r': (T_FLOOR, D_RUBBLE), 'd': (T_FLOOR, D_TABLE), 'I': (T_FLOOR, D_TABLE),
    'X': (T_FLOOR, D_RACK), 'e': (T_FLOOR, 0), '8': (T_FLOOR, 0), '9': (T_FLOOR, 0), 'g': (T_FLOOR, 0),
    'm': (T_FLOOR, 0), 'y': (T_FLOOR, 0), 'z': (T_FLOOR, 0),
}, 'perrera': {
    'R': (T_FLOOR, D_PORTCULLIS),                                         # el rastrillo del foso
    'V': (T_FLOOR, D_BARS), 'Z': (T_FLOOR, D_BARS),                       # las rejas de las jaulas (Z: la del zapato)
    'E': (T_FLOOR, D_BED), 't': (T_FLOOR, D_TABLE), 'L': (T_FLOOR, D_TABLE), 'H': (T_FLOOR, D_HEARTH),
    '1': (T_FLOOR, 0), '2': (T_FLOOR, 0), '3': (T_FLOOR, 0), '4': (T_FLOOR, 0),
    'k': (T_FLOOR, D_CRATES), 'u': (T_FLOOR, D_BARREL), 'h': (T_FLOOR, D_HAY), 'c': (T_FLOOR, D_CART), 'l': (T_FLOOR, D_LAMP),
    '&': (T_FLOOR, D_RACK), 'F': (T_FLOOR, D_CAMPFIRE), 'b': (T_FLOOR, D_BONES),
}}

# el castillo nuevo (2026-12-09): escalinatas, la poterna, las estanterías del Archivo, el atril y la mesa de las cartas,
# el carro de la tablilla y dónde están las cosas de la historia (5: la espada de Aldric; 6 y 7: el sello y el misal)
LOCAL['castillo_gris'].update({'/': (T_STAIRS, 0), 'Q': (T_FLOOR, D_PORTCULLIS), 'B': (T_FLOOR, D_SHELF), 'J': (T_FLOOR, D_TABLE),
                               'L': (T_FLOOR, D_CART), '5': (T_FLOOR, 0), '6': (T_FLOOR, 0), '7': (T_FLOOR, 0),
                               '=': (T_FLOOR, D_RUG), 'w': (T_FLOOR, D_PERCH)})
for _k in _cg.FLOOR_PLANS:
    LOCAL[_k] = LOCAL['castillo_gris']
HEIGHTS['castillo_gris'] = _cg.HEIGHT
GROUND['castillo_gris'] = _cg.GROUND
# en el castillo, lo que está encima de algo deja ver el suelo de debajo (en las plantas, losas)
for _ch in list(LOCAL['castillo_gris']):
    _t, _d = LOCAL['castillo_gris'][_ch]
    if _ch not in 'RKQ/' and _t == T_FLOOR:
        LOCAL['castillo_gris'][_ch] = (None, _d)
for _ch in 'SPxTqa|o':
    LOCAL['castillo_gris'][_ch] = (None, CH_DECOR[_ch])
LOCAL['castillo_gris']['T'] = (None, D_DEADTREE)          # el castillo, en el mundo podrido: árboles secos
HEIGHTS['castillo_gris'] = _cg.HEIGHT
ZTIGHT.add('castillo_gris')             # 2026-12-12: su roca es su borde (mundo.zcover): se entra por la Puerta Mayor
_cg.register()

# los sitios pequeños del Acto I (paso 5c, sitios.py): su plano, sus marcas y el suelo de debajo de cada marca (el de
# alrededor: camino, losas o la tierra del bioma)
import sitios as _si
for _k, _txt in _si.PLANS.items():
    PLANOS[_k] = _parse(_txt)
    LOCAL[_k] = _si.LOCAL[_k]
    _rows = PLANOS[_k]
    _g = []
    for _j, _row in enumerate(_rows):
        _out = ''
        for _i, _c in enumerate(_row):
            if _c in _si.LOCAL[_k] and _si.LOCAL[_k][_c][0] is None:
                _nb = [_rows[_j + _dy][_i + _dx] for _dx, _dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                       if 0 <= _j + _dy < len(_rows) and 0 <= _i + _dx < len(_row)]
                _c = max((',', '.', ' '), key=lambda _ch: _nb.count(_ch))
            _out += _c
        _g.append(_out)
    GROUND[_k] = _g


# la Catedral (II-e; escenario entero desde el 2026-12-11, catedral.py): las puertas (R: la Puerta Grande, D: la reja de
# la sacristía, V: la del presbiterio, W: las de las celdas de los herejes, Q: el rastrillo de atrás), la escalera ('/'),
# el altar, los santos de cera y los moldes, los cirios, el órgano y las campanas, lo de la Cerería, el Claustro y el
# Quemadero, y dónde está la guarnición (números). Lo que está encima de algo deja ver el suelo de debajo (catedral.GROUND).
LOCAL['catedral'] = {
    '/': (T_STAIRS, 0), 'R': (T_FLOOR, D_PORTCULLIS), 'D': (T_FLOOR, D_BARS), 'V': (T_FLOOR, D_BARS), 'W': (T_FLOOR, D_BARS),
    'Q': (T_FLOOR, D_PORTCULLIS),
    'A': (None, D_ALTAR), 'Z': (None, D_WAX), 'z': (None, D_WAX), 'l': (None, D_CANDLES), 'O': (None, D_ORGAN),
    'C': (None, D_BELL), 'J': (None, D_TABLE), 'M': (None, D_TABLE), 'L': (None, D_TABLE), 'N': (None, D_TABLE),
    't': (None, D_TABLE), 'B': (None, D_SHELF), 'F': (None, D_CAMPFIRE), 'n': (None, D_BENCH), 'k': (None, D_CRATES),
    '@': (T_ROCK, 0), 'u': (None, D_BARREL), 'S': (None, D_STATUE), 'P': (None, D_PILLAR), 'E': (None, D_BED), 'Y': (None, D_BED),
    'H': (None, D_HEARTH), ';': (None, D_JARS), '&': (None, D_RACK), 'o': (None, D_WELL), 'T': (None, D_DEADTREE),
    'f': (None, D_FLOWERS), 'x': (None, D_TOMB), 'b': (None, D_BONES), 'K': (None, D_STAKE), 'c': (None, D_CART),
    'G': (T_FLOOR, 0), '1': (None, 0), '2': (None, 0), '3': (None, 0), '4': (None, 0), '5': (None, 0), '6': (None, 0),
    '7': (None, 0), '8': (None, 0),
    # el laboratorio de santos (II-e2): las tinas, los barriles de sangre, los nombres de la celda, la carta de Lucan,
    # Tilo, el molde de Ébano, los carros de los viejos, la reja del osario y la portezuela de servicio
    'q': (None, D_VAT), 'j': (None, D_BARREL), 'y': (T_FLOOR, 0), 'p': (None, D_TABLE), 'r': (None, D_WAX),
    'e': (None, D_MOLD), 'i': (None, D_CART), 'X': (T_FLOOR, D_BARS), '$': (T_FLOOR, D_BARS), ';': (None, D_JARS)}
HEIGHTS['catedral'] = _ca.HEIGHT
ZTIGHT.add('catedral')                  # su roca es su borde (mundo.zcover): no se rodea por fuera
GROUND['catedral'] = _ca.GROUND
PLANOS.update(_ca.FLOOR_PLANS)          # las plantas del Campanario
for _k in _ca.FLOOR_PLANS:
    LOCAL[_k] = {**LOCAL['catedral'], **{_ch: (T_FLOOR, _d) for _ch, (_t, _d) in LOCAL['catedral'].items() if _t is None}}
_ca.register()

# la Ciudad hundida, Aguaclara (II-g, escenario entero; hundida.py): el agua (w: lago; h: el puerto, que se vacía al caer la
# reina; t: las calles, que cubre la marea; ~: el Salón del Trono), las azoteas, los tablones, las escaleras, los tejados que
# asoman, la reja de la Calle Mayor (D) y la Puerta del Paseo (Q), lo que se mira y dónde está la guarnición (números)
import hundida as _hu
PLANOS['hundida'] = _hu.PLAN
LOCAL['hundida'] = {
    '@': (T_ROCK, 0), 'w': (T_DEEP, 0), 'h': (T_DEEP, 0), 't': (T_SHALLOW, 0), '~': (T_SHALLOW, 0), '/': (T_STAIRS, 0),
    '=': (T_BRIDGE, 0), 'R': (None, D_ROOF), 'r': (None, D_RUBBLE), 'D': (T_FLOOR, D_BARS), 'Q': (T_FLOOR, D_PORTCULLIS),
    'G': (None, 0), '+': (None, 0), '!': (None, 0),
    'C': (None, D_BONES), 'g': (None, D_LOG), 'p': (None, 0), 'f': (None, D_RUBBLE), 'm': (None, D_TABLE),
    'M': (None, D_SIGN), 'Z': (None, D_STATUE), 'L': (None, D_TABLE), 'K': (None, D_BELL), 'J': (None, D_TABLE),
    'o': (None, D_TABLE), 'd': (None, D_TABLE), 'i': (None, D_TOMB), 'A': (None, D_PEDESTAL), 'X': (None, 0),
    'k': (None, D_CRATES), 'u': (None, D_BARREL), 'b': (None, D_BONES), 'c': (None, D_CART), 'l': (None, D_LAMP),
    'T': (None, D_DEADTREE), 'S': (None, D_STATUE), 'P': (None, D_PILLAR), 'q': (None, D_FOUNTAIN), 'n': (None, D_BENCH),
    'B': (None, D_SHELF), 'E': (None, D_BED), 'Y': (None, D_TABLE), ';': (None, D_JARS),
    '1': (None, 0), '2': (None, 0), '3': (None, 0), '4': (None, 0), '6': (None, 0), '7': (None, 0), '9': (None, 0)}
HEIGHTS['hundida'] = _hu.HEIGHT
ZTIGHT.add('hundida')                   # su roca es su borde: se entra por la Calzada
GROUND['hundida'] = _hu.GROUND


def find(key, ch):
    """Posiciones (x, y) del carácter ch dentro del plano."""
    return [(x, y) for y, row in enumerate(PLANOS[key]) for x, c in enumerate(row) if c == ch]


def mark_off(key, ch, i=0):
    """Casilla de la marca `ch` del plano `key`, contada desde el centro del plano (como se colocan los lugares)."""
    rows = PLANOS[key]
    x, y = find(key, ch)[i]
    return x - len(rows[0]) // 2, y - len(rows) // 2


def grace_pos(key):
    for y, row in enumerate(PLANOS[key]):
        x = row.find('G')
        if x >= 0:
            return x, y
    return len(PLANOS[key][0]) // 2, len(PLANOS[key]) // 2


def stamp(key, sx, sy, X0, Y0, N, tiles, decor, biome):
    """Copia el plano `key` con su esquina en (sx, sy) dentro del trozo que empieza en (X0, Y0)."""
    bp = PLANOS[key]
    import plantas
    loc = {**LOCAL.get(key, {}), **plantas.local_marks(key)}     # con las escaleras a otras plantas
    for j, row in enumerate(bp):
        y = sy + j
        if not (Y0 <= y < Y0 + N):
            continue
        for i, ch in enumerate(row):
            if ch == '`':
                continue
            x = sx + i
            if not (X0 <= x < X0 + N):
                continue
            ii = (y - Y0) * N + x - X0
            if ch in loc:
                t_, d_ = loc[ch]
                if t_ is None:                # la casilla del suelo de alrededor (planos.GROUND), no una losa
                    g_ = GROUND.get(key)
                    t_ = CH_TILE.get(g_[j][i] if g_ else '.', T_FLOOR)
                if t_ is None:                # ... o la tierra del bioma (sitios.py)
                    b = biome[ii]
                    t_ = BIOMES.get(b, BIOMES[B_PLAINS]).get('ground', T_GRASS)
                    if b in (B_OCEAN, B_BEACH) or t_ in SOLID_TILES:
                        t_ = T_SAND
                    if tiles[ii] not in SOLID_TILES and tiles[ii] not in (T_SHALLOW, T_DEEP, T_LAVA):
                        t_ = tiles[ii]
                tiles[ii], decor[ii] = t_, d_
                continue
            t = CH_TILE.get(ch)
            if t is None:
                b = biome[ii]
                g = BIOMES.get(b, BIOMES[B_PLAINS]).get('ground', T_GRASS)
                if b in (B_OCEAN, B_BEACH) or g in SOLID_TILES:
                    g = T_SAND
                if tiles[ii] in SOLID_TILES or tiles[ii] in (T_SHALLOW, T_DEEP, T_LAVA):
                    tiles[ii] = g
            else:
                tiles[ii] = t
            decor[ii] = CH_DECOR.get(ch, 0)


# ---------------------------------------------------------------- casas con tejado
# Qué sitios tienen casas habitadas (con tejado) y de qué: paja en las aldeas de segadores, pizarra en el cuartel.
# Las ruinas, el castillo, los cementerios… se quedan sin tejado: están rotos o nunca lo tuvieron.
ROOFS = {'arena': 'azotea', 'puerto': 'teja', 'brezal': 'paja', 'descendientes': 'paja', 'palafitos': 'junco', 'fragua': 'pizarra', 'bastion': 'pizarra', 'aldea': 'paja', 'espigal': 'paja', 'plaza_cosecha': 'paja', 'cuartel': 'pizarra', 'mercader': 'paja', 'campamento': 'paja'}
_HOUSES = {}


def houses(key):
    """Casas del plano: [(x0, y0, x1, y1)] en casillas (con los muros incluidos). Una casa es un cuarto de suelo cerrado por
    muros en casi todo su contorno (las puertas son huecos); los patios grandes no cuentan."""
    if key in _HOUSES:
        return _HOUSES[key]
    rows = PLANOS[key]
    hh = len(rows)

    def ch(x, y):
        return rows[y][x] if 0 <= y < hh and 0 <= x < len(rows[y]) else ' '

    floor = {c for c, t in CH_TILE.items() if t == T_FLOOR}
    seen, out = set(), []
    for y in range(hh):
        for x in range(len(rows[y])):
            if (x, y) in seen or ch(x, y) not in floor:
                continue
            comp, stack = [], [(x, y)]
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                comp.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if (nx, ny) not in seen and ch(nx, ny) in floor:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            walls = {(cx + dx, cy + dy) for cx, cy in comp for dx in (-1, 0, 1) for dy in (-1, 0, 1) if ch(cx + dx, cy + dy) == '#'}
            if len(walls) < 8:
                continue
            x0, x1 = min(p[0] for p in walls), max(p[0] for p in walls)
            y0, y1 = min(p[1] for p in walls), max(p[1] for p in walls)
            w, h = x1 - x0 + 1, y1 - y0 + 1
            if not (4 <= w <= 22 and 4 <= h <= 12):
                continue
            per = [(i, y0) for i in range(x0, x1 + 1)] + [(i, y1) for i in range(x0, x1 + 1)] + \
                  [(x0, j) for j in range(y0 + 1, y1)] + [(x1, j) for j in range(y0 + 1, y1)]
            if sum(1 for p in per if ch(*p) == '#') < 0.6 * len(per):
                continue
            if (x0, y0, x1, y1) not in out:
                out.append((x0, y0, x1, y1))
    _HOUSES[key] = out
    return out
