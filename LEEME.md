# NOCTURNA

Roguelite de acción 2D inspirado en la jugabilidad de *Elden Ring Nightreign*: tres días en una isla
enorme generada al azar, una lluvia nocturna que cierra el mapa, jefes por todas partes y un Señor de la
Noche esperando al final. Cooperativo o PvP por LAN.

## Cómo jugar

- **Linux:** `./jugar.sh`. La primera vez crea un entorno e instala `pygame-ce`.
- **Windows:** doble clic en `jugar.bat`. Necesita Python 3.10 o superior instalado.
- **Servidor dedicado sin ventana:** `./jugar.sh --servidor` (o `--servidor --pvp`).

### El Bastión del Crepúsculo (lobby jugable)
Al crear o unirte a una partida apareces en el **Bastión**, una fortaleza por la que te mueves libremente:
- **La Mesa Redonda** (gran salón central): el anfitrión elige modo (Cooperativo o PvP), duración y **qué Señor de la Noche cazar**
  (o «Al azar» entre los que tenga liberados), y pulsa **Partir**.
- **Salón de los Héroes** (norte): estatuas de los personajes; pulsa E para encarnarlos. Los bloqueados llevan candado.
- **Armería** (oeste, o tecla **B**): personaje, cualquiera de las 20 armas (con rareza, elemento y ranura), talismanes y
  las **armas únicas que ya hayas encontrado** en alguna expedición.
- **Patio de entrenamiento** (este): muñecos para probar golpes y habilidades. Aquí la definitiva se recarga muy rápido.
- **El Custodio** (suroeste): tienda de **mejoras permanentes** que se pagan con **Ecos de la Noche**.
- **Biblioteca de las Gestas** (sureste): los 35 logros, tus estadísticas y lo que te falta por desbloquear.
- **Altar de los Señores de la Noche** (sur): muestra la presa elegida para la próxima expedición.
- **Vestidor** (Armería): 40 aspectos para los 15 personajes, cada uno con colores, casco y un aura propia.
- **Cáliz de Reliquias** (patio de entrada): equipa hasta 3 reliquias antes de partir.

### Progresión permanente
- Cada expedición da **Ecos de la Noche** según lo que consigas (enemigos, jefes, mazmorras, noches superadas, armas únicas y victoria).
  Los logros dan Ecos extra.
- **El Custodio** vende 12 mejoras con varios niveles: vida, daño, aguante, frascos extra, runas iniciales, nivel inicial,
  arma inicial de mayor rareza, mejor botín, más runas, más carga de definitiva, caballo más resistente y
  **Segundo aliento** (te levantas solo una vez por expedición). Puedes devolverlas todas y recuperar los Ecos.
- **Desbloqueos por logros**: al empezar tienes Vanguardia, Cazadora, Piromante y Sombra.
  Berserker (mata 500 enemigos), Invocadora (5 jefes de campo), Tempestad (sobrevive a la primera noche),
  Guardiana (vence al guardián de una mazmorra). Cada Señor de la Noche que derrotas libera al siguiente.
- El progreso se guarda en `~/.local/share/nocturna/progreso.json` (cada jugador de la LAN tiene el suyo).

### Personajes desbloqueables
| Personaje | [Q] | [R] | Cómo se desbloquea |
|---|---|---|---|
| Licántropa | Aullido: aterra a los enemigos | **Se transforma en lobo gigante** 14 s con ataques propios | Despierta 5 veces |
| Dracónida | Aliento ígneo | **Se transforma en dragón** 12 s: bolas de fuego, aliento y picado | Derrota 10 jefes de campo |
| Cronomante | Rebobinar 3 s y recuperar la vida perdida | Detiene el tiempo 5 s | Completa 3 expediciones |
| Titiritera | Convierte a un enemigo en marioneta aliada | Invoca un títere gigante | Consigue 2 armas únicas |
| Alquimista | Elixir aleatorio (fuego, hielo, veneno o curación) | Convierte a los enemigos en oro | Abre 30 cofres |
| Segador | Lanza las almas acumuladas | **Se transforma en espectro** 9 s | Mata 1000 enemigos |
| Juglar | Cambia de canción (Guerra, Viento, Vida) | Réquiem: ondas que aturden y curan | Gana una expedición |

Cada uno tiene además su pasiva y su despertar propios.

