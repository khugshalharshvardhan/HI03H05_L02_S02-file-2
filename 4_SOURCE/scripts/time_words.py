#!/usr/bin/env python3
"""Measure when each word is spoken in S02's voice clips -> 4_SOURCE/word_cues.json.

Run it again after a clip is re-recorded, then run port_s01_engine.py.
Needs:  pip install faster-whisper soundfile numpy
Word starts come from speech recognition (checked against the known text); pauses, the first word
and the end of speech come from the sound itself.
"""
import json, os, sys
import numpy as np, soundfile as sf
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
S02 = os.path.normpath(os.path.join(HERE, "..", ".."))
BUILD = os.path.join(S02, "3_BUILD")
OUT = os.path.join(S02, "4_SOURCE", "word_cues.json")
card = json.load(open(os.path.join(BUILD, "card.json"), encoding="utf-8"))
AUDIO, TEXT = card["assets"]["audio"], card["assets"]["audio_text"]
for _v in AUDIO:                              # the newer .wav recording wins over an older .ogg
    if os.path.exists(os.path.join(BUILD, "assets", "Audio", _v + ".wav")):
        AUDIO[_v] = "assets/Audio/%s.wav" % _v
by = {s["id"]: s for s in card["slides"]}
model = WhisperModel(os.environ.get("WHISPER", "small"), device="cpu", compute_type="int8",
                     download_root=os.environ.get("WHISPER_DIR"))


def starts(vid, text=None):
    """-> ([start of every word in the text], [where the sound stops before each word], end)"""
    path = os.path.join(BUILD, AUDIO[vid])
    segs, _ = model.transcribe(path, language="hi", word_timestamps=True, beam_size=5,
                               initial_prompt=text or TEXT[vid], condition_on_previous_text=False)
    words = [w for s in segs for w in s.words]
    want = (text or TEXT[vid]).replace("—", " ").split()
    if len(words) != len(want):
        sys.exit("X  %s: heard %d words, expected %d: %s" % (vid, len(words), len(want), [w.word for w in words]))
    x, sr = sf.read(path)
    x = x if x.ndim == 1 else x.mean(1)
    n = int(sr * .01)
    e = np.array([np.sqrt((x[i:i + n] ** 2).mean()) for i in range(0, len(x) - n, n)])
    loud = e > e.max() * .06
    at, stop = [], []
    for w in words:
        i = min(int(w.start * 100), len(loud) - 1)
        j = i
        while j < len(loud) - 1 and not loud[j:j + 3].all():      # a pause: wait for the voice
            j += 1
        k = i
        while k > 0 and not loud[k]:                              # ...and where it stopped before
            k -= 1
        at.append(round((j if j - i < 60 else i) * .01, 2))
        stop.append(round(k * .01, 2))
    return at, stop, round(float(np.where(loud)[0][-1] + 1) * .01, 2)


def line_cues(slide):
    at, stop, end = starts(slide["audio"]["line"])
    cues, i = [], 0
    for t in slide["data"]["tokens"]:
        if t.get("br"):
            cues.append(stop[i])              # the highlight clears during the pause
            continue
        cues.append(at[i])
        i += len(t["w"].split())
    return cues + [end]


cues = {"line": {}, "summary": {}, "sentence": {}, "labels": {}, "cat": {}, "word": {}, "demo": {}}
for sid in ("T2a", "T2b", "T3a", "T3b", "G3", "G6"):
    s = by[sid]
    cues["line"][s["audio"]["line"]] = line_cues(s)
    v = s["audio"].get("summary")
    if v and sid != "G3" and os.path.exists(os.path.join(BUILD, AUDIO[v])):
        at, _, end = starts(v)
        cues["summary"][v] = [at[-2], end]    # «...काम वाला शब्द है: जाती है।»: the last two words
for c in by["T1"]["data"]["cards"]:
    try:
        cues["word"][c["audio_word"]] = starts(c["audio_word"])[0][-1]
    except SystemExit:                        # the 28 Dec recordings say the word alone, without «यह है»
        cues["word"][c["audio_word"]] = starts(c["audio_word"], TEXT[c["audio_word"]].split()[-1])[0][-1]
    at, _, end = starts(c["audio"])           # «दौड़ना | एक काम है। | राजू | दौड़ता | है।»
    cues["cat"][c["audio"]] = [at[0], at[1]] + at[-len(c["cat"].split()):] + [end]   # word, gap, the card's sentence
for sid in ("G7", "G8"):
    d = by[sid]["data"]
    v = next(o["sent"] for o in d["options"] if o["word"] == d["answer"])
    cues["sentence"][sid] = starts(v)[0]
v = "vo_g7_demo_recap"                        # even steps until the clip is recorded
cues["demo"][v] = (starts(v)[0] if os.path.exists(os.path.join(BUILD, AUDIO[v]))
                   else [0, .45, .95, 1.2, 1.75])
json.dump(cues, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(cues, ensure_ascii=False, indent=1))
