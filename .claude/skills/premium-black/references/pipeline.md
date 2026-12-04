# Premium Black: pipeline and numbers

All numbers come from the approved "Berapa Boleh Buat" build (4 Dec 2026). The scripts in `template/scripts/` are the source of truth; this file explains them.

## 1. Layer order (16:9, 1920x1080)

| z | Layer | Notes |
|---|---|---|
| 1 | `#foot > #cam > <video id=base>` | the untouched footage; `#cam` transform = camera |
| 10 | `#heads` | hero words (Archivo Black, white), BEHIND the head |
| 20 | `#pmatw > #camP > <video id=pmat>` | person matte (VP9 alpha webm) mirrored with the same camera transform; `opacity:0` until a hero word is up |
| 30 | `#oline` | outline copies of the hero words (stroke 3 px, transparent fill) |
| 35 | `#holo` | hologram PNGs on the open side |
| 40 | `#stages` | the black stages (full frame) |
| 50 | `#caps` | captions and the hook bubble |

`#cam` and `#camP` always get the same transform. The head-centre track (`headtrack.json`) is used by `cam_nodes()` so every push pivots on the face and the head sits at the keyed x.

## 2. Config blocks you edit per video (top of build.py)

- `STAGES = [("st1", t0, t1), ...]` black stages. Here: 9.0-14.5, 23.2-27.4, 30.5-36.4, 38.9-43.5, 46.7-50.4, 50.4-53.8, 62.95-67.0.
- `HEROES = [(id, lines, t0, t1, colour, size)]`: `size` 250-360 for one or two short lines, white. Top = 330 - lines x size x .9 / 2.
- `CAPS`: `kind` = small | chest | chin | serif | above | stack, `words=[(text, t)]`, `y`, `size`, optional `cx` (centre x). `chest` = Poppins with a caret that follows the word being typed; `chin` = League Gothic 104 px; `serif` = Playfair italic 110-190 px.
- `BUB`, `BUB_T1`, `PHONE`: the hook bubble words and the phone position measured on the render (x 940, y 890 in 16:9).
- `CAMK = [(t, scale, headX)]`: keys (see 4). `MOT = 0.7`.
- Stage HTML in `stages_html()` and its timeline blocks `st1..st7` in the JS; hologram timeline blocks ("zero-token coin", "video -> website -> app", "battery fills", "clock").

## 3. Black stage recipe

CSS in `build.py` `.stage`: radial gradient, `.dim` .3, `.bgl` (lines) and `.bgg` (glow) are 3840x2160 images placed at left -960, top -540 so the loops are huge and only a few show. The `BG` table in the JS gives each stage a different slow drift + rotation (never still); the content group `.grp` drifts too.

- Text lines: `ln(id, top, size, parts)` where each part is `(text, class)` with class `ms` (Playfair italic), `mh` (Archivo Black .82 em), `mr` (red). `LN(id, t, n)` slides the parts in one by one (`SIN`: dx -80, blur 16, .6 s, gap .13) and `LNOUT` slides them out (`SOUT`).
- Line art: SVG strokes (white, 5-7 px) drawn with stroke-dashoffset; `battery_svg()` builds an outline + nub + clipped fill bar; fill bars animate with `scaleX`.
- Payoff per stage here: tools list rotating into one line; DAILY/WEEKLY cards drawn; battery 100% -> -3% -> -5%; heavy video drains it with the glow dimming; 5 h ring fills and the battery recharges; week strip with Monday lit; an 8-block timeline whose playhead stalls at an empty battery (red block pulses, battery blinks), then resumes.
- Entering and leaving a stage hides camera resets: put big camera changes inside stage windows.

## 4. Camera

`CAMK` keys `(t, scale, headX)`: smoothstep between keys; headX 960 centre, 1230 head in the right third (open side left), 700 head in the left third. Scale 1.15-1.25 (the 1080p source limit). `cam_nodes()` samples every 0.25 s, multiplies the scale delta and the x offset by `MOT`, then clamps `tx` so the footage always covers the frame. Pivot `PIV = (1070, 340)` is the face.

Coach Am found 100% motion dizzy: `MOT = 0.7` is the approved level. The background drift and the hologram float are scaled by the same factor.

## 5. Holograms (`make_holo.py`, `make_panels.py`)

