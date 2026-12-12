# Furigana and pitch conventions

## Bracket notation

Anki's `furigana:` filter turns `漢字[かな]` into `<ruby>`. "Ruby" and "furigana" mean the
same thing here.

A **space precedes every kanji run that does not start the string** — that is how Anki
delimits words:

```
目指[めざ]す              single run at the start, no space
押[お]し 入[い]れ          space before 入
ずる 休[やす]み           space before 休
付[つ]け 焼[や]き 刃[ば]
```

Kana-only words carry **no brackets at all**: `VocabKanji あっさり` / `VocabFurigana あっさり`.

## Building furigana

`scripts/furigana.py::align(word, reading)` distributes a kana reading over a word.

```python
align("目指す", "めざす")        # 目指[めざ]す
align("打ち明ける", "うちあける")  # 打[う]ち 明[あ]ける
align("あっさり", "あっさり")     # あっさり   (unchanged, no kanji)
align("食べる", "たべ")          # None       (cannot align -> skip the note)
```

`align` returns `None` when the reading does not fit the word. **Skip that note**; never
force a value.

Known limit: a single kanji run that is really two words is ambiguous. `慈悲深い` /
`じひぶかい` yields `慈悲深[じひぶか]い`, while the deck sometimes stores
`慈悲[じひ] 深[ぶか]い`. Both render acceptably; the joined form is the convention. Not worth special-casing.

## Pitch accent

`VocabPitchPattern` is HTML and is **content, not styling**:

```
ム<span style="text-decoration:overline;">ク</span>ꜜイ・ム<span ...>クイ</span>
```

The overline marks high pitch and `ꜜ` marks the drop. Stripping the tags destroys the
information. Any HTML-cleaning pass must exclude this field.

`VocabPitchNum` is the accent number the template's colouring script reads. Look it up with
`scripts/accentdb.py`, which reads the [kanjium](https://github.com/mifunetoshiro/kanjium)
table. Matching, in order — it never guesses across readings that disagree:

1. `(word, reading)` — reading from `furigana_to_kana(VocabFurigana)`
2. `(word, "")` — kana headwords store a blank reading column
3. word only, **and only when every reading of that word shares one accent**
   (`脅かす` is おどかす=0,3 vs おびやかす=4, so it is refused)

If `VocabFurigana` has no ruby, `furigana_to_kana` returns the kanji — treat that as
"no reading", not as a reading, or matching silently fails.

Older notes may already hold the number inside `VocabPitchPattern`; see
[`maintenance.md`](maintenance.md#reading-the-number-from-vocabpitchpattern).

## Sentence formatting

`SentKanji` is plain Japanese. Two things that must never appear in it:

- **ruby** — leaks the reading onto the card front
- **MeCab token spaces** — `実は 　 あんた かなり 評判 に なっ てた` should read
  `実は　あんたかなり評判になってた`

ASCII spaces between Japanese characters are tokenizer residue and should be removed.
Ideographic (`　`) and EN (` `) spaces are real and appear in clean notes — keep them.
