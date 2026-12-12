# El Castillo Gris, escenario entero

Decisión del usuario del 2026-12-11: «que los castillos sean escenarios enteros, que sean gigantes». Unos **30 minutos**
la primera vez, con sus peleas y sin contar el jefe final. Primero fue la Catedral (`CATEDRAL.md`); este es el segundo.

Archivos:
- los datos, en `castillo.py`;
- el servidor, en `server_castillo.py`;
- el cliente, en `client_castillo.py`;
- la prueba, en `pruebas/t_castillo.py`.

![plano](docs/castillo_plano.png)

En el plano:
- los puntos rojos son la guarnición y los naranjas, los élites y los Caballeros de la Castellana;
- en azul claro, las escaleras a las plantas;
- en morado, las puertas que se abren;
- en amarillo, las escaleras de piedra.

## Tamaño

- El plano de arriba mide **220×200 casillas**. El de antes medía 150×126.
- Ha crecido hacia el norte, sobre un cerro de roca. La Puerta Mayor, el Patio del Heraldo y la Encrucijada se quedan
  donde estaban.
- Tiene **seis plantas**:
  - las nuevas son la Cuervera y las bodegas;
  - los calabozos son más grandes;
  - siguen las tres de la torre.
- Hay **90 enemigos** colocados a mano, 14 de ellos bandadas de cuervos. Tres son élites y hay nueve cosas que mirar con [E].
- La primera vez, el rescate de Nico y Liebre sale por unos 20–25 minutos. La subida a la torre, en la segunda visita,
  por unos 8–10.

## El recorrido

Va al estilo de Dark Souls 3:
- la puerta está cerrada y se rodea la muralla por fuera;
- se entra por arriba y se baja patio a patio;
- cada patio abre un atajo de vuelta.

### Primera visita: el rescate (etapa `castillo`)

1. **La Encrucijada del Heraldo** (gracia) y el **Patio del Heraldo**, donde está Sir Gaspar.
   - **Cuando cae, el rastrillo no sube**: la guarnición ha metido una cuña en el torno.
   - Desde la muralla, un sargento grita que no sube sin la orden de la castellana.
   - A la izquierda sube humo.
2. **La Cuesta**, al pie de la muralla del sur, lleva al **real de los carreteros**:
   - Son los que llevan los carros de la Cosecha a Solmeria. Cobran cuatro reales por cada niño que llega vivo.
   - Esperan la luna nueva con sus tiendas, su lumbre, las jaulas de repuesto y los sabuesos que les presta la Perrera.
   - En el **tablón** está tu cara y el turno de los carros: «Los que vayan a la Perrera, aparte: esos los lleva el
     montero».
   - En la muralla está **la poterna** por donde salen los carros de noche. Está atrancada por dentro.
3. **La obra de la Cuervera**:
   - La castellana quiere una torre para doscientos cuervos, que se vean desde el camino de Brezal.
   - Los canteros han echado una **rampa de piedra** contra la muralla para subir los sillares.
   - En la mesa del maestro cantero está la traza de la torre (con [E]).
4. **El adarve del oeste**, con ballesteros, llega a **la azotea de la Cuervera**, llena de perchas y cuervos.
5. **La Cuervera** por dentro (planta) es la casa de **Tobías, el cuervero** (élite):
   - Suelta a sus cuervos y tira el cuchillo de despiezar la carroña.
   - Fue un niño de la Cosecha. Es lo único que la castellana le ha dejado querer.
   - Su **cuaderno** apunta qué cuervo llevó tu cara a qué puesto. La última línea: «La señora pregunta cada noche si ha
     vuelto Hollín. No ha vuelto».
   - Su escalera baja al Patio de los Carros.
6. **El Patio de los Carros** (abajo):
   - Están los carros-jaula, el pozo, la herrería, las cuadras, la despensa y la cocina.
   - En la vara de un carro, **la tablilla de tiza de Ivo**: «Brezal: dos...».
   - Allí manda **Ivo, el sargento de la Cosecha** (élite).
   - **La poterna se desatranca desde aquí**: es el primer atajo, al real y a la Encrucijada.
   - **La escalinata al Patio de Armas está cerrada** con una barricada de carros volcados y atados con cadenas, así que
     se pasa por debajo.
7. **Las bodegas** (planta) bajan de la cocina:
   - la bodega del vino de la tropa;
   - el pasillo de la cisterna;
   - el **granero del diezmo**, con el libro de lo que paga cada pueblo. En lo de Espigal, otra mano ha tachado el número:
     «Ni trigo ni niños. Que lo apunte el Rey».

   Suben a **la cantina**, en el Patio de Armas.
