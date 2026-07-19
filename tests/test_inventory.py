import unittest

from inventory_software import normalize_entry


class InventorySoftwareTests(unittest.TestCase):
    def test_normalize_entry_keeps_valid_app(self):
        raw = {
            "DisplayName": "Visual Studio Code",
            "DisplayVersion": "1.92.0",
            "Publisher": "Microsoft Corporation",
            "InstallDate": "20250111",
        }

        self.assertEqual(
            normalize_entry(raw),
            {
                "name": "Visual Studio Code",
                "version": "1.92.0",
                "publisher": "Microsoft Corporation",
                "install_date": "20250111",
            },
        )

    def test_normalize_entry_ignores_missing_name(self):
        raw = {"DisplayVersion": "1.0", "Publisher": "Example"}

        self.assertIsNone(normalize_entry(raw))


if __name__ == "__main__":
    unittest.main()
