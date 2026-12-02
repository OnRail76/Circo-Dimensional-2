# CIRCO DIMENSIONAL 2 — DOM Y OLI (v1.1.0)

## ¡Dos artistas contra los pulpos de Saturno!

Oli, la Trapecista, se une a Dom en un cooperativo de pantalla compartida, sin pantalla dividida. Su silueta pixel-art de 32 × 38, traje turquesa y violeta, coleta animada y botas fucsia son independientes del diseño de Dom. Su látigo lleva brillo verde-cian y punta violeta.

## Controles — IMPORTANTE: DOS GAMEPADS FÍSICOS

| Jugador | Personaje | Mando | Movimiento | Disparo | Pausa |
|---|---|---|---|---|---|
| J1 | DOM | Primer gamepad conectado | Stick horizontal o cruceta | Botón principal (A/Cruz) | START |
| J2 | OLI | Segundo gamepad conectado | Stick horizontal o cruceta | Botón principal (A/Cruz) | START |

**Los dos mandos son obligatorios en cooperativo.** No se permite que el primer pad mueva o dispare con ambos personajes. El teclado sigue disponible en modo individual y para navegar por menús, pero no sustituye un pad faltante en cooperativo.

La asignación se hace por ID de dispositivo SDL2, no por el índice que cambia al desconectar. Si se desconecta un pad durante la fase, aparece PAUSA. Al volver a conectar, se conserva la asignación del dispositivo superviviente y se requiere seleccionar CONTINUAR.

## Reglas del cooperativo

- Dom y Oli tienen **3 vidas iniciales cada uno**. Vidas como smileys amarillos, separados en el HUD. Máximo 5 por artista.
- **Puntuación, cronómetro, enemigos y progreso compartidos.** La partida termina al agotarse las vidas de ambos. Si cae un artista, el otro puede seguir jugando.
- La muerte tiene explosión cómica propia; el reaparecido disfruta de **2 segundos de invulnerabilidad**.
- **Látigos independientes:** hasta dos normales o dos parejas dobles por artista. Cada uno tiene su propio tiempo de recarga.
- Los bonus **escudo de 8 segundos** y **doble látigo de 10 segundos** benefician solo a quien los recoge. El bonus **+15 segundos** mejora el reloj compartido. La vida extra es individual.
- Los bonus temporales desaparecen al completar la fase. Tras los mundos 1–4, ambos artistas reciben una vida extra hasta el máximo (puede recuperar al que esté a 0).
- Las 25 fases, los cinco fondos HD, suelo y plataformas mantienen sus posiciones y colisiones originales. La velocidad horizontal de los enemigos es **7 % mayor** en cooperativo, para evitar que dos látigos trivialicen el juego.
- Si el tiempo se agota, cada personaje que conserve vidas pierde una, y la fase se reinicia.

## Compatibilidad

Mandos USB o Bluetooth reconocidos por Pygame Community Edition / SDL2. Se recomienda probar dos controladores simultáneos en un ordenador Linux o Windows, ya que el hardware real y sus botones pueden variar. El modo individual de la v1.0.0 sigue intacto.

© 2026 Tony C. Ware
