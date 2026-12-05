"""Tests for lint.py. No Anki needed.

    python3 anki/scripts/test_lint.py     # not `-m unittest`: the anki/ folder would shadow anki.py

CLEAN is the worked example from anki/reference/adding-cards.md. Each case breaks one
thing the reference docs describe and names the rule that must catch it.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lint import lint  # noqa: E402

CLEAN = {
    "SentKanji": "これは美穂いじめの<b>報い</b>なんじゃないのかな",
    "SentFurigana": "これは 美穂[みほ]いじめの <b>報[むく]い</b>なんじゃないのかな",
    "VocabKanji": "報い",
    "VocabFurigana": "報[むく]い",
    "VocabPitchPattern": "ム<span style=\"text-decoration:overline;\">ク</span>ꜜイ",
    "VocabPitchNum": "2",
    "VocabDef": "むくい【報い】よいことあるいは悪いことをした結果として，身に受けるもの。",
    "SentAudio": "", "VocabAudio": "", "Image": "", "Notes": "", "MakeProductionCard": "",
    "Source": "show EP1",
}

KANA = dict(CLEAN, SentKanji="もっと<b>あっさり</b>した味", SentFurigana="もっと <b>あっさり</b>した 味[あじ]",
            VocabKanji="あっさり", VocabFurigana="あっさり", VocabPitchPattern="", VocabPitchNum="3",
            VocabDef="あっさり（副）さっぱりとしたさま。")

CASES = {
    "required": {"VocabDef": ""},
    "front": {"SentKanji": "これは 美穂[みほ]いじめの<b>報い</b>なんじゃないのかな"},
    "target": {"SentKanji": "これは美穂いじめの報いなんじゃないのかな"},
    "furigana": {"SentFurigana": "これは美穂いじめの<b>報い</b>なんじゃないのかな"},
    "vocab": {"VocabKanji": "報[むく]い"},
    "lemma": {"VocabFurigana": "報[むく,むくい]い"},
    "html": {"Notes": "<divstyle=\"color:red\">x</div>"},
    "headword": {"VocabKanji": "報われ", "VocabFurigana": "報[むく]われ"},
    "pitch": {"VocabPitchNum": "0"},
}


def run(*notes):
    db = {str(i): n for i, n in enumerate(notes)}
    return lint(db, set(db))


class Lint(unittest.TestCase):
    def test_clean_notes_pass(self):
        self.assertEqual(run(CLEAN, KANA), [])

    def test_each_rule_fires(self):
        for name, change in CASES.items():
            with self.subTest(rule=name):
                kinds = {line.split()[0] for line in run(dict(CLEAN, **change))}
                self.assertIn(name, kinds)

    def test_alternative_readings_are_not_a_lemma_leak(self):
        self.assertEqual(run(dict(CLEAN, VocabFurigana="報[むく, ほう]い")), [])

    def test_subtitle_pause_is_not_token_residue(self):
        self.assertEqual(run(dict(CLEAN, SentKanji="これは 美穂いじめの<b>報い</b>なんじゃないのかな")), [])

    def test_duplicates_reported_on_both_notes(self):
        dupes = [line for line in run(CLEAN, dict(CLEAN, SentKanji=CLEAN["SentKanji"] + "ね",
                                                  SentFurigana=CLEAN["SentFurigana"] + "ね"))
                 if line.startswith("duplicate")]
        self.assertEqual(len(dupes), 2)


if __name__ == "__main__":
    unittest.main()
