#!/usr/bin/env python3
"""Lint Sentence Mining JP notes against anki/reference/ (fields, conventions, maintenance).

Read-only. Each rule is one function registered with @rule: it gets a note's fields and
returns a message, or None when the note passes. Adding a rule = adding one function.
Deck-wide rules (duplicates) run after the per-note pass.

    python3 anki/scripts/lint.py                  # whole deck
    python3 anki/scripts/lint.py --added 1        # notes added in the last N days
    python3 anki/scripts/lint.py --from-json F    # a snapshot.py file instead of live Anki

--added still checks duplicates against the whole deck. Exit 1 when anything is reported.
Output, one line per issue:  <rule>  <noteId> <VocabKanji>: <message>
"""
from __future__ import annotations

import html
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anki import NOTE_TYPE, anki, fields  # noqa: E402
from furigana import IS_KANJI  # noqa: E402
from pitchnum import derive  # noqa: E402
from vocabdef import headwords, reading  # noqa: E402

REQUIRED = ("SentKanji", "SentFurigana", "VocabKanji", "VocabFurigana", "VocabDef")
FURIGANA_FIELDS = ("SentFurigana", "VocabFurigana")
UNIQUE = ("VocabKanji", "SentKanji")

TAG = re.compile(r"<[^>]+>")
BOLD = re.compile(r"<b>.*?</b>", re.S)
RUBY = re.compile(r"\[[^\]]*\]")
LEMMA_LEAK = re.compile(r"\[([^\]]*?,(?!\s)[^\]]*)\]")           # maintenance.md
EATEN_SPACE = re.compile(r"<(?:div|body|img|span|p|font)(?:style|src|class|alt)=", re.I)  # maintenance.md
JP = r"[぀-ヿ一-鿿々〆ヶー]"
TOKEN_SPACE = re.compile(rf"(?<={JP}) +(?={JP})")
# Subtitles use a space or two as a pause (眠いとか 愚図るとか); MeCab residue splits
# every word (私たち を かばって くれた). From this many on, the spaces are residue.
RESIDUE_MIN_SPACES = 3


# ───────────────── text helpers ─────────────────


def text(value: str) -> str:
    """Visible text: tags removed, entities resolved."""
    return html.unescape(TAG.sub("", value)).replace("\xa0", " ")


def bare(value: str) -> str:
    """Text without ruby or any whitespace, for comparing a field with its furigana twin."""
    return re.sub(r"\s+", "", RUBY.sub("", text(value)))


def token_residue(value: str) -> bool:
    return len(TOKEN_SPACE.findall(text(value))) >= RESIDUE_MIN_SPACES


def has_kanji(value: str) -> bool:
    return bool(IS_KANJI.search(value))


# ───────────────── per-note rules ─────────────────

RULES: list[tuple[str, callable]] = []


def rule(name: str):
    def register(fn):
        RULES.append((name, fn))
        return fn
    return register


@rule("required")
def required_fields(f):
    missing = [k for k in REQUIRED if not text(f.get(k, "")).strip()]
    return f"empty {', '.join(missing)}" if missing else None


@rule("front")
def sentence_is_plain(f):
    s = text(f.get("SentKanji", ""))
    if RUBY.search(s) or "<ruby" in f.get("SentKanji", ""):
        return "SentKanji has ruby; readings belong in SentFurigana"
    if token_residue(s):
        return "SentKanji has ASCII spaces between Japanese characters (tokenizer residue)"
    return None


@rule("target")
def one_target(f):
    n = len(BOLD.findall(f.get("SentKanji", "")))
    return None if n == 1 else f"SentKanji has {n} <b> targets, needs exactly 1"


@rule("furigana")
def sentence_twin(f):
    plain, ruby = f.get("SentKanji", ""), f.get("SentFurigana", "")
    if not plain or not ruby:
        return None
    if bare(plain) != bare(ruby):
        return "SentFurigana is not the same sentence as SentKanji (swapped or edited?)"
    if has_kanji(text(plain)) and not RUBY.search(text(ruby)):
        return "SentFurigana has no readings"
    return None