- `make_holo.py`: wireframe-extruded battery (`battery_frame.png` + `battery_cells.png` on the same canvas; the cells are revealed with a clip, one per tick), `coin0.png` (zero token, red slash drawn in JS), `clock.png`. Ice-white `(226,231,238)`, glow, scanlines, projector rings.
- `make_panels.py`: three glass screens: a frame of the footage, the website, the dashboard. Original colours, +14 lift and a diagonal sheen, alpha .80, perspective warp, HUD corner brackets and top ticks, scanlines. The dashboard must be the student's own screenshot with numbers blurred (`build/shots/dashboard_user.png`); a placeholder shows the login page.
- Known soft look: panels are 760x520 shown at 430-880 px, with alpha .8 and scanlines. Coach Am reviewed this and chose to keep it. A cleaner variant (2x resolution, alpha .97, no scanlines) is possible if asked.
- HTML: `.hw` wrapper, `HIN` (fade in with blur, dx), `HOUT` (flicker then blur out), `FLOAT` (gentle y float).

## 6. Hook bubble (first 4.3 s)

Outgoing WhatsApp light-mode bubble, `#bub` 700 px wide at (70, 96) in 16:9, transform-origin bottom-right. Words appear per `BUB` times with a caret; the height grows one line (`54 x 1.24` px) when a word wraps (detected from `offsetTop`). It pops from `PHONE` (scale .12 -> 1, `back.out(1.35)`, .62 s). The brand is an orange chip `#D97757` with `claude_mark_white.svg` and bold white text, spinning in (rotation -200 -> 0) with `back.out(2.4)`; time stamp "12:41" fades in at 3.86 s and the ticks turn `#53BDEB` at 4.02 s; exit blur at `BUB_T1`. SFX: "Smartphone, Send, Receive Message 01" at 0.02 s.

## 7. 9:16 (1080x1920) conversion

`make_build9.py` reads `build.py` and patches it (`rep()` replaces a string and asserts it exists, `between()` replaces a block). It is idempotent for the bubble patches. Re-run it and `build9.py` whenever `build.py` changes. Differences:

- Footage layer = the 1920x1080 video scaled by `K = 1.7778 x zoom` (zoom 1.0-1.05), origin (960, 0). Head X: 540 centre, about 729 right, about 360 left. `cam_nodes` returns `[t, S, tx, ty]`, `HEADY = 640`.
- Hero sizes 215 / 185 / 160 / 195, `HC = 560` (centre y above the head).
- Captions sit under the chin at y 960-1130; chest captions wrap at 840 px; hard drop shadows.
- Stages are vertical stacks (`.stage .grp{top:140px}`); the diagram parts are re-laid out.
- Holograms on the open side: coin (30, 300, w 400), panels (16, 340, w 430), battery (600, 330, w 440), clock (650, 300, w 340).
- Bubble: left 100, top 980, width 840, font 46, `h1 = 82 + lh`, `PHONE = (478, 1424)`.
- Same `audio/mix_lim.wav`. Safe-zone and dense-track lint warnings are acceptable; keep key text off the right rail and the bottom UI.

## 8. Mix recipe (`mix.py`)

1. Voice from the raw file (48 kHz stereo float), untouched.
2. `CUES = (time, key, trim start, length, peak dBFS, fade-out)`; `find(key)` matches a substring in the SFX folders (`SFX_USED`, then `SFX_DIR`); **assert no file is used twice**. `DROP` removes beeps/pops/ticks/typing/glitch/heartbeat; `SFX_OFFSET = -9 dB` on top of the per-cue peaks.
3. Bed = the supplied instrumental, `lowpass=f=5000`, fix L/R polarity if the correlation is negative, LUFS-match to `voice LUFS + BED_LU (-20)`, a voice-following duck of -3 dB (fast attack .35, slow release .04, 50 ms rms), fade in 1.5 s, fade out 3 s ending 2 s before the end.
4. Sum, `alimiter=limit=0.944:level=disabled`, write `audio/mix_lim.wav`, then mux onto the delivery render with `-c:a aac -b:a 320k -ar 48000`. Result about -18.4 LUFS, voice lag 3 ms. Stems in `audio/stem_*.wav` are reusable.

## 9. Render and verify

```bash
cd hf && npx hyperframes check
npx hyperframes snapshot --at <times> --no-end --describe false -o ../build/sn_x
npx hyperframes render . -o ../renders/x_silent.mp4 --quality delivery --keyframe-interval 1 --quiet   # run_in_background
ffmpeg -i x_silent.mp4 -i audio/mix_lim.wav -c:v copy -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart FINAL.mp4
```

Verify: `ffprobe` (size, 30 fps, duration), `ebur128` about -18.4 LUFS, frame spot checks at the hook, each stage, each hologram and the end. Files above 30 MiB cannot be sent to the phone: say so, they are desktop-only.
