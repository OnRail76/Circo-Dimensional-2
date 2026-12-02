"""Configuraciones de entrada individuales J1/J2 y selector del menú."""
import importlib
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch


class FakePad:
    def __init__(self, number, direction=0, fire=False):
        self.number = number
        self.direction = direction
        self.fire = fire
    def get_numaxes(self): return 1
    def get_axis(self, n): return self.direction
    def get_numhats(self): return 0
    def get_numbuttons(self): return 2
    def get_button(self, n): return bool(n == 0 and self.fire)


class KeyboardBindings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pg = types.ModuleType('pygame')
        pg.error = Exception
        for i, key in enumerate(('K_RIGHT', 'K_LEFT', 'K_d', 'K_a', 'K_p', 'K_o', 'K_SPACE')):
            setattr(pg, key, i)
        cls.keys = {i: False for i in range(7)}
        pg.key = types.SimpleNamespace(get_pressed=lambda: cls.keys)
        with patch.dict(sys.modules, {'pygame': pg}):
            cls.mod = importlib.import_module('circo.game')
        cls.oldpg = cls.mod.pg
        cls.mod.pg = pg

    @classmethod
    def tearDownClass(cls):
        cls.mod.pg = cls.oldpg

    def setUp(self):
        self.g = self.mod.Game.__new__(self.mod.Game)
        self.g.controls_p1 = 'TECLADO'
        self.g.controls_p2 = 'MANDO 1'
        self.g.pad_slots = [FakePad(1, .9, True), None]
        self.g.audio = types.SimpleNamespace(
            play=lambda *args: None,
            music_enabled=True, effects_enabled=True, music_volume=.25, effects_volume=.75,
            sync_music=lambda *args: None)
        self.g.state = 'CONTROLS'
        self.g.controls_selected = 0
        self.g.t = 0
        self.keys.clear();self.keys.update({i: False for i in range(7)})

    def test_dom_keyboard_oli_pad_1(self):
        self.assertTrue(self.g.input_ready(2))
        self.keys[self.mod.pg.K_RIGHT] = True
        self.keys[self.mod.pg.K_SPACE] = True
        self.assertEqual(self.g.player_control(1), (1, True))
        self.assertEqual(self.g.player_control(2), (1, True))
        self.keys[self.mod.pg.K_RIGHT] = False
        self.keys[self.mod.pg.K_SPACE] = False
        self.assertEqual(self.g.player_control(1), (0, False))
        self.assertEqual(self.g.player_control(2), (1, True))

    def test_dom_pad_oli_keyboard_swapped(self):
        self.g.controls_p1 = 'MANDO 1'
        self.g.controls_p2 = 'TECLADO'
        self.assertTrue(self.g.input_ready(2))
        self.keys[self.mod.pg.K_LEFT] = True
        self.assertEqual(self.g.player_control(1), (1, True))
        self.assertEqual(self.g.player_control(2), (-1, False))

    def test_two_pads_without_keyboard(self):
        self.g.controls_p1 = 'MANDO 1'
        self.g.controls_p2 = 'MANDO 2'
        self.assertFalse(self.g.input_ready(2))
        self.g.pad_slots[1] = FakePad(2, -.8, False)
        self.assertTrue(self.g.input_ready(2))
        self.assertEqual(self.g.player_control(2), (-1, False))
        self.assertEqual(self.g.player_control(1), (1, True))

    def test_coop_does_not_assign_same_source_twice(self):
        self.g.controls_p1 = 'MANDO 1'
        self.g.controls_p2 = 'MANDO 1'
        self.assertFalse(self.g.input_ready(2))

    def test_controls_menu_cycles_without_duplicates_and_saves(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.g.settings_path = Path(tmp) / 'settings.json'
            self.g.change_option(+1)
            self.assertEqual(self.g.controls_p1, 'MANDO 2')
            self.assertEqual(self.g.controls_p2, 'MANDO 1')
            self.assertTrue(self.g.settings_path.is_file())
            self.g.controls_selected = 1
            self.g.change_option(-1)
            self.assertEqual(self.g.controls_p2, 'TECLADO')

    def test_keyboard_only_mode_requires_no_pads(self):
        self.g.pad_slots = [None, None]
        self.assertTrue(self.g.input_ready(1))
        self.assertFalse(self.g.input_ready(2))


if __name__ == '__main__':
    unittest.main()
