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

CH_TILE = {'#': T_WALL, '.': T_FLOOR, ',': T_ROAD, '=': T_BRIDGE, '~': T_SHALLOW, 'w': T_DEEP, 'R': T_ROCK,
           'P': T_FLOOR, 'S': T_FLOOR, 'G': T_FLOOR, 'F': None, 't': None, 'T': None, 'B': None, 'x': None, 'f': None, ' ': None,
           'C': None, 'M': None, 'b': None, 'r': None, 'm': None}
CH_DECOR = {'P': D_PILLAR, 'S': D_STATUE, 'T': D_TREE, 't': D_TENT, 'F': D_CAMPFIRE, 'B': D_BOULDER, 'x': D_TOMB, 'f': D_FLOWERS,
            'b': D_BONES, 'r': D_RUBBLE, 'm': D_GLOWSHROOM}


def find(key, ch):
    """Posiciones (x, y) del carácter ch dentro del plano."""
    return [(x, y) for y, row in enumerate(PLANOS[key]) for x, c in enumerate(row) if c == ch]


def grace_pos(key):
    for y, row in enumerate(PLANOS[key]):
        x = row.find('G')
        if x >= 0:
            return x, y
    return len(PLANOS[key][0]) // 2, len(PLANOS[key]) // 2


def stamp(key, sx, sy, X0, Y0, N, tiles, decor, biome):
    """Copia el plano `key` con su esquina en (sx, sy) dentro del trozo que empieza en (X0, Y0)."""
    bp = PLANOS[key]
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
