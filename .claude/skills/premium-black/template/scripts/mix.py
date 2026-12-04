#!/usr/bin/env python3
"""Audio mix for the worked example: voice (untouched, from the raw clip) + unique SFX cues + an instrumental bed.
Paths come from env vars: RAW (raw clip), SFX_USED and SFX_DIR (folders of .mp3 SFX), MUSIC (instrumental).
Writes audio/mix.wav (48 kHz stereo float->pcm24) and audio/cues_used.txt."""
import subprocess, os, glob, sys
import numpy as np

SR = 48000
DUR = 72.8
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.environ.get("RAW", os.path.join(ROOT, "input/raw.mov"))
USED = os.environ.get("SFX_USED", os.path.join(ROOT, "input/sfx_used"))   # SFX picked for this video (searched first)
LIB = os.environ.get("SFX_DIR", os.path.join(ROOT, "input/sfx"))           # your full SFX library
BED = os.environ.get("MUSIC", os.path.join(ROOT, "input/music.mp3"))   # instrumental supplied by the student (licensed), flat energy
BED_LU = -20.0   # bed integrated loudness relative to the voice (LU)
DUCK = -3.0      # extra dB while the voice is speaking
OUT = os.path.join(ROOT, "audio")
os.makedirs(OUT, exist_ok=True)


def dec(path, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error"]
    if ss: cmd += ["-ss", str(ss)]
    cmd += ["-i", path]
    if t: cmd += ["-t", str(t)]
    if af: cmd += ["-af", af]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x): return 10 ** (x / 20)


def find(key):
    for d in (USED + "/SFX", LIB):
        m = [os.path.join(d, f) for f in os.listdir(d) if f.endswith('.mp3') and key.lower() in f.lower()]
        if len(m) == 1: return m[0]
        if len(m) > 1:
            m.sort(key=len)
            return m[0]
    raise SystemExit("not found: " + key)


