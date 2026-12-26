import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from prompt_studio import Prompt, PromptLibrary


class TestPromptStudio(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Path(self.tmp.name) / "prompts.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_save_and_reload(self):
        library = PromptLibrary(self.store)
        library.add(Prompt("Cricket clip", "Animated {player} hitting a six", ["sports"]))
        library.save()
        reloaded = PromptLibrary(self.store)
        self.assertEqual(reloaded.get("cricket clip").tags, ["sports"])

    def test_duplicate_title_rejected(self):
        library = PromptLibrary(self.store)
        library.add(Prompt("Intro", "Hello"))
        with self.assertRaises(ValueError):
            library.add(Prompt("intro", "Again"))

    def test_render_and_missing_variable(self):
        prompt = Prompt("Scene", "{animal} in a {place}")
        self.assertEqual(prompt.render({"animal": "Cat", "place": "garden"}),
                         "Cat in a garden")
        with self.assertRaises(ValueError):
            prompt.render({"animal": "Cat"})

    def test_search_and_export(self):
        library = PromptLibrary(self.store)
        library.add(Prompt("Octopus fact", "Three hearts", ["hindi", "facts"]))
        self.assertEqual(len(library.search("hindi")), 1)
        self.assertIn("## Octopus fact", library.export_markdown())


if __name__ == "__main__":
    unittest.main()
