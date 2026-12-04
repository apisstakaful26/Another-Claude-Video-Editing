---
name: premium-black
description: >-
  "Premium Black": Coach Am's locked editing style for a talking-head ad/explainer where the presenter alternates with
  full-frame BLACK STAGES (big drifting contour lines, mixed Playfair-italic + Archivo Black lines that slide in with
  directional blur, white line-art such as batteries/rings/timelines, one red accent only for "empty/stuck"),
  giant white hero words BEHIND the head (cut-out matte, outline copy on top), glass-hologram PNGs in the open side
  of the frame (battery, coin, clock, three screens) in original colours, caret captions in four type voices, a WhatsApp-style chat bubble
  hook that pops out of the presenter's phone, a calm head-pivot camera that steps to the left/right third, and a
  quiet mix (few unique soft SFX, an instrumental under the voice). First built for VGC "Berapa Boleh Buat"
  (Claude usage = battery, 72.8 s, 4 Dec 2026): 16:9 first, then a purpose-built 9:16 from the SAME build via a
  generator. Use whenever the student says "Premium Black", "style Premium Black", "macam video Berapa Boleh Buat tu",
  "black stage style", or asks for a premium black/white talking-head edit with black stages, words behind the head and
  holograms, even without naming it. NOT the Before/After layout or the Claude phone-prompt scene that was made
  afterwards. Built with HyperFrames; renders the real MP4.
---

# Premium Black

First built for **"Berapa Boleh Buat"** (4 Dec 2026): a 72.8 s Malay talking-head ad that explains Claude usage as a battery
(daily 5 h session, weekly reset on Monday). Coach Am approved the 16:9 and 9:16 finals and locked them as the **Premium Black** style.

**Scope.** Premium Black = the final edit in both sizes. It is NOT the before/after layout (raw card + final card on a gradient) and not the Claude phone-prompt scene that
was built after it. Coach Am chose to leave the before/after part out.

What changes per video and what stays locked:
- **Per video:** the script, the beat times, the stage diagrams (battery here), the hologram subjects, the hero words.
- **Locked:** everything in the identity table, the camera rules, the audio rules and the render rules.

Where everything lives:
- `references/pipeline.md`: numbers, layer order, stage recipes, hologram recipe, 9:16 conversion, mix recipe. Read it before building.
- `template/scripts/`: the exact working build. `build.py` (16:9 generator -> `hf/index.html`), `make_build9.py` (derives `build9.py` for 9:16 by patching the 16:9 text; `build9_generated_example.py` is its output), `mix.py`, `make_bg.py`, `make_holo.py`, `make_panels.py`, `headtrack.py`, `sheets.py`, `sheets9.py`.
  They are a worked example with this video's times, words and file paths: copy them into the new project, then edit the config blocks (STAGES, HEROES, CAPS, BUB, CAMK, CUES) and the stage HTML/JS. Do not write from scratch.
- **No image assets ship with the skill.** The example build expects the student's own files: `assets/img/logo_tool1.png`..`logo_tool3.png` (stage 1 tool logos), `assets/img/brand_mark.svg` + `brand_mark_white.svg` (the brand spark on the chip and captions), `build/shots/*.png` (panel sources). Use official product logos only with the student's yes, and never a client logo without permission.
- `mix.py` reads its paths from env vars: `RAW` (raw clip), `SFX_USED` / `SFX_DIR` (SFX folders), `MUSIC` (licensed instrumental). Defaults are under `input/`.

## Locked identity

