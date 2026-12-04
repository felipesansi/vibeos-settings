import tempfile
import unittest
from pathlib import Path

from vibesettings.distro import detect_distribution, parse_os_release


class DistributionDetectionTests(unittest.TestCase):
    def test_parse_quoted_values(self):
        parsed = parse_os_release('NAME="Linux Mint"\nID=linuxmint\n')
        self.assertEqual(parsed["NAME"], "Linux Mint")
        self.assertEqual(parsed["ID"], "linuxmint")

    def test_detect_linux_mint(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "os-release"
            path.write_text('NAME="Linux Mint"\nPRETTY_NAME="Linux Mint 22"\nID=linuxmint\nVERSION_ID="22"\n', encoding="utf-8")
            result = detect_distribution(str(path))
        self.assertEqual(result["id"], "linuxmint")
        self.assertEqual(result["support"], "Linux Mint")

    def test_detect_zorin(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "os-release"
            path.write_text('NAME="Zorin OS"\nPRETTY_NAME="Zorin OS 18"\nID=zorin\nVERSION_ID="18"\nID_LIKE="ubuntu"\n', encoding="utf-8")
            result = detect_distribution(str(path))
        self.assertEqual(result["id"], "zorin")
        self.assertEqual(result["support"], "Zorin OS")
        self.assertEqual(result["family"], "Ubuntu (Zorin OS)")

    def test_unknown_distribution_is_not_claimed_supported(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "os-release"
            path.write_text('NAME="Other Linux"\nID=otherlinux\n', encoding="utf-8")
            result = detect_distribution(str(path))
        self.assertEqual(result["support"], "Compatibilidade não validada")


if __name__ == "__main__":
    unittest.main()
