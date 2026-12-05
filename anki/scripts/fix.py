#!/usr/bin/env python3
"""Repair what lint.py flags, where the right value can be derived from the note itself.

    python3 fix.py                 # dry run: every before/after pair -> stdout
    python3 fix.py --apply         # snapshot, write, read back the touched notes
    python3 fix.py --skip ID ...   # leave notes the dry run showed a repair should not touch

One fixer per lint rule it repairs. A fixer returns the fields to write, or None
when the note does not have what it needs - a skipped note stays a lint todo,
never a guess (AGENTS.md). Fixers run in order on a working copy, so a later one
sees what an earlier one derived. Nothing is ever written to a field a fixer did
not name.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from anki import all_notes, fields, write  # noqa: E402
from furigana import align, furigana_to_kana  # noqa: E402
from lint import BOLD, JP, RUBY, has_kanji, text, token_residue  # noqa: E402
from vocabdef import reading  # noqa: E402

TAGS = r"(?:<[^>]+>)*"
JP_TEXT = JP[:-1] + "。、！？「」『』…・（）]"
# In a residue sentence every space touching Japanese goes; tags around it stay.
RESIDUE_SPACE = re.compile(rf"(?<={JP_TEXT})({TAGS}) +({TAGS})(?={JP_TEXT})")

FIXERS: list[tuple[str, callable]] = []


def fixer(rule: str):
    def register(fn):
        FIXERS.append((rule, fn))
        return fn
    return register


# ───────────────── fixers ─────────────────


@fixer("front")
def strip_token_spaces(f):
    s = f.get("SentKanji", "")
    if not token_residue(s):
        return None
    fixed = RESIDUE_SPACE.sub(r"\1\2", s)
    return {"SentKanji": fixed} if fixed != s else None


@fixer("furigana")
def vocab_reading(f):
    """VocabFurigana from the dictionary reading, else from the bolded span (fields.md)."""
    word, current = f.get("VocabKanji", ""), text(f.get("VocabFurigana", ""))
    if not word:
        return None
    if not has_kanji(word):
        return {"VocabFurigana": word} if current != word else None
    if RUBY.search(current):
        return None
    if (r := reading(f.get("VocabDef", ""))) and (aligned := align(word, r)):
        return {"VocabFurigana": aligned}
    for span in BOLD.findall(f.get("SentFurigana", "")):
        ruby = text(span).strip()
        if RUBY.sub("", ruby).replace(" ", "") == word and RUBY.search(ruby):
            return {"VocabFurigana": ruby}
    return None


@fixer("target")
def bold_target(f):
    """Wrap the word in <b> where it appears exactly once, unconjugated, in kanji or kana.

    A conjugated target (ごまかす in ごまかさないで) is left: where it ends is a guess.
    """
    s, sf = f.get("SentKanji", ""), f.get("SentFurigana", "")
    word, ruby = f.get("VocabKanji", ""), text(f.get("VocabFurigana", ""))
    if not word or BOLD.search(s):
        return None
    for plain, twin in ((word, ruby), (furigana_to_kana(ruby), furigana_to_kana(ruby))):
        if plain and s.count(plain) == 1:
            out = {"SentKanji": s.replace(plain, f"<b>{plain}</b>")}
            if twin and not BOLD.search(sf) and sf.count(twin) == 1:
                out["SentFurigana"] = sf.replace(twin, f"<b>{twin}</b>")
            return out
    return None


# ───────────────── run ─────────────────


def plan(notes):
    """{noteId: (rules fixed, {field: (before, after)})} for every note a fixer changes."""
    changes = {}
    for n in notes:
        original = fields(n)
        f, done = dict(original), []
        for rule, fn in FIXERS:
            if update := fn(f):
                f.update(update)
                done.append(rule)
        diff = {k: (original[k], f[k]) for k in original if f[k] != original[k]}
        if diff:
            changes[n["noteId"]] = (done, diff)
    return changes


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="snapshot, then write the changes")
    ap.add_argument("--skip", type=int, nargs="+", default=[], metavar="ID", help="note IDs to leave as they are")
    args = ap.parse_args()

    changes = plan(n for n in all_notes() if n["noteId"] not in args.skip)
    for nid, (done, diff) in changes.items():
        print(f"── {nid} [{', '.join(done)}]")
        for k, (before, after) in diff.items():
            print(f"  {k}\n    - {before}\n    + {after}")
    print(f"changes: {len(changes)} notes")
    if not args.apply or not changes:
        return 0

    backup = Path(__file__).resolve().parents[2] / "backup"
    subprocess.run([sys.executable, str(Path(__file__).with_name("snapshot.py")), str(backup)], check=True)
    for nid, (_, diff) in changes.items():
        write(nid, **{k: after for k, (_, after) in diff.items()})
    after = {n["noteId"]: fields(n) for n in all_notes() if n["noteId"] in changes}
    wrong = [nid for nid, (_, diff) in changes.items()
             if any(after[nid][k] != a for k, (_, a) in diff.items())]
    print(f"written: {len(changes) - len(wrong)} · mismatched after write: {wrong or 0}")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
