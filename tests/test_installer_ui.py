"""Drives the real Textual app without a terminal."""
import asyncio
import textwrap
import unittest
from unittest.mock import patch

from textual.widgets import Checkbox, Input, Static

from installer.core import validation
from installer.ui.textual.app import LumenInstaller

HARDWARE = {"cpu": "Test CPU", "architecture": "x86_64", "ram_mb": 8192}


class InstallerUITests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        # unittest turns on asyncio's debug mode, which is slow and very noisy.
        asyncio.get_running_loop().set_debug(False)
        patcher = patch("installer.ui.textual.app.detect_hardware", return_value=HARDWARE)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.app = LumenInstaller()

    def fill(self, **fields):
        for name, value in fields.items():
            self.app.query_one("#" + name.replace("_", "-"), Input).value = value

    def text(self, widget_id):
        return str(self.app.query_one(widget_id, Static).renderable)

    async def test_bad_setup_blocks_every_way_forward(self):
        async with self.app.run_test(size=(110, 40)) as pilot:
            self.app.show_step(2)
            self.fill(timezone="Mars/Olympus")
            for move in (
                lambda: pilot.click("#continue"),
                lambda: pilot.click("#step-nav-4"),
                lambda: pilot.press("ctrl+r"),
            ):
                await move()
                await pilot.pause()
                self.assertEqual(self.app.current_step, 2)
                self.assertEqual(self.app.focused.id, "timezone")
                self.assertIn("Unknown timezone", self.text("#status"))

    async def test_going_back_is_always_allowed(self):
        async with self.app.run_test(size=(110, 40)) as pilot:
            self.app.show_step(2)
            self.fill(timezone="nonsense")
            await pilot.click("#back")
            self.assertEqual(self.app.current_step, 1)

    async def test_password_mismatch_is_not_accepted(self):
        async with self.app.run_test(size=(110, 40)) as pilot:
            self.fill(username="greg", password="one", confirm_password="two")
            await pilot.press("ctrl+r")
            await pilot.pause()
            self.assertIn("do not match", self.text("#status"))
            self.assertNotIn("validated", self.text("#summary"))

    async def test_summary_shows_choices_but_never_the_password(self):
        async with self.app.run_test(size=(110, 40)) as pilot:
            self.fill(username="greg", password="hunter2", confirm_password="hunter2")
            self.app.query_one("#app-media", Checkbox).value = False
            await pilot.press("ctrl+r")
            await pilot.pause()
            summary = self.text("#summary")
            self.assertIn("validated", summary)
            self.assertIn("browser", summary)
            self.assertNotIn("media_player", summary)
            self.assertNotIn("hunter2", summary)
            await pilot.pause()
            view = self.app.query_one("#content").region
            self.assertTrue(view.overlaps(self.app.query_one("#summary").region))

    async def test_bottom_bar_fits_on_a_100_column_screen(self):
        async with self.app.run_test(size=(100, 37)) as pilot:
            await pilot.pause()
            status = self.app.query_one("#status").region
            longest = max((validation.username_error("9lives"), validation.username_error("root"),
                           validation.timezone_error("x"), validation.keyboard_error("x")), key=len)
            self.assertLessEqual(len(textwrap.wrap(longest, status.width)), 2)
            self.assertLessEqual(self.app.query_one("#palette").region.height, 3)

    async def test_minimal_profile_has_no_desktop_or_apps(self):
        async with self.app.run_test(size=(110, 40)) as pilot:
            self.app.query_one("#profile").value = "minimal"
            await pilot.pause()
            self.assertTrue(all(box.disabled for box in self.app.query("#step-3 Checkbox")))
            self.fill(username="greg", password="pw", confirm_password="pw")
            await pilot.press("ctrl+r")
            await pilot.pause()
            self.assertIn("None (minimal)", self.text("#summary"))
            self.assertIn("Applications: None", self.text("#summary"))


if __name__ == "__main__":
    unittest.main()