### Armas desbloqueables
14 armas nuevas, cada una con sus combos, ataque fuerte y arte [C]: Alabarda, Nunchakus, Bumerán, Arpón, Pavés, Abanicos de guerra,
Arcabuz, Campana del Juicio, Espada serpiente, Orbes arcanos, Guanteletes de magma, Hoces gemelas, Tridente abisal y Baraja del Destino.
Se desbloquean en la Armería con Ecos (o con logros) y, desde ese momento, también pueden aparecer como botín en tus expediciones.

### Reliquias
18 reliquias que cambian la forma de jugar: Pluma de Fénix (renaces una vez por día), Reloj de arena roto (congela el tiempo),
Pacto de sangre (+45% daño sin frascos), Espejo de obsidiana (devuelve proyectiles), Semilla de tormenta, Tótem de la manada
(un lobo te acompaña), Cadenas del penitente, Brújula del vacío (rodar explota), Moneda del avaro, Lágrima de luna, Calavera ardiente,
Pluma del viento, Grimorio prohibido, Ancla del gigante, Corona del usurpador, Ojo del abismo, Corazón de cristal y Dado del caos.

### Señores de la Noche (jefes finales)
Cada uno espera en la arena y **despierta con su propia cinemática** cuando te acercas:
- **Nocturnus**: un sol negro se forma sobre la arena y desciende de él. Sol Negro, lluvia de estrellas y grietas del eclipse.
- **Valdrak, el Rey Empalado**: arrodillado con su espada clavada en el pecho; se la arranca y grita. Ondas de sangre,
  lluvia de espadas, cargas encadenadas y ejecuciones desde el aire. Fases: lluvia de sangre y círculo de espadas.
- **Ysolde, Madre del Abismo**: un charco negro del que salen tentáculos y después un ojo gigante. Tentáculos que brotan bajo
  tus pies, mirada láser, mareas de tinta que ralentizan. Fases: marea de tinta y oscuridad total.
- **Gharok, la Bestia que Devora el Sol**: cae del cielo, aúlla y se traga el sol. Saltos en cadena, garras, aullido con lobos,
  devorar el sol (te atrae y estalla). Fases: anillo de fuego y eclipse con meteoritos.

### Mazmorras: un dominio y un jefe por cada arma única
Hay 8 mazmorras, una por arma única. Al entrar apareces directamente en **una sola arena**, en otro mundo con su propio
fondo animado. En el centro duerme su jefe: al acercarte **despierta con una cinemática**; a mitad de combate **el escenario
cambia** (fase 2, con peligros propios del lugar) y al vencerlo suelta **su arma única**. De noche quedan selladas.

| Dominio | Jefe | Despertar | Fase 2 | Arma |
|---|---|---|---|---|
| Trono de Ceniza | Azhrak, el Rey Ceniza | se alza del trono y arranca su espadón del suelo | el sol se vuelve negro, sube la lava | Espadón del Sol Negro |
| Picos del Cielo Partido | Vyrnax, el Dragón del Cielo Partido | enroscado en la cumbre, lo despierta un rayo | tormenta: rayos caen sin parar | Lanza del Cielo Partido |
| Jardín de la Luna Creciente | Kagetsu, el Maestro de los Mil Cortes | meditando, se levanta y desenvaina en un destello | luna roja, los pétalos cortan | Hoja de la Luna Creciente |
| Lago del Invierno Eterno | Hrima, la Reina del Invierno Eterno | congelada en un bloque de hielo que estalla | ventisca, el hielo se rompe | Martillo del Invierno Eterno |
| Catedral Carmesí | Conde Vaelor | una nube de murciélagos se junta y hace una reverencia | luna roja, la catedral sangra | Guadaña de la Luna Roja |
| Observatorio Estelar | Orrevan, el Astrólogo Caído | las estrellas se alinean y abre su único ojo | lluvia de estrellas | Báculo del Cometa |
| Horizonte de Sucesos | Nhal, la Que Devora la Luz | un punto negro crece y abre sus fauces | el horizonte se cierra y te atrae | Colmillos del Vacío |
| Nido del Primer Dragón | Ignareth, el Primer Dragón | cae del cielo, abre las alas y escupe fuego | el nido arde | Arco del Dragón Ancestral |