@rule("vocab")
def vocab_is_plain(f):
    v = f.get("VocabKanji", "")
    if v != text(v) or "&nbsp;" in v:
        return "VocabKanji has HTML"
    if RUBY.search(v):
        return "VocabKanji has ruby"
    if re.search(r"\s", v):
        return "VocabKanji has spaces"
    return None


@rule("furigana")
def vocab_twin(f):
    word, ruby = f.get("VocabKanji", ""), text(f.get("VocabFurigana", ""))
    if not word or not ruby:
        return None
    if bare(ruby) != word:
        return f"VocabFurigana {ruby!r} does not spell VocabKanji {word!r}"
    if has_kanji(word) != bool(RUBY.search(ruby)):
        return "VocabFurigana needs readings for kanji, and none for a kana-only word"
    return None


@rule("lemma")
def lemma_leak(f):
    bad = [k for k in FURIGANA_FIELDS if LEMMA_LEAK.search(f.get(k, ""))]
    return f"MeCab lemma in brackets (X[a,b]) in {', '.join(bad)}" if bad else None


@rule("html")
def broken_html(f):
    bad = [k for k, v in f.items() if EATEN_SPACE.search(v)]
    if bad:
        return f"tag lost the space before its attribute (<divstyle=…) in {', '.join(bad)}"
    if "<img" in f.get("VocabDef", ""):
        return "image inside VocabDef; images go in Image"
    return None


@rule("headword")
def dictionary_form(f):
    word, d = f.get("VocabKanji", ""), f.get("VocabDef", "")
    # Same kanji, different kana = a conjugation of the headword. A different word
    # (compound, related entry) is the definition's business, not a form error.
    stem = "".join(IS_KANJI.findall(word))
    inflections = {h for h in headwords(d) if h != word and stem and "".join(IS_KANJI.findall(h)) == stem}
    if inflections and word not in headwords(d) and word != reading(d):
        return f"VocabKanji {word!r} is an inflection of the headword {sorted(inflections)}"
    return None


@rule("pitch")
def pitch_number(f):
    num = unicodedata.normalize("NFKC", text(f.get("VocabPitchNum", ""))).strip()
    if not num:
        return None
    if not num.isdigit():
        return f"VocabPitchNum {num!r} is not a number"
    derived = derive(f.get("VocabPitchPattern", ""))
    if derived is not None and derived != int(num):
        return f"VocabPitchNum {num} disagrees with VocabPitchPattern ({derived})"
    return None


# ───────────────── run ─────────────────


def label(nid, f) -> str:
    return f"{nid} {text(f.get('VocabKanji', '')) or '?'}"


def lint(notes: dict[str, dict], scope: set[str]) -> list[str]:
    """notes: every note in the deck (noteId -> fields). scope: the ids to report on."""
    issues = [f"{name:<9} {label(nid, notes[nid])}: {msg}"
              for nid in sorted(scope) for name, check in RULES
              if (msg := check(notes[nid]))]
    for key in UNIQUE:
        seen = defaultdict(list)
        for nid, f in notes.items():
            if value := bare(f.get(key, "")):
                seen[value].append(nid)
        for value, ids in seen.items():
            for nid in sorted(set(ids) & scope) if len(ids) > 1 else []:
                others = ", ".join(i for i in ids if i != nid)
                issues.append(f"{'duplicate':<9} {label(nid, notes[nid])}: same {key} as {others}")
    return issues


def load(args: list[str]) -> tuple[dict[str, dict], set[str]]:
    if "--from-json" in args:
        notes = json.loads(Path(args[args.index("--from-json") + 1]).read_text(encoding="utf-8"))
        return notes, set(notes)
    ids = anki("findNotes", query=f'note:"{NOTE_TYPE}"')
    notes = {str(n["noteId"]): fields(n) for n in anki("notesInfo", notes=ids)}
    if "--added" in args:
        days = int(args[args.index("--added") + 1])
        recent = anki("findNotes", query=f'note:"{NOTE_TYPE}" added:{days}')
        return notes, {str(i) for i in recent}
    return notes, set(notes)


def main(args: list[str]) -> int:
    notes, scope = load(args)
    issues = lint(notes, scope)
    for line in issues:
        print(line)
    print(f"issues: {len(issues)} in {len(scope)} notes")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
