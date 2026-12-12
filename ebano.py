# -*- coding: utf-8 -*-
"""Modo historia: Ébano, la Dama de Cera, la que sube de nivel en Brezal (mundo lineal, paso 3, 2026-12-10; el usuario
quería que «la que te suba de nivel sea una mujer gótica como siempre ha sido en los souls»).

Su historia
-----------
Ébano era una niña de los Descendientes. Aprendía las letras de los Primeros bajo el Árbol Hueco con Junco, Mirla y Tilo
(sus cuatro nombres siguen tallados en las raíces, a la altura de un niño: sitios.py, 'arbol_hueco'). Cantaba mejor que
nadie. Una luna nueva, hace veinte años, las barcas blancas de la Iglesia se la llevaron «para cantarle a la Santa».
Bajo la Catedral la metieron en la cera con los otros niños, de pie, cantando. La cera le selló los ojos.
No sabe cómo salió: una noche la cera se rajó y echó a andar. Mirla la encontró en la linde de la Ciénaga, con la
máscara de cera pegada a la cara, y la esconde desde entonces en Brezal, en la casa de las velas, detrás de su huerto.
No ve, pero oye los Resquicios: cada uno guarda un trozo de la canción del dios al que mataron. Si ella se la canta, el
Resquicio despierta y las runas que traes se vuelven fuerza en ti (subir de nivel). Viste de luto por los que siguen en
la cera, con un velo de encaje negro. Habla poco, despacio y en voz baja; nunca se queja.

En el juego: es una vecina de Brezal (vecinos.py) que está siempre en su casa; con [E] habla y con [1] canta (se abre el
panel de subir de nivel de client_story, con su cara y lo que canta). El servidor solo deja subir de nivel junto a ella
(server_story.story_lvlup). Desde cualquier gracia se vuelve a Brezal («Volver a Brezal» en el menú de la gracia).
"""
import random

# la casa de las velas, en el plano de Brezal (pueblos._brezal): detrás del huerto de Mirla, junto al camino del norte
HOUSE = (24, 2, 30, 8)          # x0, y0, x1, y1 (casillas del plano)
DOOR = (27, 8)
AT = (27, 4)                    # donde está ella, al fondo, entre las velas

