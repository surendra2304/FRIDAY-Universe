import unittest

from app.services.audio_mixer import resolve_remix_music_mood


class TestRemixMusicMood(unittest.TestCase):
    def test_uses_cues_in_the_captions(self):
        self.assertEqual(resolve_remix_music_mood("auto", [
            {"text": "This robot uses machine learning."},
        ]), ("cyber_futuristic", "captions"))
        self.assertEqual(resolve_remix_music_mood("auto", [
            {"text": "ఇది ఒక రహస్యం."},
        ]), ("suspense_mystery", "captions"))

    def test_conflicting_or_unclear_cues_use_calm_bed(self):
        for text in ("A mystery about a robot.", "A showcase.", "The trace is shown."):
            self.assertEqual(resolve_remix_music_mood("auto", [
                {"text": text},
            ]), ("ambient_explainer", "neutral_fallback"))

    def test_explicit_override_wins_and_unknown_mood_fails(self):
        self.assertEqual(resolve_remix_music_mood("high_energy", [
            {"text": "A haunted mystery."},
        ]), ("high_energy", "editor"))
        with self.assertRaisesRegex(ValueError, "Unknown remix"):
            resolve_remix_music_mood("not-a-mood", [])
