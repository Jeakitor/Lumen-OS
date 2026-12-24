import tempfile
import unittest
from pathlib import Path

from installer.core import validation


class ValidationTests(unittest.TestCase):
    def test_usernames(self):
        for good in ("greg", "_test", "student-1", "a" * 32):
            self.assertIsNone(validation.username_error(good), good)
        for bad in ("", "Greg", "9lives", "has space", "a" * 33, "root", "x;reboot", "greg\n"):
            self.assertIsNotNone(validation.username_error(bad), bad)

    def test_passwords(self):
        self.assertIsNone(validation.password_error("secret", "secret"))
        self.assertIsNotNone(validation.password_error("", ""))
        self.assertIsNotNone(validation.password_error("secret", "Secret"))

    def test_timezones(self):
        self.assertIsNone(validation.timezone_error("Asia/Kolkata"))
        for bad in ("", "Mars/Olympus", "../etc/passwd"):
            self.assertIsNotNone(validation.timezone_error(bad), bad)

    def test_keyboard_layouts_come_from_the_layout_section_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "base.lst"
            path.write_text(
                "! model\n  pc105  Generic\n\n! layout\n  us  English (US)\n  in  Indian\n\n"
                "! variant\n  dvorak  us: Dvorak\n", encoding="utf-8")
            self.assertEqual(validation.keyboard_layouts(path), {"us", "in"})

    def test_unknown_keyboard_is_rejected(self):
        self.assertIsNone(validation.keyboard_error("us"))
        self.assertIsNotNone(validation.keyboard_error("zzz"))


if __name__ == "__main__":
    unittest.main()
