"""check_condition must answer constant conditions without asking Kodi.

xbmc.getCondVisibility waits for the GUI render lock. Skins put constant
conditions (<condition>True</condition>, or a rule with no condition, which
defaults to "true") into generator rules that run once per widget, so each
constant sent to Kodi costs thousands of locked calls per build.
"""
import sys
import types
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

KODI_CALLS = []
xbmc = types.ModuleType("xbmc")
xbmc.getCondVisibility = lambda condition: KODI_CALLS.append(condition) or True
xbmc.getInfoLabel = lambda label: ""
xbmc.getLocalizedString = lambda string_id: ""
sys.modules["xbmc"] = xbmc

from resources.lib.operations import check_condition, check_and_conditions  # noqa: E402


class CheckConditionTests(unittest.TestCase):
    def setUp(self):
        KODI_CALLS.clear()

    def test_true_constants_answer_true_without_kodi(self):
        for condition in ("True", "true", "TRUE", " true "):
            with self.subTest(condition=condition):
                self.assertTrue(check_condition(condition))
        self.assertEqual([], KODI_CALLS)

    def test_false_constants_answer_false_without_kodi(self):
        for condition in ("False", "false", "FALSE", " false "):
            with self.subTest(condition=condition):
                self.assertFalse(check_condition(condition))
        self.assertEqual([], KODI_CALLS)

    def test_constants_inside_and_lists_skip_kodi(self):
        self.assertFalse(check_and_conditions(["true", "false"]))
        self.assertEqual([], KODI_CALLS)

    def test_kodi_conditions_still_go_to_kodi(self):
        for condition in ("Skin.HasSetting(Foo)", "!true", "true + Skin.HasSetting(Foo)"):
            with self.subTest(condition=condition):
                check_condition(condition)
        self.assertEqual(["Skin.HasSetting(Foo)", "!true", "true + Skin.HasSetting(Foo)"], KODI_CALLS)

    def test_python_comparisons_skip_kodi(self):
        self.assertTrue(check_condition("abc==abc"))
        self.assertFalse(check_condition("abc!=abc"))
        self.assertEqual([], KODI_CALLS)


if __name__ == "__main__":
    unittest.main()
