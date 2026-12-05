"""Tests for fix.py. No Anki needed.

    python3 anki/scripts/test_fix.py     # not `-m unittest`: the anki/ folder would shadow anki.py

Each repair must leave a note lint.py passes; each skip must leave the note untouched.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fix import plan  # noqa: E402
from test_lint import CLEAN, run  # noqa: E402


def fixed(note):
    """The note after every fixer, or None when nothing changed."""
    changes = plan([{"noteId": 1, "fields": {k: {"value": v} for k, v in note.items()}}])
    if not changes:
        return None
    _, diff = changes[1]
    return dict(note, **{k: after for k, (_, after) in diff.items()})


class Fix(unittest.TestCase):
    def assertRepaired(self, broken):
        after = fixed(broken)
        self.assertIsNotNone(after)
        self.assertEqual(run(after), [])
        return after

    def test_clean_note_untouched(self):
        self.assertIsNone(fixed(CLEAN))

    def test_token_residue_removed_tags_kept(self):
        after = self.assertRepaired(dict(CLEAN, SentKanji="これ は 美穂 いじめ の <b>報い</b> なんじゃないのかな 。",
                                         SentFurigana=CLEAN["SentFurigana"] + "。"))
        self.assertEqual(after["SentKanji"], "これは美穂いじめの<b>報い</b>なんじゃないのかな。")

    def test_subtitle_pause_kept(self):
        self.assertIsNone(fixed(dict(CLEAN, SentKanji="これは 美穂いじめの<b>報い</b>なんじゃないのかな")))

    def test_vocab_reading_from_definition(self):
        self.assertEqual(self.assertRepaired(dict(CLEAN, VocabFurigana="報い"))["VocabFurigana"], "報[むく]い")

    def test_vocab_reading_from_bold_span_without_definition_reading(self):
        after = fixed(dict(CLEAN, VocabFurigana="報い", VocabDef="【報い】よいこと…"))
        self.assertEqual(after["VocabFurigana"], "報[むく]い")

    def test_target_bolded_in_both_sentences(self):
        after = self.assertRepaired(dict(CLEAN, SentKanji="これは美穂いじめの報いなんじゃないのかな",
                                         SentFurigana="これは 美穂[みほ]いじめの 報[むく]いなんじゃないのかな"))
        self.assertIn("<b>報[むく]い</b>", after["SentFurigana"])

    def test_conjugated_target_skipped(self):
        self.assertIsNone(fixed(dict(CLEAN, VocabKanji="報う", VocabFurigana="報[むく]う",
                                     SentKanji="これは美穂いじめの報いなんじゃないのかな")))


if __name__ == "__main__":
    unittest.main()
