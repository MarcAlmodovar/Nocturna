# La Catedral de la Llama Velada, escenario entero

Decisión del usuario del 2026-12-11: «que los castillos sean escenarios enteros, que sean gigantes». Unos **30 minutos**
la primera vez, con sus peleas y sin contar el jefe final. Esta es la primera; después vienen el Castillo Gris y, cuando
les toque, Solmeria, la Ciudadela, la Forja, la Torre y el Bastión. Los datos están en `catedral.py`, el servidor en
`server_catedral.py`, el cliente en `client_catedral.py` y la prueba en `pruebas/t_catedral.py`.

![plano](docs/catedral_plano.png)

## Tamaño

- El plano mide **240×180 casillas**, el triple de largo que el de antes (80×50). Las Galerías Altas y el Campanario
  tienen dos plantas, así que lo que se anda es más.
- A unas 5,6 casillas por segundo, cruzarla de punta a punta sin pararse cuesta unos 45 segundos. Hay **40 enemigos**
  colocados a mano, un élite y diez cosas que mirar con [E].
- La primera vez, con las peleas, sale por la media hora pedida.

## El recorrido

Va al estilo de Dark Souls 3: rodeas la Catedral por fuera y por arriba antes de entrar por la puerta, y al final abres
el atajo a la gracia.

1. **La Escalinata** sube del camino de la Necrópolis al **Atrio**, donde está la gracia.
   - La **Puerta Grande** está atrancada por dentro. Desde el Atrio no se abre.
2. **El Cementerio de los Hermanos**, al norte: tumbas de monjes, árboles muertos y dos penitentes.
3. **El Claustro de los Cantores**, con gracia junto al pozo del jardín. Alrededor están:
   - el **dormitorio de los niños**, con camas pequeñas y cintas de colores en los cabeceros;
   - el **aula de canto**, con dos cantoras (banshees);
   - la **celda del Hermano Odo**, con la lista de voces y la nota de «la Madre los quiere como vienen»;
   - el **refectorio**.

   Hay hermanos de la Llama por todas partes y un ballestero.
4. **La Cerería**: calderos, secaderos de velas, el libro de pedidos y los **moldes del tamaño de un niño**.
   - Aquí está **el Hermano Fabián, el Cerero Mayor**, un élite. Fue el maestro del Hermano Cirilo, y el libro dice:
     «Cirilo se ha ido. Mejor. No tenía estómago para los moldes».
5. **El Patio de las Campanas**: dos templarios, ballesteros y un penitente.
6. **El Campanario** tiene dos plantas: la sala de las cuerdas y la de las campanas. Las campanas llevan grabados nombres
   de niños y tocan cada vez que sube una barca.
   - Desde arriba, el **paso del tejado** lleva a las Galerías Altas.
7. **Las Galerías Altas** (altura 3) van sobre la nave por el norte. Desde ellas se ve la nave abajo, con Bastian.
8. **El Coro Alto**, encima del Nártex, guarda el órgano y su única partitura, y lo vigila un inquisidor. Una escalera
   baja de él (3 → 2 → 1).
9. **El Nártex**, con su gracia:
   - desde aquí se **quita la tranca de la Puerta Grande**, el atajo al Atrio (se guarda);
   - al lado empieza **la nave**.
10. **La Nave**: el Hermano Bastian (jefe 10). La arena es la nave con el crucero y se cierra con leña ardiendo en la
    puerta del Nártex y en la del pasillo del coro.

## El laboratorio de santos (II-e2)

Se baja por la escalera de la sacristía, que se abre con la llave de Bastian. Son dos plantas, en `catedral.py`
(`ct_banos` y `ct_coro`).

1. **Los Baños de Cera** (80×52):
   - el rellano de la escalera;
   - **la Espera**, el pasillo de las celdas donde pasan los niños su única noche. En una celda abierta están sus
     nombres rayados en la pared: «Ébano», «Tilo», «recuerda»… y los nuevos, «Tomé», «Garza»;
   - **la Sala de los Baños**, con doce tinas de cobre con su polea y su arnés pequeño. Allí está la **Hermana
     Clemencia, la de los Baños**, una élite: baja a los niños a la tina y les canta para que no lloren;
   - **la Despensa**, con los barriles de «sangre de santo» de los Hermanos Sanguijuela;
   - **el Escritorio del Pontífice**, con la carta de Lucan. Explica por qué se llevan a los niños que cantan: el
     Resquicio de la Madre se aquieta con voces, y cuando esté llena la subirán a Solmeria, para el Rey;
   - **la Bajada**. Desde allí, la **portezuela de servicio** se abre desde abajo y vuelve al rellano: es el atajo.