# (time s, file key, trim start s, length s or None, peak dBFS, fade-out s)
# Peaks: SFX -14..-20 dB under the voice, zoom/camera swishes ~ -24.
CUES = [
 (0.02, "Smartphone, Send, Receive Message 01", 0, None, -18, .15),   # chat bubble pops out of the phone
 (0.40, "Lens Zoom Whir", 0, 1.2, -27, .4),                           # slow push-in (quiet)
 (2.94, "Notification 05", 0, None, -19, .08),                        # Claude spark spins in the bubble
 (5.30, "Designed, Whoosh, Soft Airy", 0, .8, -22, .25),              # "salah faham"
 (5.95, "Swish, Deep, Short, Roll Fast", 0, None, -25, .1),           # camera glide to right third
 (6.14, "Keyboard, Typing, Fast", 0.4, 2.7, -23, .12),                # chest caption typing
 (8.92, "Short, Harsh, Dry 02", 0.25, .55, -18, .1),                  # cut to black stage 1
 (9.15, "Select, Notification 18", 0, None, -20, .1),                 # tool 1 logo
 (10.30, "Menu UI, Notification 04", 0, .5, -20, .1),                 # tool 2
 (11.28, "Wobble, Bloop", 0, None, -20, .05),                         # tool 3
 (12.44, "Bubble, Single Pop 01", 0, None, -21, .05),                 # token
 (13.37, "Bubble, Single Pop 02", 0, None, -21, .05),                 # kredit
 (13.00, "Reversed Vibration 02", 0, .6, -23, .15),                   # bars drain to red
 (13.93, "Duvet, Hit Hand", 0, None, -17, .1),                        # "tak ada" lands
 (14.05, "Crayon, Draw Straight Line", 0, None, -21, .08),            # underline
 (14.42, "Short, Bright, Fast, Flyby", 0, .8, -19, .2),               # back to speaker
 (14.60, "Coins, Drop 01", 0, 1.0, -19, .2),                          # coin hologram
 (15.40, "Soft Knock On Tree Log", 0, .6, -19, .15),                  # slash through coin
 (16.94, "Open 08", 0, None, -20, .08),                               # panel video
 (17.88, "Glitch, Digital Pulse", 0, None, -20, .1),                  # panel website
 (19.01, "Click, Pops, Glass, UI, Pops", 0, None, -20, .08),          # panel apps
 (21.52, "Whoosh, Softs", 0, .7, -20, .25),                           # USAGE hero
 (23.08, "Swish, Rope", 0, .8, -18, .15),                             # stage 2 in
 (24.85, "Draw Line On Cardboard Sheet", 0, None, -20, .1),  # DAILY drawn
 (26.65, "Cardboard Sheet 02", 0, None, -20, .1),                     # WEEKLY drawn
 (27.32, "Short, Car, Fast, Dry", 0, .9, -19, .2),                    # back to speaker
 (28.40, "Power Up, Flash 02", 0, .9, -20, .2),                       # battery hologram in
 (28.95, "Clock, Classic", 0.2, .9, -22, .1),                         # cells fill, 10 ticks
 (29.60, "Tiny, High Pitch", 0, None, -22, .05),                      # 100%
 (30.38, "Tech, Data Transition 02", 0, .6, -19, .15),                # stage 3 in
 (31.60, "Servo Lens, Zoom", 0.6, .95, -22, .2),                      # bar fills
 (35.38, "Take Out Of Charger", 0, None, -18, .1),                    # -3%
 (35.95, "Select, Previous", 0, None, -21, .08),                      # -5%
 (36.35, "Tech, Data Transition 08", 0, .6, -19, .15),                # back to speaker
 (37.55, "Balloon, Hit, Thud 01", 0, .3, -20, .1),                    # heavy-heavy
 (38.82, "Deep Reversed, Dry", 0, .6, -19, .15),                      # stage 4 in
 (39.30, "Vinyl Rewind", 0.1, .7, -23, .2),                           # battery drains
 (41.60, "Heartbeats", 0.3, 1.5, -23, .3),                            # low battery
 (43.42, "Tech, Data Transition 09", 0, .6, -19, .15),                # back to speaker
 (44.44, "Typing On Keyboard", 0, 0, -99, .1),                        # placeholder muted (kept unique below)
 (45.55, "Fist Hit, Thud 02", 0, .4, -20, .1),                        # KOSONG
 (46.62, "Push Into Slot", 0, None, -18, .15),                        # refill: battery in
 (47.90, "Cardboard Sheet 03", 0.1, .6, -21, .1),                     # underline 5 jam
 (48.44, "Power Up 07", 0, None, -20, .2),                            # bar refills
 (49.33, "Confirm, Option", 0, None, -22, .08),                       # "d" tag
 (50.42, "Pages, Flip, Fast", 0.4, 1.0, -19, .2),                     # week strip
 (52.43, "Bubbly, Select", 0, None, -22, .06),                        # reset
 (53.17, "Confirm, Light", 0, None, -21, .1),                         # Isnin lights up
 (53.72, "Tonal Flyby", 0, .7, -20, .15),                             # back to speaker
 (55.40, "Deep Sub, Very Short 02", 0, .8, -22, .2),                 # TAK ADA MASALAH
 (58.46, "Bubble Pop", 0, None, -22, .05),                 # 1 jam
 (58.50, "Shimmer, Sparkle, Twinkle 03", 0, .9, -24, .3),             # clock hologram in
 (59.28, "Pops x6", 0, .25, -22, .05),                                # 2 jam
 (60.05, "Air Whip", 0, .5, -23, .15),                                # clock out
 (60.90, "Short, Build Up, Horror", 0.2, 2.0, -26, .6),               # tension into the stall
 (62.88, "Short, Flanging", 0, .6, -19, .15),                         # stage 7 in
 (63.30, "Mouse, Apple, Mighty Mouse, Click", 0, None, -22, .05),     # playhead start
 (64.10, "Electrical Hum, Static", 0.1, .9, -25, .3),                 # stall
 (65.07, "Completions, Melodic, Success", 0, .8, -24, .3),            # resume
 (66.92, "Short Fast Placeholder", 0, 0, -99, .1),                    # replaced below
 (70.75, "Designed, Swoosh, Light", 0, .5, -24, .2),                  # soft tail on the question
]

# the placeholder rows above: replace with real picks (uniqueness is asserted)
FIX = {
 "Typing On Keyboard": (67.16, "Typing On Keyboard", 1.0, 2.4, -24, .12),
 "Short Fast Placeholder": (66.92, "Data Transition 10", 0, .6, -19, .15),
}


# v3: user found the SFX too loud/annoying -> drop the small beeps/pops/clicks/glitches/ticks, keep whooshes, impacts, draws
DROP = ("Notification 05", "Select, Notification 18", "Menu UI, Notification 04", "Wobble, Bloop", "Bubble, Single Pop 01",
        "Bubble, Single Pop 02", "Open 08", "Glitch, Digital Pulse", "Click, Pops, Glass", "Clock, Classic", "Tiny, High Pitch",
        "Select, Previous", "Confirm, Option", "Bubbly, Select", "Confirm, Light", "Bubble Pop", "Pops x6",
        "Shimmer, Sparkle", "Mouse, Apple", "Completions, Melodic", "Heartbeats", "Typing On Keyboard", "Keyboard, Typing, Fast",
        "Air Whip", "Reversed Vibration 02", "Vinyl Rewind", "Electrical Hum")
SFX_OFFSET = -9.0   # dB, on top of the per-cue peaks

