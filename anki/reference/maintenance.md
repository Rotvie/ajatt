# Maintaining the deck

For editing notes that already exist. You do not need this file to add a card. The safe-edit
steps (snapshot, dry run, verify) are in [`AGENTS.md`](../../AGENTS.md); they caught every
problem listed here. When a rule cannot decide, skip and report rather than guess.

## Data problems worth checking for

| Symptom | What it is |
|---|---|
| Ruby inside `SentKanji` | Readings leaked onto the card *front*, defeating the point of a recognition card |
| `SentKanji` and `SentFurigana` swapped | The plain sentence is in the furigana field and vice versa |
| Ruby inside `VocabKanji` | The furigana string got written into both vocab fields |
| `X[reading,lemma]` brackets | MeCab lemma leaked into the furigana; see [below](#comma-inside-a-furigana-bracket-two-different-things) |
| `<divstyle=` `<bodystyle=` `<imgsrc=` | Pasted from a Qt editor, which ate the space before the first attribute. Browsers treat these as unknown elements and render the text anyway, so they are invisible until you grep |
| Images inside `VocabDef` | Render inline in the definition instead of the image block, bypassing the styling |
| HTML / `&nbsp;` inside `VocabKanji` | Shows up inside `【…】` and corrupts links built from the field |

## Traps

- **Comparing "stripped" text is not a safety check.** Verifying two fields match after
  removing ruby passes trivially when one side has no ruby — and would delete the only copy
  of the readings. Require the ruby to be *present and identical*.
- **A field can hold the other field's value.** Check both directions before deciding which
  one is wrong.
- **Dictionary brackets are not all furigana.** For loanwords 【…】 holds the foreign
  etymology — `マンネリズム【mannerism】`. Taking it as the word writes Latin text into a
  Japanese field.
- **One regex, two meanings.** `X[a,b]` and `X[a, b]` differ only by a space and mean
  completely different things. A rule that ignores the separator destroys real data while
  fixing junk.
- **Verifying against an old snapshot flags earlier passes.** Scope each comparison to the
  fields the current pass writes.
- **Date-named snapshots overwrite each other.** Timestamp to the second.
- **Anki renders `{{…}}` inside `shared.js` too, comments included.** A comment naming
  `{{FrontSide}}` got the whole front pasted into the script and broke every card back.
  Never write double braces in the script; render a card and check for JS errors after
  every template install.

## Comma inside a furigana bracket: two different things

Do not treat these alike. The separator is the tell:

| Form | Meaning | Action |
|---|---|---|
| `X[reading,lemma]` — **no** space | MeCab lemma leaked in | keep the first value: `守[まも,まもる]` → `守[まも]` |
| `[,lemma]` — no space, empty first | kana word, nothing to annotate | delete the whole bracket: `する[,する]` → `する` |
| `X[a, b]` — **space** after comma | genuine alternative readings | **leave alone** |

Where the same base appears cleanly elsewhere in the deck, it is the first value that
matches — that is why it is kept.

The space-separated form is real data — `筒[とう, つつ]`, `経緯[けいい, いきさつ, たてぬき]`,
`鋼[こう, はがね]`. A rule that ignores the separator destroys it while fixing the leaks.

Regex that matches only the leak:  `\[([^\]]*?,(?!\s)[^\]]*)\]`

## Reading the number from VocabPitchPattern

`VocabPitchPattern` already encodes the accent number, so it rarely needs looking up.
`scripts/pitchnum.py::derive(pattern)` reads it.

```
カ<span ...>バ</span>ꜜウ    -> 2    morae before the downstep
<span ...>に</span>ꜜんむ    -> 1
ツ<span ...>イキュー</span>  -> 0    no downstep = 平板
```

Details that matter:

- the downstep is `ꜜ` (U+A71C) and also appears as the entity `&#42780;`
- `°` is a nasal-g marker, **not a mora** — counting it inflates the number by one
- small `ゃゅょ` combine with the preceding mora; `ー`, `っ`, `ん` each count as one
- some stored numbers use fullwidth digits (`０`); normalise with NFKC before comparing
- entries may list several accepted accents (`ムクꜜイ・ムクイ`). **Take the first** — that
  is the deck's convention. `derive(..., strict=True)` refuses ambiguous ones instead.

## Checking pitch against the table

Use it as an audit as well as a source: a pattern-derived value and the table agreeing is
what makes a bulk fill trustworthy.

Known disagreement classes (do not bulk-overwrite on a mismatch):

- **different reading, both correct** — `経緯` as イキサツ[0] vs ケイイ[1]
- **corrupt `VocabPitchPattern`** — `貪る` stored as `ボꜜル・ムサボꜜル`, first variant a fragment
- **pattern missing its downstep** — `湯呑み`, `高嶺の花` derive 0, dictionary disagrees
- **the table itself can be wrong** — `はにかむ` is [3]; the table says 1

## Environment

- Anki profile: whatever `getActiveProfile` returns. Check it before writing, so a
  script never edits the wrong collection.
- Deck and note type: both named **Sentence Mining JP**; one deck, no subdecks
- Every note has a Recognition card. Production is gated on `MakeProductionCard` (`y`);
  it is set on a hand-picked subset of mature, common words (JPDB rank ≤ 10k), not on all notes
- Check which add-ons are installed before assuming a field is auto-generated.
  If there is no pitch-accent or furigana add-on, anything that looks auto-filled
  was done by hand or by a script.

## Invariant worth checking

**Card count must not change on a template edit.** Cards = notes + notes with
`MakeProductionCard` set. If a template edit changes the count, the
`{{#MakeProductionCard}}` gate on the Production front was broken and Anki has generated
a second card per note. Check before and after every template write:

```python
len(anki("findCards", query='note:"Sentence Mining JP"'))
```

## Backups

Take the field snapshot before any bulk edit ([`AGENTS.md`](../../AGENTS.md)); it allows an
exact revert, field by field. Before anything structural, also export the whole deck, with
media and scheduling:

```python
anki("exportPackage", deck="Sentence Mining JP",
     path="/absolute/path/deck-YYYY-MM-DD.apkg", includeSched=True)
```

## Templates

Edit the files in the [note type](../note-types/sentence-mining-jp/) and run `install.py`.
Template and CSS edits sync normally. Adding, removing or renaming a *field* is a schema
change and forces a one-way full sync to AnkiWeb.

Anki silently ignores unknown template filters, so a stale `{{morphHighlight:…}}` fails
without an error. A card that renders does not prove that a filter works.

## Verifying a rendered card

`cardsInfo` returns the fully rendered `question` and `answer` HTML — the only way to
check what a card actually produces without opening Anki:

```python
cid = anki("findCards", query=f"nid:{note_id}")[0]
html = anki("cardsInfo", cards=[cid])[0]["answer"]
```

## Telling your edits from the user's

`noteId` is the creation time in milliseconds; `mod` is the last-modified time in seconds.
A cluster of notes modified ~30 seconds apart is a human clicking through the browser; a
script writes hundreds within a second. Use this before blaming a script — or an add-on —
for an unexpected change.
