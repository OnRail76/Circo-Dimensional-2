"""Sprites arcade de Dom y los pulpos; sin decorados procedimentales."""
from __future__ import annotations
import math
import random
from .config import WIDTH, HEIGHT, HUD_HEIGHT, FLOOR_Y, COLORS, SIZE_RADIUS
from .physics import blend
from .sprites import load_octopus_frames

THEMES = {
    "circus": ((16, 19, 51), (72, 32, 78), (250, 98, 150), (86, 221, 216)),
    "inverted": ((8, 34, 58), (22, 81, 109), (126, 248, 211), (250, 121, 169)),
    "saturn": ((23, 19, 56), (91, 45, 105), (237, 190, 106), (151, 151, 254)),
    "phantom": ((9, 23, 43), (20, 65, 76), (130, 235, 177), (179, 116, 230)),
    "core": ((30, 10, 49), (108, 27, 71), (255, 103, 114), (100, 220, 255)),
}

# Colores de la pista de juego (bajo los pies de Dom). El suelo queda
# separado del paisaje HD y cambia de ambiente con cada mundo.
FLOOR_PALETTES = {
    "circus":   ((30, 21, 52), (232, 104, 161), (113, 209, 235)),
    "inverted": ((18, 27, 53), (108, 221, 219), (164, 125, 243)),
    "saturn":   ((39, 26, 52), (235, 178, 125), (134, 193, 247)),
    "phantom":  ((19, 26, 45), (152, 218, 191), (178, 135, 246)),
    "core":     ((32, 20, 49), (233, 109, 173), (130, 210, 252)),
}




