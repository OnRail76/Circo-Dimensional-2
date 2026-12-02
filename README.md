# CIRCO DIMENSIONAL 2

<p align="center"><img src="assets/cover/caratula_oficial.png" alt="Carátula oficial de Circo Dimensional 2" width="340"></p>

**Edición cooperativa revisada v1.1.1 · © 2026 Tony C. Ware · Python / Pygame · Linux / Windows**

> Dom se deshizo de los malditos pulpos en su anterior aventura en 48K, pero los pulpos han vuelto. El circo ahora flota por la galaxia y viaja hacia Saturno. Dom tiene un látigo láser. A veces, dos.

**La historia original íntegra**, escrita por el autor, está en [HISTORIA_ORIGINAL.txt](HISTORIA_ORIGINAL.txt). El modo de un jugador conserva la jugabilidad de la **v1.0.0**. La **v1.1.0** añadió el cooperativo DOM + OLI, con asignación individual de teclado y mandos.

## Descarga oficial de la versión cooperativa v1.1.1

- [**Release v1.1.1 — Dom + Oli**](https://github.com/OnRail76/Circo-Dimensional-2/releases/tag/v1.1.1): juego completo y fuentes, manual, atlas, carátula, AppImage Linux x86_64 y EXE Windows x64 (los ejecutables aparecen al terminar las compilaciones de GitHub Actions).
- [Guía del cooperativo y elección de teclado/mandos](docs/MODO_COOPERATIVO_DOM_Y_OLI.md).
- [Release clásica v1.0.0](https://github.com/OnRail76/Circo-Dimensional-2/releases/tag/v1.0.0) conservada sin cambios.

El modo de dos jugadores permite dos pads físicos o mezclas de teclado y mando. La v1.1.1 mantiene el modo individual.

## Cooperativo local DOM + OLI (v1.1.1)

**Correcciones de esta revisión:** el panel selector morado del título y de pausa permanece centrado y estable al cambiar de opción. El regalo de +1 vida al terminar un mundo se entrega solo a jugadores supervivientes (1–4 vidas); **nunca resucita** a Dom u Oli cuando están a cero. La pantalla de fase superada indica quién lo recibe.

La edición cooperativa añade **Oli la Trapecista** como segundo personaje.

- **1 jugador:** Dom (teclado o mando 1), igual que en la v1.0.0.
- **2 jugadores simultáneos:** Dom y Oli pueden elegir **teclado + mando, mando + teclado o dos mandos distintos** desde CONTROLES. Cada dispositivo controla exclusivamente al jugador asignado.
- Vidas y bonus independientes, puntuación y tiempo compartidos. Cada domador tiene su propia cadencia y límite de disparos.
- La desconexión de un mando asignado pausa la partida; al reconectar, el juego conserva el dispositivo superviviente y pide continuar manualmente.
- Los cinco mundos y las 25 fases se conservan; en cooperativo hay más enemigos y sube ligeramente su velocidad.
- **Pulpo Espectro** desde el tercer mundo; **Pulpo Primordial** en fase 25, con 9 impactos de resistencia, barra de energía, aviso antes de disparar, dos descargas en fase 1 y tres bolas con mayor cadencia en fase 2.
- Más portales, halos, estrellas y efectos ambientales en los cinco mundos.
- [Guía del modo cooperativo](docs/MODO_COOPERATIVO_DOM_Y_OLI.md).

**La v1.0.0 permanece publicada sin modificaciones.** Los documentos PDF de esa versión siguen siendo válidos para el modo individual; la guía del enlace anterior explica todas las novedades del cooperativo.

## El juego

Arcade de pantalla fija inspirado en la mecánica de división de enemigos de *Pang*, pero con identidad, personajes, gráficos y música propios. Dom debe eliminar pulpos saltarines con su látigo láser. Los pulpos grandes se dividen hasta desaparecer. **25 fases** repartidas entre La Carpa Errante, El Circo Invertido, Jardines de Saturno, El Teatro Fantasma y Corazón Dimensional. La fase 25 incorpora al Pulpo Primordial.

- Cuatro modelos de pulpo PNG aprobados por el autor (sonriente, bandana, Espectro y Primordial), 25 paletas cromáticas y animación de salto. Bandana resiste dos golpes; Primordial, nueve.
- Cinco **fondos HD oficiales** ilustrados, suelo bajo Dom, plataformas luminosas, estrellas y portales de energía animados.
- **Ocho pistas OGG originales** y nueve efectos WAV, incluidos en el repositorio.
- Dom con 3 vidas iniciales, smileys amarillos de VIDAS, explosión cómica al morir y **2 s de invulnerabilidad** al reaparecer.
- Bonus: **doble látigo durante 10 s**, escudo 8 s, +15 s al reloj o vida extra. Los efectos temporales no se trasladan a la siguiente fase. Máximo 1 ítem en fases 1-5 y 2 desde la 6; no se genera uno inútil al matar al último enemigo.
- Menús con cabeza animada de Dom y pulpito rebotador; configuración persistente de música, efectos y volumen; mandos USB/Bluetooth detectados por SDL.
- GAME OVER y VICTORIA con **al menos 3 s** de permanencia antes de volver al título.

## Descarga y ejecución desde fuentes

### Linux (Bazzite, Fedora y distribuciones compatibles)

```bash
bash iniciar_linux.sh
```

El primer arranque crea un `.venv` local e instala **pygame-ce==2.5.8** desde paquetes binarios. Hace falta Python 3 compatible, `venv` y conexión para la primera instalación; después funciona sin conexión. Si quieres crear un ejecutable AppImage:

```bash
bash CREAR_APPIMAGE_LINUX.sh
```

**Los ejecutables de la v1.1.1 se adjuntan automáticamente a su Release oficial tras compilarse.** Los de la Release 1.0.0 no contienen a Oli. El script genera `dist/Circo_Dimensional_2_v1.1.1_x86_64.AppImage` cuando se ejecuta correctamente en Linux x86_64. Para sistemas sin FUSE, puede ayudar `APPIMAGE_EXTRACT_AND_RUN=1`.

### Windows

Ejecuta `iniciar_windows.bat` con Python instalado. Para construir un **EXE autónomo** en Windows usando PyInstaller:

```powershell
powershell -ExecutionPolicy Bypass -File tools/crear_exe_windows.ps1
```

El resultado previsto es `dist/CircoDimensional2.exe`; **El EXE v1.1.1 se adjunta automáticamente a la Release oficial cuando termina el workflow**. El workflow [portables.yml](.github/workflows/portables.yml) permite compilar binarios para Linux y Windows usando GitHub Actions, una vez publicado el código.

## Controles

| Acción | Teclado | Mando (mapeo según SDL) |
|---|---|---|
| Mover a Dom u Oli | `O/P`, `A/D` o flechas, al jugador con teclado | Stick izquierdo o cruceta del mando asignado |
| Látigo láser | `ESPACIO` | Botón principal |
| Aceptar / jugar | `INTRO` o `ESPACIO` | Botón principal |
| Pausar | `ESC` | START / OPTIONS |
| Opciones de menú | Flechas; izquierda/derecha cambia valor | Cruceta / stick |
| Música ON/OFF | `N` | Menú Opciones |
| Silenciar todo | `M` | Menú Opciones |
| Volumen de música | `+ / -` | Menú Opciones |
| Pantalla completa | `F11` | Teclado |

Desde **CONTROLES** en el menú, elige para J1/DOM y J2/OLI: `TECLADO`, `MANDO 1`, `MANDO 2`. No se permite asignar un mismo dispositivo a dos jugadores. Se guardan tus preferencias. Los controles exactos del mando pueden variar según fabricante; **no se han ensayado mandos físicos en este entorno**.

## Manual, atlas y material gráfico

- [Manual ilustrado del jugador (PDF)](docs/MANUAL_ILUSTRADO_CIRCO_DIMENSIONAL_2_v1.0.0.pdf)
- [Atlas visual y memoria técnica (PDF)](docs/ATLAS_VISUAL_Y_MEMORIA_CIRCO_DIMENSIONAL_2_v1.0.0.pdf)
- [Muestrario de las 25 fases (PNG)](docs/muestrario_25_fases_sprites.png)
- [Carátula oficial PNG](assets/cover/caratula_oficial.png) / [original WEBP](assets/cover/caratula_original.webp)
- [Historia original](HISTORIA_ORIGINAL.txt)
- [Ilustraciones HD originales enviadas por el autor](docs/originales_hd/) (WEBP; se conservan sin cambios)

**Nota de fidelidad visual:** la documentación usa arte suministrado por el autor, fondos y sprites PNG extraídos del proyecto. No se han creado capturas ficticias de juego; las imágenes de interfaz antigua que puedan aparecer en la memoria se rotulan como históricas. No se ha podido realizar una captura final de juego en ejecución aquí al no disponer de la biblioteca Pygame.

## Fuentes y arquitectura

```text
main.py                     punto de entrada
circo/game.py               estados, interfaz, controles, bonus y partida
circo/physics.py            física, rebotes, colisiones y división
circo/boss.py               patrones de ataque y bolas del Primordial
circo/levels.py             25 fases y parámetros
circo/art.py                Dom, sprites procedimentales, HUD, plataformas, FX
circo/backgrounds.py        carga y composición de fondos HD
circo/sprites.py            sprites PNG y fotogramas
circo/stage_colors.py       colores por fase
circo/audio.py              música OGG y efectos WAV
assets/backgrounds/         5 fondos HD aprobados
assets/sprites/             originales y recoloreados de 25 fases
assets/music/               8 pistas OGG
assets/sfx/                 9 WAV
assets/icons/               icono del pulpo normal
assets/cover/               carátula oficial
scripts y tools/            arranque, empaquetado y regeneración
.github/workflows/          tests y ejecutables portátiles
tests/                      pruebas automatizadas
```

## Verificación

```bash
python -m unittest discover -s tests -v
# Opcional si tienes pytest:
python -m pytest -q
```

**98 pruebas automatizadas superadas** en la edición v1.1.1. Se han comprobado la integridad de los ZIP/PDF y la sintaxis; no se ha ejecutado una sesión gráfica completa ni compilado el AppImage/EXE en este entorno. Los workflows son procedimientos de compilación, no certificados de funcionamiento en todos los equipos.

## Publicación en GitHub

Consulta [PUBLICAR_EN_GITHUB.md](PUBLICAR_EN_GITHUB.md) para crear un **repositorio nuevo** sin tocar el de Circo Dimensional 48K. Recomendación: etiqueta `v1.0.0`, Release `Circo Dimensional 2 — Edición definitiva` y adjuntos de distribución.

## Licencia y créditos

© 2026 **Tony C. Ware**. Código y recursos originales del proyecto: **MIT**, conforme al fichero [LICENSE](LICENSE). La carátula y la historia han sido facilitadas por el autor para esta publicación. **Pygame Community Edition** es software de terceros y conserva su propia licencia. No se distribuye ningún binario de Pygame dentro de este ZIP de fuentes.
