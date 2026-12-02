"""Patrones del Pulpo Primordial: lógica pura, independiente de Pygame."""
from __future__ import annotations
from dataclasses import dataclass
import math
from .config import FLOOR_Y, HUD_HEIGHT, WIDTH

# Disparos suficientemente lentos y telegrafiados para esquivarse.
BOSS_INITIAL_COOLDOWN = 3.0
BOSS_WARNING = 0.68
BOSS_NORMAL_COOLDOWN = 3.1
BOSS_ENRAGED_COOLDOWN = 2.15
BOSS_MAX_BALLS = 12
BOSS_MAX_HP = 9

@dataclass(slots=True)
class BossBall:
    x: float
    y: float
    vx: float
    vy: float
    radius: int = 6
    life: float = 4.5

    def step(self, dt: float):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    @property
    def alive(self):
        return (self.life > 0 and -10 <= self.x <= WIDTH + 10
                and HUD_HEIGHT - 10 <= self.y <= FLOOR_Y + 12)


def aimed_burst(x: float, y: float, targets: tuple[float, ...], enraged: bool) -> list[BossBall]:
    """Abanico de 2/3 esferas de energía con dirección al suelo y apertura fija.

    La telemetría apunta a la posición del jugador *al disparar*, no lo sigue
    durante el vuelo. Por ello, moverse después del aviso sirve para esquivar.
    """
    if not targets:
        targets = (WIDTH / 2,)
    target = sum(targets) / len(targets)
    dx = target - x
    dy = max(25.0, FLOOR_Y - 15 - y)
    angle = math.atan2(dy, dx)
    speed = 121.0 if enraged else 107.0
    offsets = (-0.33, 0.0, 0.33) if enraged else (-0.21, 0.21)
    balls = []
    for offset in offsets:
        a = angle + offset
        vy = max(40.0, math.sin(a) * speed)
        balls.append(BossBall(x, y, math.cos(a) * speed, vy,
                              radius=6 if enraged else 5))
    return balls