8. **El Patio de Armas**:
   - la calle de faroles;
   - la **horca de Aldric**, con su espada a sus pies;
   - los muñecos y las dianas;
   - la hoguera de la tropa;
   - **la capilla de la Guardia (gracia)**, con el sello del capellán, su misal y el cementerio;
   - el dormitorio, la cantina y el cuerpo de guardia.

   **La barricada se echa abajo desde aquí**: es el segundo atajo, al Patio de los Carros.
9. **Los calabozos** (planta) bajan del cuerpo de guardia:
   - las celdas, con **Nico y Liebre** en la de en medio;
   - la sala de la Cosecha;
   - el cuarto de **Bodo, el carcelero** (élite, lleva las llaves);
   - **las celdas de castigo**. En la de Aldric, abierta porque nadie la ha vuelto a usar, está lo que rayó con la hebilla
     la última noche: «No me lo llevo». «Que alguien se lo diga a su madre».

   La **palanca** sube la reja del oeste: es el tercer atajo, a la escalera del rincón del Patio de Armas.

### Segunda visita: la torre (etapa `vuelta`)

Al volver a Brezal con los niños llega la nota de la castellana: «Sube a mi torre y paga tú. El rastrillo está abierto».
Entonces se abren **el rastrillo de la Puerta Mayor**, **la reja del cuervo** del Patio Alto y **el rastrillo de la
torre**.

10. **El Patio Alto** está tras la reja del cuervo. Lo guardan los **Caballeros de la Castellana**, con capa de plumas
    negras y un cuervo de hierro en el yelmo. Tiene:
    - **el Gran Salón de la Guardia**, con sus mesas largas y **el muro de los escudos**: un escudo por cada pueblo que
      paga la Cosecha. Los que ya no tienen a quién dar llevan una cinta negra, y la del de Espigal aún está húmeda;
    - **el jardín de los cuervos**;
    - la escalera de la torre, entre dos cuervos de piedra.
11. **La torre del homenaje** (plantas):
    - el Archivo, con el Libro de la Cosecha y tu nombre;
    - los aposentos, con las cartas al Rey y la gracia de la Antesala;
    - el **Salón de los Cuervos**, donde está Lady Corvina.

## Cómo está hecho

- **Las alturas**:
  - fuera (la Cuesta, el real y la obra) y el Patio de los Carros están a 0;
  - el Patio de Armas, a 1;
  - el Patio Alto, a 2;
  - el adarve y el Gran Salón, a 3;
  - las torres y la azotea de la Cuervera, a 4.
- **Los muros entre alturas** salen solos:
  - Mirando al sur, el muro cae en las casillas bajas: dos filas por cada nivel. Las escalinatas van en esas filas.
  - A los lados, el muro va en la casilla alta, y la escalera también.
  - La rampa de la obra sube 0 → 1 → 2 → 3 de oeste a este.
- **La roca del cerro** (`@` → `T_ROCK`) rodea todo, y el castillo está en `planos.ZTIGHT`. Así solo se entra por la
  explanada de la Puerta Mayor. La zona de Limhaven (`zonas.py`) cubre el plano y el Patio del Heraldo.
- **El adarve** solo se pisa en el tramo del oeste, de la rampa a la Cuervera. El resto da la vuelta a los patios y no
  baja a ninguno; un muro lo corta al norte de la obra.
- **Las plantas** se dan de alta con `register()`, `STAIRS` y `LINKS`, como antes. Las marcas de las escaleras de arriba
  son:
  - `(` la azotea de la Cuervera y `[` su puerta de abajo;
  - `>` la cocina y `)` la cantina;
  - `]` el cuerpo de guardia y `}` el rincón de la reja;
  - `^` la torre.
- **Las puertas** (`DOORS`):
  - el rastrillo (`R`), la reja del cuervo (`U`) y la torre (`K`) se abren al volver a Brezal;
  - la poterna (`Q`) se abre desde dentro;
  - la barricada (`Z`) se abre desde el norte;
  - la reja de los calabozos (`W`) con la palanca (`!`);
  - la celda (`D`), cuando ha caído Bodo.

  Todo se guarda en la partida, en `castillo.open`.
- **El objetivo** (el rombo):
  - mientras Gaspar guarda el patio, está delante del rastrillo;
  - después, si estás fuera de las murallas, en la rampa de la obra, o en la poterna si ya la has abierto;
  - dentro, en la celda.
- **La guarnición** se coloca con marcas en el plano (`GARRISON`) y aparece cuando alguien se acerca (1.300 px).
  - Los muertos vuelven al descansar.
  - Va a nivel 2, y los élites a 3.
- **Enemigos nuevos**: el carretero de la Cosecha, Ivo el sargento, Tobías el cuervero (invoca cuervos) y el Caballero
  de la Castellana.
- **Los libros** que se guardan en la estantería de casa (`escritos.LIBROS`): el cuaderno del cuervero y el libro del
  granero, además del Libro de la Cosecha y las cartas.
