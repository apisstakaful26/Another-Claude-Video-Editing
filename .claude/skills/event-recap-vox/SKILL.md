---
name: event-recap-vox
description: >-
  "Event Recap Vox": a locked 9:16 style for brand-activation / event recap videos (booth, pop-up, festival,
  launch, roadshow), copied from a festival recap reference (Dec 2026). A host from the brand walks the event with the
  product in hand and asks guests quick questions; the interview audio is the spine while the picture cuts every
  0.4–1.5 s between the speaker in sync and event B-roll. One-phrase captions in Montserrat 800 warm yellow
  #F4DE18 at 71 % height with a soft shadow (no stroke, no animation). Mostly hard cuts on the voice, broken by
  collage moves: torn-paper photo bursts, a photo-card pop stack, zoom-blur pushes, a whip-spin with the product at
  the lens. A one-word-answer montage near the end and a product hero close as the last shot. Footage grade
  untouched, upbeat light bed under the voice, soft paper/shutter SFX, −14 LUFS. Use whenever the student says
  "Event Recap", "Event Recap Vox", "vox pop", "style recap event", "macam video festival / booth tu", or asks for
  a 9:16 event or booth recap with street interviews, even without naming it. Built with HyperFrames; renders the
  real MP4.
compatibility: >-
  Claude Code or Codex with shell access. Needs ffmpeg/ffprobe, Python 3 with numpy and soundfile (faster-whisper
  for captions), Node 18+ (npx hyperframes@0.8.216). Run `bash setup.sh` once.
---

# Event Recap Vox

The look is in `references/style-dna.md` (measured from the reference, frame by frame). The commands, the EDL
format and the gotchas are in `references/pipeline.md`. Read both before planning.

`template/` is a data-driven worked example: `edl.json` (shots, transitions, dialog bites, captions, audio)
is the only file you edit. `scripts/build.py` turns it into `index.html`. Copy the template, swap in the student's
footage and edit the data; never hand-write `index.html` (the next build overwrites it).

Each new video keeps the identity below and finds **its own question set and its own signature move placement**.
The reference spent its moves on "where we are" (stack), "the question" (torn) and "product at the lens" (spin);
a booth video might put the torn burst on the queue, a launch on the reveal. Don't paste the last video's order.

## Locked identity

| Layer | Rule |
|---|---|
| Inputs | Handheld 9:16 (or 16:9 to crop) phone/camera clips from one event: the host's interview takes (host + guest in frame, product in hand), plus B-roll: venue wide, signage, crowd, the activity, the booth, product in hands, product close-ups. Optional: the student's song, logo. Probe every file (HDR iPhone HLG gets tone-mapped by `prep.py`). |
| Format | 1080×1920, 30 fps, SDR BT.709. 15–40 s (the reference is 28.7 s). |
| Spine | The interview **audio** runs continuously: bites cut tight (pauses ~0.12 s, never inside a word), ambience kept. Picture follows the words, not the other way round. |
| Pace | Median shot ~0.6 s; 1.2–2.0 s only for a shot that holds a full answer in sync. Cut on the voice: every new phrase is a chance for a new picture. |
| Structure | Hook (host to camera, product up, "kami kat [event]") ≤ 1.5 s → where / with whom over fast B-roll → brand line → 2–3 questions, each answered in sync with B-roll cut-aways → **one-word answer montage** (one person/place per word, ~0.8 s) → product hero close as the last shot. |
| Captions | One spoken phrase (1–4 words, ≤ 24 chars), sentence case with punctuation. Montserrat 800, 56 px, centred, top y = 1330, colour `#F4DE18` (swap for the brand colour only if it stays a warm, high-contrast yellow/orange). No stroke, soft dark shadow, hard in/out on the voice. No keyword highlight, no emoji, no second tier. |
| Moves | Mostly hard cuts. About 1 cut in 4–5 gets a move: `stack` (photo-card pop, 3–5 stills), `torn` (torn-paper strips, 3–5 stills), `push` (zoom-blur), `spin` (whip-spin, best when the product comes at the lens), `whip` (sideways). Never the same move twice in a row; at most 2 torn and 1 stack per 30 s. Stills come from the student's own footage. |
| Picture | Footage grade untouched: no tint, LUT, vignette or overlay. Every shot drifts slowly (scale 1.00→1.05). Product visible in the first second and in the last shot. |
| Sound | Voice −16 LUFS (cleaned), music ~19 dB under the voice and ducked 5 dB more while someone talks (student's track or the synthesised indie bed), soft SFX on the collage moves only, mix −14 LUFS / −1 dBTP. |
| End | No end card by default: the last image is the product. If the student wants one, `end.enabled: true` shows the logo + URL on the caption colour for 1.6 s. |
| Brand | Only the student's brand, product, event and handle. The reference's brand, festival and people are never used. |

## Storyboard first (must)

Make storyboard frames with `storyboard-frames` (`.claude/skills/storyboard-frames/`) before any MP4 render: one
still per beat (hook, each question, each move at its peak, the montage, the last shot), on numbered sheets. Refine
frame by frame, re-snapshot only what changed, and render only after the student replies "ok storyboard".

## Workflow

1. **Look at the inputs.** Probe everything; make contact sheets; transcribe each interview take
   (`npx hyperframes transcribe` or faster-whisper). Note the best answers, the funniest lines, the product moments.
2. **Plan** (needs an "ok" before building). If there is no script yet, use `vgc-master-knowledge` for the hook and
   the question set. Show the student: the dialog selects (bite order), a beat table `time | words | picture | move`,
   and what is missing (e.g. no product close-up, no venue wide).
3. **Project.** `cp -r .claude/skills/event-recap-vox/template work/<name>`, then in `edl.json`:
   1. `dialog`: the bites in story order (`src`, `in`, `out`). Run `python3 scripts/audio.py dialog work/<name>`.
   2. `python3 scripts/captions.py work/<name> --lang ms --prompt "<brand>, <event>, <place>"`; fix names by hand.
   3. `shots`: lay pictures over the dialog, using `sync: <bite>` for on-camera speakers and `src`/`in` for B-roll;
      the shot durations must add up to the dialog length (+ `tail`). Choose the moves.
   4. `python3 scripts/prep.py work/<name>` (cuts shots, grabs stills), `python3 scripts/audio.py mix work/<name>`,
      `python3 scripts/build.py work/<name>`.
4. **Check.** `cd work/<name> && npx --yes hyperframes@0.8.216 check` must show 0 errors.
5. **Storyboard**, then **render** to `output/<name>_9x16.mp4`, copy the approved sheet to
   `output/<name>_storyboard.jpg`, and verify with ffprobe + ebur128 (≈ −14 LUFS). Commands in the pipeline file.

No footage yet? `python3 scripts/placeholders.py work/<name>` makes labelled colour-field clips that the
template's `edl.json` already points at, so the whole style can be previewed and rendered before the shoot.
