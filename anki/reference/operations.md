# Operations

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