Armas únicas: Espadón del Sol Negro (corte gigante de fuego · C: pira de fuego negro), Lanza del Cielo Partido (lanza de rayo · C: tormenta),
Hoja de la Luna Creciente (tres lunas · C: mil cortes entre enemigos), Martillo del Invierno Eterno (abanico de hielo ·
C: era glacial que congela y estalla), Guadaña de la Luna Roja (hoces gemelas · C: luna de sangre que atrae y cura),
Báculo del Cometa (cometa · C: lluvia de estrellas), Colmillos del Vacío (teletransporte a la espalda · C: singularidad)
y Arco del Dragón Ancestral (flecha explosiva · C: aliento del dragón).

### Arenas de los Señores de la Noche
Cada Señor tiene su propio mundo alrededor de la arena: Nocturnus un eclipse que crece, Valdrak un cielo carmesí con espadas
flotando y un campo de espadas clavadas, Ysolde un mar de tinta con tentáculos y ojos en la oscuridad, y Gharok un desierto
bajo un sol que se va eclipsando en cada fase.

### LAN
1. Uno pulsa **Crear partida LAN**.
2. Los demás pulsan **Unirse a partida LAN**: la partida aparece sola en la lista, o escribe la IP del anfitrión.
   Se puede entrar en cualquier momento, también con la expedición ya empezada.

Puertos usados: **5555/TCP** para el juego y **5556/UDP** para el descubrimiento. Si el cortafuegos los bloquea, ábrelos.

## Controles
| Tecla | Acción |
|---|---|
| WASD | Moverse |
| Ratón | Apuntar |
| Clic izq. (mantener) | Ataque ligero |
| Clic der. | Ataque fuerte (propio de cada arma) |
| C / clic de rueda | Arte del arma |
| V | Llamar / bajar del caballo |
| Espacio | Rodar (invulnerable) |
| Q / R | Habilidad / Definitiva |
| F | Beber frasco de lágrimas |
| E | Recoger, abrir cofres, descansar, rezar; mantener para reanimar |
| 1 2 3 / rueda | Cambiar de arma |
| X | Soltar arma |
| M / Tab / H | Mapa / Inventario / Ayuda |
| F11 | Pantalla completa |

## Estructura de una partida
- **Caída:** al empezar eliges en el mapa dónde aterrizar. Al amanecer del día 2 puedes volver a elegir o quedarte donde estás.
- **Duración:** Corta (~18 min), Normal (~30 min) o Larga (~45 min).
- **Día 1 y Día 2:** explora, mata, saquea y sube de nivel en los Lugares de Gracia. La lluvia nocturna se cierra
  en dos fases y al caer la noche aparece una **pesadilla nocturna** en el centro de la zona segura.
- **Día 3:** al amanecer se abre el **Portal del Eclipse** donde cayó la última pesadilla. Entrad caminando: lleva a una arena enorme
  donde espera **Nocturnus, Señor de la Noche Eterna**. Quien no entre en 60 s es absorbido.
- **La batalla final no perdona.** Nocturnus encadena ataques casi sin pausa y sus avisos se acortan en cada fase.
  - *Sol Negro*: hace surgir monolitos; solo sobrevive quien se esconde detrás de uno.
  - *Lluvia de estrellas*: meteoros por toda la arena, con pocos refugios dorados.
  - *Rayo del eclipse*: un barrido de 360° que hay que atravesar rodando.
  - *Tajos de sombra*: embestidas encadenadas, cada una rematada con una onda.
  - Al 50 % el borde de la arena se derrumba hacia el vacío. Al 25 % se encoge aún más, todo queda en penumbra y dos grietas de energía giran sin parar.
- **Cooperativo:** los aliados caídos se reaniman con E. Si caéis todos de noche, perdéis.
- **PvP:** matar a otros jugadores da puntos y les roba runas. Gana quien más puntos tenga al final.

## Novedades del mundo
- **Cinemáticas:** hay una introducción al empezar la expedición y una presentación cuando despierta un jefe. La de los jefes nocturnos y la de Nocturnus son más espectaculares, con un eclipse.
- **Transformaciones de jefes:** al 50 % de vida pasan a su *Forma desatada*. Los nocturnos y Nocturnus tienen además una *Forma verdadera* al 25 %.
- **Despertar de los personajes:** cada uno se transforma al cumplir su propia condición (por ejemplo, Sombra con 8 críticos por la espalda o la Guardiana curando 500 de vida). La barra está bajo el retrato.
- **Caballo (V):** +80 % de velocidad y atropella enemigos. Absorbe parte del daño y, si cae, tarda 20 s en volver.
- **Entorno destructible:** árboles, rocas, tumbas, cristales, tiendas y columnas se rompen a golpes. Los jefes los arrasan.
- **Mazmorras (▼ morado en el mapa):** 8 dominios, cada uno con una arena, un jefe propio y su **arma única**. De noche quedan selladas.

