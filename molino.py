# -*- coding: utf-8 -*-
"""Modo historia, H4b: Brezal y la Bestia del Molino (datos; servidor en server_molino.py, cliente en client_molino.py).

Ruperto, el molinero de Brezal, compró barato el trigo de la Cosecha de Espigal que la Guardia Gris vende después de
cada siega. En un saco venía una piedrecita roja y caliente: el Resquicio que cayó en el pozo de Espigal. Se la tragó con
la harina y se fue convirtiendo en una bestia. Lleva tres semanas encerrado; Benita, su mujer, le deja la comida en la
puerta y por la mañana el plato aparece lamido. De noche, en el ventanuco de arriba, se mueve una luz roja.

Etapas (se guardan en la partida como 'molino'):
- 'rumor': lo que se cuenta en el pueblo. La puerta del molino está atrancada.
- 'llave': Benita te da la llave del molino y te pide que vayas a ver a Ruperto.
- 'prado': al abrir, algo enorme revienta la pared de atrás y huye al prado del norte. Allí espera la Bestia.
- 'hecho': la Bestia ha caído (jefes 'bestia'). Benita lo enterrará junto al molino; las ovejas vuelven al prado.
"""
STAGES = ['rumor', 'llave', 'prado', 'hecho']
IDX = {s: i for i, s in enumerate(STAGES)}

# lo que pone en el objetivo de la pantalla
GOALS = {
    'llave': 'Abre el molino de Brezal con la llave de Benita',
    'prado': 'Sigue las huellas hasta el prado al norte del molino',
}

# lo que ves al usar la puerta del molino en cada etapa
DOOR = {
    'rumor': 'La puerta está atrancada por dentro. Se oye respirar algo grande, muy despacio. Huele a harina y a sangre.',
    'prado': 'Dentro solo hay harina pisoteada, platos lamidos y un agujero en la pared de atrás. Las huellas van hacia el prado del norte.',
    'hecho': 'El molino está en silencio. Benita ha barrido la harina y ha dejado flores de brezo encima de la muela.',
}
# al abrir la puerta: lo que pasa (subtítulos, en orden)
BREAK = [('voz', '(Un rugido sacude el molino. Algo enorme revienta la pared de atrás y sale corriendo hacia el prado del norte.)'),
         ('benita', '¡Ruperto! ¡RUPERTO! ¡Llevaba su delantal... llevaba su delantal puesto!')]
