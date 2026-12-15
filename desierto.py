# -*- coding: utf-8 -*-
"""Modo historia, Acto III «El precio del oro» (2026-12-15): lo que pasa en el Desierto de Ceniza Dorada (solo datos).

III-a: el Camino de los Peregrinos. La Catedral vende sus santos a Arena Eterna y cobra la renta del Campeón (Ramiro).
En el Carro de los Santos (sitios.py), tres de los cinco santos se levantaron cuando el sol derritió la cera. Una es
**Alondra**, la hija de Casta (ecos.py «Treinta y siete», vecinos.VIAJEROS 'casta'), la que «canta regular». La cuida
Don Eladio, un peregrino sin zapatos. Si le dices que su madre la busca, se van juntos a los Palafitos.

III-b: Zahir, el Jinete del Simún (server_zahir.py). Su hijo Hamid, el que busca en cada cara, es el caravanero de Arena
Eterna: se escapó aquella noche, tiene cuarenta y ocho años y no se lo ha dicho nunca a nadie.

El estado va en la partida como 'desierto': {'alo': 0|1, 'ham': 0|1} (server_desierto.py) y al cliente en me['de'].
"""

KEYS = ('alo', 'ham')

# la opción que sale en el diálogo: vecino -> (clave, condición de misiones.py o None, texto)
OPC = {
    'alondra': ('alo', None, '«Te llamas Alondra. Tu madre te busca»'),
    'caravanero': ('ham', 'jd:zahir', '«He parado el Simún. Tu padre ya no busca»'),
}
# dónde hay que estar para elegirla (lo comprueba el servidor): (lugar o sitio, radio en casillas)
WHERE = {'alo': ('carro_santos', 30), 'ham': ('arena_eterna', 80)}

_ALO = ('Alondra', 'alondra')
_ELA = ('Don Eladio, peregrino', 'eladio')
_HAM = ('Hamid, el caravanero', 'caravanero')

DLG = {
    'alo': [
        (_ALO, '...¿Mi madre? ¿La de las velas?'),
        (_ALO, 'Le faltaban tres. Yo las conté con ella. Canté para que no se enfadaran con nosotras.'),
        (_ELA, 'Yo bajaba a la ciudad a comprarme una bendición, hija. Sin zapatos no llego. Pero para atrás sí que sé ir.'),
        (_ALO, '¿Y estos dos?'),
        (_ELA, 'A estos les hacemos una casa de piedras, y luego nos vamos.'),
        (_ALO, '(Canta, muy bajo, para los que se quedan. Canta bien. Canta muy bien.)'),
        (_ELA, 'Toma. Era para la bendición. Ya no me hace falta: la llevo de la mano.'),
    ],
    'ham': [
        (_HAM, '...¿Quién te ha dicho que era mi padre?'),
        (_HAM, 'En el Costillar, ¿no? Las letras torcidas. Tenía catorce años y ya me daban vergüenza.'),
        (_HAM, 'Abrió la jaula y me dijo: «Corre a los huesos y no mires». Corrí. No miré. Y él abrió aquel cofre para que el '
               'viento los parara a ellos.'),
        (_HAM, 'El viento los paró a todos. Luego empezó a buscarme. Paraba las caravanas y miraba las caras una por una. '
               'Pero buscaba a un niño.'),
        (_HAM, 'Una vez me tuvo delante. Yo tenía treinta años y barba. Me miró... y pasó de largo.'),
        (_HAM, '(Se suena con la punta del turbante.) Esta noche no hay viento. ¿Lo oyes? Treinta y cuatro años y no hay viento.'),
        (_HAM, 'Toma. Es el resto del silbato. Las tres primeras notas las tiene él. Que las junte quien pueda.'),
    ],
}
# lo que te dan: runas (Don Eladio, la bolsa de la bendición; Hamid, lo que ganó una caravana)
GIFT = {'alo': 1500, 'ham': 3000}
NOTE = {'alo': 'Don Eladio se lleva a Alondra a los Palafitos', 'ham': 'Hamid te da la otra mitad del silbato'}

# el objetivo de «El precio del oro»
GOAL_PUERTA = 'Por detrás de la Catedral, abre la Puerta de los Peregrinos'
GOAL_DUNAS = 'Cruza las dunas por el Camino de los Peregrinos'
GOAL_SIMUN = 'Una tormenta cierra la Garganta, antes de la ciudad. Dentro hay alguien a caballo'
GOAL_CIUDAD = 'Entra en Arena Eterna, la ciudad del Gran Coliseo'
