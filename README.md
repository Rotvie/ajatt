# AJATT — my Japanese immersion setup

Configuration and resources for learning Japanese through immersion: watch native material,
mine sentences out of it into Anki, review daily, repeat.

Everything here is what I actually run, kept reproducible so it's useful to someone else.
Take the parts you want — nothing depends on the rest.

Background: [My journey learning Japanese](https://rotvie.github.io/blog/2025/my-journey-learning-japanese/).

> **Platform:** macOS.

## What's here

**The loop** — get material, immerse, mine, review:

| | |
|---|---|
| [`yt-dlp/`](yt-dlp/) | Download material with Japanese subtitles intact |
| [`mpv/`](mpv/) | Watch it, and mine cards straight out of playback |
| [`yomitan/`](yomitan/) | Look words up — and fill word, definition, pitch on the card |
| [`screenshot-mining/`](screenshot-mining/) | Mine from the phone: send a screenshot to Claude Code, get a card with audio and a clean frame |
| [`anki/`](anki/) | Review — the note type, what makes a good card, formatting reference, and scripts for editing the collection safely |

Each folder has its own README with install paths and what the settings do.

## The loop

```
   watch / read            mine                  review
   ──────────────  ───────────────────────  ──────────────
   mpv + subs      Yomitan → Anki card      daily reps
   yt-dlp          mpvacious → audio+image
                           ↑
                    card-formulation policy
```

1. **Get material** — `yt-dlp` with subtitles, or stream straight into mpv.
2. **Immerse** — watch in mpv. Subtitles are copied to the clipboard, where
   [Yomitan](yomitan/) looks them up.
3. **Mine** — when a sentence has exactly *one* unknown word, add it from Yomitan;
   [mpvacious](https://github.com/Ajatt-Tools/mpvacious) attaches the sentence audio,
   screenshot and source a couple of seconds later.
4. **Review** — daily, in Anki.

Away from the desk, step 3 is a [screenshot sent from the phone](screenshot-mining/): an agent on
the Mac finds the video, builds the card and syncs it back.

![The back of a card: furigana, pitch contour, accent number, definition, the frame mpvacious captured, and dictionary links](anki/note-types/sentence-mining-jp/screenshots/card-night.png)


The one non-obvious rule is step 3's **i+1 gate**: a sentence with two or more unknown words
becomes a leech. [`anki/card-formulation/`](anki/card-formulation/) is about why, and what else makes
cards cheap or expensive to review — it's the difference between a collection you keep and
one you abandon.

[`anki/reference/`](anki/reference/) and [`anki/scripts/`](anki/scripts/) are the maintenance
layer: a few thousand mined cards accumulate malformed furigana, stray HTML and half-filled
fields, and fixing that by hand doesn't scale.

## Prerequisites

| Tool | Install | What for |
|---|---|---|
| [mpv](https://mpv.io/) | `brew install mpv` | Watching and mining |
| [yt-dlp](https://github.com/yt-dlp/yt-dlp) | `brew install yt-dlp` | Downloading material |
| [Anki](https://apps.ankiweb.net/) | `brew install --cask anki` | Reviews |
| [Yomitan](https://github.com/yomidevs/yomitan) | Chrome / Firefox extension (no Safari) | Lookups, and the word half of each card |
| Python 3 | preinstalled | The note-type installer |
| [Claude Code](https://code.claude.com/docs/en/overview) and a few more | see [`screenshot-mining/`](screenshot-mining/#setup) | Optional: mining from a screenshot |

## Quick start

```sh
git clone https://github.com/Rotvie/ajatt
cd ajatt

# ---- mpv ----
sh mpv/install.sh                     # config to ~/.config/mpv, fetches scripts incl. mpvacious

# ---- yt-dlp ----
mkdir -p ~/.config/yt-dlp
cp yt-dlp/config.txt ~/.config/yt-dlp/config
$EDITOR ~/.config/yt-dlp/config     # set the -P download path

# ---- Anki ----
# Install the add-ons listed in anki/README.md, restart Anki, leave it running:
python3 anki/note-types/sentence-mining-jp/install.py           # dry run
python3 anki/note-types/sentence-mining-jp/install.py --apply   # note type + deck

# Pitch accent table, read by the scripts that add cards:
curl -o anki/data/accents.txt \
  https://raw.githubusercontent.com/mifunetoshiro/kanjium/master/data/source_files/raw/accents.txt
```

Then set up Yomitan by hand — dictionaries, clipboard monitor, Anki field mapping — per
[`yomitan/`](yomitan/). mpvacious is already pointed at the note type by
`mpv/script-opts/subs2srs.conf`.

### Check it worked

```sh
mpv --version                                    # mpv sees the config dir
mpv <any video>                                  # plays with Japanese subtitles
curl -s localhost:8765 -d '{"action":"version","version":6}'   # AnkiConnect answers
```

In Anki there should be a deck named **Sentence Mining JP**, and `Tools → Manage Note Types`
should list a note type of the same name with 13 fields and two card types. Playing a video in mpv and pressing `Ctrl+n` should create a card; adding a
word from Yomitan's search page should get audio and a screenshot attached within ~2 s.

## What is AJATT?

A language-learning approach built on full immersion: surround yourself with Japanese, mine
sentences from what you consume, and review them with spaced repetition. The details are
adaptable; the immersion isn't.

- [Tatsumoto's guide](https://tatsumoto.neocities.org/blog/table-of-contents.html) — the most
  practical modern write-up, and where most of this tooling comes from
- [Refold roadmap](https://refold.la/roadmap) — a structured, stage-by-stage version

## Dictionaries

Monolingual (JP→JP) dictionaries are the goal; JP→EN is the training wheel.

[Dictionaries](https://www.monokakido.jp/en/dictionaries/app/index.html) (macOS / iOS) —
大辞林, 大辞泉, 新明解 and the NHK accent dictionary in one app, searched together.
[qolibri](https://github.com/ludios/qolibri) does the same for EPWING files.

Online: [Kotobank](https://kotobank.jp) (大辞泉 and 日本国語大辞典) and [Jisho](https://jisho.org). For
sentence mining specifically,
[jpdb](https://jpdb.io) (pitch + definitions + examples) and
[Massif](https://massif.la) (real usage) are the two I use most.

## Other tools

- [Textractor](https://github.com/Artikash/Textractor) — pull text out of visual novels
- [subs2cia](https://github.com/dxing97/subs2cia) — condense audio for passive immersion
- [VPNGate](https://www.vpngate.net/en/download.aspx) — reach region-locked Japanese content

## For agents

[`AGENTS.md`](AGENTS.md) is the entry point — what's authoritative, the safe-edit workflow
for the Anki collection, and what's still open. `CLAUDE.md` is a symlink to it. A Claude
Code skill in `.claude/skills/` loads the deck's rules automatically; other harnesses read
`AGENTS.md` and use the same scripts.

## Licence

[MIT](LICENSE).
