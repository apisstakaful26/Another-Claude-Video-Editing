# Event Recap Vox: pipeline reference

## Contents
1. [Files](#1-files)
2. [edl.json](#2-edljson)
3. [Commands](#3-commands)
4. [Planning the cut](#4-planning-the-cut)
5. [Moves in detail](#5-moves-in-detail)
6. [Audio](#6-audio)
7. [Render and verification](#7-render-and-verification)
8. [Gotchas](#8-gotchas)

## 1. Files
```
.claude/skills/event-recap-vox/
  SKILL.md                    locked identity + workflow
  references/style-dna.md     what the reference does, measured
  references/pipeline.md      this file
  scripts/prep.py             cut shots (1080x1920 30 fps SDR, handles), grab burst stills, resolve sync shots
  scripts/audio.py            dialog spine (dialog.wav) and final mix (mix.wav, -14 LUFS)
  scripts/captions.py         faster-whisper word times -> caption chunks in edl.json
  scripts/build.py + page.html   edl.json -> index.html (HyperFrames root composition)
  scripts/placeholders.py     labelled colour-field clips for previewing without footage
  template/edl.json           worked example (20 s, placeholder media, Malay captions)
  template/assets/fonts/      Montserrat 700 / 800 (OFL)
```
Paths inside `edl.json` are relative to the project folder (`work/<name>/`). Put the student's files in
`input/` at the repo root and refer to them as `../../input/<file>`, or copy them into `work/<name>/input/`.

## 2. edl.json
```jsonc
{
  "project": "kopi-roadshow",          // used for the <title>
  "brand": { "caption": "#F4DE18" },   // caption colour
  "caption_top": 1330,                 // px from the top
  "audio": "assets/audio/mix.wav",     // written by audio.py mix
  "music": "../../input/song.mp3",     // or null for the synthesised bed; "music_in": 12.0 to start later in the song
  "bpm": 112, "music_under_db": 19,    // synth bed tempo; music level under the voice
  "dialog": [                          // the spine, in story order
    { "src": "../../input/IMG_0412.MOV", "in": 3.42, "out": 5.10 },              // host: "Hai semua, kami kat ..."
    { "src": "../../input/IMG_0415.MOV", "in": 11.8, "out": 13.0, "gap": 0.2 }   // gap after this bite (default "gap": 0.12)
  ],
  "dialog_offset": 0,                  // when the dialog starts on the timeline
  "shots": [                           // laid end to end; durations must cover the dialog
    { "sync": 0, "dur": 1.5 },                                         // speaker of bite 0, lips in sync
    { "src": "../../input/IMG_0420.MOV", "in": 2.0, "dur": 0.8 },      // B-roll (hard cut)
    { "src": "../../input/IMG_0421.MOV", "in": 0.5, "dur": 1.0, "fx": "stack",
      "stills": [ { "src": "../../input/IMG_0430.MOV", "t": 1.2 }, { "from": "sh02", "t": 0.3 }, "assets/img/own.jpg" ] },
    { "src": "../../input/IMG_0440.MOV", "in": 4.0, "dur": 0.8, "fx": "push", "push": 1.08 }
  ],
  "captions": [ { "start": 0.10, "end": 1.50, "text": "Hai semua, kami kat sini" } ],  // written by captions.py
  "titles": [ { "start": 34.45, "end": 38.9, "text": "Nama Tempat", "sub": "Pizza & Drinks", "top": 300 } ],  // optional venue tag: 92 px caption colour + white sub-line, pops in; place it over a dark, calm part of the frame (never on a yellow subject)
  "sfx": [ { "t": 18.2, "kind": "pop", "gain": 0.8 } ],            // optional extra SFX: push | spin | whip | rip | click | pop
  "end": { "enabled": false, "dur": 1.6, "logo": "assets/img/logo.png", "name": "NAMA BRAND", "line": "namabrand.com" },
  "tail": 0                            // extra seconds after the last shot (end card time)
}
```
Shot keys: `src` + `in` (source seconds) or `sync` (bite index); `dur`; `fx` = the move **into** this shot
(`cut` default, `push`, `spin`, `whip`, `torn`, `stack`); `stills` for torn/stack; `push` = drift scale over the
shot (default 1.05; `1` for none; below 1 pulls out); `drift_x` px sideways; `note` is free text for the plan.
`prep.py` adds `clip`, `handle`, `_cut` and resolves `stills` to JPG paths (`stills_src` keeps what you wrote).

A sync shot's in-point is computed: `in = bite.in + (shot start − bite start on the timeline)`, so a sync shot
may start before or after its bite and still be in sync. If the shot starts before the source has picture, prep
stops with a message: move the cut. Use `"video": "<file>"` on a bite whose picture lives in another file
(e.g. a lav recorder track).

## 3. Commands
Run from the repo root (`SK=.claude/skills/event-recap-vox`, `P=work/<name>`):
```bash
cp -r $SK/template $P                     # once
python3 $SK/scripts/placeholders.py $P    # only to preview without footage
python3 $SK/scripts/audio.py dialog $P    # dialog.wav + each bite's "at"
python3 $SK/scripts/captions.py $P --lang ms --prompt "NamaBrand, Nama Event"   # or --words words.json
python3 $SK/scripts/prep.py $P            # re-cuts only shots whose src/in/dur changed (--force for all)
python3 $SK/scripts/audio.py mix $P
python3 $SK/scripts/build.py $P
cd $P && npx --yes hyperframes@0.8.216 check
```
After any edit to `edl.json`: re-run `prep.py` (if shots changed), `audio.py mix` (if timing or moves changed;
SFX follow the moves) and `build.py`.

## 4. Planning the cut
1. Transcribe every interview take; list the usable answers with their in/out. Pick 2–3 questions with the best
   answers, then the one-word question (ask the student to shoot it if they didn't: "Satu perkataan untuk vibe hari ni?").
2. Order the bites: hook → where/who → brand line → Q1 + answers → Q2 + answers → one-word montage → last line.
   Cut every pause to ~0.12 s; never cut inside a word (check the envelope, Whisper drifts 0.2–0.3 s).
3. Picture over each bite: start in sync on the speaker, cut away to B-roll after 0.6–1.2 s, come back to sync
   for the punchline. Each new phrase may get a new picture. The montage uses one face/place per word.
4. Pick 3–6 moves for a 20–30 s video, each on a moment that earns it (see `style-dna.md` §4).
5. Show the beat table and wait for "ok".

## 5. Moves in detail
| fx | Timing (t = shot start) | Notes |
|---|---|---|
| `push` | outgoing scales 1→1.38 + blur 16 px over t−0.2…t+0.25; incoming 1.3→1, blur 18→0, fades in over 0.32 s | air SFX at t−0.3 |
| `spin` | outgoing rotates 0→−24°, 1→1.55, blur; incoming 18°→0, 1.5→1 over 0.36 s | best when the outgoing shot ends with the product at the lens |
| `whip` | outgoing xPercent 0→−38 + blur; incoming 42→0 over 0.3 s | for activity / energy beats |
| `torn` | n strips slap in every 0.1 s from t−0.12−0.1n; the last strip nearly fills the frame; cut at t | strips alternate horizontal / vertical, white torn-fibre edge, drop shadow; a paper rip per strip |
| `stack` | n cards pop every 0.17 s from t−0.18−0.17n (scale 0.55→1, back-out), the last one zooms to fill at t−0.16 | stills: wides and faces from the same event; a shutter click per card |
The torn and stack layouts are random but seeded (`"seed"` in edl.json): change the seed for a different layout.
Stills should differ from the shots right before and after the move.

## 6. Audio
- `audio.py dialog`: per bite ffmpeg cut, mono, 12 ms fades, gaps, then `highpass 80, afftdn nr 8, compressor 2.5:1,
  loudnorm −16`. Writes `dialog_dur` and each bite's `at` into edl.json.
- `audio.py mix`: music RMS set 19 dB (`music_under_db`) under the speech RMS, a further 5 dB duck under speech
  (envelope at −38 dBFS, 0.25 s hold), SFX ~10 dB under the voice (`sfx_under_db`), loudnorm −14 LUFS / −1 dBTP.
- The synthesised bed is original (Am–F–C–G, kick/clap/shaker, bass, plucks, 112 BPM). The student's own
  licensed song is better when they have one.

## 7. Render and verification
```bash
cd work/<name>
npx --yes hyperframes@0.8.216 snapshot --at 0.6,2.0,3.1,3.5,6.9,8.0,9.1,11.6,15.3,19.0   # one per beat + move peaks
npx --yes hyperframes@0.8.216 render --quality looks --fps 30 -o ../../output/<name>_9x16.mp4
ffprobe -v error -show_entries stream=width,height,pix_fmt,color_transfer -of compact ../../output/<name>_9x16.mp4
ffmpeg -nostats -i ../../output/<name>_9x16.mp4 -af ebur128 -f null - 2>&1 | grep "I:"
```
Snapshot the **peak** of each move: torn = the frame after its 3rd strip (t − 0.12 − 0.1n + 0.25), stack = the
frame after the last card pops, push/spin = t + 0.08.

## 8. Gotchas
- Shot durations must add up to at least the dialog length, or the voice runs past the end.
- A clip shorter than `in + dur + 0.6` holds its last frame (prep warns). Choose another in-point.
- Captions: the chunker breaks after punctuation; a question and its answer must be separate chunks (add the
  `?` in words.json if Whisper missed it). Malay spelling and brand names need a hand check.
- Bright sky behind the caption: the shadow keeps it readable; don't add a stroke or a box (not the style).
- Never reuse frames from someone else's video as stills; stills come from the student's own footage.
- `index.html` is generated: edit `edl.json` or `scripts/page.html`, then rebuild.
- `check` warns `line_unread` on short captions. That is the style (captions follow the voice phrase by phrase, as
  in the reference), not an error; only lengthen a caption if the student finds it hard to read.
