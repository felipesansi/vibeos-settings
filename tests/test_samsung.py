import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from vibesettings import samsung


class SamsungTests(unittest.TestCase):
    def test_firmware_attribute_reads_boolean_state(self):
        fake = Mock()
        fake.is_file.return_value = True
        fake.parent = Path("/fake/power_on_lid_open")
        with patch("vibesettings.samsung.attribute_path", return_value=fake), patch(
            "vibesettings.samsung.read", side_effect=["1", "Power On Lid Open", "0;1"]
        ):
            result = samsung.firmware_attribute("power_on_lid_open")
        self.assertTrue(result["supported"])
        self.assertEqual(result["value"], "1")

    def test_firmware_attribute_missing_is_not_supported(self):
        fake = Mock()
        fake.is_file.return_value = False
        with patch("vibesettings.samsung.attribute_path", return_value=fake):
            result = samsung.firmware_attribute("block_recording")
        self.assertFalse(result["supported"])

    def test_unknown_firmware_attribute_is_rejected(self):
        with self.assertRaises(ValueError):
            samsung.attribute_path("arbitrary_path")

    def test_charge_limit_allowlist(self):
        with patch("vibesettings.samsung.battery_info", return_value={"charge_limit_supported": True}), patch(
            "vibesettings.samsung._run_helper", return_value=(True, "ok")
        ) as helper:
            self.assertFalse(samsung.set_charge_limit(75)[0])
            helper.assert_not_called()
            self.assertTrue(samsung.set_charge_limit(85)[0])
            helper.assert_called_once_with("samsung:charge-limit:85")

    def test_charge_limit_requires_kernel_attribute(self):
        with patch("vibesettings.samsung.battery_info", return_value={"charge_limit_supported": False}):
            ok, message = samsung.set_charge_limit(85)
        self.assertFalse(ok)
        self.assertIn("não disponibilizou", message)

    def test_recording_control_maps_to_firmware_attribute(self):
        with patch("vibesettings.samsung.firmware_attribute", return_value={"supported": True}), patch(
            "vibesettings.samsung._run_helper", return_value=(True, "ok")
        ) as helper:
            self.assertTrue(samsung.set_firmware_attribute("block_recording", True)[0])
            helper.assert_called_once_with("samsung:block-recording:on")

    def test_firmware_control_does_not_run_if_unsupported(self):
        with patch("vibesettings.samsung.firmware_attribute", return_value={"supported": False}), patch(
            "vibesettings.samsung._run_helper"
        ) as helper:
            self.assertFalse(samsung.set_firmware_attribute("power_on_lid_open", True)[0])
            helper.assert_not_called()

    def test_action_parser_rejects_shell_payload(self):
        ok, message = samsung.perform_action("charge:85;reboot")
        self.assertFalse(ok)
        self.assertIn("não permitida", message)


if __name__ == "__main__":
    unittest.main()