| Layer | Rule |
|---|---|
| Rhythm | **Speaker ↔ black stage.** 6-7 stages of 3.4-5.5 s in a 72 s video; between them the presenter, with a hero word, a caption or a hologram. Every stage ends on a visual payoff and the video never stays on one still graphic |
| Palette | Black and neutral greys + **white** only. One accent, red `#E5271D`, used **only** for "bad/empty/stuck" (drained bar, stalled block). Claude orange `#D97757` only on the Claude spark/chip. No hacker green, no gradients on type, no coloured overlay on the presenter |
| Black stage | `radial-gradient(ellipse 85% 75% at 50% 30%, #17181c, #09090b 58%, #020203)` + a `.dim` scrim rgba(0,0,0,.3). On it: **big contour lines** (level lines at alpha .26, ~2.3 px at 3840 px so only a few huge loops show) and a blurred soft-grey glow copy (blur 60, alpha .30). Both drift and rotate slowly the whole time (never still), the content group drifts too. Neutral grey glow, not blue |
| Stage type | Mixed lines: **Playfair Display italic** (soft, 400) + **Archivo Black** (0.82 em) in white; one red word at most. Words slide in with a **directional blur** (`SIN`: dx -80, blur 16, .55-.6 s) and leave with `SOUT`. White line art (batteries, rings, week strip, timeline) drawn with stroke-dash; a glow on the battery that dims on drain and returns on refill |
| Hero word | One huge **Archivo Black** word/phrase in white (250-360 px) placed **behind the head** (below the matte layer `#pmatw`) with an outline copy (`-webkit-text-stroke:3px #fff`, transparent fill) above for the edge. 4 per video, 1.0-1.8 s each |
| Captions | Four voices: **small / chest** = Poppins 600 word by word with a caret (`chest` under the chin, wrap about 840 px in 9:16); **chin** = League Gothic 104 px under the chin (video/website/apps list); **serif** = Playfair italic key word at 110-190 px (e.g. "salah faham", "bateri", "1 jam / 2 jam", "Puas hati ke?"). Soft double text-shadow on all. Text goes on the open side of the head, never on the face |
| Holograms | Transparent PNG "glass" objects on the open side, **original colours** (not blue): a battery (frame + 10 cells revealed by clip), a coin with a red slash, a clock, and three screens (footage frame, website, dashboard) with white HUD corners, translucent screen, ice-white frame, glow, projector ring. Fade in with blur, float gently (amp 9 px x MOT), flicker out. User accepted the soft screens and scanlines as they are |
| Hook | First 4 s: a **WhatsApp-style outgoing bubble** (light mode `#D9FDD3`, text `#111B21`, tail top-right, "12:41" + double tick grey to blue) pops out of the phone in the shot and types the spoken question word by word; the brand word is an orange chip (`#D97757`, white spark, `back.out(2.4)` pop). Box grows one wrapped line at a time. Exits at about 4.3 s |
| Camera | Calm. Smoothstep glides between keys, head pivot, head held at **centre / right third (x 1230) / left third (x 700)** only where an open side is needed; zoom 1.15-1.25x max for 1080p; every reset is hidden inside a black stage. Motion factor `MOT = 0.7` (Coach Am found 100% dizzy): scale and x offsets are multiplied by it. No snap punch-ins, no shakes |
| Footage | The grade, retouch and voice are **never touched**. Tag BT.709. The matte is the exact source pixels (`hyperframes remove-background`) and is only used while something sits behind the head |
| Audio | Voice untouched. About 34 SFX cues, **every cue a different file**, peaks -27...-36 dBFS (about 24 LU under the voice). Keep whooshes, impacts, marker/crayon draws, a phone message; **drop** beeps, pops, ticks, typing, glitch, heartbeat (Coach Am found them annoying). A supplied instrumental song at original tempo, low-pass 5 kHz, LUFS = voice -20 LU, a -3 dB voice-following duck, fade in 1.5 s, fade out 3 s ending 2 s before the end. Final `alimiter` limit 0.944, about -18.4 LUFS |
| Delivery | 16:9 1920x1080 and 9:16 1080x1920, 30 fps. Render with `--quality delivery --keyframe-interval 1` (the default `looks` preset has sparse keyframes and the file stutters in players) |

## Storyboard first (must)

Use the `storyboard-frames` skill before any render: build, snapshot one still per beat (about 30-37 frames on 3-4 sheets), let the student refine frame by frame, render only after approval. Re-snapshot only the changed frames.

## Workflow

1. **Plan.** Transcribe (faster-whisper large-v3 via `/usr/bin/python3`), snap word starts to the voice-energy envelope (Whisper drifts 0.2-0.3 s). Write PLAN.md: beat table (time | words | visual | SFX), stages, 4 hero words, hologram subjects, hook sentence. Pick the accent (default red) and ask for the song and the logos needed.
2. **Matte + head track.** `npx hyperframes remove-background` (about 4 min for 72 s) -> `person.webm`; `scripts/headtrack.py matte.webm build/headtrack.json` (head top/centre x, 4 samples per second).
3. **Assets.** `make_bg.py` (contours), `make_holo.py` (battery/coin/clock), `make_panels.py` (3 screens; the dashboard must be the student's own screenshot with numbers blurred), official logos only for real products (download with the user's yes).
4. **Build 16:9.** Edit `build.py` config + stage blocks -> `hf/index.html`. `npx hyperframes check` (0 errors; safe-zone and dense-track warnings are acceptable).
5. **Audio.** Edit `mix.py` (CUES, DROP, SFX_OFFSET, BED, fade times) and run it with `/usr/bin/python3`. Check voice lag 3 ms and loudness.
6. **Storyboard sheets** with `sheets.py <tag>`. After approval render 16:9 (delivery, 1 s keyframes, `run_in_background` directly, not inside `( ... &)`), mux the audio with `ffmpeg -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart`, verify with ffprobe / ebur128 and spot-check frames.
7. **9:16** only after the 16:9 is approved (or when asked): `make_build9.py` -> `build9.py` -> `hf9/index.html` (see pipeline.md for the portrait layout). Same audio file. Sheets with `sheets9.py`, render, mux, verify.

## Known gotchas

- Run Python with `/usr/bin/python3` (numpy, scipy, cv2, PIL). Homebrew `python3` lacks them. `glob` breaks on paths with `[VGC]`; use `os.listdir`.
- HyperFrames: a render started in a `( ... &)` subshell is cancelled; run it directly with `run_in_background`. Never `pkill` hyperframes globally (it kills other sessions' renders).
- GSAP: declare `const MOT = D.mot` right after `const D = __DATA__` (TDZ). Caret tweens must end before a later `tl.set` on the same target. Words listed out of time order break the caret logic. Use `gsap.set` for initial scaleX/svgOrigin (lint `gsap_css_transform_conflict`).
- `transform-style: preserve-3d` stages that hold videos render black; use per-element perspective.
- 9:16 from a 1080p source is the 1920x1080 video scaled by 1.7778 x zoom (1.0-1.05); it is slightly soft. Say so; do not claim it is native.
- Cookie `[role=dialog]` and other page dialogs break some lint selectors; keep ids unique.
- Loudness: a global scale to avoid peak clipping lowers the voice; use a limiter instead and keep the voice at -18.4 LUFS.
- Never reuse another video's signature effect: this style is a locked look, but its hero devices (battery, WhatsApp bubble) belong to this video. New videos keep the identity table and invent their own stage diagrams and hook.
