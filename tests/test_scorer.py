import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "examples"))
import make_samples  # noqa: E402

from photo_scorer import judge, measure, score  # noqa: E402


class Scorer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        make_samples.HERE = Path(cls.tmp.name)
        make_samples.main()
        cls.photos = Path(cls.tmp.name) / "photos"

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_bad_photos_are_weak_with_reasons(self):
        dark = score.score_listing(self.photos / "dark-blurry")
        self.assertEqual(dark["verdict"], "weak")
        self.assertIn("dark", dark["why"])
        self.assertIn("upright", score.score_listing(self.photos / "upright-soft")["why"])

    def test_measurements_alone_never_say_good(self):
        self.assertEqual(score.score_listing(self.photos / "clear")["verdict"], "unclear")

    def test_placeholder_and_empty_sets(self):
        self.assertEqual(score.score_listing(self.photos / "coming-soon")["verdict"], "no photos")
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(score.score_listing(empty)["verdict"], "no photos")

    def test_missing_folder_is_an_error_not_a_lead(self):
        with self.assertRaises(FileNotFoundError):
            score.score_listing(self.photos / "nope")

    def test_judge_decides_unclear_sets_and_unsure_weak_becomes_mixed(self):
        def say(confidence):
            return lambda paths: {"verdict": "weak", "confidence": confidence, "reason": "tilted"}
        self.assertEqual(score.score_listing(self.photos / "clear", say(0.9))["verdict"], "weak")
        self.assertEqual(score.score_listing(self.photos / "clear", say(0.5))["verdict"], "mixed")

    def test_bad_judge_replies_are_refused(self):
        for text in ("no idea", '{"verdict":"great","confidence":1,"reason":""}', '{"verdict":"good","confidence":7,"reason":""}'):
            with self.assertRaises(ValueError):
                judge.parse_reply(text)

    def test_phone_rotation_counts_as_upright(self):
        path = self.photos / "rotated.jpg"
        img = Image.new("RGB", (400, 300))
        exif = img.getexif()
        exif[0x0112] = 6
        img.save(path, exif=exif)
        self.assertTrue(measure.measure(measure.load(path))["portrait"])

    def test_sample_covers_the_whole_set(self):
        self.assertEqual(score.spread(list(range(42)), 6), [0, 8, 16, 25, 33, 41])


if __name__ == "__main__":
    unittest.main()
