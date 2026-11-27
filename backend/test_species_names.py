import unittest
from types import SimpleNamespace

from .exploration import NativeExplorer
from .species_names import apply_display_names


class SpeciesNameTests(unittest.TestCase):
    def test_names_are_display_metadata_only(self):
        explorer = NativeExplorer()
        event_rows = [explorer.entries[i].copy() for i in explorer.events]
        original = [{k: v for k, v in r.items() if k != "common"} for r in explorer.entries]
        focal = {"id": "test", "scientific": "Chiasmocleis mehelyi", "common": ""}
        alert = dict(focal, alert_eligible=True)
        apply_display_names(SimpleNamespace(explorer=explorer, focal_labels=[focal], labels=[alert]))
        for query in ("Indian Nightjar", "caprimulgus ASIATICUS"):
            row, = explorer.search(query, "broad")["results"]
            self.assertEqual((row["scientific"], row["common"], row["index"]),
                             ("Caprimulgus asiaticus", "Indian Nightjar", 2203))
        self.assertEqual(focal["common"], "Mehely's Humming Frog")
        self.assertEqual(alert["common"], focal["common"])
        self.assertTrue(alert["alert_eligible"])
        self.assertEqual(explorer.search("Prionacris erosa", "broad")["results"][0]["common"], "")
        self.assertEqual(event_rows, [explorer.entries[i] for i in explorer.events])
        self.assertEqual(original, [{k: v for k, v in r.items() if k != "common"} for r in explorer.entries])
