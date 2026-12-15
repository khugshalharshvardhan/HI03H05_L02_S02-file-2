# -*- coding: utf-8 -*-
"""«भाषा के मोती» — the shared lesson builder for LO HI03H05_L02 (Grade 3 Hindi grammar).

The LO's skills share one shape: find a word CLASS inside real sentences — S01 नाम वाले शब्द
(संज्ञा), S02 काम वाले शब्द (क्रिया), S03 विशेषता बताने वाले शब्द (विशेषण). A skill's own builder
supplies the words; the flow, the hint ladder, every templated line and the guards live here.

THE ROPE LOOK (SME review of S01, 2026-11-30). Pearls, shells and the माला are gone: every
collection is a rope with clips and picture-and-word cards. Modules (engine_local/rope_modules.js,
patched in by patch_moti.py): NAAM_MEET (teach), WORD_HUNT (auto demo / guided ghost-tap steps /
free hunt), ROPE_TAP, ROPE_SORT, SENTENCE_COMPLETE with tap_fill. Screens can drop the top
heading (`no_heading`) — the instruction is then VO only and Swiftee sits lower left.

Register: आप (the G2/G3 default; matches the gate lines). Never छोटी/बड़ी, never a तुम form.
The mascot is «स्विफ्टी» everywhere (the dictated «सुफ्ती» in the review is a transcription slip).
"""
import json
import os
import re
import shutil
import sys

FLN_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CARD_TAG = re.compile(r'(<script type="application/json" id="cardData">)(.*?)(</script>)', re.S)
VER_RE = re.compile(r'ENGINE_VERSION\s*=\s*["\']([^"\']+)["\']')
NEED_MODULES = ["NAAM_MEET", "WORD_HUNT", "ROPE_TAP", "ROPE_SORT", "SENTENCE_COMPLETE"]   # + every type a card uses
NEED_CODE = [("function renderRopeLanding(", "the rope landing"),
             ("function buildRope(", "the rope kit"),
             ("function noHeadSync(", "the no-heading layout switch"),
             ("if(d.tap_fill)", "tap-to-fill on the sentence screens"),
             ("function makeHints(", "the three-rung hint ladder"),
             ("function revealHand(", "the per-slide Hint-3 hand switch"),
             ("function sayLocked(", "the per-item praise under an input lock")]
TEST_TYPES = ("ROPE_TAP", "ROPE_SORT", "SENTENCE_COMPLETE", "WORD_HUNT")
COPY_AUDIO = ["sfx_celebrate", "sfx_correct", "sfx_wrong", "sfx_tap", "sfx_pop"]
KIT_GATE_AUDIO = ["vo_pt_guided", "vo_pt_practice"]      # copied from the kit only if not our own
GATE_TITLES = {"tutorial": "चलिए, शुरू करें!", "guided": "चलिए, साथ में करें!",
               "practice": "अब आपकी बारी!", "independent": "अब आपकी बारी!"}
STALE_THEME = ["सीपी", "माला", "मोती", "डालिए", "सुफ्ती"]   # old look / drag verb / name slip; plus each
# lesson's own `banned` list — S01 bans «काम»
# «काम» concept (SME 2026-11-30: «पढ़ती काम बताता है» — remove; the lesson is about naming words ONLY)
PUNCT = "।,?!"


def _tts_safe(text):
    return re.sub(r"\s*—\s*", ", ", text)


def bare(w):
    return w.strip(PUNCT)


