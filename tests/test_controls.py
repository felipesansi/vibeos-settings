import unittest
from unittest.mock import patch
from vibesettings import controls


class ControlsTests(unittest.TestCase):
    def test_unknown_action_is_rejected(self):
        ok, message = controls.perform("run-anything")
        self.assertFalse(ok)
        self.assertIn("não permitida", message)

    def test_action_uses_allowlisted_arguments(self):
        with patch("vibesettings.controls.execute", return_value=(True, "ok")) as execute:
            self.assertEqual(controls.perform("volume_up"), (True, "ok"))
            execute.assert_called_once_with(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", "5%+"])

    def test_power_profile_is_allowlisted(self):
        with patch("vibesettings.controls.execute", return_value=(True, "ok")) as execute:
            self.assertFalse(controls.set_power_profile("custom-command")[0])
            execute.assert_not_called()

    def test_valid_power_profile(self):
        with patch("vibesettings.controls.execute", return_value=(True, "ok")) as execute:
            self.assertTrue(controls.set_power_profile("balanced")[0])
            execute.assert_called_once_with(["powerprofilesctl", "set", "balanced"])


if __name__ == "__main__":
    unittest.main()