2. **El Coro de Cera** (84×56):
   - una sala redonda con dos filas de santos de cera alrededor de un altar de cera. Cantan sin mover la boca;
   - entre ellos, **Tilo**, el amigo de Ébano, que aún tararea dentro, y **el molde roto** del que salió ella;
   - al este, **la escalera de la Santa**, con su gracia («Bajo el Altar de la Santa»). Sube al presbiterio, por debajo
     del altar, donde espera Ilse (II-e3);
   - al sur, **el Pasadizo de los Viejos**: los carros con los santos que «ya no cantan», camino del Osario de Lázaro.
     Su reja se abre desde el laboratorio y la escalera sale **al Osario, en la Necrópolis**: el atajo de vuelta.

Diario: «Bajo la Catedral» (de Bastian a Ilse). Pendiente para II-f: contarle a Ébano lo de Tilo.

## Lo que queda alrededor

- **La sacristía**, al norte del crucero, tras su reja, que se abre con la llave de Bastian. De ella baja la escalera al
  laboratorio de santos (II-e2, lo siguiente).
- **El pasillo del coro** va hacia el sur y acaba en la puerta del coro, que da al **Camino del Coro**. Ese camino lleva
  a la Reja del Coro (atajos 'coro'), que se abre desde este lado y es el atajo a la Cripta de los Cantores.
- **El presbiterio**, al este, está tras su reja: el altar de la Santa y los santos de cera. Se llega por debajo, por la
  escalera de la Santa, y en el centro pelea **la Madre Ilse** (II-e3, `jefes.ARENAS['presbiterio']`, `server_ilse.py`):
  - el suelo de en medio está libre (x 116..140, y 75..101 del plano). El altar queda en el ábside del norte y las
    velas, por fuera;
  - al entrar, la cera baja y tapa la escalera y el rastrillo;
  - el altar se mira con [E]: lo que ella raspó con la uña cuando la cera aún era blanda;
  - al caer Ilse se abre la reja del presbiterio (el atajo de vuelta a la nave).
- Detrás está el **rastrillo de la puerta de atrás**, que sube al caer Ilse, y **el Patio de los Peregrinos**. Allí
  están los carros del oro de la Iglesia y sale el camino al desierto, el Camino de los Peregrinos, con su Puerta, que
  también pide a Ilse.
- **El Quemadero y la Casa de la Inquisición** son opcionales y están al sur del Atrio, por su verja:
  - en el Quemadero, estacas y hogueras;
  - en la Casa, el tribunal con sus bancos, el **libro de herejes** («Ezequiel, maestro del coro: preguntó adónde van
    los niños. Tapiado») y las celdas.

## Cómo está hecho

- **Las alturas**: todo el recinto está en alto (1) sobre el monte. Las Galerías Altas y el Coro Alto están en 3.
  - Los muros de contención salen solos entre alturas distintas.
  - Las escaleras (`/`) van en la casilla alta del borde; si no, ahí queda muro.
- **La roca del monte** (`@` → `T_ROCK`) rodea el recinto por fuera. Solo se sube por tres sitios: la Escalinata, la
  escalera del coro y la salida de los peregrinos.
  - La Catedral está en `planos.ZTIGHT`: el mundo lineal no le añade margen andable alrededor (`mundo.zcover`).
  - Sin eso se rodeaba la Catedral por fuera, de la Escalinata a la puerta del coro, y se entraba a la nave sin hacer
    nada.
  - Por eso la zona de la Necrópolis (`zonas.py`) acaba ahora en la Escalinata.
- **Las plantas del Campanario** (`ct_cuerdas`, `ct_campanas`) se dan de alta como las del Castillo Gris: `register()`,
  `STAIRS` y `LINKS`.
- **La guarnición** se coloca con números en el plano (`GARRISON`) y aparece cuando alguien se acerca (1.300 px).
  - Los muertos vuelven al descansar en una gracia.
  - Nivel 5 (el de la Necrópolis) y 6 para el élite.
- **Piezas nuevas**: el órgano (`D_ORGAN`) y la campana (`D_BELL`). **Enemigos nuevos**: el Hermano de la Llama
  (`llama_hermano`) y el Cerero Mayor (`cerero_mayor`, élite).
