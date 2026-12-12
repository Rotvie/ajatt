# Mining from a screenshot

Watching on the phone, away from mpv and Yomitan? Pause on a line, send the screenshot to
[Claude Code](https://code.claude.com/docs/en/overview) running on your Mac, and get a
finished card: the one unknown word, its reading and Japanese definition, the sentence
audio, a clean frame, and a link back to the second it was said.

| You send | You get |
|---|---|
| ![A paused video with the title, the time and a Japanese subtitle visible](images/screenshot-in.png) | ![The back of the card: furigana, reading, definition, the same frame without player controls, and the source](images/card-out.png) |

*Drawn example; the video does not exist. The card uses this repo's real template.*

It complements [`mpv/`](../mpv/) rather than replacing it. At the desk, mpvacious is faster.

## How it works

```
 phone                      Mac (Claude Code, in this repo)                    phone
 ─────────────────────      ─────────────────────────────────────────────      ──────────
 pause → action button  →   read title, time, sentence → find the video    →   sync Anki
 → paste → send             → one unknown word? → audio + frame → Anki         → review
```

The title and the time in the screenshot are enough to find the video; no link needed. The
player buttons in your screenshot do not matter, because the image on the card is taken
from the video. The agent's side, step by step, is in [`procedure.md`](procedure.md).

## Setup

Do the [Quick start](../README.md#quick-start) first, at least the Anki part. Then:

**1. Tools**

```sh
brew install yt-dlp ffmpeg imagemagick whisper-cpp jq
mkdir -p ~/.cache/whisper.cpp
curl -L -o ~/.cache/whisper.cpp/ggml-large-v3-turbo.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo.bin   # ~1.6 GB
```

Whisper finds where the sentence starts and ends. Without it you still get cards, with no audio.

**2. Claude Code on the Mac, reachable from the phone**

Start Claude Code inside this repo, so the skill in `.claude/skills/` loads, and connect the
session to the Claude app on your phone with
[Remote Control](https://code.claude.com/docs/en/remote-control).

**3. Tell it your level**

The agent decides which word is unknown from two things: your level and what is already in
your deck. Say it once at the start of a session ("my level is N2"), or write it in
`~/.claude/CLAUDE.md`, which is yours and is not in this repo.

**4. The iPhone button** (optional; a normal screenshot works too)

In the Shortcuts app, make a shortcut with three actions:

1. `Take Screenshot`
2. `Copy to Clipboard`
3. `Open App` → Claude

Assign it in Settings → Action Button → Shortcut. On an iPhone without that button, use
Settings → Accessibility → Touch → Back Tap. If pasting the image does not work, replace
action 2 with `Save to Photo Album` and attach it from there.

## Using it

1. Pause while the line is on screen. Tap once so the **title** and the **time** show.
2. Press the button, paste into the session, send. The first time in a session, add "mine this".
3. The agent replies with the word it picked, what it saved and what it left empty.
4. Sync Anki on the phone. New cards wait in the new-card queue, so search for the word if
   you want to see it right away.

| What happens | Why |
|---|---|
| It names two words and saves nothing | The sentence has two unknowns. Say which one you already know, or skip it: see the [i+1 gate](../anki/card-formulation/) |
| The card has no audio | Nobody says the line (it is only on-screen text), or the video was not found |
| The card shows your screenshot, buttons included | The video was not found. Send the link |
| Nothing is saved | Anki is closed or the Mac is asleep |

If a line still makes no sense with the word explained, ask about it in the same session. What
you missed is often a different word, and that one is worth a card too.

## What it does not do

- It only reaches videos yt-dlp can open. Streaming services with DRM give a card from the
  screenshot, with no audio.
- It can be wrong about what you know. Delete the card if you knew the word.
- The clips and frames are for your own reviews. Do not publish a deck made of them.