## Enemigos humanos
Hay menos enemigos que antes, pero entre ellos aparecen **humanos y humanoides** con patrones complejos (no tienen más vida ni más daño, son más listos):
- **Espadachín errante / Danzarín de las dunas:** te rodean, esquivan hacia un lado, encadenan combos de 3 tajos, embisten y bloquean para contraatacar.
- **Ballestero mercenario:** apunta con un láser que te sigue y dispara un virote muy rápido. Retrocede si te acercas.
- **Acechador:** se vuelve invisible, reaparece a tu espalda para apuñalarte y huye entre humo.
- **Guardia del Norte / Caballero de ceniza:** el escudo bloquea los golpes de frente, así que hay que flanquearlos. Cargan con el escudo y dan golpes descendentes.
- **Hereje / Piromante renegado / Inquisidor:** anillos de orbes que se cierran, líneas malditas cruzadas, juicios que te persiguen y teletransporte.
- **Señor de la guerra:** clava un estandarte que potencia a sus aliados y ordena lluvias de flechas.
- **Monje prismático y Templario caído:** ráfagas, ondas de choque y barridos amplios.

Los jefes tienen patrones nuevos: anillos-trampa con un hueco, cuadrículas en dos oleadas, saltos, barridos de 290°, muros de proyectiles, persecuciones, cruces de rayos, fintas y clones. En la forma desatada encadenan ataques.

## Mercaderes
Hay 9 mercaderes junto a varios Lugares de Gracia, marcados con una moneda en el mapa. Pulsa E para comerciar:
- **Comprar** armas y talismanes. Las zonas peligrosas venden mejor material.
- **Rellenar frascos**, comprar un **frasco adicional** (uno por mercader) y **afilar** el arma equipada (+12 % de daño por nivel, hasta +5).
- **Vender** armas que no uses.
Se reabastecen al amanecer y los precios suben cada día.

## Contenido
- **8 personajes**, cada uno con pasiva, habilidad y definitiva propias: Vanguardia, Cazadora, Piromante, Sombra,
  Berserker, Invocadora, Tempestad y Guardiana.
- **20 tipos de arma**: espada, mandoble, daga, lanza, martillo, katana, hacha, guadaña, látigo, garras, arco, ballesta,
  bastón, sello, grimorio del trueno, chakram, cuchillos arrojadizos, vara ígnea, espada y escudo, y mangual.
  Cada una tiene su **combo** de ataques ligeros, un **ataque fuerte** propio y un **arte** (tecla C). Algunos ejemplos:
  ondas de acero, saltos, torbellinos, paradas con contraataque, hachas y chakrams que vuelven, rayos encadenados,
  lanzallamas, rayo arcano continuo, orbes que te rodean, minas, reflejar proyectiles y tirar de los enemigos con el látigo.
  Tienen 5 rarezas, 6 elementos (fuego, escarcha, veneno, sangrado, rayo, sagrado) y afijos.
- **13 talismanes** y armas legendarias con nombre propio.
- **38 enemigos** con 12 comportamientos distintos, repartidos por **10 biomas**.
- **11 jefes de campo**, **4 jefes nocturnos** y el jefe final, con patrones de ataque telegrafiados.

## Archivos
- `data.py`: personajes, armas, enemigos, jefes y biomas. Es fácil de modificar.
- `worldgen.py`: generación del mapa.
- `server.py`: simulación del juego y red.
- `client.py` y `gfx.py`: gráficos, interfaz y efectos.
- `finals.py`, `client_finals.py`, `gfx_finals.py`: Señores de la Noche (ataques, cinemáticas y dibujo).
- `meta.py`, `client_meta.py`: progresión permanente, logros y menús del Bastión.
- `contenido.py`: personajes, armas, aspectos y reliquias desbloqueables (fácil de ampliar).
- `server_ext.py`, `client_ext.py`, `gfx_ext.py`: su lógica, interfaz y dibujo.
- `main.py`: menús.
- `sfx.py`: sonidos sintetizados.