def _inflate_rect(rect, dx: int, dy: int):
    """Compatibilidad con pygame.Rect y con dobles de prueba basados en tuplas."""
    if hasattr(rect, 'inflate'):
        return rect.inflate(dx, dy)
    x, y, w, h = rect
    return (x - dx // 2, y - dy // 2, w + dx, h + dy)


class Art:
    def __init__(self, pg):
        self.pg = pg
        self.fonts = {}
        self.octopus_images = {}
        for size in SIZE_RADIUS:
            for frame in range(4):
                self.octopus_images[(size, frame)] = self.make_octopus(size, frame)
        self.palette_stage = 0
        self.sprite_images = load_octopus_frames(pg, level_index=0)
        self.hero_images = {k: self.make_dom(k) for k in range(4)}
        self.oli_images = {k: self.make_oli(k) for k in range(4)}
        # Se construyen una sola vez, sin coste de composición por fotograma.
        self.floor_images = {name: self.make_floor(name) for name in THEMES}
        self._fx_layer = pg.Surface((WIDTH, HEIGHT), pg.SRCALPHA)
        self._star_field = {}
        for theme_index, name in enumerate(THEMES):
            rng = random.Random(2026 + theme_index * 137)
            # Estrellas únicas por mundo, muy ligeras y sin saltos aleatorios
            # durante el juego: los brillos se calculan solo con el reloj.
            self._star_field[name] = [
                (rng.randrange(14, WIDTH - 14), rng.randrange(HUD_HEIGHT + 9, 199),
                 rng.random() * math.tau, rng.uniform(.7, 1.9), i % 6 == 0)
                for i in range(46)
            ]

    def set_level_palette(self, level_index: int):
        """Solo reconstruye los fotogramas al cambiar de fase, nunca por frame."""
        if level_index != self.palette_stage:
            self.sprite_images = load_octopus_frames(self.pg, level_index)
            self.palette_stage = level_index

    def font(self, size: int, bold: bool = True):
        key = size, bold
        if key not in self.fonts:
            try:
                self.fonts[key] = self.pg.font.SysFont("consolas", size, bold=bold)
            except Exception:
                self.fonts[key] = self.pg.font.Font(None, size)
        return self.fonts[key]

    def text(self, dest, string: str, cx: float, y: float, *, size: int = 15,
             color=(255, 255, 255), center: bool = True, shadow: bool = True,
             alpha: int = 255):
        f = self.font(size)
        img = f.render(string, False, color)
        if alpha != 255:
            img.set_alpha(alpha)
        rect = img.get_rect()
        rect.topleft = (round(cx - rect.width / 2) if center else round(cx), round(y))
        if shadow:
            sh = f.render(string, False, (5, 7, 20))
            sh.set_alpha(alpha)
            dest.blit(sh, rect.move(1, 2))
        dest.blit(img, rect)
        return rect

    def make_floor(self, theme: str):
        """Pista frontal arcade: comienza EXACTAMENTE en la línea física del suelo.

        No sustituye ni modifica el fondo HD, simplemente le da a Dom un
        plano de apoyo inequívoco. La textura no incluye objetos figurativos.
        """
        pg = self.pg
        base, rim, glow = FLOOR_PALETTES[theme]
        height = HEIGHT - FLOOR_Y
        surf = pg.Surface((WIDTH, height), pg.SRCALPHA)
        surf.fill((*base, 245))
        # Canto de escenario: sombra, filo brillante y borde secundario.
        pg.draw.rect(surf, (7, 11, 25, 252), (0, 0, WIDTH, 2))
        pg.draw.line(surf, (*rim, 255), (0, 2), (WIDTH - 1, 2), 2)
        pg.draw.line(surf, (*glow, 179), (0, 4), (WIDTH - 1, 4))
        pg.draw.line(surf, (12, 14, 35, 180), (0, 7), (WIDTH - 1, 7))
        # Piezas de la pista de baja intensidad, sin nuevos decorados.
        for y in range(8, height):
            factor = (y - 7) / max(1, height - 7)
            col = tuple(max(0, int(c * (1 - .30 * factor))) for c in base)
            pg.draw.line(surf, (*col, 240), (0, y), (WIDTH - 1, y))
        for x in range(0, WIDTH + 1, 48):
            pg.draw.line(surf, (*glow, 74), (x, 9), (x - 9, height - 1))
            pg.draw.line(surf, (9, 12, 30, 128), (x + 2, 9), (x - 7, height - 1))
        pg.draw.line(surf, (*rim, 82), (0, height - 8), (WIDTH - 1, height - 8))
        for x in range(24, WIDTH, 48):
            pg.draw.line(surf, (*glow, 93), (x - 5, 15), (x + 5, 15))
        return surf

    def floor(self, dest, theme: str, tick: float):
        """Suelo estable de todas las fases; solo palpita una línea sutil."""
        dest.blit(self.floor_images[theme], (0, FLOOR_Y))
        # Breve reflejo de energía desplazándose por la arista frontal.
        phase = (tick * 42) % (WIDTH + 100) - 50
        x = round(phase)
        col = FLOOR_PALETTES[theme][2]
        self.pg.draw.line(dest, (*col, 155), (max(0, x - 10), FLOOR_Y + 3),
                          (min(WIDTH - 1, x + 10), FLOOR_Y + 3))

    def star_glints(self, dest, theme: str, tick: float):
        """Portales más presentes y estrellas animadas, solo sobre el fondo.

        Los dos portales laterales mantienen siluetas estables y un halo
        pulsante. Dos anillos en arcos y partículas orbitantes señalan que
        hay energía dimensional, sin tapar la zona central de la acción.
        Todos los trazos siguen siendo semitransparentes en la capa del HD.
        """
        pg = self.pg
        fx = self._fx_layer
        fx.fill((0, 0, 0, 0))
        _, _, accent, glow = THEMES[theme]
        idx = list(THEMES).index(theme)

        # Las estrellas palpitan, con cruces cortas cada cierto tiempo.
        for x, y, phase, speed, cross in self._star_field[theme]:
            light = .5 + .5 * math.sin(tick * speed * 2.0 + phase)
            if light < .30:
                continue
            alpha = round(38 + 161 * light ** 2)
            pg.draw.circle(fx, (*glow, alpha), (x, y), 1)
            if light > .91:
                pg.draw.circle(fx, (247, 252, 255, 66), (x, y), 2)
            if cross and light > .75:
                reach = 2 if light < .93 else 4
                pg.draw.line(fx, (*glow, round(alpha * .70)),
                             (x - reach, y), (x + reach, y))
                pg.draw.line(fx, (246, 250, 255, round(alpha * .77)),
                             (x, y - reach), (x, y + reach))

        # Tres estelas finas, desplazadas a distinta altura y velocidad.
        for i in range(3):
            travel = (tick * (23 + i * 7) + 171 * i) % (WIDTH + 290)
            if travel > WIDTH + 35:
                continue
            x = round(travel - 45)
            y = 51 + i * 38
            pg.draw.line(fx, (*glow, 90), (x - 17, y - 5), (x + 2, y))
            pg.draw.line(fx, (244, 249, 255, 54), (x - 9, y - 2), (x + 3, y + 1))
            pg.draw.circle(fx, (235, 248, 255, 166), (x + 2, y), 2)

        # Los dos portales no nacen fuera de pantalla: se aprecia un 80-90 %
        # de sus aros. La animación es lenta y nunca se convierten en objetos
        # que bloqueen o se confundan con las plataformas.
        for side in (-1, 1):
            cx = 31 if side < 0 else WIDTH - 31
            cy = 125 + idx * 5 + (6 if side > 0 else 0)
            pulse = .5 + .5 * math.sin(tick * 1.13 + idx * .8 + side)
            outer_r = 39 + 2 * math.sin(tick * .9 + side)
            main = pg.Rect(round(cx - outer_r), round(cy - outer_r * 1.27),
                           round(2 * outer_r), round(outer_r * 2.54))
            halo = _inflate_rect(main, 14, 18)
            inner = _inflate_rect(main, -10, -14)
            # Halo ancho tenue, con dos arcos casi completos para conservar
            # visible la forma del portal durante toda su rotación.
            pg.draw.arc(fx, (*accent, round(49 + 21 * pulse)), halo,
                        .18, math.tau - .18, 7)
            pg.draw.arc(fx, (*glow, round(63 + 24 * pulse)), main,
                        .10, math.tau - .15, 3)
            pg.draw.arc(fx, (244, 252, 255, round(91 + 39 * pulse)), inner,
                        .28, math.tau - .40, 2)
            # Reflejos más intensos que avanzan por los anillos.
            sweep = (tick * .57 + idx * .33 + (math.pi if side > 0 else 0)) % math.tau
            pg.draw.arc(fx, (*accent, 180), main, sweep, sweep + 1.14, 4)
            pg.draw.arc(fx, (*glow, 202), inner,
                        sweep + math.pi * .78, sweep + math.pi * .78 + .92, 3)
            # Chispas orbitantes discretas: cuatro puntos, sin tapar enemigos.
            for k in range(4):
                phase = tick * (.48 if side < 0 else -.42) + k * math.tau / 4 + idx
                x = round(cx + math.cos(phase) * (outer_r - 3))
                y = round(cy + math.sin(phase) * (outer_r * 1.27 - 4))
                if 2 <= x < WIDTH - 2 and HUD_HEIGHT + 4 < y < FLOOR_Y - 9:
                    pg.draw.circle(fx, (*glow, 147 + k * 12), (x, y), 2)
                    pg.draw.circle(fx, (252, 253, 255, 108), (x, y), 1)

        # Un tercer eco lejano, pequeño y traslúcido, distinto en cada mundo.
        # Se mantiene en la zona superior, lejos del jugador y del HUD.
        remote_x = 144 if idx % 2 == 0 else WIDTH - 144
        remote_y = 77 + idx * 3
        ripple = 15 + math.sin(tick * .82 + idx) * 1.6
        small = pg.Rect(round(remote_x - ripple), round(remote_y - ripple * 1.15),
                        round(ripple * 2), round(ripple * 2.3))
        pg.draw.arc(fx, (*accent, 80), _inflate_rect(small, 9, 9),
                    .22, math.tau - .30, 3)
        pg.draw.arc(fx, (*glow, 165), small,
                    .38 + tick * .3 % math.tau, .38 + tick * .3 % math.tau + 2.2, 2)
        pg.draw.circle(fx, (*glow, 70), (remote_x, remote_y), 4)

        dest.blit(fx, (0, 0))

    def platforms(self, dest, platforms, theme):
        """Plataformas arcade muy visibles sobre los cinco fondos HD.

        La arista blanca empieza justo en p.y, que es la superficie física de
        rebote: no se modifican plataformas ni colisiones, solo el dibujo.
        Cuerpo oscuro + doble franja luminosa + remates sólidos evitan que se
        confundan con las estructuras representadas en las ilustraciones.
        """
        pg = self.pg
        _, rim, glow = FLOOR_PALETTES[theme]
        ink = (5, 9, 25)
        body = (21, 28, 56)
        body_light = (47, 57, 87)
        light = (246, 249, 253)
        for p in platforms:
            x, y = round(p.x1), round(p.y)
            w = max(8, round(p.x2 - p.x1))
            right = x + w - 1
            # Contorno negro amplio y grosor real de 14 px.
            pg.draw.rect(dest, ink, (x - 2, y - 1, w + 4, 16), border_radius=3)
            pg.draw.rect(dest, body, (x, y + 2, w, 10))
            pg.draw.rect(dest, body_light, (x + 4, y + 5, max(1, w - 8), 4))
            # Superficie de colisión: blanca en el centro y neón por debajo.
            pg.draw.line(dest, light, (x + 2, y), (right - 2, y), 2)
            pg.draw.line(dest, rim, (x + 2, y + 2), (right - 2, y + 2), 2)
            pg.draw.line(dest, glow, (x + 5, y + 4), (right - 5, y + 4), 1)
            # Segundo canto que define la plataforma incluso en un fondo claro.
            pg.draw.line(dest, rim, (x + 3, y + 11), (right - 3, y + 11), 2)
            pg.draw.line(dest, ink, (x + 3, y + 13), (right - 3, y + 13), 1)
            # Bordes gruesos y marcas de ensamblaje discretas, no decorados.
            pg.draw.rect(dest, rim, (x, y + 2, 3, 10))
            pg.draw.rect(dest, rim, (right - 2, y + 2, 3, 10))
            pg.draw.line(dest, light, (x + 1, y + 4), (x + 1, y + 7))
            pg.draw.line(dest, light, (right - 1, y + 4), (right - 1, y + 7))
            for k in range(x + 13, right - 8, 20):
                pg.draw.rect(dest, ink, (k, y + 6, 3, 3))
                pg.draw.rect(dest, glow, (k + 1, y + 6, 2, 2))

    def make_octopus(self, size: int, frame: int):
        pg = self.pg
        r = SIZE_RADIUS[size]
        box = r * 2 + 12
        s = pg.Surface((box, box), pg.SRCALPHA)
        cx = cy = r + 6
        palette = {
            -1: ((235, 79, 161), (132, 37, 134), (255, 186, 153)),
            0: ((79, 226, 216), (28, 112, 158), (173, 253, 226)),
            1: ((181, 135, 250), (89, 75, 175), (240, 207, 255)),
            2: ((252, 177, 90), (209, 92, 105), (255, 231, 146)),
            3: ((251, 126, 162), (164, 63, 127), (255, 206, 215)),
        }
        col, dark, light = palette[size]
        leg_rad = max(2, round(r * .12))
        for i in range(8):
            px = cx + (i - 3.5) * (r * .205)
            shift = (1 if (i + frame) % 2 else -1) * (3 if size <= 1 else 2)
            end = (round(px + (i - 3.5) * r * .08 + shift), round(cy + r * .86))
            origin = (round(px), round(cy + r * .24))
            pg.draw.line(s, dark, origin, end, max(2, round(r * .26)))
            pg.draw.line(s, col, origin, end, leg_rad)
            pg.draw.circle(s, col, end, max(1, leg_rad))
        body_rect = pg.Rect(round(cx - r * .87), round(cy - r * .88), round(1.74 * r), round(1.65 * r))
        pg.draw.ellipse(s, dark, body_rect.inflate(3, 3))
        pg.draw.ellipse(s, col, body_rect)
        shine = pg.Rect(round(cx - r * .65), round(cy - r * .72), round(.88 * r), round(.61 * r))
        pg.draw.ellipse(s, light, shine)
        pg.draw.ellipse(s, col, (round(cx - r * .46), round(cy - r * .56), round(r * 1.14), round(.65 * r)))
        eye_y = round(cy - r * .20)
        eye_dx = round(r * .31)
        er = max(2, round(r * .22))
        for ex in (cx - eye_dx, cx + eye_dx):
            pg.draw.ellipse(s, (250, 249, 249), (round(ex - er), eye_y - er, 2 * er, 2 * er + 1))
            pg.draw.rect(s, (13, 23, 51), (round(ex - 1), eye_y - 1, max(2, r // 7), max(2, r // 5)))
        if size == -1:
            pg.draw.line(s, (255, 215, 154), (cx - 7, eye_y - 10), (cx - 2, eye_y - 7), 2)
            pg.draw.line(s, (255, 215, 154), (cx + 2, eye_y - 7), (cx + 7, eye_y - 10), 2)
            pg.draw.arc(s, (52, 8, 61), (cx - 9, cy + 1, 18, 12), 0, math.pi, 2)
            for i in range(3):
                pg.draw.rect(s, (255, 198, 101), (round(cx - 12 + i * 12), round(cy - r * .75), 3, 3))
        elif r >= 13:
            pg.draw.line(s, dark, (cx - 3, cy + 4), (cx + 3, cy + 4), 2)
        else:
            pg.draw.line(s, dark, (cx - 2, cy + 3), (cx + 2, cy + 3))
        return s

    def octopus(self, dest, obj, t):
        pg = self.pg
        frame = int(t * 10 + obj.x * .018) % 4
        sprite = self.sprite_images.get((obj.variant, obj.size, frame),
                                        self.octopus_images[(obj.size, frame)])
        if obj.variant == "primordial":
            # Silueta amenazadora, aura roja y marcas de vida cerca del cuerpo.
            rad = obj.radius + 4 + round(2 * math.sin(t * 4))
            pg.draw.circle(dest, (250, 69, 113), (round(obj.x), round(obj.y)), rad, 2)
        dest.blit(sprite, (round(obj.x - sprite.get_width() // 2), round(obj.y - sprite.get_height() // 2)))

    def make_dom(self, frame):
        pg = self.pg
        s = pg.Surface((32, 38), pg.SRCALPHA)
        bob = frame % 2
        # Sombrero de copa + rostro + nariz + bigote.
        pg.draw.rect(s, (11, 17, 38), (9, 2 + bob, 14, 14))
        pg.draw.rect(s, (37, 25, 60), (10, 3 + bob, 12, 7))
        pg.draw.rect(s, (255, 90, 145), (10, 11 + bob, 12, 3))
        pg.draw.rect(s, (12, 16, 36), (5, 14 + bob, 23, 4))
        pg.draw.rect(s, (244, 188, 126), (11, 17 + bob, 11, 8))
        # Opcion DIBUJOS: dos ojos blancos grandes con pupilas negras.
        # Permanecen legibles al doble de escala y en los cuatro fotogramas.
        pg.draw.rect(s, (15, 17, 37), (11, 18 + bob, 5, 4))
        pg.draw.rect(s, (15, 17, 37), (17, 18 + bob, 5, 4))
        pg.draw.rect(s, (250, 252, 255), (12, 18 + bob, 4, 3))
        pg.draw.rect(s, (250, 252, 255), (18, 18 + bob, 4, 3))
        pg.draw.rect(s, (15, 17, 37), (14, 19 + bob, 2, 2))
        pg.draw.rect(s, (15, 17, 37), (19, 19 + bob, 2, 2))
        pg.draw.rect(s, (27, 22, 42), (13, 23 + bob, 8, 1))
        # Casaca domador, faldones, botones y guantes.
        pg.draw.polygon(s, (97, 35, 100), [(9, 24), (22, 24), (25, 34), (6, 34)])
        pg.draw.rect(s, (204, 62, 103), (10, 25, 12, 9))
        pg.draw.line(s, (246, 195, 87), (11, 25), (12, 33), 2)
        pg.draw.line(s, (246, 195, 87), (21, 25), (20, 33), 2)
        pg.draw.circle(s, (255, 225, 143), (16, 28), 1)
        pg.draw.circle(s, (255, 225, 143), (16, 32), 1)
        pg.draw.line(s, (204, 62, 103), (8, 26), (4, 29), 3)
        pg.draw.line(s, (204, 62, 103), (24, 26), (27, 24), 3)
        pg.draw.rect(s, (244, 188, 126), (26, 22, 4, 4))
        pg.draw.rect(s, (243, 220, 121), (28, 18, 2, 5))
        pg.draw.rect(s, (26, 25, 50), (10, 33, 5, 5))
        pg.draw.rect(s, (26, 25, 50), (19, 33, 5, 5))
        if frame >= 2:
            pg.draw.rect(s, (14, 18, 42), (8, 35, 7, 2))
            pg.draw.rect(s, (14, 18, 42), (20, 34, 7, 3))
        return s

    def make_oli(self, frame):
        """Oli la Trapecista: sprite original 32x38, cuatro poses acrobáticas.

        Silueta de circo, coleta en movimiento, antifaz violeta, ojos de
        dibujos animados, leotardo turquesa y botas fucsias. No es Dom recoloreado.
        """
        pg = self.pg
        s = pg.Surface((32, 38), pg.SRCALPHA)
        bob = 1 if frame % 2 else 0
        ink = (22, 16, 45)
        hair = (70, 32, 94)
        violet = (169, 77, 208)
        cyan = (64, 226, 218)
        pink = (239, 96, 182)
        skin = (243, 181, 133)
        # Coleta alta y cabello asimétrico; cola oscila según el paso.
        pg.draw.rect(s, ink, (5, 6 + bob, 9, 14))
        pg.draw.polygon(s, hair, [(10, 7 + bob), (5, 8 + bob),
                                  (2 if frame < 2 else 6, 16 + bob), (9, 14 + bob)])
        pg.draw.rect(s, ink, (10, 4 + bob, 14, 17))
        pg.draw.rect(s, hair, (11, 5 + bob, 12, 10))
        pg.draw.rect(s, violet, (12, 7 + bob, 10, 3))
        pg.draw.rect(s, skin, (11, 15 + bob, 12, 10))
        pg.draw.rect(s, ink, (11, 17 + bob, 12, 5))
        for x in (12, 18):
            pg.draw.rect(s, (249, 253, 255), (x, 17 + bob, 4, 3))
            pg.draw.rect(s, ink, (x + 2, 18 + bob, 2, 2))
        pg.draw.rect(s, pink, (16, 22 + bob, 4, 1))
        # Pecho y corsé de trapecista: patrón distinto a la casaca de Dom.
        pg.draw.polygon(s, ink, [(9, 24), (23, 24), (26, 33), (6, 33)])
        pg.draw.polygon(s, cyan, [(10, 24), (22, 24), (23, 32), (9, 32)])
        pg.draw.line(s, violet, (10, 26), (22, 30), 2)
        pg.draw.line(s, violet, (22, 26), (10, 30), 2)
        pg.draw.rect(s, pink, (11, 31, 10, 2))
        # Brazos acrobáticos, un guante elevado para lanzar látigo azul.
        pg.draw.line(s, skin, (10, 25), (5, 19 + (frame % 2) * 3), 3)
        pg.draw.line(s, skin, (22, 25), (27, 21 - (frame % 2) * 2), 3)
        pg.draw.rect(s, violet, (3, 17 + (frame % 2) * 3, 4, 4))
        pg.draw.rect(s, violet, (26, 18 - (frame % 2) * 2, 4, 4))
        pg.draw.line(s, cyan, (27, 16), (30, 11), 2)
        # Piernas y botas de estrella, con animación caminando.
        pg.draw.line(s, skin, (12, 32), (11 - (frame // 2), 35), 3)
        pg.draw.line(s, skin, (20, 32), (21 + (frame // 2), 35), 3)
        pg.draw.rect(s, ink, (8 - (frame // 2), 34, 8, 4))
        pg.draw.rect(s, ink, (18 + (frame // 2), 34, 8, 4))
        pg.draw.rect(s, pink, (9 - (frame // 2), 34, 6, 3))
        pg.draw.rect(s, pink, (19 + (frame // 2), 34, 6, 3))
        return s

    def oli(self, dest, player_x, frame, invulnerable, t, shield):
        if invulnerable > 0 and int(t * 11) % 3 == 0:
            return
        s = self.oli_images[frame]
        x, y = round(player_x) - 16, FLOOR_Y - 37
        if shield > 0:
            self.pg.draw.ellipse(dest, (97, 255, 213), (x - 3, y - 6, 38, 48), 2)
            self.pg.draw.ellipse(dest, (30, 105, 117), (x - 5, y - 7, 42, 50), 1)
        dest.blit(s, (x, y))

    def dom(self, dest, player_x, frame, invulnerable, t, shield):
        if invulnerable > 0 and int(t * 11) % 3 == 0:
            return
        s = self.hero_images[frame]
        x, y = round(player_x) - 16, FLOOR_Y - 37
        if shield > 0:
            self.pg.draw.ellipse(dest, (99, 225, 247), (x - 3, y - 6, 38, 48), 2)
            self.pg.draw.ellipse(dest, (23, 72, 106), (x - 5, y - 7, 42, 50), 1)
        dest.blit(s, (x, y))

    def laser(self, dest, beam, tick, oli=False):
        pg = self.pg
        x, top = round(beam.x), round(beam.top)
        base = round(beam.bottom)
        pg.draw.line(dest, (36, 80, 134), (x - 2, top), (x - 2, base), 5)
        pg.draw.line(dest, (119, 255, 196) if oli else (81, 233, 255), (x, top), (x, base), 3)
        pg.draw.line(dest, (229, 255, 255) if oli else (255, 251, 212), (x, top), (x, base), 1)
        pg.draw.polygon(dest, (171, 126, 255) if oli else (255, 112, 194),
                        [(x - 4, top + 5), (x, top - 5), (x + 4, top + 5)])
        for iy in range(top + 12, base, 17):
            jitter = 1 if int(tick * 26 + iy) % 2 else -1
            pg.draw.line(dest, (165, 242, 255), (x, iy), (x + jitter * 4, iy + 3))

    def smiley(self, dest, x, y, radius=6):
        pg = self.pg
        cx, cy = round(x), round(y)
        # Smiley retro legible en HUD: amarillo relleno, contorno oscuro,
        # ojos negros y sonrisa gruesa. Debe leerse incluso a 1x.
        pg.draw.circle(dest, (18, 21, 34), (cx, cy), radius + 1)
        pg.draw.circle(dest, (251, 216, 81), (cx, cy), radius)
        if radius >= 6:
            pg.draw.circle(dest, (255, 239, 151), (cx - 2, cy - 2), max(1, radius // 3))
        eye_w = 2 if radius >= 6 else 1
        eye_h = 2 if radius >= 6 else 1
        pg.draw.rect(dest, (18, 21, 34), (cx - 3, cy - 2, eye_w, eye_h))
        pg.draw.rect(dest, (18, 21, 34), (cx + 2, cy - 2, eye_w, eye_h))
        # Sonrisa en píxel-art, más nítida que un arco fino.
        mouth = [(cx - 4, cy + 1), (cx - 3, cy + 2), (cx - 2, cy + 3),
                 (cx - 1, cy + 3), (cx, cy + 4), (cx + 1, cy + 3),
                 (cx + 2, cy + 3), (cx + 3, cy + 2), (cx + 4, cy + 1)]
        for i in range(len(mouth) - 1):
            pg.draw.line(dest, (18, 21, 34), mouth[i], mouth[i + 1])

    def dom_menu_selector(self, dest, x, y, frame=0):
        pg = self.pg
        # Cabeza de Dom animada para menús: 16x16 aprox, con pequeño bote/parpadeo.
        bob = 1 if frame % 2 else 0
        wink = frame % 4 == 2
        # ala del sombrero
        pg.draw.rect(dest, (12, 16, 36), (x + 1, y + 6 + bob, 16, 3))
        # copa
        pg.draw.rect(dest, (11, 17, 38), (x + 4, y + 0 + bob, 10, 7))
        pg.draw.rect(dest, (38, 27, 67), (x + 5, y + 1 + bob, 8, 3))
        pg.draw.rect(dest, (255, 90, 145), (x + 5, y + 5 + bob, 8, 2))
        # cara
        pg.draw.rect(dest, (18, 21, 34), (x + 3, y + 9 + bob, 11, 8))
        pg.draw.rect(dest, (244, 188, 126), (x + 4, y + 9 + bob, 9, 7))
        # ojos tipo “dibujos”
        if wink:
            pg.draw.rect(dest, (15, 17, 37), (x + 5, y + 11 + bob, 3, 1))
            pg.draw.rect(dest, (250, 252, 255), (x + 9, y + 10 + bob, 3, 2))
            pg.draw.rect(dest, (15, 17, 37), (x + 10, y + 10 + bob, 1, 1))
        else:
            pg.draw.rect(dest, (250, 252, 255), (x + 5, y + 10 + bob, 3, 2))
            pg.draw.rect(dest, (250, 252, 255), (x + 9, y + 10 + bob, 3, 2))
            pg.draw.rect(dest, (15, 17, 37), (x + 6, y + 10 + bob, 1, 1))
            pg.draw.rect(dest, (15, 17, 37), (x + 10, y + 10 + bob, 1, 1))
        pg.draw.rect(dest, (225, 132, 108), (x + 8, y + 11 + bob, 1, 2))
        # bigote
        pg.draw.rect(dest, (27, 22, 42), (x + 5, y + 14 + bob, 7, 1))
        pg.draw.rect(dest, (27, 22, 42), (x + 4, y + 13 + bob, 2, 1))
        pg.draw.rect(dest, (27, 22, 42), (x + 11, y + 13 + bob, 2, 1))

    def pulpo_menu_selector(self, dest, x, y, t):
        """Pulpo sonriente auténtico, animado y ligeramente saltarín.

        Reutiliza los PNG y fotogramas del juego. Se mueve únicamente el
        selector resaltado; nunca se rasteriza el sprite cada fotograma.
        """
        frame = int(t * 9) % 4
        sprite = self.sprite_images[("smile", 3, frame)]
        # Rebote periódico de 4 px, con squash/stretch en el aterrizaje.
        bounce = max(0.0, math.sin(t * 8.0)) * 4.0
        dest.blit(sprite, (round(x - sprite.get_width() / 2),
                           round(y - sprite.get_height() / 2 - bounce)))

    def vignette(self, dest):
        pg = self.pg
        pg.draw.rect(dest, (17, 10, 30), (0, 0, WIDTH, HEIGHT), 3)
        for x in range(0, WIDTH, 5):
            pg.draw.rect(dest, (11, 14, 29), (x, HEIGHT - 2, 3, 2))
