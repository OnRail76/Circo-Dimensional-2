"""Pruebas offline del cooperativo real con dos control pads SDL."""
import importlib
import random
import sys
import types
import unittest
from unittest.mock import patch
from circo.config import DOUBLE_WHIP_DURATION, HIT_INVULN_SECS


class FakePad:
    def __init__(self, identity, axis=0, hat=0, fire=False):
        self.identity = identity
        self.axis = axis
        self.hat = hat
        self.fire = fire
    def init(self): pass
    def get_instance_id(self): return self.identity
    def get_name(self): return f'Gamepad {self.identity}'
    def get_numaxes(self): return 1
    def get_axis(self, n): return self.axis
    def get_numhats(self): return 1
    def get_hat(self, n): return (self.hat, 0)
    def get_numbuttons(self): return 3
    def get_button(self, n): return self.fire if n == 0 else False


class FakeArt:
    class Img:
        def subsurface(self, rect): return self
        def copy(self): return self
    hero_images = {0: Img()}
    oli_images = {0: Img()}
    def set_level_palette(self, level_index): pass


class CoopTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg = types.ModuleType('pygame')
        pg.error = Exception
        pg.Rect = lambda *args: args
        with patch.dict(sys.modules, {'pygame': pg}):
            cls.mod = importlib.import_module('circo.game')
        cls.pg = cls.mod.pg
        cls.oldpg = cls.mod.pg
        cls.mod.pg = pg

    @classmethod
    def tearDownClass(cls):
        cls.mod.pg = cls.oldpg

    def game(self):
        g = self.mod.Game.__new__(self.mod.Game)
        g.coop_mode = True
        g.players = [self.mod.CoopPlayer(1, 'DOM', 130.0),
                     self.mod.CoopPlayer(2, 'OLI', 320.0)]
        g.state = 'PLAY'
        g.state_age = 0.0
        g.level_idx = 0
        g.t = 0.0
        g.timer = 120.0
        g.rng = random.Random(31)
        g.shake = 0.0
        g.audio = types.SimpleNamespace(play=lambda _: None, sync_music=lambda *args: None,
                                        sounds={'dom_boom': True})
        g.art = FakeArt()
        g.beams = []
        g.enemies = []
        g.pickups = []
        g.float_texts = []
        g.particles = []
        g.death_fragments = []
        g.pad_slots = [FakePad(10), FakePad(20)]
        g.joystick = g.pad_slots[0]
        g.high_score = 0
        g.score = 0
        g.combo = 0
        g.last_hit_t = -100
        g.world_bonus_life = False
        g.pause_resume_state = 'PLAY'
        g.pause_selected = 0
        g.coop_notice = ''
        g.coop_notice_until = 0
        g.pickup_kills_since_drop = 0
        g.pickups_spawned_this_stage = 0
        g.shield_timer = 0
        g.multishot_timer = 0
        g.invulnerable = 0
        return g

    def test_two_pads_have_independent_direction_fire(self):
        g = self.game()
        g.pad_slots[0].axis = -0.75
        g.pad_slots[1].axis = 0.8
        g.pad_slots[1].fire = True
        self.assertEqual(g.pad_control(1), (-1, False))
        self.assertEqual(g.pad_control(2), (1, True))
        g.pad_slots[1].hat = -1
        self.assertEqual(g.pad_control(2), (-1, True))
        g.pad_slots[0] = None
        self.assertEqual(g.pad_control(1), (0, False))
        self.assertEqual(g.pad_control(2), (-1, True))

    def test_hotplug_retains_surviving_players_slot(self):
        g = self.game()
        g.coop_mode = False
        pads = [FakePad(10), FakePad(20)]
        self.pg.joystick = types.SimpleNamespace(init=lambda: None,
           get_count=lambda: len(pads), Joystick=lambda index: pads[index])
        g.refresh_joystick()
        self.assertEqual([p.identity for p in g.pad_slots], [10, 20])
        pads[:] = [FakePad(20)]
        g.refresh_joystick()
        self.assertEqual([p.identity if p else None for p in g.pad_slots], [None, 20])
        pads[:] = [FakePad(20), FakePad(30)]
        g.refresh_joystick()
        self.assertEqual([p.identity for p in g.pad_slots], [30, 20])

    def test_disconnect_auto_pauses_and_reconnect_does_not_swap(self):
        g = self.game()
        pads = [FakePad(10), FakePad(20)]
        self.pg.joystick = types.SimpleNamespace(init=lambda: None,
           get_count=lambda: len(pads), Joystick=lambda index: pads[index])
        pads[:] = [FakePad(10)]
        g.refresh_joystick()
        self.assertEqual(g.state, 'PAUSE')
        self.assertEqual(g.pause_resume_state, 'PLAY')
        self.assertFalse(g.two_pads_connected())
        pads.append(FakePad(20))
        g.refresh_joystick()
        self.assertTrue(g.two_pads_connected())
        self.assertEqual(g.state, 'PAUSE')  # hay que pulsar continuar

    def test_olI_cannot_steal_dom_shots_and_double_is_individual(self):
        g = self.game()
        dom, oli = g.players
        g.fire_player(dom)
        g.fire_player(oli)
        self.assertEqual([b.owner for b in g.beams], [1, 2])
        self.assertEqual([b.x for b in g.beams], [dom.x + 12, oli.x + 12])
        dom.cooldown = oli.cooldown = 0
        g.beams = []
        oli.multishot_timer = DOUBLE_WHIP_DURATION
        g.fire_player(oli)
        g.fire_player(dom)
        self.assertEqual([b.owner for b in g.beams], [2, 2, 1])
        self.assertEqual(dom.multishot_timer, 0)

    def test_bonus_and_life_independent(self):
        g = self.game()
        dom, oli = g.players
        gift = self.mod.Pickup(320, 244, 'DOUBLE')
        g.pickups = [gift]
        g.collect_pickup(gift, oli)
        self.assertEqual(oli.multishot_timer, 10.0)
        self.assertEqual(dom.multishot_timer, 0)
        oli.lives = 2
        gift = self.mod.Pickup(320, 244, 'LIFE')
        g.pickups = [gift]
        g.collect_pickup(gift, oli)
        self.assertEqual(oli.lives, 3)
        self.assertEqual(dom.lives, 3)
        g.clear_temporary_powerups()
        self.assertEqual(oli.multishot_timer, 0)

    def test_death_only_affects_oli_and_respawn_invulnerable(self):
        g = self.game()
        dom, oli = g.players
        g.explode_player(oli)
        self.assertEqual(oli.lives, 2)
        self.assertEqual(dom.lives, 3)
        self.assertFalse(oli.active)
        self.assertTrue(dom.active)
        self.assertTrue(g.death_fragments)
        self.assertTrue(g.particles)
        # Situamos un pulpo lejos de ambos para evitar completar la fase.
        from circo.physics import Octopus
        g.enemies = [Octopus(40, 90, 50, -80, 2, grace=1.0)]
        g.pad_slots[0] = FakePad(10)
        g.pad_slots[1] = FakePad(20)
        g.update_play_coop(1.2)
        self.assertTrue(oli.active)
        self.assertEqual(oli.invulnerable, HIT_INVULN_SECS)
        self.assertEqual(dom.lives, 3)

    def test_coop_needs_two_pads_before_start(self):
        g = self.game()
        g.coop_mode = False
        g.state = 'TITLE'
        g.pad_slots[1] = None
        g.new_game(mode=2)
        self.assertEqual(g.state, 'TITLE')
        self.assertIn('MANDOS ASIGNADOS', g.coop_notice)

    def test_world_bonus_never_revives_eliminated_dom(self):
        g = self.game()
        g.level_idx = 4  # última fase del primer mundo
        g.enemies = []
        dom, oli = g.players
        dom.lives, oli.lives = 0, 2
        dom.death_timer = 0
        g.update_play_coop(.05)
        self.assertEqual(g.state, 'CLEAR')
        self.assertEqual((dom.lives, oli.lives), (0, 3))
        self.assertFalse(dom.active)
        self.assertEqual(g.world_bonus_recipients, ('OLI',))
        self.assertTrue(g.world_bonus_life)
        # Al empezar la siguiente fase tampoco reaparece Dom por accidente.
        g.level_idx = 5
        g.start_level()
        self.assertEqual(dom.lives, 0)
        self.assertFalse(dom.active)
        self.assertTrue(oli.active)

    def test_world_bonus_never_revives_eliminated_oli(self):
        g = self.game()
        g.level_idx = 9  # última fase del segundo mundo
        g.enemies = []
        dom, oli = g.players
        dom.lives, oli.lives = 2, 0
        oli.death_timer = 0
        g.update_play_coop(.05)
        self.assertEqual((dom.lives, oli.lives), (3, 0))
        self.assertFalse(oli.active)
        self.assertEqual(g.world_bonus_recipients, ('DOM',))

    def test_world_bonus_respects_maximum_and_only_lists_recipients(self):
        g = self.game()
        g.level_idx = 14
        g.enemies = []
        dom, oli = g.players
        dom.lives, oli.lives = 5, 1
        g.update_play_coop(.05)
        self.assertEqual((dom.lives, oli.lives), (5, 2))
        self.assertEqual(g.world_bonus_recipients, ('OLI',))
        self.assertTrue(g.world_bonus_life)

    def test_world_bonus_at_maximum_does_not_claim_extra_life(self):
        g = self.game()
        g.level_idx = 19
        g.enemies = []
        dom, oli = g.players
        dom.lives = oli.lives = 5
        g.update_play_coop(.05)
        self.assertEqual((dom.lives, oli.lives), (5, 5))
        self.assertEqual(g.world_bonus_recipients, ())
        self.assertFalse(g.world_bonus_life)

    def test_regular_level_has_no_world_bonus(self):
        g = self.game()
        g.level_idx = 2
        g.enemies = []
        g.update_play_coop(.05)
        self.assertEqual(tuple(p.lives for p in g.players), (3, 3))
        self.assertFalse(g.world_bonus_life)

    def test_menu_selector_is_centered_and_never_changes_width(self):
        labels = ('1 JUGADOR - DOM', '2 JUGADORES - DOM + OLI',
                  'OPCIONES', 'CONTROLES', 'SALIR')
        max_width = max(len(label) * 9 for label in labels)
        rects = [self.mod.menu_selector_rect(max_width, 17, 166 + i * 23, 23)
                 for i in range(len(labels))]
        for x, y, w, h in rects:
            self.assertLessEqual(abs((2 * x + w) - 480), 1)
            self.assertLessEqual(y + h, 278)
            self.assertGreaterEqual(y, 160)
            self.assertLessEqual(h, 22)
            self.assertGreaterEqual(h, 20)
            self.assertGreaterEqual((w - max_width) // 2, 34)
        self.assertEqual(len({w for x, y, w, h in rects}), 1)
        self.assertEqual(len({x for x, y, w, h in rects}), 1)
        self.assertTrue(all(rects[i][1] + rects[i][3] < rects[i+1][1]
                            for i in range(len(rects) - 1)))

    def test_pause_menu_selector_uses_same_centered_geometry(self):
        entries = ('CONTINUAR', 'OPCIONES', 'REINICIAR PARTIDA', 'VOLVER AL TITULO')
        max_width = max(len(label) * 8 for label in entries)
        for i in range(len(entries)):
            x, y, w, h = self.mod.menu_selector_rect(max_width, 17, 118 + i*30, 30)
            self.assertLessEqual(abs(2*x+w-480), 1)
            self.assertGreaterEqual((w-max_width)//2, 34)
            self.assertLess(y+h, 240)

    def test_menu_render_draws_fixed_box_and_centers_text_and_icon(self):
        """Comprobar el dibujo real, no solo el cálculo de rectángulos."""
        g = self.game()
        g.state = 'TITLE'
        g.canvas = object()
        g.t = 0.1
        boxes, icons, labels = [], [], []
        class Font:
            def size(self, text):
                return (len(text)*9, 17)
        g.art = types.SimpleNamespace(
            font=lambda size: Font(),
            dom_menu_selector=lambda dest, x, y, frame: icons.append((x, y)),
            text=lambda dest, caption, cx, y, **kw: labels.append((caption, cx, y)))
        old_draw = getattr(self.pg, 'draw', None)
        self.pg.draw = types.SimpleNamespace(rect=lambda dest, color, box, *a, **k:
                                              boxes.append(tuple(box)))
        try:
            entries = g.menu_items()
            samples = []
            for i in range(len(entries)):
                boxes.clear(); icons.clear(); labels.clear()
                g.draw_menu_entries(entries, i, 166, 23, 15)
                self.assertEqual(len(boxes), 2)
                self.assertEqual(boxes[0], boxes[1])
                self.assertEqual(len(icons), 1)
                self.assertEqual(len(labels), len(entries))
                self.assertTrue(all(cx == 240 for text, cx, y in labels))
                x, y, w, h = boxes[0]
                icon_x, icon_y = icons[0]
                self.assertLessEqual(abs(2*x+w-480), 1)
                self.assertGreaterEqual(icon_x, x)
                self.assertLessEqual(icon_x+18, x+w)
                self.assertGreaterEqual(icon_y, y)
                self.assertLessEqual(icon_y+18, y+h)
                samples.append((x, w))
            self.assertEqual(len(set(samples)), 1)
        finally:
            if old_draw is None:
                delattr(self.pg, 'draw')
            else:
                self.pg.draw = old_draw

    def test_coop_stage_clear_rewards_each_and_shared_score(self):
        g = self.game()
        g.enemies = []
        g.level_idx = 4
        g.timer = 50
        for player in g.players: player.lives = 2
        g.update_play_coop(.05)
        self.assertEqual(g.state, 'CLEAR')
        self.assertEqual([p.lives for p in g.players], [3, 3])
        self.assertGreater(g.score, 0)


if __name__ == '__main__':
    unittest.main()
