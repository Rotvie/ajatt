# Screenshot to card: the agent's side

For the agent that receives a screenshot. This file covers only what a screenshot adds. What
a field holds and how a note is added is in
[`../anki/reference/adding-cards.md`](../anki/reference/adding-cards.md); read it first.

"Mine this", or a screenshot alone, authorizes adding the card. Ask only when blocked.

**Given only a word,** find a real sentence that uses it: in the video the learner is watching,
or with a search. Then continue from step 2. Never invent a sentence.

**Asked to choose the words,** take them from the captions of videos already mined, linked in
the `Source` of the newest cards. Step 2 decides what counts as a target; skip sentences with
two. Then continue from step 4, and say in the report that you chose them.

## 1. Read the screenshot

Take the sentence, title, channel, time and duration. Flag text you cannot read; never fill
it in. Player controls may cover part of the line: complete it from the clean frame in step 4.

## 2. Pick the target

The target is the **one** word that is above the learner's level and not in the deck. If you
do not know the level, ask once. Search the deck by dictionary form *and* by kanji, because a
related card (飢える) changes how guessable a word (飢餓) is. A kanji hit is not a word hit:
a card for 漆黒 does not make 漆 (うるし) known. Count a word as known only when the word
itself, with its reading, is in the deck or below the level.

- **None:** no card. Say so.
- **Two or more:** no card yet. Name them, say which you would card and why, and wait.
- **Already in the deck,** as a word or as a sentence: report it, add nothing.

## 3. Find the video

```sh
yt-dlp --ignore-config --flat-playlist \
  --print '%(id)s | %(duration)s | %(channel)s | %(title)s' "ytsearch5:<visible title>"
```

- Search the title alone. Adding the channel handle can return nothing.
- Confirm by title, channel and duration, not by rank: the right video can be fifth. Durations
  may differ by a second.
- `--ignore-config` matters here. The learner's config may embed thumbnails and subtitles or
  read browser cookies, and any of those can break a short download.
- A screenshot with no title may come from the same video as the last one. Check its captions
  before asking.

No confident match: use the screenshot as the image, leave the audio empty, and say so.

## 4. Get the audio and the frame

Work in a temporary folder, never in the repo. `T` is the time in seconds.

```sh
U="https://www.youtube.com/watch?v=<id>"
yt-dlp --ignore-config --skip-download --write-subs --write-auto-subs --sub-langs ja \
  --sub-format json3 -o "cap.%(ext)s" "$U"
yt-dlp --ignore-config -f ba --download-sections "*$((T-10))-$((T+12))" \
  --force-keyframes-at-cuts -o "audio.%(ext)s" "$U"
yt-dlp --ignore-config -f "bv[height<=720]" --download-sections "*$((T-5))-$((T+9))" \
  --force-keyframes-at-cuts -o "video.%(ext)s" "$U"
```

**Sentence.** Automatic captions mishear words (課して → 貸して). Trust the on-screen text for
the spelling and the audio for what is said. When the two differ, the card takes what is
said, so that the text matches the audio. Start and end where the on-screen line does; add a
neighbouring clause only if the line makes no sense without it.

**Audio.** Find the bounds, cut, then check the cut:

```sh
ffmpeg -i audio.webm -ar 16000 -ac 1 a16.wav
whisper-cli -m ~/.cache/whisper.cpp/ggml-large-v3-turbo.bin -l ja -ml 1 -f a16.wav
ffmpeg -ss <start> -to <end> -i audio.webm -map 0:a:0 \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11" -ar 44100 -ac 1 -b:a 64k clip.mp3
```

- Whisper's times can be off by half a second. Cut in the silence around the sentence, with
  up to 0.3 s of padding.
- Whisper drops fillers (こう, まあ, その, あの, えっと) unless prompted. Transcribe the sentence
  with `--prompt "えーと、あの、まあ、こう、その、えー、"` and keep every filler it hears: the
  card's text must match the audio.
- Transcribe `clip.mp3` again. It must hold exactly the sentence. Mumbled speech may come out
  wrong at full speed; slow a copy down with `atempo=0.7` before deciding that the cut is bad.
- If nobody says the line, leave `SentAudio` empty and write テロップ in `Source`.
- Leave `VocabAudio` empty. A word cut out of a sentence is not a clean recording.

**Frame.** Take it while the sentence is on screen, look at it, then compress it:

```sh
ffmpeg -ss <offset> -i video.mp4 -frames:v 1 frame.png
magick frame.png -resize 480x -quality 60 frame.webp
```

## 5. Add, check, sync

Build the fields as in `adding-cards.md`, pitch number included. `Source` is the channel, title, time and the link
with `&t=<seconds>`. If the sentence is too short to make sense alone, put one line of context
in `Notes`, in Japanese.

```python
# sys.path as in adding-cards.md
from anki import store_media, add_note, sync

fields["SentAudio"] = f"[sound:{store_media('clip.mp3', 'show-word-videoid-0214.mp3')}]"
fields["Image"] = f'<img src="{store_media("frame.webp", "show-word-videoid-0214.webp")}">'
nid = add_note(fields)
sync()                          # without this the card never reaches the phone
```

Name media files in lowercase ASCII with hyphens, as above: romaji for the word, no kana or
kanji. Store the media before adding the note, so that no card points to a missing file. Before
`sync()`, read the note back and run `lint.py --added 1`, as `adding-cards.md` says.

If the deck had no notes before this one, ask whether it is new before you sync. A new deck is
fine. If the learner expected cards there, it is the wrong profile or an emptied collection,
and syncing could spread the loss to the phone.

## 6. Report

One line per card: the word, what was saved, what is empty and why. Remind the learner that
the phone needs its own sync.
