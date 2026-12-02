"""Pruebas de combate de jefe y sprites del 1.1, sin entorno gráfico."""
import importlib
from pathlib import Path
import random
import sys
import types
import unittest
from unittest.mock import patch
from PIL import Image

from circo.boss import (BOSS_ENRAGED_COOLDOWN, BOSS_NORMAL_COOLDOWN,
                        BOSS_MAX_HP, BOSS_WARNING, BossBall, aimed_burst)
from circo.config import FLOOR_Y
from circo.physics import Octopus, split_octopus
from circo.levels import LEVELS, validate_levels
from circo.stage_colors import color_for


class PrimordialLogic(unittest.TestCase):
    def test_boss_and_specters_only_in_later_levels(self):
        validate_levels()
        self.assertEqual(len(LEVELS), 25)
        bosses = [(i, o) for i, lev in enumerate(LEVELS)
                  for o in lev.enemies if o.variant == 'primordial']
        self.assertEqual(len(bosses), 1)
        self.assertEqual(bosses[0][0], 24)
        self.assertEqual(bosses[0][1].hp, BOSS_MAX_HP)
        self.assertGreaterEqual(sum(o.variant == 'espectro' for lev in LEVELS
                                    for o in lev.enemies), 7)

    def test_two_then_three_projectiles_with_bounded_speed(self):
        normal = aimed_burst(90, 135, (240,), False)
        rage = aimed_burst(90, 135, (240, 280), True)
        self.assertEqual(len(normal), 2)
        self.assertEqual(len(rage), 3)
        self.assertTrue(all(b.vy >= 40 and b.radius >= 5 for b in normal + rage))
        self.assertTrue(all(b.vx > 0 for b in normal + rage))

    def test_shots_do_not_homing_and_expire_outside_play(self):
        ball = aimed_burst(160, 122, (240,), False)[0]
        old_v = ball.vx, ball.vy
        ball.step(.2)
        self.assertEqual(old_v, (ball.vx, ball.vy))
        ball.y = FLOOR_Y + 20
        self.assertFalse(ball.alive)

    def test_projectiles_stop_after_four_seconds(self):
        b = BossBall(150, 100, 1, 1, life=.1)
        b.step(.15)
        self.assertFalse(b.alive)

    def test_specter_splits_into_specters_and_bandana_into_smile(self):
        specter = Octopus(200, 125, 70, -100, 1, variant='espectro')
        self.assertTrue(all(o.variant == 'espectro' for o in split_octopus(specter)))
        bandana = Octopus(200, 125, 70, -100, 1, variant='bandana')
        self.assertTrue(all(o.variant == 'smile' for o in split_octopus(bandana)))

    def test_official_sprites_have_alpha_and_are_not_placeholder(self):
        root = Path(__file__).parent.parent / 'assets/sprites'
        for file in ('pulpo_espectro.png', 'pulpo_primordial.png'):
            with Image.open(root / file) as png:
                self.assertEqual(png.mode, 'RGBA')
                self.assertGreater(png.getchannel('A').getbbox()[2], 100)
                self.assertEqual(png.getpixel((0, 0))[3], 0)
        self.assertNotEqual(color_for(24, 'primordial'), color_for(24, 'bandana'))


class BossIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg = types.ModuleType('pygame')
        pg.error = Exception
        pg.Rect = lambda *args: args
        with patch.dict(sys.modules, {'pygame': pg}):
            cls.mod = importlib.import_module('circo.game')

    def game(self, coop=False):
        g = self.mod.Game.__new__(self.mod.Game)
        g.level_idx = 24
        g.coop_mode = coop
        g.player_x = 240
        g.players = ([self.mod.CoopPlayer(1, 'DOM', 130),
                      self.mod.CoopPlayer(2, 'OLI', 320)] if coop else [])
        g.boss_balls = []
        g.boss_attack_clock = 0.001
        g.enemies = [Octopus(82, 98, 80, -110, -1, hp=9, variant='primordial')]
        g.audio = types.SimpleNamespace(play=lambda *args: None)
        g.t = 0
        g.state = 'PLAY'
        g.rng = random.Random(12)
        g.particles = []
        g.float_texts = []
        g.score = 0
        g.high_score = 0
        g.last_hit_t = -30
        g.combo = 0
        g.shake = 0
        return g

    def test_boss_issues_two_balls_then_three_after_rage(self):
        g = self.game()
        g.update_boss(.02)
        self.assertEqual(len(g.boss_balls), 2)
        self.assertAlmostEqual(g.boss_attack_clock, BOSS_NORMAL_COOLDOWN)
        g.boss_balls.clear()
        g.enemies[0].hp = 4
        g.boss_attack_clock = .01
        g.update_boss(.02)
        self.assertEqual(len(g.boss_balls), 3)
        self.assertAlmostEqual(g.boss_attack_clock, BOSS_ENRAGED_COOLDOWN)
        self.assertLessEqual(max(ball.y for ball in g.boss_balls), FLOOR_Y - 70 + 5)

    def test_rage_bounces_seek_nearest_player_and_are_capped(self):
        g = self.game(coop=True)
        boss = g.enemies[0]
        boss.hp = 4
        g.boss_attack_clock = 2
        g.update_boss(.01, bounced=True)
        self.assertGreater(boss.vx, 0)
        self.assertEqual(abs(boss.vx), 149)

    def test_only_oli_is_hurt_by_ball(self):
        g = self.game(coop=True)
        g.boss_balls = [BossBall(320, FLOOR_Y - 12, 0, 0)]
        harmed = []
        g.explode_player = lambda p: harmed.append(p.slot)
        g.hit_by_boss_balls()
        self.assertEqual(harmed, [2])
        self.assertFalse(g.boss_balls)

    def test_shield_absorbs_ball(self):
        g = self.game(coop=True)
        g.players[1].shield_timer = 5
        g.boss_balls = [BossBall(320, FLOOR_Y - 12, 0, 0)]
        harmed = []
        g.explode_player = lambda p: harmed.append(p.slot)
        g.hit_by_boss_balls()
        self.assertFalse(harmed)
        self.assertEqual(len(g.boss_balls), 0)

    def test_boss_final_hit_does_not_split_and_clears_shots(self):
        g = self.game()
        g.enemies[0].hp = 1
        boss = g.enemies[0]
        g.boss_balls = [BossBall(150, 150, 5, 5)]
        g.hit_enemy(boss)
        self.assertEqual(g.enemies, [])
        self.assertFalse(g.boss_balls)
        self.assertGreater(g.score, 3000)
        self.assertTrue(any('PRIMORDIAL' in f.caption for f in g.float_texts))


if __name__ == '__main__':
    unittest.main()
