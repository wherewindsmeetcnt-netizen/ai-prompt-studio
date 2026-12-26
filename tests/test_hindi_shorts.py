import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from hindi_shorts import chunk_script, estimate_seconds, split_sentences, to_srt


class TestHindiShorts(unittest.TestCase):
    def test_split_on_danda_and_period(self):
        text = "Pehla vaakya hai। Doosra vaakya hai. Teesra?"
        self.assertEqual(len(split_sentences(text)), 3)

    def test_estimate_seconds(self):
        self.assertAlmostEqual(estimate_seconds(" ".join(["shabd"] * 140)), 60.0)

    def test_chunks_respect_max_chars_and_are_timed(self):
        text = " ".join(["Ye ek chhota vaakya hai."] * 20)
        chunks = chunk_script(text, max_chars=60)
        self.assertTrue(all(len(c.text) <= 60 for c in chunks))
        self.assertEqual(chunks[0].start_seconds, 0.0)
        for prev, nxt in zip(chunks, chunks[1:]):
            self.assertEqual(prev.end_seconds, nxt.start_seconds)

    def test_srt_output(self):
        srt = to_srt(chunk_script("Namaste doston. Aaj ka fact suno."))
        self.assertIn("00:00:00,000 -->", srt)
        self.assertIn("Namaste doston.", srt)


if __name__ == "__main__":
    unittest.main()
