# CIRCO DIMENSIONAL 2 — DOM Y OLI (v1.1.0)

## ¡Dos artistas contra los pulpos de Saturno!

Oli, la Trapecista, se une a Dom en un cooperativo de pantalla compartida, sin pantalla dividida. Su silueta pixel-art de 32 × 38, traje turquesa y violeta, coleta animada y botas fucsia son independientes del diseño de Dom. Su látigo lleva brillo verde-cian y punta violeta.

## Controles — configurables por jugador

Elige desde el menú **CONTROLES** la fuente de entrada de cada artista: `TECLADO`, `MANDO 1` o `MANDO 2`. Selecciones válidas: J1 teclado/J2 mando, J1 mando/J2 teclado, y dos mandos distintos. No pueden compartir la misma fuente.

| Entrada | Movimiento | Disparo | Pausa |
|---|---|---|---|
| Teclado | O/P, A/D o flechas | Espacio | ESC |
| Mando (USB/Bluetooth) | Stick izquierdo o cruceta | Botón principal | START |

Los mandos se asignan por identificador SDL2 y la configuración se guarda. Si se desconecta **un mando asignado**, el juego se pausa hasta que pueda seguir el jugador.

## Reglas del cooperativo

- Dom y Oli tienen **3 vidas iniciales cada uno**. Vidas como smileys amarillos, separados en el HUD. Máximo 5 por artista.
- **Puntuación, cronómetro, enemigos y progreso compartidos.** La partida termina al agotarse las vidas de ambos. Si cae un artista, el otro puede seguir jugando.
- La muerte tiene explosión cómica propia; el reaparecido disfruta de **2 segundos de invulnerabilidad**.
- **Látigos independientes:** hasta dos normales o dos parejas dobles por artista. Cada uno tiene su propio tiempo de recarga.
- Los bonus **escudo de 8 segundos** y **doble látigo de 10 segundos** benefician solo a quien los recoge. El bonus **+15 segundos** mejora el reloj compartido. La vida extra es individual.
- Los bonus temporales desaparecen al completar la fase. Tras los mundos 1–4, reciben +1 vida únicamente los artistas con **al menos una vida restante**, hasta el máximo de cinco. Un jugador eliminado (0 vidas) **NO reaparece** por este bonus.
- Las 25 fases, los cinco fondos HD, suelo y plataformas mantienen sus posiciones y colisiones originales. La velocidad horizontal de los enemigos es **7 % mayor** en cooperativo y aparece alguna criatura adicional. Los disparos de Primordial se anuncian antes de salir.
- Si el tiempo se agota, cada personaje que conserve vidas pierde una, y la fase se reinicia.

## Compatibilidad

Teclado y mandos USB o Bluetooth reconocidos por Pygame Community Edition / SDL2. Se recomienda probar dos controladores simultáneos en un ordenador Linux o Windows, ya que el hardware real y sus botones pueden variar. El modo individual de la v1.0.0 sigue intacto.

© 2026 Tony C. Ware

## Efectos ambientales (revisión gráfica)

Los cinco mundos muestran dos portales laterales y un eco pequeño en el cielo. Sus anillos, chispas y estrellas se animan con tiempo continuo, sin modificar colisiones y sin oscurecer a Dom, Oli ni los enemigos.

## Nuevos enemigos v1.1.0

**Pulpo Espectro.** Sprite turquesa fantasmal aprobado por el autor. Presente desde el mundo 3 y capaz de dividirse en otros espectros.

**Pulpo Primordial.** Jefe exclusivo de la fase 25, con sprite propio, **9 impactos**, barra de vida, aviso rojo durante 0,68 s y bolas de energía peligrosas (2 en fase inicial y 3 en la fase furiosa al quedar 4 vidas). Los rebotes buscan a Dom/Oli con velocidad limitada. Las bolas no siguen al jugador después de dispararse y desaparecen al morir el jefe.

**Atmósfera.** Dos portales grandes semitransparentes en los laterales, eco en el cielo, estrellas adicionales y chispas orbitantes. No generan colisiones ni tapan el HUD.