class Lesson:
    def __init__(self, code, title_hi, title_en, skill_hi, landing_vo, landing_cards, recap,
                 word_class, hand=None, gate_vo=None, sibling_engine_from=None, banned=None):
        self.code = code
        self.title_hi, self.title_en, self.skill_hi = title_hi, title_en, skill_hi
        self.landing_vo, self.recap = landing_vo, recap
        self.landing_cards = landing_cards      # [(word, img_key, emoji)]
        self.word_class = word_class            # «नाम वाला शब्द» — the class being taught
        self.hand = dict(hand or {})            # slide id -> bool (Hint-3 hand)
        self.gate_vo = dict(gate_vo or {})
        self.sibling = sibling_engine_from
        self.banned = list(banned or [])         # words this lesson must never say (SME rulings)
        self.audio = {}
        self.images = {}                        # key -> emoji fallback
        self.bundle = os.path.join(FLN_ROOT, "G3", code)
        self.engine = os.path.join(self.bundle, "engine_local", "lesson_template.html")

    # ------------------------------------------------------------------ primitives
    def vo(self, vid, text):
        text = _tts_safe(text)
        if vid in self.audio and self.audio[vid] != text:
            raise ValueError("clip %s registered twice:\n  %s\n  %s" % (vid, self.audio[vid], text))
        self.audio[vid] = text
        return vid

    def img(self, key, emoji):
        self.images[key] = emoji
        return key

    def name_clip(self, slug, word):
        return self.vo("vo_name_" + slug, bare(word))

    # ------------------------------------------------------------------ tutorial
    def meet(self, sid, heading, prompt, cards, no_heading=True):
        """cards = [(cat, word, img_key, emoji, line_word, line)] — «यह है मीना।» then
        «मीना एक व्यक्ति का नाम है।»: the word appears on the first clip, the category on the second."""
        out = []
        for i, (cat, word, key, emoji, lw, line) in enumerate(cards):
            out.append({"cat": cat, "word": word, "img": self.img(key, emoji), "emoji": emoji,
                        "audio_word": self.vo("vo_%s_w%d" % (sid.lower(), i + 1), lw),
                        "audio": self.vo("vo_%s_c%d" % (sid.lower(), i + 1), line)})
        return {"id": sid, "phase": "tutorial", "eis": "iconic", "type": "NAAM_MEET",
                "prompt_hi": heading,
                "audio": {"prompt": self.vo("vo_%s_prompt" % sid.lower(), prompt)},
                "data": {"cards": out, "no_heading": no_heading}}

    def _tokens(self, sid, tokens):
        """tokens = [(word, target?, cat, slug, why, reveal) | "/"]; returns (data_tokens, line)"""
        out, words = [], []
        for t in tokens:
            if t == "/":
                out.append({"br": True})
                continue
            w, is_t, cat, slug, why, reveal = (list(t) + [None] * 6)[:6]
            tok = {"w": w}
            words.append(w)
            if cat:
                tok["cat"] = cat
            if is_t:
                tok["t"] = True
                tok["audio"] = self.name_clip(slug, w)
                if reveal:
                    tok["reveal"] = self.vo("vo_rev_%s_%s" % (sid.lower(), slug), reveal)
            if why:
                tok["why"] = self.vo("vo_why_%s" % (slug if slug else re.sub(r"\W", "", bare(w))), why)
            out.append(tok)
        return out, " ".join(words)

    def _scene(self, d, scene, scene_emoji):
        if scene:
            d["scene_img"], d["scene_emoji"] = self.img(scene, scene_emoji), scene_emoji

    def hunt_demo(self, sid, heading, prompt, tokens, demo, summary, scene=None, scene_emoji=None):
        """The tutorial demo. demo = [(word_index_ignoring_breaks, line)]"""
        toks, line = self._tokens(sid, tokens)
        idx = [i for i, t in enumerate(toks) if not t.get("br")]
        steps = [{"i": idx[k], "audio": self.vo("vo_%s_d%d" % (sid.lower(), n + 1), text)}
                 for n, (k, text) in enumerate(demo)]
        d = {"tokens": toks, "auto": True, "demo": steps, "no_heading": True}
        self._scene(d, scene, scene_emoji)
        return {"id": sid, "phase": "tutorial", "eis": "symbolic", "type": "WORD_HUNT",
                "prompt_hi": heading,
                "audio": {"prompt": self.vo("vo_%s_prompt" % sid.lower(), prompt),
                          "line": self.vo("vo_%s_line" % sid.lower(), line),
                          "summary": self.vo("vo_%s_summary" % sid.lower(), summary)},
                "data": d}

    # ------------------------------------------------------------------ guided
    def hunt_guided(self, sid, heading, tokens, steps, after, summary, scene=None, scene_emoji=None):
        """Light guided practice (Page 4): the VO asks for each naming word in turn, a ghost hand
        points at it, the child taps. steps = [(word_index, ask, early, explain)];
        after = [(word_index, line)] — the action word explained once the names are collected."""
        toks, line = self._tokens(sid, tokens)
        idx = [i for i, t in enumerate(toks) if not t.get("br")]
        st = []
        for n, (k, ask, early, explain) in enumerate(steps):
            st.append({"i": idx[k], "ask": self.vo("vo_%s_ask%d" % (sid.lower(), n + 1), ask),
                       "early": self.vo("vo_%s_early%d" % (sid.lower(), n + 1), early),
                       "explain": self.vo("vo_%s_d%d" % (sid.lower(), n + 1), explain)})
        af = [{"i": idx[k], "audio": self.vo("vo_%s_after%d" % (sid.lower(), n + 1), text)}
              for n, (k, text) in enumerate(after)]
        d = {"tokens": toks, "steps": st, "after": af, "no_heading": True}
        self._scene(d, scene, scene_emoji)
        ln = self.vo("vo_%s_line" % sid.lower(), line)
        return {"id": sid, "phase": "guided", "eis": "enactive", "type": "WORD_HUNT",
                "prompt_hi": heading,
                "audio": {"prompt": ln, "line": ln,      # the SME's entry VO IS the sentence
                          "summary": self.vo("vo_%s_summary" % sid.lower(), summary)},
                "data": d}

    def _rungs(self, sid, prompt, hint1, hint2, hint3=None, correct=None):
        a = {"prompt": self.vo("vo_%s_prompt" % sid.lower(), prompt),
             "hint1": self.vo("vo_%s_hint1" % sid.lower(), hint1),
             "hint2": self.vo("vo_%s_hint2" % sid.lower(), hint2)}
        if hint3:
            a["hint3"] = self.vo("vo_%s_hint3" % sid.lower(), hint3)
        if correct:
            a["correct"] = self.vo("vo_%s_correct" % sid.lower(), correct)
        return a

    def hunt(self, sid, heading, prompt, tokens, hint1, hint2, correct, scene=None, scene_emoji=None):
        toks, line = self._tokens(sid, tokens)
        a = self._rungs(sid, prompt, hint1, hint2, correct=correct)
        a["line"] = self.vo("vo_%s_line" % sid.lower(), line)
        d = {"tokens": toks, "hint3_hand": self.hand.get(sid, True), "no_heading": True}
        self._scene(d, scene, scene_emoji)
        return {"id": sid, "phase": "guided", "eis": "enactive", "type": "WORD_HUNT",
                "prompt_hi": heading, "audio": a, "data": d}

    def tap(self, sid, heading, prompt, options, answer, hint1, hint2, hint3, correct):
        """options = [(word, slug, img_key, emoji)] — picture cards on the rope"""
        return {"id": sid, "phase": "guided", "eis": "symbolic", "type": "ROPE_TAP",
                "prompt_hi": heading,
                "audio": self._rungs(sid, prompt, hint1, hint2, hint3, correct),
                "data": {"hint3_hand": self.hand.get(sid, True),
                         "cards": [{"word": w, "img": self.img(k, e), "emoji": e,
                                    "audio": self.name_clip(s, w), "correct": w == answer}
                                   for w, s, k, e in options]}}

    def _clip(self, c):
        """(key, label, cap) or (key, label, cap, img_key, emoji) — a clip label with a picture"""
        k, l, cap = c[:3]
        d = {"key": k, "label": l, "cap": cap}
        if len(c) > 3 and c[3]:
            d["img"], d["emoji"] = self.img(c[3], c[4] if len(c) > 4 else ""), (c[4] if len(c) > 4 else "")
        return d

    def sort(self, sid, heading, prompt, clips, cards, hint1, hint2, rope_label=None, no_heading=False):
        """clips = [(key, label, cap)]; cards = [(word, bin|None, img_key, emoji, slug, praise, reveal, keep)].
        bin None = a distractor that stays in the tray (needs `keep`, its Hint-3 line)."""
        out = []
        for w, b, key, emoji, slug, praise, reveal, keep in cards:
            c = {"bin": b, "word": w, "img": self.img(key, emoji) if key else None, "emoji": emoji,
                 "audio": self.name_clip(slug, w)}
            if b:
                c["reveal"] = self.vo("vo_rev_%s_%s" % (sid.lower(), slug), reveal)
                c["correct"] = self.vo("vo_ok_%s_%s" % (sid.lower(), slug), praise)
            else:
                c["keep"] = self.vo("vo_keep_%s_%s" % (sid.lower(), slug), keep)
            out.append(c)
        d = {"hint3_hand": self.hand.get(sid, True), "no_heading": no_heading,
             "clips": [self._clip(c) for c in clips], "cards": out}
        if rope_label:
            d["rope_label"] = rope_label
        return {"id": sid, "phase": "guided", "eis": "enactive", "type": "ROPE_SORT",
                "prompt_hi": heading, "audio": self._rungs(sid, prompt, hint1, hint2), "data": d}

    def sentence(self, sid, pre, post, answer, scene, scene_emoji, options, hint3, correct):
        """options = [(word, slug, img_key, emoji)]. Tap-to-fill; the sentence is read with a
        pause at the blank (two clips), then the option names."""
        p = "चित्र देखकर सही शब्द चुनकर वाक्य पूरा कीजिए।"
        opts = [{"word": w, "img": self.img(k, e), "emoji": e, "audio": self.name_clip(s, w),
                 "sent": self.vo("vo_sent_%s_%s" % (sid.lower(), s), pre + w + post)}
                for w, s, k, e in options]
        a = self._rungs(sid, p, "फिर से देखिए। " + p, p, hint3, correct)
        a["line_pre"] = self.vo("vo_%s_pre" % sid.lower(), pre.strip())
        a["line_post"] = self.vo("vo_%s_post" % sid.lower(), post.strip())
        return {"id": sid, "phase": "guided", "eis": "symbolic", "type": "SENTENCE_COMPLETE",
                "prompt_hi": "सही शब्द चुनकर वाक्य पूरा कीजिए।", "audio": a,
                "data": {"sentence_pre": pre, "sentence_post": post, "answer": answer, "tap_fill": True,
                         "hint3_hand": self.hand.get(sid, False),
                         "scene_img": self.img(scene, scene_emoji), "scene_emoji": scene_emoji,
                         "options": opts}}

    def game(self, sid, src, stages, lines, instr, wrong):
        """The platform game (round 3, before the celebration). It runs in an iframe (Game.html) and
        gets this config from the lesson by postMessage. stages = [(cat, [(word, img, emoji, ok)])];
        lines = {key: text} (tutorial, fall, early, stage_done, final); instr = {cat: text};
        wrong = {cat: text}. Every correct card speaks «दादी, व्यक्ति का नाम।»."""
        vo = {k: self.vo("vo_gm_" + k, t) for k, t in lines.items()}
        st = []
        for n, (cat, cards) in enumerate(stages):
            cs = []
            for w, key, emoji, ok in cards:
                c = {"word": w, "img": self.img(key, emoji), "emoji": emoji, "ok": bool(ok)}
                if ok:
                    c["vo"] = self.vo("vo_gm_ok_%d_%s" % (n + 1, key.split("_", 1)[1]), "%s, %s का नाम।" % (w, cat))
                cs.append(c)
            st.append({"cat": cat, "cards": cs,
                       "instr": self.vo("vo_gm_instr_%d" % (n + 1), instr[cat]),
                       "wrong": self.vo("vo_gm_wrong_%d" % (n + 1), wrong[cat])})
        return {"id": sid, "phase": "practice", "eis": "enactive", "type": "PLATFORM_GAME",
                "prompt_hi": "खेल: सही नाम वाले कार्ड इकट्ठे कीजिए।",
                "audio": {"prompt": vo["tut_move"]},
                "data": {"src": src, "stages": st, "vo": vo, "no_heading": True}}

    def balloon_game(self, sid, src, rounds, lines, instr, wrong):
        """«काम के गुब्बारे» (round 3): word balloons rise; the child pops the action words and
        Swiftee acts each one out. rounds = [(scene, [(verb, act)], [noun, …])]; act is the
        animation name the game knows (run, jump, dance, swim, fly, sing, read, laugh, play)."""
        vo = {k: self.vo("vo_gm_" + k, t) for k, t in lines.items()}
        rs = []
        for n, (scene, verbs, nouns) in enumerate(rounds):
            rs.append({"scene": scene,
                       "verbs": [{"word": v[0], "act": v[1],
                                  "vo": self.vo("vo_gm_v_%s" % v[1], v[2] if len(v) > 2 else v[0])} for v in verbs],
                       "nouns": [{"word": w} for w in nouns],
                       "instr": self.vo("vo_gm_instr_%d" % (n + 1), instr),
                       "wrong": self.vo("vo_gm_wrong", wrong)})
        return {"id": sid, "phase": "practice", "eis": "enactive", "type": "IFRAME_GAME",
                "prompt_hi": "खेल: काम वाले शब्दों के गुब्बारे फोड़िए।",
                "audio": {"prompt": vo["intro"]},
                "data": {"src": src, "game": "balloons", "rounds": rs, "vo": vo, "no_heading": True}}

    def hub(self, sid, heading, center, intro, words, summary):
        """A recap hub: a circle «<center>» in the middle; arrows reach out one by one to the
        words already met, each spoken; then the summary. words = [(word, img_key, emoji, line)]"""
        ws = [{"word": w, "img": self.img(k, e) if k else None, "emoji": e,
               "audio": self.vo("vo_%s_w%d" % (sid.lower(), n + 1), line)} for n, (w, k, e, line) in enumerate(words)]
        return {"id": sid, "phase": "tutorial", "eis": "iconic", "type": "WORD_HUB", "prompt_hi": heading,
                "audio": {"prompt": self.vo("vo_%s_prompt" % sid.lower(), intro),
                          "summary": self.vo("vo_%s_summary" % sid.lower(), summary)},
                "data": {"center": center, "words": ws, "no_heading": True}}

    def external_game(self, sid, src, lines, prompt_key):
        """A game supplied as its own HTML (e.g. the SME's «क्रिया का खज़ाना»). Every line the game
        speaks is recorded here; the lesson sends the game {text: clip} so it plays recorded audio
        instead of browser speech. lines = {key: text}. Game lines are the game author's words:
        the register guard applies, the lesson's own word-ban does not."""
        vo = {k: self.vo("vo_gx_" + k, t) for k, t in lines.items()}
        return {"id": sid, "phase": "practice", "eis": "enactive", "type": "IFRAME_GAME",
                "prompt_hi": "खेल: काम वाला शब्द चुनकर खज़ाने तक पहुँचिए।",
                "audio": {"prompt": vo[prompt_key]},
                "data": {"src": src, "game": "external", "no_heading": True,
                         "vo_map": {self.audio[v]: "assets/Audio/%s.ogg" % v for v in vo.values()}}}

    def celebration(self):
        return {"id": "CEL", "phase": "independent", "eis": "iconic", "type": "CELEBRATION",
                "prompt_hi": self.recap,
                "audio": {"prompt": self.vo("vo_cel_prompt", self.recap)}, "data": {}}

    # ------------------------------------------------------------------ card
    def card(self, slides):
        self.vo("vo_landing", self.landing_vo)
        self.vo("vo_try_again", "एक बार फिर सुनिए।")
        for ph, t in self.gate_vo.items():
            self.vo("vo_pt_" + ph, t)
        counts = {}
        for s in slides:
            counts[s["phase"]] = counts.get(s["phase"], 0) + 1
        audio = {v: "assets/Audio/%s.ogg" % v for v in sorted(self.audio)}
        for v in COPY_AUDIO + KIT_GATE_AUDIO:
            audio.setdefault(v, "assets/Audio/%s.ogg" % v)
        cells = [{"word": w, "img": self.img(k, e), "emoji": e} for w, k, e in self.landing_cards]
        return {
            "version": "0.2", "skill_code": self.code, "lo_code": self.code.rsplit("_", 1)[0],
            "grade": "03", "attribute": self.code[4:7], "skill_type": "CORE", "medium": "hi",
            "title": {"hi": self.title_hi, "en": self.title_en}, "subtitle_hi": "",
            "theme": "toybox", "look": "rope", "skill_description_hi": self.skill_hi,
            "landing_audio": "vo_landing",
            "landing_hero": {"kind": "rope", "cells": cells},
            "phase_transition_audio": {"tutorial": "vo_pt_tutorial", "guided": "vo_pt_guided",
                                       "practice": "vo_pt_practice"},
            "phase_transition_title": dict(GATE_TITLES),
            "phase_distribution": counts,
            "scaffold_rules": {"nudge_timeout_ms": {"guided": 6000, "practice": 8000},
                               "idle_hint_ms": 9000, "max_attempts": 3, "hand_on_attempt": 3,
                               "reveal_on_attempt": 3, "silent_after_reveal": True},
            "signals_expected": ["slide_entered", "slide_completed", "train_tap_first_try",
                                 "matra_sort_item", "matra_sort_first_try", "word_hunt_found",
                                 "word_hunt_complete", "sentence_complete", "answer_wrong",
                                 "hint_shown", "idle_cue", "phase_transition", "lesson_completed"],
            "_emoji_fallback": dict(self.images),
            "assets": {"audio": audio, "audio_text": dict(self.audio),
                       "image": {k: "assets/Images/%s.png" % k for k in sorted(self.images)},
                       "audio_ext": "ogg", "img_ext": "png"},
            "slides": slides}

    # ------------------------------------------------------------------ guards
    def guards(self, src, slides, card):
        m = VER_RE.search(src)
        if not m:
            sys.exit("X  no ENGINE_VERSION in engine_local")
        for name in sorted(set(NEED_MODULES) | {s["type"] for s in slides if s["type"] != "CELEBRATION"}):
            if ("SlideModules." + name + " = ") not in src:
                sys.exit("X  engine_local lacks %s — run engine_local/patch_moti.py + inject_train.py" % name)
        for need, why in NEED_CODE:
            if need not in src:
                sys.exit("X  engine_local lacks %s — run engine_local/patch_moti.py + inject_train.py" % why)
        print("  OK  engine: %s  (per-game engine_local, rope look)" % m.group(1))

        ph = [s["phase"] for s in slides]
        if ph[-1:] != ["independent"] or "guided" not in ph or ph[0] != "tutorial":
            sys.exit("X  flow guard: phases %s" % ph)
        order = {"tutorial": 0, "guided": 1, "practice": 2, "independent": 2}
        if [order[p] for p in ph] != sorted(order[p] for p in ph):
            sys.exit("X  flow guard: phases out of order %s" % ph)
        print("  OK  flow guard: %s" % card["phase_distribution"])

        for s in slides:
            if not (s.get("prompt_hi") or "").strip():
                sys.exit("X  prompt guard: %s has no heading text (kept for notes even when hidden)" % s["id"])
        bad_tum = ["करो", "देखो", "सुनो", "बताओ", "डालो", "चुनो", "सोचो", "पढ़ो", "तुम", "तुमने", "ढूँढो"]
        for vid, t in list(self.audio.items()) + [("", s.get("prompt_hi", "")) for s in slides] + [("", self.title_hi)]:
            for b in bad_tum:
                if re.search(r"(?<![ऀ-ॿ])" + b + r"(?![ऀ-ॿ])", t):
                    sys.exit("X  register guard: %r is a तुम form in: %s" % (b, t))
            for b in ("छोटी", "बड़ी"):
                if b in t:
                    sys.exit("X  register guard: %r in: %s" % (b, t))
            for b in STALE_THEME + ([] if vid.startswith("vo_gx_") else self.banned):
                if b in t:
                    sys.exit("X  theme guard: %r (old pearl/shell look or a drag verb) in: %s" % (b, t))
        print("  OK  prompt + register + theme guard: आप throughout, no सीपी/माला/मोती/डालिए (%d clips)" % len(self.audio))

        for s in slides:
            a, d = s.get("audio") or {}, s.get("data") or {}
            if s["type"] == "WORD_HUNT":
                toks = [t for t in d["tokens"] if not t.get("br")]
                tg = [i for i, t in enumerate(d["tokens"]) if t.get("t")]
                if not tg:
                    sys.exit("X  hunt guard: %s has no target word" % s["id"])
                if d.get("auto"):
                    for st in d["demo"]:
                        if not (0 <= st["i"] < len(d["tokens"])) or d["tokens"][st["i"]].get("br"):
                            sys.exit("X  hunt guard: %s demo index %s" % (s["id"], st["i"]))
                    if [st["i"] for st in d["demo"] if d["tokens"][st["i"]].get("t")] != tg:
                        sys.exit("X  hunt guard: %s demo must visit every target, in order" % s["id"])
                elif d.get("steps"):
                    if [st["i"] for st in d["steps"]] != tg:
                        sys.exit("X  hunt guard: %s steps must ask for every target, in order" % s["id"])
                    for st in d["steps"]:
                        if not (st.get("ask") and st.get("early") and st.get("explain")):
                            sys.exit("X  hunt guard: %s step lacks ask/early/explain" % s["id"])
                    for need in ("line", "summary"):
                        if not a.get(need):
                            sys.exit("X  hunt guard: %s has no %s" % (s["id"], need))
                else:
                    for i in tg:
                        if not d["tokens"][i].get("reveal"):
                            sys.exit("X  hunt guard: %s target %r has no Hint-3 line" % (s["id"], d["tokens"][i]["w"]))
                    for t in toks:
                        if not t.get("t") and not t.get("why"):
                            sys.exit("X  hunt guard: %s non-target %r has no Hint-2 «why» line" % (s["id"], t["w"]))
                    for need in ("prompt", "hint1", "hint2", "correct", "line"):
                        if not a.get(need):
                            sys.exit("X  hint guard: %s has no %s" % (s["id"], need))
            if s["type"] in ("ROPE_TAP", "SENTENCE_COMPLETE"):
                for need in ("prompt", "hint1", "hint2", "hint3", "correct"):
                    if not a.get(need):
                        sys.exit("X  hint guard: %s has no %s" % (s["id"], need))
                if s["type"] == "ROPE_TAP" and sum(1 for c in d["cards"] if c["correct"]) != 1:
                    sys.exit("X  tap guard: %s needs exactly one correct card" % s["id"])
            if s["type"] == "SENTENCE_COMPLETE" and d.get("tap_fill"):
                if not (a.get("line_pre") and a.get("line_post")):
                    sys.exit("X  sentence guard: %s tap_fill needs line_pre/line_post" % s["id"])
            if s["type"] == "ROPE_SORT":
                if a.get("correct"):
                    sys.exit("X  hint guard: %s has a screen-level praise (no completion VO)" % s["id"])
                keys = {}
                for c in d["clips"]:
                    keys[c["key"]] = keys.get(c["key"], 0) + c["cap"]
                need = {}
                for c in d["cards"]:
                    if c["bin"]:
                        if c["bin"] not in keys:
                            sys.exit("X  sort guard: %s card %r for a clip that does not exist" % (s["id"], c["word"]))
                        if not (c.get("reveal") and c.get("correct")):
                            sys.exit("X  hint guard: %s card %r lacks reveal/praise" % (s["id"], c["word"]))
                        need[c["bin"]] = need.get(c["bin"], 0) + 1
                    elif not c.get("keep"):
                        sys.exit("X  hint guard: %s distractor %r lacks its Hint-3 «keep» line" % (s["id"], c["word"]))
                if need != keys:
                    sys.exit("X  sort guard: %s clip capacity %s != cards %s" % (s["id"], keys, need))
            for t in (d.get("tokens") or []):
                if t.get("cat") and t["cat"] in self.banned:
                    sys.exit("X  theme guard: %s shows a «काम» chip on %r — naming words only" % (s["id"], t["w"]))
            if s["type"] == "WORD_HUB":
                if not (2 <= len(d["words"]) <= 6) or not d.get("center"):
                    sys.exit("X  hub guard: %s needs a centre and 2-6 words" % s["id"])
            if s["type"] == "IFRAME_GAME":
                if not os.path.exists(os.path.join(self.bundle, d["src"])):
                    sys.exit("X  game guard: %s not found in the bundle" % d["src"])
                if d.get("game") == "external":
                    src_txt = open(os.path.join(self.bundle, d["src"]), encoding="utf-8").read()
                    if "SwiftPAL lesson bridge" not in src_txt:
                        sys.exit("X  game guard: %s lacks the lesson bridge (recorded VO)" % d["src"])
                for n, rd in enumerate(d.get("rounds", [])):
                    if len(rd["verbs"]) < 3 or len(rd["nouns"]) < 3:
                        sys.exit("X  game guard: round %d needs 3+ action words and 3+ distractors" % (n + 1))
                for k in (("intro", "tut_guide", "round_done", "final") if d.get("game") == "balloons" else ()):
                    if k not in d["vo"]:
                        sys.exit("X  game guard: missing VO %s" % k)
            if s["type"] == "PLATFORM_GAME":
                for n, stg in enumerate(d["stages"]):
                    ok = [c for c in stg["cards"] if c["ok"]]
                    if len(ok) != 3 or len(stg["cards"]) != 6:
                        sys.exit("X  game guard: stage %d needs 3 correct + 3 distractors" % (n + 1))
                    if any(not c.get("vo") for c in ok):
                        sys.exit("X  game guard: stage %d correct card without its VO" % (n + 1))
                for k in ("tut_move", "tut_jump", "tut_collect", "tut_guide", "tut_guide2", "fall", "early", "stage_done", "final"):
                    if k not in d["vo"]:
                        sys.exit("X  game guard: missing VO %s" % k)
                if not os.path.exists(os.path.join(self.bundle, d["src"])):
                    sys.exit("X  game guard: %s not found in the bundle" % d["src"])
            if s["type"] in TEST_TYPES and not d.get("auto") and not d.get("steps") and "hint3_hand" not in d:
                sys.exit("X  hint guard: %s does not say whether Hint 3 shows the hand" % s["id"])
        hand = [s["id"] for s in slides if (s.get("data") or {}).get("hint3_hand")]
        print("  OK  hint guard: 3 rungs on every test; per-card praise on sorts; hand at Hint 3 on %s" % ",".join(hand))

        declared = set(card["assets"]["audio"])
        for s in slides:
            for v in (s.get("audio") or {}).values():
                if v not in declared:
                    sys.exit("X  audio guard: %s -> %s undeclared" % (s["id"], v))
        print("  OK  audio guard: %d clips declared" % len(declared))

    # ------------------------------------------------------------------ stale audio / images
    def quarantine_stale(self):
        script = os.path.join(self.bundle, "_vo_script.json")
        adir = os.path.join(self.bundle, "assets", "Audio")
        old = json.load(open(script, encoding="utf-8")) if os.path.exists(script) else {}
        q = os.path.join(self.bundle, "_quarantine", "stale_audio")
        moved = []
        for vid, text in self.audio.items():
            f = os.path.join(adir, vid + ".ogg")
            own = vid.startswith("vo_pt_") and old.get(vid) != text     # a kit copy we now record ourselves
            if os.path.exists(f) and ((vid in old and old[vid] != text) or own):
                os.makedirs(q, exist_ok=True)
                dst = os.path.join(q, vid + ".ogg")
                if os.path.exists(dst):
                    os.remove(dst)
                shutil.move(f, dst)
                moved.append(vid)
        for fn in os.listdir(adir) if os.path.isdir(adir) else []:
            vid = fn.rsplit(".", 1)[0]
            if fn.endswith(".ogg") and vid not in self.audio and vid not in COPY_AUDIO + KIT_GATE_AUDIO:
                os.makedirs(q, exist_ok=True)
                dst = os.path.join(q, fn)
                if os.path.exists(dst):
                    os.remove(dst)
                shutil.move(os.path.join(adir, fn), dst)
                moved.append(vid + " (unused)")
        return moved

    # ------------------------------------------------------------------ emit
    def emit(self, slides):
        if not os.path.exists(self.engine):
            sys.exit("X  no engine_local/lesson_template.html in %s" % self.bundle)
        src = open(self.engine, encoding="utf-8").read()
        card = self.card(slides)
        self.guards(src, slides, card)
        for sub in ("UI", "Audio", "Images"):
            os.makedirs(os.path.join(self.bundle, "assets", sub), exist_ok=True)
        stale = self.quarantine_stale()
        with open(os.path.join(self.bundle, "card.json"), "w", encoding="utf-8") as f:
            json.dump(card, f, ensure_ascii=False, indent=2)
        payload = json.dumps(card, ensure_ascii=False, indent=2)
        out = CARD_TAG.sub(lambda m: m.group(1) + "\n" + payload + "\n" + m.group(3), src, count=1)
        with open(os.path.join(self.bundle, self.code + ".html"), "w", encoding="utf-8") as f:
            f.write(out)
        with open(os.path.join(self.bundle, "_vo_script.json"), "w", encoding="utf-8") as f:
            json.dump(self.audio, f, ensure_ascii=False, indent=2)
        have = sum(1 for v in self.audio
                   if os.path.exists(os.path.join(self.bundle, "assets", "Audio", v + ".ogg")))
        imgs = [k for k in self.images
                if not os.path.exists(os.path.join(self.bundle, "assets", "Images", k + ".png"))]
        print("  OK  card:   %d slides  %s" % (len(slides), card["phase_distribution"]))
        print("  %s  audio:  %d/%d recorded%s" % ("OK" if have == len(self.audio) else "..", have,
              len(self.audio), ("  — %d quarantined: %s" % (len(stale), ", ".join(stale))) if stale else ""))
        print("  %s  images: %d/%d present%s" % ("OK" if not imgs else "..", len(self.images) - len(imgs),
              len(self.images), ("  — missing: " + ", ".join(imgs)) if imgs else ""))
        print("  OK  html:   %s.html" % self.code)
        return card