def main():
    cues = []
    for c in CUES:
        if c[1] in FIX: c = FIX[c[1]]
        if any(d in c[1] for d in DROP) and c[1] != "Typing On Keyboard": continue
        if c[1] == "Typing On Keyboard": continue
        c = (c[0], c[1], c[2], c[3], c[4] + SFX_OFFSET, c[5])
        cues.append(c)
    # voice
    v = dec(RAW)
    n = int(DUR * SR)
    voice = np.zeros((n, 2), np.float32)
    voice[:min(n, len(v))] = v[:n]
    act = np.abs(voice).max(1)
    vpeak = 20 * np.log10(act.max() + 1e-9)
    # active speech rms (frames above -40 dB)
    fr = 4800
    rms = np.array([np.sqrt((voice[i:i + fr] ** 2).mean()) for i in range(0, n - fr, fr)])
    act_rms = 20 * np.log10(np.sqrt((rms[rms > db(-45)] ** 2).mean()))
    print(f"voice peak {vpeak:.1f} dBFS, active rms {act_rms:.1f} dBFS")

    sfx = np.zeros((n, 2), np.float32)
    used, lines = set(), []
    for (t, key, ss, ln, pk, fo) in cues:
        path = find(key)
        bn=os.path.basename(path)
        assert bn not in used, "duplicate file: " + bn
        used.add(bn)
        a = dec(path, ss=ss if ss else None, t=ln if ln else None)
        # light stereo, remove DC, fades
        a = a - a.mean(0)
        m = np.abs(a).max()
        a = a / (m + 1e-9) * db(pk)
        k = int(.003 * SR); a[:k] *= np.linspace(0, 1, k)[:, None]
        kf = min(int(fo * SR), len(a)); a[-kf:] *= np.linspace(1, 0, kf)[:, None]
        i = int(t * SR)
        j = min(n, i + len(a))
        sfx[i:j] += a[:j - i]
        lines.append(f"{t:6.2f}  {pk:5.1f} dB  {os.path.basename(path)[3:-22]}  (ss {ss}, len {ln or 'full'}={len(a)/SR:.2f}s)")
    open(os.path.join(OUT, "cues_used.txt"), "w").write("\n".join(lines))
    print(len(cues), "cues, all unique")

    # bed: original tempo, low-pass 5 kHz, LUFS-matched to voice+BED_LU, light voice-following duck, fades
    def lufs(x):
        tmp = os.path.join(OUT, "_l.raw"); x.astype(np.float32).tofile(tmp)
        r = subprocess.run(["ffmpeg", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        os.remove(tmp)
        return float(r.split("Integrated loudness:")[1].split("I:")[1].split("LUFS")[0])
    bed = dec(BED, t=DUR + 1, af="lowpass=f=5000")[:n]
    c = np.corrcoef(bed[:, 0], bed[:, 1])[0, 1]
    print(f"bed L/R correlation {c:.2f}")
    if c < 0: bed[:, 1] *= -1
    t = np.arange(n) / SR
    fade = np.clip(t / 1.5, 0, 1) * np.clip((70.8 - t) / 3.0, 0, 1)     # in 1.5 s, out 67.8-70.8, last 2 s clean
    vlu = lufs(voice)
    # voice activity envelope (50 ms rms, smoothed: fast attack, slow release)
    fr = int(.05 * SR); nf = n // fr
    e = np.sqrt((voice[:nf * fr, 0].reshape(nf, fr) ** 2).mean(1))
    act = (e > db(-45)).astype(float)
    sm = np.zeros(nf); cur = 0.0
    for i in range(nf):
        cur += (act[i] - cur) * (0.35 if act[i] > cur else 0.04)
        sm[i] = cur
    duck = np.interp(t, (np.arange(nf) + .5) * .05, 10 ** (DUCK * sm / 20))
    shaped = bed * (fade * duck)[:, None].astype(np.float32)
    g = vlu + BED_LU - lufs(shaped)
    bed = shaped * db(g)
    print(f"voice {vlu:.1f} LUFS, bed gain {g:.1f} dB -> bed {lufs(bed):.1f} LUFS")

    mix = voice + sfx + bed
    pk = np.abs(mix).max()
    print(f"mix peak {20*np.log10(pk):.2f} dBFS")
    wav = os.path.join(OUT, "mix.wav")
    tmp = os.path.join(OUT, "mix_f32.raw")
    mix.astype(np.float32).tofile(tmp)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp, "-c:a", "pcm_s24le", wav], check=True)
    os.remove(tmp)
    # stems for QC
    for nm, arr in (("voice", voice), ("sfx", sfx), ("bed", bed)):
        arr.astype(np.float32).tofile(tmp)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", tmp, os.path.join(OUT, f"stem_{nm}.wav")], check=True)
    os.remove(tmp)


main()
