import unittest
from unittest.mock import Mock, patch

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

    def test_power_on_lid_open_is_reported_unsupported_without_kernel_attribute(self):
        fake_path = Mock()
        fake_path.is_file.return_value = False
        with patch("vibesettings.advanced.POWER_ON_LID_OPEN_PATH", fake_path):
            supported, value, message = advanced.power_on_lid_open_state()
        self.assertFalse(supported)
        self.assertIsNone(value)
        self.assertIn("não disponibilizou", message)
        fake_path.read_text.assert_not_called()

    def test_power_on_lid_open_reads_firmware_boolean(self):
        fake_path = Mock()
        fake_path.is_file.return_value = True
        fake_path.read_text.return_value = "1"
        with patch("vibesettings.advanced.POWER_ON_LID_OPEN_PATH", fake_path):
            supported, value, _message = advanced.power_on_lid_open_state()
        self.assertTrue(supported)
        self.assertTrue(value)

    def test_power_on_lid_open_rejects_unknown_firmware_value(self):
        fake_path = Mock()
        fake_path.is_file.return_value = True
        fake_path.read_text.return_value = "2"
        with patch("vibesettings.advanced.POWER_ON_LID_OPEN_PATH", fake_path):
            supported, value, message = advanced.power_on_lid_open_state()
        self.assertFalse(supported)
        self.assertIsNone(value)
        self.assertIn("desconhecido", message)

    def test_power_on_lid_open_rejects_non_boolean_input(self):
        with patch("vibesettings.advanced.power_on_lid_open_state", return_value=(True, False, "ok")):
            ok, message = advanced.set_power_on_lid_open(1)
        self.assertFalse(ok)
        self.assertIn("inválido", message)


    def test_battery_charge_limit_detects_kernel_attribute(self):
        fake_root = Mock()
        fake_battery = Mock()
        fake_attribute = Mock()
        fake_root.is_dir.return_value = True
        fake_root.glob.return_value = [fake_battery]
        fake_battery.__truediv__ = Mock(return_value=fake_attribute)
        fake_attribute.is_file.return_value = True
        fake_attribute.read_text.return_value = "85"
        with patch("vibesettings.advanced.BATTERY_CHARGE_LIMIT_ROOT", fake_root):
            supported, limit, _message = advanced.battery_charge_limit_state()
        self.assertTrue(supported)
        self.assertEqual(limit, 85)

    def test_battery_charge_limit_reports_unsupported_hardware(self):
        fake_root = Mock()
        fake_root.is_dir.return_value = True
        fake_root.glob.return_value = []
        with patch("vibesettings.advanced.BATTERY_CHARGE_LIMIT_ROOT", fake_root):
            supported, limit, message = advanced.battery_charge_limit_state()
        self.assertFalse(supported)
        self.assertIsNone(limit)
        self.assertIn("não disponibilizou", message)

    def test_battery_charge_limit_only_accepts_85_or_100(self):
        with patch("vibesettings.advanced.battery_charge_limit_state", return_value=(True, 85, "ok")), patch("vibesettings.advanced.lid_helper_path", return_value="/helper"), patch("vibesettings.advanced.shutil.which", return_value="/usr/bin/pkexec"), patch("vibesettings.advanced.run", return_value=(True, "ok")) as run:
            self.assertFalse(advanced.set_battery_charge_limit(90)[0])
            run.assert_not_called()
            self.assertTrue(advanced.set_battery_charge_limit(100)[0])
            run.assert_called_once_with(["pkexec", "/helper", "battery-charge-limit:100"], timeout=30)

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

    def test_icc_profiles_are_limited_to_profiles_associated_with_device(self):
        device_output = """Object Path: /org/freedesktop/ColorManager/devices/display_one
Device ID: display_one
Profile 1: /org/freedesktop/ColorManager/profiles/profile_srgb
Object Path: /org/freedesktop/ColorManager/devices/display_two
Device ID: display_two
Profile 1: /org/freedesktop/ColorManager/profiles/profile_p3
"""
        with patch("vibesettings.advanced.shutil.which", return_value="/usr/bin/colormgr"), patch("vibesettings.advanced.run", return_value=(True, device_output)):
            options = advanced.color_profile_options()
        self.assertEqual(
            options,
            [
                ("display_one", "/org/freedesktop/ColorManager/profiles/profile_srgb", "profile_srgb"),
                ("display_two", "/org/freedesktop/ColorManager/profiles/profile_p3", "profile_p3"),
            ],
        )

    def test_audio_parser_does_not_include_endpoint_sections(self):
        sample = """Audio
 ├─ Sinks:
 │  * 52. Speakers
 ├─ Sink endpoints:
 │    70. Endpoint
 ├─ Sources:
 │    53. Microphone
 ├─ Source endpoints:
 │    71. Source endpoint
"""
        with patch("vibesettings.advanced.run", return_value=(True, sample)):
            devices = advanced.audio_devices()
        self.assertEqual(devices["sinks"], [("52", "Speakers", True)])
        self.assertEqual(devices["sources"], [("53", "Microphone", False)])


if __name__ == "__main__":
    unittest.main()
