import tempfile
import unittest
from pathlib import Path
from installer.core.application_catalogue import load_application_catalogue

class ApplicationCatalogueTests(unittest.TestCase):
    def test_loads_project_catalogue(self):
        apps = load_application_catalogue()
        self.assertEqual(len(apps), 5)
        self.assertEqual(apps[0]["widget_id"], "browser")
        self.assertTrue(apps[0]["default_selected"])

    def test_rejects_missing_column(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applications.csv"
            path.write_text("widget_id,label\nbrowser,Firefox\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                load_application_catalogue(path)

    def test_rejects_invalid_boolean(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applications.csv"
            path.write_text("widget_id,config_id,label,default_selected\nbrowser,browser,Firefox,yes\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "expected true or false"):
                load_application_catalogue(path)

    def test_rejects_duplicate_widget_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "applications.csv"
            path.write_text("widget_id,config_id,label,default_selected\nbrowser,browser,Firefox,true\nbrowser,other,Other,false\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Duplicate widget_id"):
                load_application_catalogue(path)

if __name__ == "__main__":
    unittest.main()
