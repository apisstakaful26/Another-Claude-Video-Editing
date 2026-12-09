#!/usr/bin/env python3
"""Event Recap Vox: word-timed captions from dialog.wav.

usage: python3 captions.py <project_dir> [--lang ms|en|auto] [--model small] [--words words.json]

Transcribes assets/audio/dialog.wav with faster-whisper (word timestamps) into words.json, then groups the words
into the style's caption chunks and writes them into edl.json "captions":
  - one short spoken phrase per chunk: 1-4 words, at most 24 characters;
  - break after . ? ! , and before a pause > 0.3 s; a question and its answer never share a chunk;
  - sentence case, punctuation kept ("Vibrant." "What's a great word"), no emoji, no ALL CAPS;
  - each chunk holds until the next one starts (or 0.25 s past its last word), never shorter than 0.4 s.
Whisper word times drift 0.2-0.3 s: after this runs, check the chunk starts against the voice envelope and fix
brand / place names by hand in edl.json (or pass --prompt "NamaBrand, Kuala Lumpur" for better spelling).
"""
import argparse, json, re
from pathlib import Path

MAXW, MAXC, PAUSE = 4, 24, 0.3

def transcribe(wav, lang, model, prompt):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device="auto", compute_type="int8")
    segs, _ = m.transcribe(str(wav), language=None if lang == "auto" else lang, word_timestamps=True,
                           vad_filter=True, initial_prompt=prompt or None)
    words = []
    for s in segs:
        for w in s.words or []:
            words.append({"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)})
    return words

def chunk(words):
    out, cur = [], []
    def flush():
        if cur:
            out.append({"start": cur[0]["s"], "last": cur[-1]["e"], "text": " ".join(x["w"] for x in cur)})
            cur.clear()
    for i, w in enumerate(words):
        if cur:
            text = " ".join(x["w"] for x in cur + [w])
            if len(cur) >= MAXW or len(text) > MAXC or w["s"] - cur[-1]["e"] > PAUSE:
                flush()
        cur.append(w)
        if re.search(r"[.?!,]$", w["w"]):
            flush()
    flush()
    for k, c in enumerate(out):
        nxt = out[k + 1]["start"] if k + 1 < len(out) else c["last"] + 0.6
        end = min(nxt, c["last"] + 0.25) if nxt - c["last"] > 0.6 else nxt
        c["end"] = round(max(end, c["start"] + 0.4), 3)
        t = c["text"]
        c["text"] = t[:1].upper() + t[1:]
        del c["last"]
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("proj"); ap.add_argument("--lang", default="auto"); ap.add_argument("--model", default="small")
    ap.add_argument("--words"); ap.add_argument("--prompt", default="")
    a = ap.parse_args()
    proj = Path(a.proj).resolve()
    edl_p = proj / "edl.json"; edl = json.loads(edl_p.read_text())
    if a.words:
        words = json.loads(Path(a.words).read_text())
    else:
        words = transcribe(proj / "assets/audio/dialog.wav", a.lang, a.model, a.prompt)
        (proj / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
    off = float(edl.get("dialog_offset", 0))
    caps = chunk(words)
    for c in caps:
        c["start"] = round(c["start"] + off, 3); c["end"] = round(c["end"] + off, 3)
    edl["captions"] = caps
    edl_p.write_text(json.dumps(edl, indent=2, ensure_ascii=False) + "\n")
    print(f"{len(words)} words -> {len(caps)} captions")
    for c in caps:
        print(f"  {c['start']:6.2f}-{c['end']:6.2f}  {c['text']}")

if __name__ == "__main__":
    main()
