import unittest

from installer.core.application_catalogue import load_application_catalogue
from installer.core.packages import PACKAGE_MAP


class PackageTests(unittest.TestCase):
    def test_every_catalogue_app_has_a_package(self):
        for app in load_application_catalogue():
            self.assertIn(app["config_id"], PACKAGE_MAP)


if __name__ == "__main__":
    unittest.main()
