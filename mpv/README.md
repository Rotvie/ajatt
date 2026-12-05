# mpv

[mpv](https://mpv.io/) is where immersion happens: subtitles, instant dictionary lookups,
and card creation straight out of playback via
[mpvacious](https://github.com/Ajatt-Tools/mpvacious).

## Install

```sh
sh mpv/install.sh            # copies the config to ~/.config/mpv and fetches mpvacious
```

`MPV_HOME=/other/dir sh mpv/install.sh` to target somewhere else.

The script copies `mpv.conf` and `script-opts/`, then fetches
[mpvacious](https://github.com/Ajatt-Tools/mpvacious) **v26.7.28.0**, pinned because its config
keys and bindings change between releases. Nothing third-party is checked in here, so it keeps
its own licence. Everything else is stock mpv.

Re-running the script **overwrites** `~/.config/mpv/script-opts/subs2srs.conf` with the one
here. mpvacious needs `ffmpeg` only if `use_ffmpeg=yes`; by default mpv encodes the media.

## What's here

```
install.sh            copy config + fetch mpvacious
mpv.conf              player settings
script-opts/          subs2srs.conf — mpvacious
```

`mpv.conf` sets the subtitle font to Kaiti SC (Chinese brush style, ships with macOS; some kanji take
Chinese glyph forms — `Hiragino Kaku Gothic Pro` is the Japanese alternative),
points mpv at Homebrew's `yt-dlp` so `mpv <YouTube URL>` streams, resumes where you stopped,
and saves screenshots as PNG to `~/Downloads`.

The live `subs2srs.conf` may be mpvacious's full default file; it must set the same values as
the short one here, which lists only what differs or matters.

## mpvacious

[mpvacious](https://github.com/Ajatt-Tools/mpvacious) cuts sentence audio and a screenshot
out of playback and writes them to Anki through AnkiConnect. **Anki must be running.**

It does not look words up. The word, definition, furigana and pitch come from
[Yomitan](../yomitan/); mpvacious attaches media to the card Yomitan just made.

### Mining loop

1. Play a video with Japanese text subtitles. Each line is copied to the clipboard as it
   appears (`autoclip=yes`) and shows up in Yomitan's search page.
2. Pause on a line with one unknown word. `Shift` + hover it in Yomitan, click **＋**.
3. Within ~2 s mpvacious spots the new card and adds `SentAudio`, `Image` and `Source`.
   If it doesn't, `Ctrl+m` in mpv.

`Ctrl+n` makes a sentence-only card without Yomitan.

### `script-opts/subs2srs.conf`

Only the settings that matter are set; everything else is an upstream default.

| Setting | Value | Why |
|---|---|---|
| `deck_name` / `model_name` | `Sentence Mining JP` | The [note type](../anki/note-types/sentence-mining-jp/) |
| `sentence_field` | `SentKanji` | Yomitan fills it too; mpvacious keeps Yomitan's `<b>` on the target word |
| `audio_field` / `image_field` | `SentAudio` / `Image` | Filled only if empty — Yomitan must leave them blank |
| `vocab_field` / `vocab_audio_field` | `VocabKanji` / `VocabAudio` | |
| `miscinfo_field` | `Source` | Show, episode, timestamp. Keeps `Notes` free |
| `secondary_field` | *(empty)* | No English sentence field |
| `autoclip` | `yes` | The hand-off to Yomitan. `Ctrl+t` toggles |
| `enable_new_note_timer` | `yes` | Auto-attaches media to Yomitan's card |
| `snapshot_format` | `avif` | Homebrew mpv/ffmpeg have **no webp encoder** — webp gives no image |
| `audio_padding` | `0.5` | Added to both ends: clip is 1 s longer |

The config is re-read before every card, so edits apply without restarting mpv. Pads are
not applied to timings set by hand in the menu.

## Key bindings

Stock mpv bindings, plus mpvacious's (v26.7.28.0, from its `main.lua`):

| Key | Does |
|---|---|
| `a` | mpvacious menu — set clip start/end by hand for lines with bad timing |
| `Ctrl+n` | New card from the current line |
| `Ctrl+m` | Add audio + screenshot to the last added card (fills empty fields) |
| `Ctrl+M` | Same, but **overwrites** — e.g. to redo a clip after changing `audio_padding` |
| `Ctrl+t` | Toggle clipboard autocopy |
| `Ctrl+c` | Copy the current line by hand |
| `H` / `L` | Previous / next subtitle |
