# -*- coding: utf-8 -*-
"""DRAFT speaker notes for the ROPE-look lessons of LO HI03H05_L02 (S02 onward), in the SME's own
section order (Heading / On Screen / VO / Hint 1-2-3 / Developer Notes). Generated from card.json;
every note opens with a DRAFT banner so generated text is never mistaken for a signed-off spec.
(moti_notes.py was the pearl-look version used for S01's first build.)

    python rope_notes.py <bundle_dir>      -> <bundle>/_speaker_notes.json  (+ _gate_notes.json)
"""
import json
import os
import sys

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass
DRAFT = "[DRAFT — generated from the card for the SME's first review. Not yet reviewed.]"


def draft(card):
    at = card["assets"]["audio_text"]
    q = lambda vid: ("“%s”" % at[vid]) if vid and vid in at else "—"
    words = lambda toks: " ".join(t["w"] for t in toks if not t.get("br"))
    out = {"01": [DRAFT, "Recommendation: Landing, %s" % card["title"]["hi"],
                  "On screen", "Title «%s»; a rope with four picture cards arriving one by one: %s; a round ▶ play button."
                  % (card["title"]["hi"], ", ".join(c["word"] for c in card["landing_hero"]["cells"])),
                  "VO", q("vo_landing")]}
    for n, s in enumerate(card["slides"], 2):
        a, d, t = s.get("audio") or {}, s.get("data") or {}, s["type"]
        hand = "Show a hand nudge on the correct answer." if d.get("hint3_hand") else "No hand — glow and lock only."
        head = ("(not shown — VO only; Swiftee lower left) " if d.get("no_heading") else "") + "“%s”" % s.get("prompt_hi", "")
        L = [DRAFT, "Recommendation: %s, %s, %s" % (s["id"], t, s["phase"]), "Heading / Question Text:", head]
        if t == "NAAM_MEET":
            L += ["VO:", q(a.get("prompt"))]
            for c in d["cards"]:
                L += ["%s card: picture → «%s» on %s → chip «%s» on %s" % (c["word"], c["word"], q(c["audio_word"]), c["cat"], q(c["audio"]))]
            L += ["Each card slides along the rope into focus, then moves to its place; आगे after the last card."]
        elif t == "WORD_HUNT" and d.get("auto"):
            L += ["On Screen:", "Rope with %d empty clip(s) on top; the sentence «%s»; the picture below."
                  % (sum(1 for x in d["tokens"] if x.get("t")), words(d["tokens"])),
                  "VO:", q(a.get("prompt")), q(a.get("line"))]
            for st in d["demo"]:
                L += ["%s → %s (a copy hangs on the next clip)" % (d["tokens"][st["i"]]["w"], q(st["audio"]))]
            L += [q(a.get("summary"))]
        elif t == "WORD_HUNT" and d.get("steps"):
            L += ["On Screen:", "Rope with %d empty clips on top; «%s»; the picture below." % (len(d["steps"]), words(d["tokens"])),
                  "VO:", q(a.get("line"))]
            for st in d["steps"]:
                L += ["Ask %s — ghost hand on «%s»; child taps → %s; an early tap on a later target → %s"
                      % (q(st["ask"]), d["tokens"][st["i"]]["w"], q(st["explain"]), q(st["early"]))]
            L += ["A tap on any other word: soft shake + error cue, the current ask again. No 3-rung ladder.",
                  "Summary: " + q(a.get("summary"))]
        elif t == "WORD_HUNT":
            tg = [x["w"] for x in d["tokens"] if x.get("t")]
            L += ["On Screen:", "Rope with %d empty clips on top (drawn clip by clip); «%s»; the picture." % (len(tg), words(d["tokens"])),
                  "Instruction VO:", q(a.get("prompt")), "Then: " + q(a.get("line")),
                  "Correct: " + ", ".join(tg) + " — any order; each found word speaks and a copy hangs on the rope.",
                  "Completion VO:", q(a.get("correct")),
                  "Hint 1 — 1st wrong tap: shake. " + q(a.get("hint1")),
                  "Hint 2 — 2nd wrong tap: the tapped word's own line, then " + q(a.get("hint2"))]
            for x in d["tokens"]:
                if x.get("why"):
                    L += ["  %s → %s" % (x["w"], q(x["why"]))]
            L += ["Hint 3 — 3rd wrong tap: glow the next unfound target in order, freeze the rest. " + hand]
            seen = set()
            for x in d["tokens"]:
                if x.get("reveal") and x["reveal"] not in seen:
                    seen.add(x["reveal"])
                    L += ["  " + q(x["reveal"])]
            L += ["Developer Notes:", "One wrong-tap counter for the screen. After a Hint-3 finish, no praise VO."]
        elif t == "ROPE_TAP":
            ok = next(c["word"] for c in d["cards"] if c["correct"])
            L += ["On Screen:", "Three picture cards on the rope: " + " · ".join(c["word"] for c in d["cards"]),
                  "Instruction VO:", q(a.get("prompt")), "then the three names in order; taps open after.",
                  "Correct Answer: " + ok, "Correct Response VO:", q(a.get("correct")),
                  "Hint 1:", q(a.get("hint1")), "Hint 2: read all three, then:", q(a.get("hint2")),
                  "Hint 3: glow %s, lock the others. %s" % (ok, hand), q(a.get("hint3")),
                  "Developer Notes:", "One wrong-attempt counter for the screen; silent after a Hint-3 finish."]
        elif t == "ROPE_SORT":
            clips = ", ".join("%s×%d" % (c["label"] or "clip", c["cap"]) for c in d["clips"])
            L += ["On Screen:", ("Rope labelled «%s»; " % d["rope_label"] if d.get("rope_label") else "Rope; ") +
                  "clips: " + clips + ". Cards in the tray: " + " · ".join(c["word"] for c in d["cards"]),
                  "Instruction VO:", q(a.get("prompt")), "then every card's name; drag opens after.",
                  "Correct Response VO — play only the matching line:"]
            L += ["  " + q(c["correct"]) for c in d["cards"] if c.get("correct")]
            L += ["Hint 1:", q(a.get("hint1")), "Hint 2: read only the dropped card, then:", q(a.get("hint2")),
                  "Hint 3: glow the card and its clip, freeze the others. " + hand]
            L += ["  " + q(c["reveal"]) for c in d["cards"] if c.get("reveal")]
            keeps = [c for c in d["cards"] if c.get("keep")]
            if keeps:
                L += ["Hint 3 on a distractor: its line, then guide the first remaining target:"] + ["  " + q(c["keep"]) for c in keeps]
            L += ["Completion: no extra VO.", "Developer Notes:", "A separate wrong-attempt counter per card."]
        elif t == "SENTENCE_COMPLETE":
            L += ["On Screen:", "Picture left; “%s ___ %s” right; options: %s" % (
                  d["sentence_pre"].strip(), d["sentence_post"].strip(), " · ".join(o["word"] for o in d["options"])),
                  "Instruction VO:", q(a.get("prompt")),
                  "then the sentence with a pause at the blank: %s … %s, then the option names; taps open after."
                  % (q(a.get("line_pre")), q(a.get("line_post"))),
                  "Correct Answer: " + d["answer"] + " (tap)", "Correct Response VO:", q(a.get("correct")),
                  "Hint 1:", q(a.get("hint1")), "Hint 2: the sentence with each option previewed, then:", q(a.get("hint2")),
                  "Hint 3: glow the answer and the blank, lock the others. " + hand, q(a.get("hint3"))]
        elif t in ("IFRAME_GAME", "PLATFORM_GAME"):
            vo = d.get("vo", {})
            L = [DRAFT, "Recommendation: %s, GAME (%s), %s" % (s["id"], d.get("game", "platform"), s["phase"]),
                 "After the «अब आपकी बारी!» gate, the game fills the screen (%s in an iframe; config from this card)." % d["src"]]
            if d.get("rounds"):
                L += ["«काम के गुब्बारे»: word balloons float up; pop ONLY the action words; Swiftee acts each one out. No timer, no fail."]
                for k, r in enumerate(d["rounds"], 1):
                    L += ["Round %d (%s): action words %s · distractors %s" % (k, r["scene"], " · ".join(v["word"] for v in r["verbs"]),
                          " · ".join(w["word"] for w in r["nouns"]))]
                L += ["Intro VO: " + q(vo.get("intro")), "Round 1 starts guided — «दौड़ना» waits with a hand: " + q(vo.get("tut_guide")),
                      "Each round: " + q(d["rounds"][0]["instr"]), "A popped word: its own VO, then Swiftee acts it out (play pauses).",
                      "A naming-word balloon: wobble, never pops, " + q(d["rounds"][0]["wrong"]) + "; after 3 wrong taps in a round the next action balloon glows (no hand).",
                      "Round done: " + q(vo.get("round_done")), "End: «9 / 9 काम वाले शब्द», " + q(vo.get("final")) + ", then «आगे» → celebration.",
                      "Developer Notes:", "Popped words hang on the rope at the top. Balloons that float away come back. Events: game_verb_popped, game_noun_tapped, game_round_complete, game_complete."]
        elif t == "CELEBRATION":
            L = [DRAFT, "CELEBRATION — no text on the page. VO:", q(a.get("prompt"))]
        out["%02d" % n] = L
    gates = {"tutorial": [DRAFT, "Gate 1 «चलिए, शुरू करें!» — VO: " + q("vo_pt_tutorial")],
             "guided": [DRAFT, "Gate 2 «चलिए, साथ में करें!» (before Page 4, which is guided) — VO: " + q("vo_pt_guided")],
             "round3": [DRAFT, "Gate 3 «अब आपकी बारी!» (before the game) — VO: " + q("vo_pt_practice")]}
    return out, gates


if __name__ == "__main__":
    b = sys.argv[1]
    card = json.load(open(os.path.join(b, "card.json"), encoding="utf-8"))
    notes, gates = draft(card)
    json.dump(notes, open(os.path.join(b, "_speaker_notes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    json.dump(gates, open(os.path.join(b, "_gate_notes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("OK  %s/_speaker_notes.json (%d pages) + _gate_notes.json" % (b, len(notes)))
