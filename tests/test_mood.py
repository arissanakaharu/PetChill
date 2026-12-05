import unittest
from datetime import datetime

import mood

T0 = datetime(2026, 12, 1, 9, 0, 0)


class TestMood(unittest.TestCase):
    def test_default_mood_is_none_and_returns_default_greeting(self):
        self.assertIsNone(mood.get_mood({}))
        self.assertEqual(mood.get_greeting({}), mood.DEFAULT_GREETING)

    def test_set_valid_moods_case_insensitive(self):
        for label in ("Happy", "OKAY", " tired ", "Stressed"):
            d = mood.set_mood({}, label, T0)
            expected = label.strip().lower()
            self.assertEqual(mood.get_mood(d), expected)
            self.assertEqual(d["mood"]["value"], expected)
            self.assertEqual(mood.get_greeting(d), mood.MOOD_GREETINGS[expected])
            self.assertEqual(d["mood"]["updated_at"], T0.isoformat())

    def test_invalid_mood_is_ignored_without_overwriting(self):
        d = mood.set_mood({}, "happy", T0)
        d = mood.set_mood(d, "marah", T0)
        d = mood.set_mood(d, 123, T0)
        self.assertEqual(mood.get_mood(d), "happy")

    def test_clear_mood_resets_to_default(self):
        d = mood.set_mood({}, "tired", T0)
        d = mood.clear_mood(d)
        self.assertIsNone(mood.get_mood(d))
        self.assertIsNone(d["mood"]["value"])
        self.assertIsNone(d["mood"]["updated_at"])
        self.assertEqual(mood.get_greeting(d), mood.DEFAULT_GREETING)

    def test_set_mood_none_or_empty_clears_mood(self):
        d = mood.set_mood({}, "stressed", T0)
        d = mood.set_mood(d, None, T0)
        self.assertIsNone(mood.get_mood(d))

        d = mood.set_mood(d, "okay", T0)
        d = mood.set_mood(d, "   ", T0)
        self.assertIsNone(mood.get_mood(d))

    def test_get_greeting_for_mood(self):
        self.assertEqual(mood.get_greeting_for_mood("TIRED"), mood.MOOD_GREETINGS["tired"])
        self.assertEqual(mood.get_greeting_for_mood("tidak-valid"), mood.DEFAULT_GREETING)
        self.assertEqual(mood.get_greeting_for_mood(None), mood.DEFAULT_GREETING)

    def test_corrupt_mood_data_does_not_crash(self):
        corrupt = {"mood": "bukan-dict"}
        self.assertIsNone(mood.get_mood(corrupt))
        self.assertEqual(mood.get_greeting(corrupt), mood.DEFAULT_GREETING)

        fixed = mood.set_mood(corrupt, "okay", T0)
        self.assertEqual(mood.get_mood(fixed), "okay")


if __name__ == "__main__":
    unittest.main()