import unittest
from unittest.mock import patch
from vibesettings import advanced


class AdvancedTests(unittest.TestCase):
    def test_audio_device_id_must_be_numeric(self):
        ok, message = advanced.set_audio_default("42;rm")
        self.assertFalse(ok)
        self.assertIn("inválido", message)

    def test_lid_action_allowlist(self):
        ok, message = advanced.set_lid_action("reboot")
        self.assertFalse(ok)
        self.assertIn("inválida", message)

    def test_night_temperature_allowlist(self):
        ok, message = advanced.set_night_temperature(2700)
        self.assertFalse(ok)
        self.assertIn("não permitida", message)

    def test_keyboard_level_is_checked_against_detected_device(self):
        with patch("vibesettings.advanced.keyboard_backlights", return_value=[("test_kbd_backlight", 1, 3)]):
            ok, message = advanced.set_keyboard_backlight("test_kbd_backlight", 4)
        self.assertFalse(ok)
        self.assertIn("não suportado", message)

    def test_icc_profile_identifier_is_validated(self):
        with patch("vibesettings.advanced.run") as run:
            ok, message = advanced.apply_color_profile("monitor", "not-a-profile")
        self.assertFalse(ok)
        run.assert_not_called()


if __name__ == "__main__":
    unittest.main()
