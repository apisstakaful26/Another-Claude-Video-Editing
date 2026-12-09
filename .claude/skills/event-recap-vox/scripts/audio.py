#!/usr/bin/env python3
"""Event Recap Vox: dialog spine, music bed, SFX and the final mix.

usage:
  python3 audio.py dialog <project_dir>   # edl "dialog" bites -> assets/audio/dialog.wav, writes each bite's "at"
  python3 audio.py mix <project_dir>      # dialog + music (ducked) + SFX from the shot transitions -> assets/audio/mix.wav

dialog: every bite {"src", "in", "out"} is cut from its file, mono-folded, 12 ms fades at both ends, and laid
end to end with "gap" seconds between bites (default 0.12; the edit is tight). Then highpass 80 Hz,
light denoise, 2.5:1 compression and loudnorm -16 LUFS. Ambient crowd under the voice is kept: it is the vibe.
mix: music = edl "music" (the student's own track) or a synthesised upbeat bed. It sits ~18-20 dB under the
voice and ducks a further 5 dB while someone speaks; it swells in the gaps and after the last word. SFX are soft and
synthesised per transition kind (never the same whoosh twice). The mix is normalised to -14 LUFS, -1 dBTP.
"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np

SR = 48000

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"failed: {' '.join(map(str, cmd))}\n{r.stderr[-1500:]}")
    return r

def read_wav(p):
    import soundfile as sf
    x, sr = sf.read(str(p), always_2d=True)
    assert sr == SR, sr
    return x.mean(1)

def write_wav(p, x):
    import soundfile as sf
    sf.write(str(p), x.astype(np.float32), SR, subtype="FLOAT")

def lufs(p):
    r = subprocess.run(["ffmpeg", "-nostats", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines()[::-1]:
        if line.strip().startswith("I:"):
            return float(line.split()[1])
    return None

def shot_times(edl):
    t, out = 0.0, []
    for s in edl["shots"]:
        out.append(t); t += s["dur"]
    return out, t + edl.get("tail", 0)

# ---------------------------------------------------------------- dialog
def dialog(proj):
    edl_p = proj / "edl.json"; edl = json.loads(edl_p.read_text())
    bites = edl.get("dialog", [])
    if not bites:
        sys.exit("edl.json has no \"dialog\" bites")
    gap = float(edl.get("gap", 0.12))
    tmp = Path(tempfile.mkdtemp())
    parts, at = [], 0.0
    for k, b in enumerate(bites):
        p = tmp / f"b{k}.wav"
        d = float(b["out"]) - float(b["in"])
        sh(["ffmpeg", "-y", "-v", "error", "-ss", f"{b['in']:.3f}", "-i", str(proj / b["src"]), "-t", f"{d:.3f}",
            "-vn", "-ac", "1", "-ar", str(SR), "-af", f"afade=t=in:d=0.012,afade=t=out:st={max(0, d-0.012):.3f}:d=0.012", str(p)])
        x = read_wav(p)
        if b.get("gain_db"):
            x = x * 10 ** (b["gain_db"] / 20)
        b["at"] = round(at, 3)
        parts.append(x)
        at += len(x) / SR
        if k < len(bites) - 1:
            g = float(b.get("gap", gap)); parts.append(np.zeros(int(g * SR))); at += g
    raw = tmp / "raw.wav"; write_wav(raw, np.concatenate(parts))
    out = proj / "assets/audio/dialog.wav"; out.parent.mkdir(parents=True, exist_ok=True)
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af",
        "highpass=f=80,afftdn=nr=8:nf=-45,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5:LRA=9",
        "-ar", str(SR), "-ac", "1", str(out)])
    edl["dialog_dur"] = round(at, 3)
    edl_p.write_text(json.dumps(edl, indent=2, ensure_ascii=False) + "\n")
    print(f"dialog.wav {at:.2f} s, {len(bites)} bites, {lufs(out):.1f} LUFS")

# ---------------------------------------------------------------- synth helpers
rng = np.random.default_rng(11)

def env(n, a, r):
    e = np.ones(n); a, r = int(a * SR), int(r * SR)
    if a: e[:a] = np.linspace(0, 1, a)
    if r: e[-r:] *= np.exp(-np.linspace(0, 5, r))
    return e

def bandnoise(n, lo, hi):
    x = rng.standard_normal(n)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    y = np.fft.irfft(X, n)
    return y / (np.abs(y).max() + 1e-9)

def sweep_noise(n, f0, f1, q=0.35):
    """noise through a moving band: a whoosh whose centre glides f0 -> f1."""
    seg, out = 1024, np.zeros(n)
    x = rng.standard_normal(n + seg)
    for s in range(0, n, seg // 2):
        c = f0 * (f1 / f0) ** (s / max(1, n))
        blk = x[s:s + seg] * np.hanning(seg)
        X = np.fft.rfft(blk); f = np.fft.rfftfreq(seg, 1 / SR)
        X *= np.exp(-((f - c) / (c * q)) ** 2)
        y = np.fft.irfft(X, seg)
        e = min(n, s + seg) - s
        out[s:s + e] += y[:e]
    return out / (np.abs(out).max() + 1e-9)

def sfx(kind, var=0):
    if kind == "push":   # rising air into the lens
        n = int(0.5 * SR); y = sweep_noise(n, 300 + 60 * var, 3200 + 300 * var) * np.sin(np.linspace(0, np.pi, n)) ** 1.6
        return y * 0.5
    if kind == "spin":   # two quick swirls
        n = int(0.55 * SR); t = np.arange(n) / SR
        y = sweep_noise(n, 900, 2400 + 200 * var, 0.25) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) * np.sin(np.linspace(0, np.pi, n)) ** 1.2
        return y * 0.45
    if kind == "whip":
        n = int(0.32 * SR); y = sweep_noise(n, 2600, 700, 0.4) * np.sin(np.linspace(0, np.pi, n)) ** 2.2
        return y * 0.5
    if kind == "rip":    # one paper tear: crackly band noise with grain
        n = int((0.16 + 0.04 * (var % 3)) * SR)
        g = (rng.random(n) < 0.08).astype(float) * rng.uniform(0.4, 1, n)
        y = bandnoise(n, 1200, 7000) * (0.35 + g) * env(n, 0.004, 0.07)
        return y * 0.32
    if kind == "click":  # soft camera shutter / card pop
        n = int(0.09 * SR); t = np.arange(n) / SR
        y = (bandnoise(n, 2000, 9000) * env(n, 0.0005, 0.03) * 0.6 + np.sin(2 * np.pi * (1800 + 120 * var) * t) * env(n, 0.0005, 0.02) * 0.3)
        return y * 0.3
    if kind == "pop":
        n = int(0.14 * SR); t = np.arange(n) / SR
        y = np.sin(2 * np.pi * (520 + 400 * np.exp(-t * 40)) * t) * env(n, 0.002, 0.11)
        return y * 0.25
    return np.zeros(1)

def bed(dur, bpm=112):
    """Original upbeat indie-pop bed: kick, clap, shaker, bass and plucked chords. No vocals."""
    n = int(dur * SR); out = np.zeros(n + SR); beat = 60 / bpm
    def add(x, t, g=1.0):
        i = int(t * SR); j = min(len(out), i + len(x))
        if i < len(out): out[i:j] += x[:j - i] * g
    tt = np.arange(int(0.35 * SR)) / SR
    kick = np.sin(2 * np.pi * (48 + 90 * np.exp(-tt * 28)) * tt) * np.exp(-tt * 9)
    clap = bandnoise(int(0.18 * SR), 900, 5000) * env(int(0.18 * SR), 0.001, 0.14)
    shk = bandnoise(int(0.06 * SR), 5000, 12000) * env(int(0.06 * SR), 0.003, 0.04)
    prog = [(57, [69, 72, 76]), (53, [69, 72, 77]), (48, [67, 72, 76]), (55, [67, 71, 74])]  # Am F C G
    mt = lambda m: 440 * 2 ** ((m - 69) / 12)
    nb = int(dur / beat) + 2
    for b in range(nb):
        t = b * beat; bar = b // 4; root, ch = prog[bar % 4]
        if b % 4 in (0, 2) or (b % 8 == 7): add(kick, t, 0.9)
        if b % 4 in (1, 3): add(clap, t, 0.35)
        for h in range(2): add(shk, t + h * beat / 2, 0.18 if h else 0.1)
        bl = int(beat * 0.9 * SR); tb = np.arange(bl) / SR
        bass = np.sin(2 * np.pi * mt(root - 12) * tb) + 0.3 * np.sin(2 * np.pi * mt(root) * tb)
        add(bass * env(bl, 0.005, 0.2), t, 0.32)
        if b % 2 == 0:
            pl = int(beat * 1.6 * SR); tp = np.arange(pl) / SR
            pluck = sum(np.sin(2 * np.pi * mt(m) * tp) * (0.7 ** k2) for k2, m in enumerate(ch)) * np.exp(-tp * 4.5)
            add(pluck, t + (beat / 2 if b % 4 == 2 else 0), 0.16)
    x = out[:n]
    fi, fo = int(0.4 * SR), int(1.2 * SR)
    x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
    return x / (np.abs(x).max() + 1e-9) * 0.7

def speech_env(v, thr_db=-38, hold=0.25):
    """1 while someone speaks (smoothed), else 0."""
    hop = int(0.02 * SR)
    fr = np.sqrt(np.convolve(v ** 2, np.ones(hop) / hop, "same")[::hop] + 1e-12)
    on = 20 * np.log10(fr) > thr_db
    h = int(hold / 0.02)
    on = np.convolve(on.astype(float), np.ones(2 * h + 1), "same") > 0
    sm = np.convolve(on.astype(float), np.hanning(15) / np.hanning(15).sum(), "same")
    return np.interp(np.arange(len(v)), np.arange(len(sm)) * hop, sm)

# ---------------------------------------------------------------- mix
def mix(proj):
    edl = json.loads((proj / "edl.json").read_text())
    starts, total = shot_times(edl)
    n = int(total * SR)
    tmp = Path(tempfile.mkdtemp())
    dp = proj / "assets/audio/dialog.wav"
    voice = np.zeros(n)
    if dp.exists():
        v = read_wav(dp); off = int(float(edl.get("dialog_offset", 0)) * SR)
        voice[off:off + len(v)] = v[:max(0, n - off)]
    # music
    mp = edl.get("music")
    if mp:
        mw = tmp / "m.wav"
        sh(["ffmpeg", "-y", "-v", "error", "-ss", str(edl.get("music_in", 0)), "-i", str(proj / mp), "-t", f"{total:.3f}", "-ac", "1", "-ar", str(SR), str(mw)])
        m = read_wav(mw); m = np.pad(m, (0, max(0, n - len(m))))[:n]
    else:
        m = bed(total, edl.get("bpm", 112))
    # level: music RMS about 19 dB under the voice RMS while speaking, minus 5 dB more under speech
    se = speech_env(voice)
    vr = np.sqrt(np.mean(voice[se > 0.5] ** 2)) if (se > 0.5).any() else 0.1
    mr = np.sqrt(np.mean(m ** 2)) + 1e-9
    m = m * (vr / mr) * 10 ** (-float(edl.get("music_under_db", 19)) / 20)
    duck = 10 ** (-5 * se / 20) if voice.any() else np.ones(n)
    m = m * duck
    # SFX from the transitions
    fxs = np.zeros(n + SR); count = {}
    def put(x, t, g=1.0):
        i = int(max(0, t) * SR); j = min(len(fxs), i + len(x)); fxs[i:j] += x[:j - i] * g
    for i, s in enumerate(edl["shots"]):
        fx, t = s.get("fx", "cut"), starts[i]
        if i == 0 or fx == "cut":
            continue
        c = count.get(fx, 0); count[fx] = c + 1
        if fx in ("push", "spin", "whip"):
            put(sfx(fx, c % 4), t - (0.3 if fx != "whip" else 0.16))
        elif fx == "torn":
            k = len(s.get("stills", [])); t0 = t - 0.12 - 0.1 * k
            for q in range(k): put(sfx("rip", q + c), t0 + 0.02 + q * 0.1, 0.9 - 0.08 * q)
        elif fx == "stack":
            k = len(s.get("stills", [])); t0 = t - 0.18 - 0.17 * k
            for q in range(k): put(sfx("click", q + c), t0 + q * 0.17)
            put(sfx("push", c + 2), t - 0.3, 0.6)
    for e in edl.get("sfx", []):   # extra hand-placed SFX: {"t": 3.2, "kind": "pop", "gain": 0.8}
        put(sfx(e["kind"], e.get("var", 0)), e["t"], e.get("gain", 1.0))
    sfxg = vr * 10 ** (-float(edl.get("sfx_under_db", 10)) / 20) / (np.sqrt(np.mean(fxs[fxs != 0] ** 2)) + 1e-9) if fxs.any() else 0
    mixx = voice + m + fxs[:n] * sfxg
    raw = tmp / "mix_raw.wav"; write_wav(raw, mixx)
    out = proj / "assets/audio/mix.wav"; out.parent.mkdir(parents=True, exist_ok=True)
    # measured gain to -14 LUFS, then a true-peak limiter at -1 dBTP (single-pass loudnorm undershoots on short mixes)
    for _ in range(4):
        g = -14.0 - lufs(raw)
        if abs(g) < 0.3:
            break
        sh(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-af", f"volume={g:.2f}dB,alimiter=limit=0.89:attack=3:release=60:level=false",
            "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le", str(tmp / "n.wav")])
        (tmp / "n.wav").replace(raw)
    sh(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(out)])
    print(f"mix.wav {total:.2f} s, {lufs(out):.1f} LUFS, music={'student track' if mp else 'synth bed'}, sfx={sum(count.values())} transitions")

if __name__ == "__main__":
    cmd, proj = sys.argv[1], Path(sys.argv[2]).resolve()
    {"dialog": dialog, "mix": mix}[cmd](proj)