_PALE = (232, 214, 200)         # la piel de quien lleva veinte años sin sol
VECINO = dict(
    k='ebano', name='Ébano, la Dama de Cera', route=[AT], wait=(0, 1),
    look=dict(skin=_PALE, armc=(30, 26, 32), handc=_PALE, legc=(26, 22, 28), bootc=(20, 18, 22), hair=(22, 18, 22),
              robe=True, sash=(70, 22, 30), veil=(18, 16, 22), mask=(236, 226, 196), scale=0.96),
    lines=['No te acerques tanto a las velas. ...Hueles a río y a hierro. Y a otra cosa: llevas Resquicios dentro. Los '
           'oigo.',
           'Me llamo Ébano. Mirla me esconde aquí desde hace mucho. No preguntes por la máscara: no me la puedo quitar.',
           'Los Resquicios son lo que queda de un dios al que mataron. Cada uno guarda un trozo de su canción. Si se la '
           'canto, despiertan.',
           'Tráeme las runas que les arrancas a los muertos y cantaré. Así se hace fuerte la gente como tú.',
           'Cuando quieras que cante, ven. Desde cualquier Lugar de Gracia se vuelve a Brezal: la luz sabe el camino a '
           'casa.'],
    amb=['...', '(Tararea algo muy bajo, sin palabras.)', '(Las velas se inclinan hacia ella, como si escucharan.)'],
    by={
        # la Bestia del Molino (molino.py)
        'prado': ['Me llamo Ébano. Mirla me esconde aquí. No preguntes por la máscara: no me la puedo quitar.',
                  'Algo llora en el prado del norte. Llora con la voz de un hombre. Tiene un Resquicio dentro, rojo y '
                  'pequeño.',
                  'Tráeme las runas que les arrancas a los muertos y cantaré para tus Resquicios.'],
        'hecho': ['Me llamo Ébano. Mirla me esconde aquí. No preguntes por la máscara: no me la puedo quitar.',
                  'El molinero tenía un Resquicio dentro. Lo oía llorar desde aquí, todas las noches. Ya no llora.',
                  'Los Resquicios guardan trozos de la canción de un dios muerto. Tráeme las runas que les arrancas a los '
                  'muertos y se la cantaré a los tuyos. Así se hace fuerte la gente como tú.'],
        # Acto II (llama.py)
        'odo': ['Me llamo Ébano. Si vienes a que cante, siéntate. Si vienes por el monje, no.',
                'En la posada hay un hombre que huele a la Catedral. A cera y a incienso. No le digas que estoy aquí.',
                'La niña que viene con él canta la canción de la Santa. Yo también la cantaba.'],
        'palafitos': ['Así que ya lo sabes. Los niños de la cera. Yo estuve dentro. Una noche la cera se rajó y eché a '
                      'andar. No he parado desde entonces.',
                      'La cera me selló los ojos. No veo. Pero oigo los Resquicios, las velas... y a ti.',
                      'Mi nombre está en el Árbol Hueco, con el de Mirla y el de Junco. Éramos cuatro. A Tilo también se lo llevaron las '
                      'barcas. Él no salió.'],
        'camino': ['Las barcas blancas... Las oía llegar desde dentro de la cera: el agua contra la madera, y luego '
                   'alguien que lloraba.'],
        'barcas': ['¿Los Sanguijuela? Me acuerdo del garfio. Y de las manos frías del otro. Gracias.'],
        'libro': ['Bastian. Dilo otra vez... Bastian. Él me puso la vela en las manos. Tenía la voz dulce y las manos '
                  'frías.',
                  'Si vas a la Catedral, no dejes que te canten. Canta tú más alto.'],
        # II-e3/II-f: ha caído la Madre Ilse
        'santa': ['La Madre se ha callado. Lo he notado esta mañana: las velas ya no se inclinan hacia el norte.',
                  'Ella también estuvo en la cera, ¿sabes? La primera. Nadie la sacó.',
                  'Tráeme las runas que les arrancas a los muertos y cantaré.'],
    },
    # II-f2: después de darle la cinta de Tilo (client_molino.mol_lines)
    by_tilo=['(Lleva dos cintas atadas a la muñeca, una vieja y una más vieja. Las toca cuando habla.)',
             'Tilo desafinaba la tercera a propósito. Yo me reía y la Hermana nos castigaba a los dos sin cena. Valía la '
             'pena.',
             'Ahora canto mejor. Tráeme runas y lo oirás.'],
    amb_tilo=['(Tararea la canción del Árbol Hueco. Desafina la tercera nota.)', '(Se toca las cintas de la muñeca.)'])

# lo que dice mientras canta (el panel de subir de nivel)
SING = ['Escucha... ahí está. Un trozo de canción que no es tuya.',
        'Quédate quieto. Esto no duele. Duele después.',
        'Cada Resquicio canta distinto. Los tuyos cantan como el agua del río.',
        'Cierra los ojos, como yo. Así se oye mejor.',
        'Más bajo... así. Ya despierta.']
# al terminar de cantar (subir de nivel)
DONE = ['Ya está. Ahora es tuyo.', 'Vuelve cuando traigas más. Aquí estaré: no tengo adónde ir.',
        'Lo oyes, ¿verdad? Eso eras tú, un poco más.']


def sing_line(rng=random):
    return rng.choice(SING)


def pos_px():
    """Píxel donde está Ébano (el centro de su casilla)."""
    import mundo
    import planos
    from data import TILE
    pl = mundo.PLACE_BY_KEY['brezal']
    rows = planos.PLANOS[pl['plan']]
    sx, sy = pl['x'] - len(rows[0]) // 2, pl['y'] - len(rows) // 2
    return (sx + AT[0]) * TILE + TILE // 2, (sy + AT[1]) * TILE + TILE // 2
