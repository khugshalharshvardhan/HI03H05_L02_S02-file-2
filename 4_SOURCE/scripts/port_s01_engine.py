#!/usr/bin/env python3
"""Rebuild HI03H05_L02_S02.html on the FINISHED engine of HI03H05_L02_S01.

S01 (../HI03H05_L02_S01_file-1/3_BUILD/HI03H05_L02_S01.html) carries every SME fix made after the
first build: layout, buttons, animations, gates, celebration, hint ladder, audio nets. S02 must look
and behave exactly the same, so this script takes S01's HTML as it is and changes only:

  1. the <title> and the embedded card (S02's content, plus S01's gate / celebration settings and
     the per-slide switches S01's SME review turned on: headings on, no rope label, gate_before,
     the shared sentence instruction, the worked example on G7, the summary on G3);
  2. the few engine features S02 needs that S01 never had:
       - WORD_HUB (page 5, the «काम वाले शब्द» circle) and its styles,
       - picture clip labels on ROPE_SORT (page 12: कुत्ता / मुर्गा / गाय) and text-only cards,
       - IFRAME_GAME (page 16: the submarine game in Swiftee_Kriya_Quest_Enhanced.html);
  3. S01's word-timing tables belong to S01's recordings. S02's own live in 4_SOURCE/word_cues.json
     (made by time_words.py) and reach the engine through the card: CARD.word_cues / data.word_onsets;
  4. S02 fits the whole picture to each frame, including when the picture and frame have different shapes.

Clip lengths (assets.audio_dur) are measured from the files on every run, so run it again after
new voice-overs are generated:   python3 4_SOURCE/scripts/port_s01_engine.py
"""
import json, os, re, struct, sys, wave

HERE = os.path.dirname(os.path.abspath(__file__))
S02 = os.path.normpath(os.path.join(HERE, "..", ".."))
S01 = os.path.normpath(os.path.join(S02, "..", "HI03H05_L02_S01_file-1"))
S01_HTML = os.path.join(S01, "3_BUILD", "HI03H05_L02_S01.html")
S02_BUILD = os.path.join(S02, "3_BUILD")
OUT_HTML = os.path.join(S02_BUILD, "HI03H05_L02_S02.html")
CARD_JSON = os.path.join(S02_BUILD, "card.json")
WORD_CUES = os.path.join(S02, "4_SOURCE", "word_cues.json")


# ------------------------------------------------------------------ clip lengths
def ogg_seconds(path):
    data = open(path, "rb").read()
    rate = None
    i = data.find(b"\x01vorbis")
    if i >= 0:
        rate = struct.unpack("<I", data[i + 12:i + 16])[0]
        skip = 0
    else:
        i = data.find(b"OpusHead")
        if i >= 0:
            rate, skip = 48000, struct.unpack("<H", data[i + 10:i + 12])[0]
    if not rate:
        return None
    last = data.rfind(b"OggS")
    if last < 0:
        return None
    granule = struct.unpack("<q", data[last + 6:last + 14])[0]
    return round(max(0, granule - skip) / rate, 3)


def wav_seconds(path):
    try:
        with wave.open(path) as w:
            return round(w.getnframes() / float(w.getframerate()), 3)
    except Exception:
        return None


def clip_seconds(path):
    if not os.path.exists(path):
        return None
    head = open(path, "rb").read(4)   # several S02 clips are WAV data under an .ogg name
    if head == b"RIFF":
        return wav_seconds(path)
    if head == b"OggS":
        return ogg_seconds(path)
    return None


# ------------------------------------------------------------------ the card
def build_card(s01_card):
    card = json.load(open(CARD_JSON, encoding="utf-8"))
    # S01's three-piece Swiftee gate and the lip-synced celebration (generic UI, not content)
    card["gate"] = s01_card["gate"]
    card["end_anim"] = s01_card["end_anim"]
    A = card["assets"]
    audio, text = A["audio"], A.setdefault("audio_text", {})

    def vo(vid, line, ext="ogg"):
        audio.setdefault(vid, "assets/Audio/%s.%s" % (vid, ext))
        if os.path.exists(os.path.join(S02_BUILD, "assets", "Audio", vid + ".wav")):
            audio[vid] = "assets/Audio/%s.wav" % vid
        text[vid] = line
        return vid

    by = {s["id"]: s for s in card["slides"]}
    for sid, scene in (
        ("T2a", "scn_meena_walks_to_school"),
        ("T2b", "scn_rohan_khana_animated"),
    ):
        A["image"][scene] = f"assets/Images/{scene}.gif"
        by[sid]["data"]["scene_img"] = scene
    # S01 review: guided pages show their heading; the transition plays only where a slide asks
    for sid in ("T3a", "T3b", "G3", "G5", "G6"):
        by[sid]["data"]["no_heading"] = False
    by["T3a"]["data"]["gate_before"] = True
    by["GM"]["data"]["gate_before"] = True
    # S01 review: the rope on the sort page carries no label
    by["G4"]["data"].pop("rope_label", None)
    # S01 review: one shared instruction on both sentence pages
    instr = vo("vo_sentence_instruction", "चित्र देखकर सही शब्द चुनकर वाक्य पूरा कीजिए।", "wav")
    for sid in ("G7", "G8"):
        by[sid]["prompt_hi"] = text[instr]
        by[sid]["audio"]["prompt"] = instr
    # Review (26 Dec): G7's heading is shorter; its instruction VO stays the shared one
    by["G7"]["prompt_hi"] = "सही शब्द से वाक्य पूरा कीजिए।"
    # Review (26 Dec): G4 - the children read the options themselves; hint 2 reads them all, then asks
    by["G4"]["audio"]["hint2"] = vo("vo_g4_hint2_all", "अब सोचिए, इनमें से कौन-सा शब्द काम बताता है? वही क्लिप पर लगाइए।", "wav")
    by["G4"]["data"]["silent_options"] = True
    # S01 review: a summary after the free hunt on the first practice sentence
    # (until it is recorded the page ends on its own praise line, vo_g3_correct)
    g3 = vo("vo_g3_summary", "इस वाक्य में दो काम वाले शब्द हैं—बनाती हैं और पढ़ती हैं।")
    by["G3"]["audio"].pop("summary", None)
    if os.path.exists(os.path.join(S02_BUILD, audio[g3])):
        by["G3"]["audio"]["summary"] = g3
    # S01 review (15 Dec): sort and sentence pages praise with one plain «शाबाश!»; the sentence page
    # then reads the finished sentence word by word
    praise = vo("vo_shabash", "शाबाश!", "wav")
    for sid in ("G7", "G8"):
        by[sid]["audio"]["correct"] = praise
    # S01 review: a worked example before the first sentence page. The example's answer sits in a
    # distractor's place, so the demo never shows where उड़ती is.
    by["G7"]["data"]["demo"] = {
        "pre": "मछली पानी में ", "post": " है।", "answer": "तैरती",
        "img": "scn_machli_paani",
        "intro": vo("vo_g7_demo_intro", "आइए जानते हैं कि सही शब्द चुनकर वाक्य पूरा कैसे करना है।", "wav"),
        "question": vo("vo_g7_demo_question", "देखिए, मछली पानी में क्या करती है?"),
        "recap": vo("vo_g7_demo_recap", "मछली पानी में तैरती है।"),
        # S01 review (15 Dec): the child taps the example's answer; the hand only points at it
        "nudge": vo("vo_g7_demo_nudge", "इस शब्द पर टैप कीजिए।"),
        "instruction_hi": "सही शब्द से वाक्य पूरा कीजिए।",
        "replacements": {
            "पेड़": {"word": "तैरती", "img": "obj_tairna", "emoji": "🏊"},
            "उड़ती": {"word": "किताब", "img": "obj_kitab", "emoji": "📕"},
            "घोंसला": {"word": "गेंद", "img": "obj_gend", "emoji": "⚽"},
        },
    }
    card["_emoji_fallback"]["scn_machli_paani"] = "🐟"
    # until that scene is drawn, the game's fish stands in for it
    A.setdefault("image", {})["scn_machli_paani"] = (
        "assets/Images/scn_machli_paani.png"
        if os.path.exists(os.path.join(S02_BUILD, "assets", "Images", "scn_machli_paani.png"))
        else "assets/kriya_mela/underwater-3d/fish.png")
    # the submarine game speaks its own lines; the old map game's VO table no longer applies
    by["GM"]["data"].pop("vo_map", None)
    by["GM"]["data"]["src"] = "Swiftee_Kriya_Quest_Enhanced.html"
    # word timings, measured on S02's own recordings
    cues = json.load(open(WORD_CUES, encoding="utf-8"))
    card["word_cues"] = {k: cues[k] for k in ("line", "summary", "sentence", "labels", "cat")}
    by["T1"]["data"]["word_onsets"] = [cues["word"][c["audio_word"]] for c in by["T1"]["data"]["cards"]]
    by["G7"]["data"]["demo"]["cues"] = cues["demo"]["vo_g7_demo_recap"]
    # the 28 Dec recordings are saved as assets/Audio/<id>.wav: use them over the older .ogg
    for vid, rel in list(audio.items()):
        if rel.startswith("assets/Audio/") and os.path.exists(os.path.join(S02_BUILD, "assets", "Audio", vid + ".wav")):
            audio[vid] = "assets/Audio/%s.wav" % vid
    # every clip's real length, for the engine's audio nets
    dur = {}
    for vid, rel in audio.items():
        sec = clip_seconds(os.path.join(S02_BUILD, rel))
        if sec:
            dur[vid] = sec
    for vid, sec in s01_card["assets"].get("audio_dur", {}).items():
        if vid.startswith("sfx_"):
            dur[vid] = sec
    A["audio_dur"] = dur
    return card


# ------------------------------------------------------------------ engine edits
def edit(html, old, new, label):
    n = html.count(old)
    if n != 1:
        sys.exit("X  %s: expected 1 match, found %d" % (label, n))
    return html.replace(old, new)


S02_CSS = r"""
/* == S02 ADDITIONS (port_s01_engine.py) == */
/* --- picture clip labels (page 12 «कौन क्या करता है»), text-only cards, sentence chips --- */
.rp-cliplabel.has-pic{ top:-138px; display:flex; flex-direction:column; align-items:center; gap:2px; padding:6px 14px 4px; border-radius:18px; }
.rp-climg{ width:62px; height:62px; object-fit:contain; }
.rp-clemoji{ font-size:48px; line-height:1; }
.rs-stage .rp-sort.rp-piclabels{ margin-top:150px; }
.rp-piclabels .rs-pt{ min-width:206px; min-height:70px; }
.rp-sort.rp-piclabels .rs-pt:empty{ min-height:70px; }
/* the cell keeps its size after its card leaves, so the rope above never moves */
.rs-stage:has(.rp-piclabels) .rs-cell{ width:208px; min-width:0; height:100px; min-height:0; }   /* min-height:0 beats S01r10+ .rs-n3 min-height:186px, which lifted the rope and cut off the picture labels */
.rs-card.no-pic, .rs-n3 .rs-card.no-pic{ width:200px !important; min-width:0; padding:16px 10px; margin:0 7px; }
.rs-card.no-pic .rp-word{ font-size:34px; white-space:nowrap; }
.nm-card .rp-cat{ font-size:17px; white-space:nowrap; padding:0 9px; }
/* --- picture frames: the entire illustration fills the available area --- */
.lesson-photo{ position:relative; display:grid; place-items:center; overflow:hidden;
  line-height:0; }
.lesson-photo > img:is(.rp-img,.rp-climg,.wh-simg,.sc-img,.sc-optpic){ object-fit:cover; object-position:center 22%; }   /* equal frames, picture fills edge to edge, never stretched; anchored high so heads stay and any trim comes off the bottom */
.lr-card.has-pic{ --rope-photo-height:154px; gap:2px; padding-bottom:4px; }
.rp-clpic.lesson-photo{ border-radius:8px; }
.sc-opt:has(> .sc-option-photo){ padding:0 0 8px; overflow:hidden; }
.sc-option-photo{ width:100%; }
.lesson-scene-photo{ border-radius:20px; }
.wh-scene .lesson-scene-photo{ box-shadow:0 8px 18px rgba(11,61,140,.12); }
.wh-stage.wh-guided-example .wh-simg{ width:312px; height:312px; }
.lesson-scene-photo :is(.wh-simg,.sc-img){ display:block; border-radius:0; box-shadow:none; }
/* --- reading: each word lights as it is spoken; the action word stays lit (T1, tutorial sentences) --- */
.wh-w .wh-txt.wh-main, .wh-w.wh-hit .wh-txt.wh-main{ color:#FF8A00; }
.nm-card .cat-w{ display:inline-block; transition:scale 140ms ease-out, color 140ms ease-out; }
.nm-card .cat-w.wh-spoken{ scale:1.16; color:#FFE27A; }
.nm-card .cat-w.wh-main{ color:#FFE27A; }
/* --- WORD_HUB (page 5): painted carousel --- */
.hb-stage{ position:relative; width:1000px; height:480px; margin:0 auto; flex:0 0 auto; }
.hb-svg{ position:absolute; inset:0; width:100%; height:100%; overflow:visible; pointer-events:none; }
.hb-line{ stroke:#689A92; stroke-width:3; stroke-linecap:round; opacity:.75; transition:opacity .25s ease; }
.hb-line.hb-seq-hidden{ opacity:0; }
.hb-wheel{ position:absolute; z-index:2; left:50%; width:312px; aspect-ratio:1;
  display:grid; place-items:center; border:6px solid #987052; border-radius:50%; background:#FFF2CE;
  transform:translate(-50%,-50%) scale(var(--hb-scale,1));
  transition:transform .59s cubic-bezier(.22,.75,.24,1);
  box-shadow:0 0 0 3px #FFF0C9,0 0 0 6px #D4A86D,0 14px 27px #10294338; }
.hb-wheel::after{ content:""; position:absolute; z-index:1; inset:3%; border:1px solid #FFFFFFB8;
  border-radius:50%; pointer-events:none; }
.hb-rotor{ position:absolute; inset:0; transform:rotate(var(--hb-turn,0deg));
  transition:transform var(--hb-turn-duration,.68s) cubic-bezier(.25,.66,.26,1); }
.hb-rotor::before{ content:""; position:absolute; inset:0; border-radius:50%;
  background:radial-gradient(circle,transparent 64%,#FFF2CE77 64.1% 65.25%,transparent 65.5%),
    conic-gradient(from -36deg,#38C1AB 0 71deg,#FFF0CD 71deg 73deg,#F6BD50 73deg 143deg,#FFF0CD 143deg 145deg,
    #F68769 145deg 215deg,#FFF0CD 215deg 217deg,#60A9E4 217deg 287deg,#FFF0CD 287deg 289deg,#A3C45C 289deg 359deg,#FFF0CD 359deg); }
.hb-thumb{ position:absolute; width:21%; height:21%; display:grid; place-items:center; padding:2px;
  background:#FFF8EC; border:2px solid #FFF9E8; border-radius:8px; box-shadow:0 3px 7px #17221C64;
  transform:translate(-50%,-50%) rotate(calc(0deg - var(--hb-turn,0deg)));
  transition:transform var(--hb-turn-duration,.68s) cubic-bezier(.25,.66,.26,1); }
.hb-thumb.hb-seq-hidden, .hb-card.hb-seq-hidden{ visibility:hidden; }
.hb-mini-img, .hb-flight-img{ width:100%; height:100%; min-width:0; min-height:0; object-fit:contain; }
.hb-mini-emoji{ font-size:24px; }
.hb-center{ position:relative; z-index:2; width:40%; aspect-ratio:1; display:grid; place-items:center;
  border:2px solid #987052; border-radius:50%; padding:7px; background:#FFF4D6; color:#184763;
  text-align:center; font:800 25px/1.18 var(--font-hi);
  box-shadow:0 2px 0 #FFF0C9,inset 0 0 0 4px #F0DEAE; }
.hb-center.is-on{ box-shadow:0 0 0 8px #FFF0C9A0,inset 0 0 0 4px #F0DEAE; }
.hb-card{ position:absolute; z-index:1; translate:-50% -50%; width:150px; --rope-photo-height:110px; }
.hb-card .rp-word{ font-size:28px; }
.hb-card.is-on{ border-color:#2E9E8F; box-shadow:0 0 0 6px rgba(46,158,143,.28),0 6px 14px rgba(90,60,20,.12); }
.hb-flight{ position:absolute; z-index:4; display:grid; place-items:center; padding:4px; border-radius:10px;
  background:#FFF8EC; box-shadow:0 8px 22px #184A5150; pointer-events:none; }
.stage.tut.no-head:has(.hb-stage) .slide-stage{ padding:var(--activity-frame-inset); }
.tut-card:has(.hb-stage) .tut-mascot{ left:-24px; bottom:-12px; }
.tut-card:has(.hb-stage) .tut-audio{ left:88px; bottom:-14px; }
.stage.tut .hb-stage{ transform:scale(.88); transform-origin:top center; margin-bottom:-140px; }
@media (prefers-reduced-motion:reduce){ .hb-wheel, .hb-rotor, .hb-thumb, .hb-line{ transition:none; } }
/* --- IFRAME_GAME (page 16): the submarine game fills the viewport --- */
body:has(.pg-box.pg-iframe){ background:#06324f; }
.pg-box.pg-iframe{ position:fixed; inset:0; background:#06324f; }
.pg-frame{ width:100%; height:100%; border:0; display:block; animation:gameSessionArrive .38s ease-out both; }
@keyframes gameSessionArrive{ from{opacity:0} to{opacity:1} }
/* ═══ CALM UNDERWATER THEME ═════════════════════════════════════════════════
   Tutorial slides use the shared white stage and blue grid-paper teaching board. */
:root{ --s02-water:linear-gradient(180deg, #BFEFF0 0%, #8FDCE0 100%); }
body:not(.is-start,.is-end,.bal-page,.tut-page){ background:var(--s02-water); }
.stage:not(.tut), body.guided-page .stage:not(.tut), .sg-card:has(.rp-landing){
  background:
    radial-gradient(circle at 4% 82%, rgba(255,255,255,.6) 0 10px, transparent 11px),
    radial-gradient(circle at 7% 72%, rgba(255,255,255,.6) 0 6px, transparent 7px),
    radial-gradient(circle at 5% 63%, rgba(255,255,255,.6) 0 4px, transparent 5px),
    radial-gradient(circle at 96% 28%, rgba(255,255,255,.6) 0 9px, transparent 10px),
    radial-gradient(circle at 93% 19%, rgba(255,255,255,.6) 0 5px, transparent 6px),
    radial-gradient(circle at 97% 12%, rgba(255,255,255,.6) 0 3px, transparent 4px),
    radial-gradient(circle at 92% 90%, rgba(255,255,255,.6) 0 7px, transparent 8px),
    var(--s02-water);
}
body:has(.stage.game-on){ background:#06324F; }
body:has(.stage.game-on) .stage.game-on{ background:transparent; }
/* --- 2026-12-24 layout pass (user) --- */
/* page 1: the cards carry the word only; the sentence is still spoken */
.nm-card .rp-cat{ display:none; }
/* small wheel thumbnails (page 4): filled too */
.hb-mini-img, .hb-flight-img{ object-fit:cover; object-position:center 22%; }
/* Pages 2 and 3 (T2a, T2b): leave clearance above the Next button. */
.stage.tut .wh-stage.wh-large .wh-simg{ width:332px; height:332px; }
.stage.tut .wh-stage.wh-large .wh-scene{ translate:-60px 0; }
/* White word buttons with blue outlines and a light raised edge. */
.wh-w:not(.wh-hit,.wh-not,.wh-nudge,.is-reading),
.wh-w:is(.wh-seq-hidden-hit,.wh-seq-hidden-not):not(.wh-nudge,.is-reading){
  background:#fff; border-color:#C5DDF5; box-shadow:0 3px 0 #DCE7F4;
}
.wh-w:not(.wh-hit,.wh-not,.wh-nudge,.is-reading):hover{
  border-color:#8DB8E6; box-shadow:0 4px 0 #D3E3F5;
}
/* Room around and between words on every Word Hunt page. */
.stage .wh-stage .wh-card{ padding:18px 28px 20px; }
.wh-stage .wh-line{ gap:14px; }
.wh-stage .wh-w{ padding-inline:6px; }
/* Give the longer one-line sentence room beside its picture. */
/* card words a step bigger across the lesson (user, 2026-12-24) */
.stage .nm-card .rp-word{ font-size:38px; }
.stage .hb-card .rp-word{ font-size:32px; }
.stage .rt-card .rp-word{ font-size:46px; }
.stage .rs-card .rp-word{ font-size:41px; }
.stage .rs-card.no-pic .rp-word{ font-size:38px; }
.stage .sc-opt .sc-optlbl{ font-size:44px; }
.stage .wh-stage.wh-single .wh-line .wh-txt{ font-size:43px; }   /* one-line sentences only: the page-12 story keeps its size so it stays on 3 lines */
/* page 4 (HUB): the disc sits lower, closer to आगे */
.stage.tut .hb-stage{ translate:0 50px; }
/* Page 11 animal art fills the clip card above its word. */
.rs-stage .rp-sort.rp-piclabels{ margin-top:278px; margin-bottom:-64px; }
.rp-cliplabel.has-pic{ top:-212px; padding:0 0 6px; border-radius:20px; overflow:hidden; }
.rp-cliplabel.has-pic .rp-clpic{ width:auto; height:140px; aspect-ratio:var(--ar,1.2); border-radius:0; }
.rp-cliplabel.has-pic .rp-climg{ display:block; width:100%; height:100%; }
.rp-cliplabel.has-pic .rp-cat, .rp-cliplabel.has-pic .rp-clword{ font-size:30px; }
/* --- COVER: under the sea (user pick, 2026-12-24) - the lesson ends in the submarine game, so the
   Cover seascape with a crawling turtle and floating jellyfish --- */
.start-gate .sg-card{ position:relative; }
.cv-sea{ position:absolute; inset:0; z-index:1; overflow:hidden; border-radius:inherit; pointer-events:none;
  background:linear-gradient(180deg,transparent 0 30%,#5cc2d455 62%,#2f8fb58c 100%); }
.cv-light{ position:absolute; left:-110px; top:-95px; width:760px; height:620px; transform-origin:20% 0;
  background:conic-gradient(from 126deg at 18% 0,transparent,#ffffff4d 12deg,transparent 19deg,#ffffff38 31deg,transparent 49deg);
  mask-image:linear-gradient(#000,transparent 92%); -webkit-mask-image:linear-gradient(#000,transparent 92%);
  animation:lightSweep 9s ease-in-out infinite alternate; }
.cv-light.r{ left:auto; right:-160px; transform-origin:80% 0; animation-delay:-4.5s; scale:-1 1; }
@keyframes lightSweep{ from{ opacity:.32; transform:rotate(-8deg); } to{ opacity:.75; transform:rotate(9deg); } }
.cv-sea .reef-bubble{ position:absolute; bottom:60px; border:1px solid #dcfbffd0; border-radius:50%;
  background:radial-gradient(circle at 34% 26%,#fff9,transparent 30%,#94e2f930 68%,#d9f6ff75); animation:reefRise linear infinite; }
@keyframes reefRise{ 0%{ opacity:0; transform:translate(0,0) scale(.55); } 18%{ opacity:.68; transform:translate(-11px,-24px) scale(.85); }
  52%{ opacity:.45; transform:translate(14px,-80px) scale(1); } 100%{ opacity:0; transform:translate(-8px,-166px) scale(1.18); } }
.cv-sea .reef-bubble.tall{ animation-name:reefRiseTall; }
@keyframes reefRiseTall{ 0%{ opacity:0; transform:translate(0,0) scale(.55); } 15%{ opacity:.7; transform:translate(-10px,-60px) scale(.85); }
  55%{ opacity:.5; transform:translate(14px,-300px) scale(1); } 100%{ opacity:0; transform:translate(-8px,-560px) scale(1.2); } }
.cv-sand{ position:absolute; left:-2%; right:-2%; bottom:0; height:74px; background:linear-gradient(#eed69f,#d9b874);
  border-radius:50% 50% 0 0/34px 34px 0 0; box-shadow:inset 0 6px 0 #f6e6bd; }
.cv-turtle{ position:absolute; left:calc(100% - 278px); bottom:19px; width:186px; aspect-ratio:768/330;
  animation:cvTurtleCrawl 38s linear infinite; }
.cv-turtle::before{ content:""; position:absolute; left:13%; bottom:2%; width:76%; height:9%;
  border-radius:50%; background:#7455294d; filter:blur(3px); }
.cv-turtle-turn{ position:absolute; inset:0; animation:cvTurtleTurn 38s steps(1,end) infinite; }
.cv-turtle-turn img{ position:absolute; inset:0; width:100%; height:100%; object-fit:contain; object-position:center bottom; }
.cv-crawl-anchor{ animation:cvAnchor 1.2s steps(1,end) infinite; }
.cv-crawl-pull{ opacity:0; animation:cvPull 1.2s steps(1,end) infinite; }
.cv-crawl-recover{ opacity:0; animation:cvRecover 1.2s steps(1,end) infinite; }
.cv-crawl-blink{ opacity:0; animation:cvBlink 4.8s steps(1,end) infinite; }
@keyframes cvTurtleCrawl{
  0%,2%,98%,100%{ left:calc(100% - 278px); }
  48%,52%{ left:22px; }
}
@keyframes cvTurtleTurn{ 0%,100%{ scale:1 1; } 50%{ scale:-1 1; } }
@keyframes cvAnchor{ 0%,100%{ opacity:1; } 35%{ opacity:0; } }
@keyframes cvPull{ 0%,70%,100%{ opacity:0; } 35%{ opacity:1; } }
@keyframes cvRecover{ 0%,100%{ opacity:0; } 70%{ opacity:1; } }
@keyframes cvBlink{ 0%,81%,100%{ opacity:0; } 78%{ opacity:1; } }
.cv-jelly{ position:absolute; bottom:84px; width:84px; aspect-ratio:810/887;
  background:url("assets/Images/lesson-motion/cover-cradle-coral.png") center/contain no-repeat;
  animation:cvJellyRise 12s ease-in-out infinite; }
.cv-jelly img{ position:absolute; left:0; top:9%; width:100%; height:59%; object-fit:contain; animation:cvBob 2.7s ease-in-out infinite; }
.cv-jelly.a{ left:7%; animation-delay:-4s; }
.cv-jelly.b{ right:6%; width:92px; animation-delay:-8s;
  background-image:url("assets/Images/lesson-motion/cover-cradle-lavender.png"); }
.cv-jelly.c{ right:14%; width:67px; animation-delay:-1s; }
@keyframes cvJellyRise{
  0%{ translate:0 25px; opacity:0; } 14%{ opacity:.9; }
  45%{ translate:17px -133px; } 75%{ opacity:.95; } 100%{ translate:-13px -350px; opacity:0; }
}
.cv-star{ position:absolute; right:52px; bottom:16px; width:78px; animation:cvBob 4.2s ease-in-out -1s infinite; }
@keyframes cvBob{ 50%{ translate:0 -8px; } }
@media (prefers-reduced-motion:reduce){
  .cv-light, .cv-sea .reef-bubble{ display:none; }
  .cv-turtle, .cv-turtle-turn, .cv-turtle-turn img, .cv-jelly, .cv-jelly img, .cv-star{ animation:none; }
}
/* Live scene layers sit over the original still, which serves as the reduced-motion view. */
.lesson-motion{ position:absolute; inset:0; overflow:hidden; pointer-events:none; }
.lesson-motion img{ position:absolute; display:block; }
.lesson-motion .motion-bg{ inset:0; width:100%; height:100%; object-fit:cover; }
.lesson-motion .motion-actor{ position:absolute; aspect-ratio:1; }
.motion-actor > img{ inset:0; width:100%; height:100%; object-fit:contain; }
.motion-actor .motion-alt{ opacity:0; }
.lesson-motion-climb .motion-actor{ width:52%; left:19%; top:0%; animation:monkeyClimb 4.8s linear 1 both; }
/* Climb once and stay at the top. The legs are cut from the same picture and step in turn under the body. */
@keyframes monkeyClimb{
  0%{ left:9%; top:52%; } 30%{ left:12%; top:38%; } 62%{ left:15%; top:20%; } 100%{ left:19%; top:0%; }
}
.lesson-motion-climb .climb-body{ clip-path:polygon(0 0,100% 0,100% 41%,52% 41%,52% 62%,100% 62%,100% 67%,42% 67%,42% 100%,0 100%); }
.lesson-motion-climb .leg-a{ clip-path:polygon(52% 41%,100% 41%,100% 62%,52% 62%); transform-origin:51% 53%;
  animation:climbLegA .8s ease-in-out 6 both; }
.lesson-motion-climb .leg-b{ clip-path:polygon(42% 67%,100% 67%,100% 100%,42% 100%); transform-origin:47% 67%;
  animation:climbLegB .8s ease-in-out 6 both; }
.lesson-motion-climb .motion-alt{ animation:poseAlternate .8s steps(1,end) 6 both; }
.lesson-motion-climb .motion-pose{ animation:posePrimary .8s steps(1,end) 6 both; }
@keyframes climbLegA{ 0%,50%,100%{ rotate:0deg; } 25%{ rotate:-18deg; } }
@keyframes climbLegB{ 0%,50%,100%{ rotate:0deg; } 75%{ rotate:-15deg; translate:1% -4%; } }
.lesson-motion-climb .seam-a{ clip-path:polygon(44% 41%,60% 41%,60% 62%,44% 62%); }
.lesson-motion-climb .seam-b{ clip-path:polygon(38% 62%,60% 62%,60% 74%,38% 74%); }
.lesson-motion-eat .motion-actor{ left:21%; top:17%; width:61%; transform-origin:50% 97%;
  animation:bananaChew 3.6s ease-in-out .5s 1 both; }
/* One bite: lean in, bite, chew a few times, then sit still. */
.lesson-motion-eat .motion-alt{ animation:bananaBite 3.6s steps(1,end) .5s 1 both; }
.lesson-motion-eat .motion-actor > img:first-child{ animation:bananaHold 3.6s steps(1,end) .5s 1 both; }
@keyframes bananaBite{ 0%,22%{ opacity:0; } 23%,48%{ opacity:1; } 49%,100%{ opacity:0; } }
@keyframes bananaHold{ 0%,22%{ opacity:1; } 23%,48%{ opacity:0; } 49%,100%{ opacity:1; } }
@keyframes bananaChew{
  0%{ rotate:0deg; scale:1; } 20%{ rotate:-4deg; scale:1; } 30%,44%{ rotate:-1deg; scale:1; }
  56%{ scale:1 .975; } 64%{ scale:1; } 72%{ scale:1 .975; } 80%{ scale:1; } 88%{ scale:1 .975; } 100%{ rotate:0deg; scale:1; }
}
.lesson-motion-bird .motion-actor{ width:55%; animation:birdGlide 5.8s ease-in-out infinite; }
.lesson-motion-bird .motion-alt{ animation:poseAlternate .48s steps(1,end) infinite; }
.lesson-motion-bird .motion-actor > img:first-child{ animation:posePrimary .48s steps(1,end) infinite; }
@keyframes poseAlternate{ 50%{ opacity:1; } }
@keyframes posePrimary{ 50%{ opacity:0; } }
@keyframes birdGlide{
  0%{ left:43%; top:32%; opacity:0; } 12%{ opacity:1; }
  38%{ left:26%; top:13%; } 65%{ left:13%; top:21%; }
  88%{ opacity:1; } 100%{ left:-10%; top:15%; opacity:0; }
}
.lesson-motion-fish .motion-bg{ animation:waterDrift 7s ease-in-out infinite alternate; }
.lesson-motion-fish .motion-actor{ top:24%; width:47%; animation:fishSwim 6s ease-in-out infinite; }
.lesson-motion-fish .fish-body{ position:absolute; left:0; top:12.2%; width:100%; aspect-ratio:160/121;
  animation:fishTurn 6s steps(1,end) infinite; }
.lesson-motion-fish .fish-body > img{ inset:0; width:100%; height:100%; }
.fish-eye{ position:absolute; left:64.8%; top:34.4%; width:15.9%; height:21.2%; border-radius:50%; overflow:hidden;
  background:radial-gradient(ellipse at 40% 38%, #fff 0 45%, #eef1f6 68%, #c9d3e0 100%); }
.fish-iris{ position:absolute; left:33%; top:23%; width:62%; aspect-ratio:1; border-radius:50%;
  background:radial-gradient(circle, #02060f 0 36%, #0a2c58 44%, #1c6cc2 60%, #0e4a92 70%, #072548 74%);
  animation:fishLook 5s ease-in-out infinite; }
.fish-iris::after{ content:""; position:absolute; left:26%; top:18%; width:24%; height:24%; border-radius:50%; background:#fff; }
.fish-lid{ position:absolute; inset:-2px; transform-origin:50% 0; scale:1 0;
  background:linear-gradient(#2f8fe0, #2780d6 80%, #1a64b4); box-shadow:inset 0 -3px 0 #0c3f7c;
  animation:fishBlink 3.7s ease-in-out infinite; }
.fish-lid.far{ inset:auto; left:90.8%; top:38.5%; width:4.2%; height:12%; border-radius:50%; }
@keyframes fishLook{
  0%,24%,100%{ translate:0 0; } 32%,48%{ translate:-40% -6%; } 56%,70%{ translate:-14% 12%; } 78%,92%{ translate:-4% -14%; }
}
@keyframes fishBlink{ 0%,84%,100%{ scale:1 0; } 89%{ scale:1 1; } 93%{ scale:1 0; } }
@keyframes waterDrift{ from{ transform:scale(1.04) translateX(-1%); } to{ transform:scale(1.12) translateX(2%); } }
@keyframes fishSwim{ 0%,100%{ left:6%; translate:0 5%; } 25%{ translate:0 -10%; } 50%{ left:49%; translate:0 7%; } 75%{ translate:0 -6%; } }
@keyframes fishTurn{ 0%,100%{ scale:1 1; } 50%{ scale:-1 1; } }
/* The children are cut out of the playground picture; their shadows stay on the grass while they hop. */
/* The children pass a ball: blue boy -> yellow boy -> girl -> back, on a 6.6s loop. Each child gives a
   small kick as the ball leaves them. The ball rolls with a ground shadow and a soft lift between kids. */
.lesson-motion-play .play-kid{ inset:0; width:100%; height:100%; object-fit:cover; }
.lesson-motion-play .play-kid.blue{ transform-origin:22% 84%; animation:kickBlue 6.6s ease-in-out infinite; }
.lesson-motion-play .play-kid.yellow{ transform-origin:52% 64%; animation:kickYellow 6.6s ease-in-out infinite; }
.lesson-motion-play .play-kid.pink{ transform-origin:84% 81%; animation:kickPink 6.6s ease-in-out infinite; }
@keyframes kickBlue{ 0%,10%,90%,100%{ rotate:0deg; translate:0 0; } 4%{ rotate:-2.2deg; translate:.4% -.6%; } 95%{ translate:0 -.4%; } }
@keyframes kickYellow{ 0%,30%,44%,100%{ rotate:0deg; translate:0 0; } 33%{ translate:0 -.5%; } 38%{ rotate:2.4deg; translate:.3% -.5%; } }
@keyframes kickPink{ 0%,62%,76%,100%{ rotate:0deg; translate:0 0; } 65%{ translate:0 -.5%; } 70%{ rotate:-2.4deg; translate:-.4% -.5%; } }
.lesson-motion-play .play-ball{ position:absolute; aspect-ratio:1; translate:-50% -50%;
  animation:ballPass 6.6s infinite; }
@keyframes ballPass{
  0%,6%{ left:42.5%; top:78.5%; width:10.4%; animation-timing-function:cubic-bezier(.35,0,.35,1); }
  30%,38%{ left:57%; top:63%; width:8%; animation-timing-function:cubic-bezier(.35,0,.35,1); }
  62%,70%{ left:64%; top:80.5%; width:9.8%; animation-timing-function:cubic-bezier(.35,0,.35,1); }
  94%,100%{ left:42.5%; top:78.5%; width:10.4%; }
}
.lesson-motion-play .pb-arc{ position:absolute; inset:0; animation:ballArc 6.6s infinite; }
.lesson-motion-play .pb-arc img{ inset:0; width:100%; height:100%; object-fit:contain; animation:ballSpin 6.6s infinite; }
@keyframes ballArc{
  0%,6%,30%,38%,62%,70%,94%,100%{ translate:0 0; animation-timing-function:cubic-bezier(.3,.6,.5,1); }
  18%{ translate:0 -90%; animation-timing-function:cubic-bezier(.5,0,.7,.4); }
  50%{ translate:0 -55%; animation-timing-function:cubic-bezier(.5,0,.7,.4); }
  82%{ translate:0 -100%; animation-timing-function:cubic-bezier(.5,0,.7,.4); }
}
@keyframes ballSpin{
  0%,6%{ rotate:0deg; animation-timing-function:ease-in-out; } 30%,38%{ rotate:300deg; animation-timing-function:ease-in-out; }
  62%,70%{ rotate:600deg; animation-timing-function:ease-in-out; } 94%,100%{ rotate:960deg; }
}
.lesson-motion-play .pb-shadow{ position:absolute; left:8%; right:8%; bottom:-8%; height:22%; border-radius:50%;
  background:radial-gradient(closest-side, rgba(30,50,10,.45), rgba(30,50,10,0)); animation:ballShadow 6.6s infinite; }
@keyframes ballShadow{
  0%,6%,30%,38%,62%,70%,94%,100%{ scale:1; opacity:1; animation-timing-function:ease-out; }
  18%,50%,82%{ scale:.6; opacity:.55; animation-timing-function:ease-in; }
}
@media (prefers-reduced-motion:reduce){ .lesson-motion{ display:none; } }
.wh-stage.wh-story-rows .wh-card{ align-items:stretch; }
.wh-stage.wh-story-rows .wh-line{ justify-content:flex-start; }
.sc-opts .sc-opt:not(:has(.sc-option-photo)){ min-height:72px; padding:12px 18px; }
/* Page 11: the read-aloud highlight enlarges the word 14%; give the word cards room so it stays inside. */
.rs-stage:has(.rp-piclabels) .rs-cell{ width:240px; }
.rs-stage .rs-card.no-pic, .rs-stage.rs-n3 .rs-card.no-pic{ width:236px !important; max-width:none; }
/* Page 12 story video (16:9). */
.lesson-photo.has-video{ display:block; width:400px; height:225px; overflow:hidden; }
.wh-stage.wh-story-rows:has(.has-video){ width:1250px; max-width:none; }
.lesson-video{ display:block; width:100%; height:100%; object-fit:cover; }
/* Page 11: the animal pictures can be tapped to hear the animal. */
.rp-cliplabel.has-sound{ cursor:pointer; pointer-events:auto; }
.nudge-hand.nh-wait{ opacity:0 !important; visibility:hidden !important; }
/* Title screen (review 28 Dec, replaces the 26 Dec freeze): everything moves once while Swiftee greets
   the child - light rays, bubbles, turtle, jellyfish, starfish, the floating cards, the star bubbles
   behind the card and the glow. The moment the Play button appears (body.cover-still, set by
   coverOnce below) the whole scene stops where it is; only the Play button keeps its pulse. */
body.cover-still #startGate :not(.sg-btn), body.cover-still #startGate :not(.sg-btn)::before,
body.cover-still #startGate :not(.sg-btn)::after{ animation-play-state:paused !important; }
/* (29 Dec) only the card stops: the star bubbles and the glow behind it keep moving */
body.cover-still .sg-sky, body.cover-still .sg-sky *, body.cover-still .sg-sky *::before,
body.cover-still .sg-sky *::after, body.cover-still .sg-glow{ animation-play-state:running !important; }
/* ...and so the scene always stops in its approved layout (28 Dec): during the 5.9 s greeting the
   turtle walks in from the right edge, stepping all the way, and reaches its spot as the greeting
   ends; the jellyfish bubbles rise up from the sand one after another and settle in their places. */
/* (29 Dec) the jellyfish bubbles float in from the middle of their own side - the left one from the
   left edge, the right ones from the right edge - so they never cross Swiftee or the turtle */
#startGate .cv-jelly{ animation:cvJellyArrive 4.6s cubic-bezier(.25,.6,.35,1) 1 both; }
#startGate .cv-jelly.a{ --fx:-230px; --fy:-95px; animation-duration:4.8s; animation-delay:.2s; }
#startGate .cv-jelly.b{ --fx:230px; --fy:-125px; animation-duration:4.6s; animation-delay:.6s; }
#startGate .cv-jelly.c{ --fx:200px; --fy:-50px; animation-duration:4.4s; animation-delay:1s; }
@keyframes cvJellyArrive{
  0%{ translate:var(--fx) var(--fy); opacity:0; } 14%{ opacity:.95; }
  45%{ translate:calc(var(--fx) * .45) calc(var(--fy) * .3 - 14px); }
  75%{ translate:calc(var(--fx) * .12) calc(var(--fy) * .05 + 8px); }
  100%{ translate:0 0; opacity:1; }
}
/* (29 Dec) no starfish on the title screen */
#startGate .cv-star{ display:none; }
/* (29 Dec) the heading and the rope of pictures sit higher, so the Play button has room below the cards */
#startGate #sgTitle{ translate:0 -26px; }
#startGate #sgHero{ translate:0 -44px; }
#startGate .cv-turtle{ animation:cvTurtleArrive 5.6s linear 1 both; }
#startGate .cv-turtle-turn{ animation:none; }
#startGate .cv-crawl-anchor{ animation:cvAnchor 1.12s steps(1,end) 5 both; }
#startGate .cv-crawl-pull{ animation:cvPull 1.12s steps(1,end) 5 both; }
#startGate .cv-crawl-recover{ animation:cvRecover 1.12s steps(1,end) 5 both; }
@keyframes cvTurtleArrive{ from{ left:calc(100% - 40px); } to{ left:calc(100% - 350px); } }
/* the walk-in and the rise start once the cover is on screen, not behind the loading spinner */
body:not(.loaded) #startGate :is(.cv-jelly, .cv-turtle, .cv-crawl-anchor, .cv-crawl-pull, .cv-crawl-recover){ animation-play-state:paused !important; }
/* Page 13 (review 28 Dec): the scene waits, still, until its sentence is completed with the right
   word - then the fish swims (the example) and the bird flies (the question). The bird's first glide
   starts from where it rests, so nothing jumps when it sets off. */
.sc-stage:not(:has(.sc-blank.filled)) .lesson-motion, .sc-stage:not(:has(.sc-blank.filled)) .lesson-motion *{ animation-play-state:paused !important; }
.lesson-motion-bird .motion-actor{ animation:birdGlideIn 5.8s ease-in-out 1, birdGlide 5.8s ease-in-out 5.8s infinite; }
@keyframes birdGlideIn{
  0%{ left:43%; top:32%; opacity:1; } 38%{ left:26%; top:13%; } 65%{ left:13%; top:21%; }
  88%{ opacity:1; } 100%{ left:-10%; top:15%; opacity:0; }
}
/* Page 10 (review 28 Dec): the see-through card the demo hand carries */
.nudge-hand.nh-demo{ opacity:.6; }   /* (29 Dec) the demo hand is see-through too, and simply carries the card */
.nudge-hand.nh-demo img{ animation:none; }
.nudge-hand.nh-demo .nh-tapfx{ display:none; }
.rs-ghost{ opacity:0; filter:saturate(.9) drop-shadow(0 8px 14px rgba(20,40,80,.25)); transform-origin:50% 50%; }
/* Title screen (review 28 Dec): the jellyfish bubbles sit higher so they clear Swiftee (left) and the
   turtle (right); the turtle is a step further forward (it faces left). */
#startGate .cv-jelly{ bottom:150px; }
#startGate .cv-jelly.a{ bottom:185px; }
#startGate .cv-jelly.c{ right:3%; bottom:240px; }
#startGate .cv-turtle{ left:calc(100% - 350px); }
/* == S02 ADDITIONS :: END == */

/* Cover title lettering */
.sg-title.lr-title:has(.lr-title-art)::after{ content:none; }
.lr-title-art{ display:block; width:590px; max-width:100%; height:auto; }

"""

IFRAME_MODULE = r"""
  /* ================================================================ IFRAME_GAME (S02, page 16) */
  /* The submarine game (Swiftee_Kriya_Quest_Enhanced.html) fills the stage in an iframe. It says
     "ready" -> it gets slide.data; its events become SwiftPAL signals; "complete" (the treasure is
     open) -> the game's own end panel stays about 4 s, then the celebration, exactly as S01's game. */
  SlideModules.IFRAME_GAME = {
    mount(host, slide){
      noHeadSync(state.idx);
      gameTeardown();
      const d = slide.data, mine = state.idx;
      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      $("navBtn").style.display = "none";
      if(typeof stopAudio === "function") try { stopAudio(); } catch(e){}
      if(typeof BG_MUSIC !== "undefined") BG_MUSIC.suspend();
      const stage = document.getElementById("stage");
      const box = document.createElement("div");
      box.className = "pg-box pg-iframe";
      const fr = document.createElement("iframe");
      fr.className = "pg-frame";
      fr.title = "खेल";
      fr.setAttribute("allow", "autoplay");
      fr.src = d.src + "?embed=1";
      box.appendChild(fr);
      stage.classList.add("game-on");
      document.body.appendChild(box);
      const send = ()=>{ try { fr.contentWindow.postMessage({ type: "swiftpal-game-config", config: d }, "*"); } catch(e){} };
      if(window.__pgMsg) window.removeEventListener("message", window.__pgMsg);
      window.__pgMsg = (e)=>{
        const m = e.data;
        if(!m || m.type !== "swiftpal-game" || e.source !== fr.contentWindow || state.idx !== mine || !box.isConnected) return;
        if(m.event === "ready"){ send(); return; }
        const p = Object.assign({ slide_id: slide.id, phase: slide.phase }, m); delete p.type;
        try { SwiftPAL.emit("game_" + m.event, p); }
        catch(error){ console.warn("Game event could not be recorded", error); }
        if(m.event === "complete"){
          setTimeout(()=>{
            if(state.idx !== mine) return;
            window.removeEventListener("message", window.__pgMsg); window.__pgMsg = null;
            state.demoRunning = false;
            gameTeardown();
            $("navBtn").style.display = "";
            platformArrivalSlide = mine + 1;
            completeSlide(true);
          }, 4200);
        }
      };
      window.addEventListener("message", window.__pgMsg);
      fr.addEventListener("load", send);
    }
  };

"""


def apply_lesson_photos(html, card):
    anchor = "function letterCell(letter){"
    # each frame takes its own picture's shape (measured from the image header), so the picture
    # fills it edge to edge: no stretch, no white bands, and only extreme shapes lose a sliver
    ar = {}
    img_dir = os.path.join(S02_BUILD, "assets", "Images")
    for name in sorted(os.listdir(img_dir)):
        stem, ext = os.path.splitext(name)
        if ext not in (".png", ".gif"):
            continue
        with open(os.path.join(img_dir, name), "rb") as image:
            head = image.read(24)
        if ext == ".gif":
            w, h = struct.unpack("<HH", head[6:10])
        else:
            w, h = struct.unpack(">II", head[16:24])
        ar[stem] = round(min(1.5, max(0.7, w / h)), 3)
    for key, rel in card["assets"]["image"].items():
        stem = os.path.splitext(os.path.basename(rel))[0]
        if stem in ar:
            ar[key] = ar[stem]
    helper = """const PHOTO_AR = """ + json.dumps(ar) + """;
const SCENE_MOTIONS = {
  scn_bandar_ped: ["climb", "tree.png", "climb-reach.png", "climb-step.png"],
  scn_bandar_baag: ["eat", "branch.png", "banana-hold.png", "banana-bite.png"],
  scn_chidiya_aasman: ["bird", "sky.png", "bird-up.png", "bird-down.png"],
  scn_machli_paani: ["fish", "../../kriya_mela/underwater-3d/ocean.jpg", "../../kriya_mela/underwater-3d/fish.png"],
};
function lessonMotion(img){
  const scene = SCENE_MOTIONS[img];
  if(!scene) return "";
  const [kind, background, pose, alternate] = scene;
  const picture = (file, cls) => '<img src="assets/Images/lesson-motion/' + file + '" class="' + cls + '" alt="">';
  let actor;
  if(kind === "play"){
    actor = ["blue", "yellow", "pink"].map(k => picture("kid-" + k + ".png", "play-kid " + k)).join("");
    actor += '<span class="play-ball"><span class="pb-shadow"></span><span class="pb-arc">' +
      picture("../../kriya_mela/underwater-3d/ball.png", "pb-img") + "</span></span>";
  } else if(kind === "climb"){
    actor = '<span class="motion-actor">' + picture(pose, "seam-a") + picture(pose, "seam-b") + picture(pose, "leg-a") + picture(pose, "leg-b") +
      picture(pose, "motion-pose climb-body") + picture(alternate, "motion-alt climb-body") + "</span>";
  } else if(kind === "fish"){
    actor = '<span class="motion-actor"><span class="fish-body">' + picture(pose, "motion-pose") +
      '<span class="fish-eye"><span class="fish-iris"></span><span class="fish-lid"></span></span>' +
      '<span class="fish-lid far"></span></span></span>';
  } else {
    actor = '<span class="motion-actor">' + picture(pose, "motion-pose") +
      (alternate ? picture(alternate, "motion-alt") : "") + "</span>";
  }
  return '<span class="lesson-motion lesson-motion-' + kind + '" aria-hidden="true">' + picture(background, "motion-bg") + actor + "</span>";
}
/* HAND NUDGE WAITS FOR «… पर टैप कीजिए». The hand (#nudgeHand) is kept hidden while Swiftee is speaking,
   and appears when the clip reaches its tap sentence. TAP_ONSETS: seconds into each clip where the
   «X पर टैप कीजिए» sentence starts, measured from the 28 Dec recordings (speech envelope; for two-sentence
   clips, the pause before the last sentence). Re-measure if a clip is re-recorded. With no voice
   playing (an idle cue), the hand shows as before. */
const TAP_ONSETS = {"vo_t3a_ask1": 0.28, "vo_t3a_early1": 0.27, "vo_t3b_ask1": 0.29, "vo_t3b_early1": 0.29, "vo_g1_prompt": 0.28, "vo_g1_hint1": 1.88, "vo_g1_hint2": 0.3, "vo_g1_hint3": 2.39, "vo_g2_prompt": 0.28, "vo_g2_hint1": 1.88, "vo_g2_hint2": 0.3, "vo_g2_hint3": 2.58, "vo_rev_g3_banati_hain": 4.41, "vo_rev_g3_padhti_hain": 4.36, "vo_g3_prompt": 0.28, "vo_rev_g6_uthta_hai": 4.11, "vo_rev_g6_saaf_karta_hai": 4.26, "vo_rev_g6_nahata_hai": 4.8, "vo_rev_g6_naashta_karta_hai": 4.61, "vo_g6_prompt": 0.33, "vo_g7_hint3": 3.06, "vo_g8_hint3": 3.53};
(function tapHandGate(){
  let shownAt = 0, revealed = false, wasShown = false, watched = null;
  (function frame(){ check(); requestAnimationFrame(frame); })();
  function check(){
    const nh = document.getElementById("nudgeHand");
    if(nh && watched !== nh){ watched = nh;   // act in the same task the hand is switched on: no one-frame flash
      new MutationObserver(check).observe(nh, { attributes: true, attributeFilter: ["class"] }); }
    if(nh){
      const on = nh.classList.contains("show");
      if(on && !wasShown){ shownAt = performance.now(); revealed = false; }
      wasShown = on;
      if(on && !revealed){
        const a = typeof currentAudio !== "undefined" ? currentAudio : null;
        const playing = !!(a && !a.paused && !a.ended);
        const id = playing ? decodeURIComponent((a.src || "").split("/").pop() || "").replace(/\.[a-z0-9]+(\?.*)?$/i, "") : "";
        const busy = typeof _voiceBusy === "function" ? _voiceBusy() : (typeof isPlaying !== "undefined" && isPlaying);
        let hide;
        if(nh.classList.contains("nh-demo")) hide = false;   /* a demo hand shows at once (page 10) */
        else if(playing && id in TAP_ONSETS) hide = a.currentTime < TAP_ONSETS[id];
        else if(playing || busy) hide = true;
        else hide = performance.now() - shownAt < 450;
        if(!hide) revealed = true;
        nh.classList.toggle("nh-wait", hide);
      } else if(nh.classList.contains("nh-wait")) nh.classList.remove("nh-wait");
    }
  }
})();
/* Page 12: the story scene is a video. Its four 2-second scenes match the story's four actions, so
   the part being read aloud (or the action word just tapped) plays its own scene. */
const SCENE_VIDEOS = {
  scn_sonu_subah: { src: "assets/video/sonu_subah.mp4", segs: [[0, 2], [2, 4], [4, 6], [6, 8.04]],
    words: { 0:0, 1:0, 2:0, 3:0, 5:1, 6:1, 7:1, 8:2, 9:2, 11:3, 12:3, 13:3 }, actions: 4,
    /* the story clip and when each scene's words begin in it (s), from word_cues.line.vo_g6_line:
       «सोनू…उठता है।» 0.28 · «वह दाँत साफ़ करता है» 2.58 · «और नहाता है।» 4.32 · «फिर…नाश्ता करता है।» 5.73 · end 7.34
       (28 Dec recording) */
    sync: { clip: "vo_g6_line", starts: [0.28, 2.58, 4.32, 5.73], end: 7.34 } },
};
/* The video waits on its first frame until the story is read. While the story clip plays, the video
   follows its clock: each scene plays at the speed that makes it end as its line ends. Tapping a word
   afterwards plays that scene once; when all the action words are found the whole video loops. */
function bindSceneVideo(v){
  const cfg = SCENE_VIDEOS[v.dataset.scene]; if(!cfg || v.dataset.bound) return;
  v.dataset.bound = "1";
  v.loop = false; v.pause();
  const showFirst = ()=>{ try{ v.currentTime = 0.02; }catch(e){} };
  if(v.readyState >= 1) showFirst(); else v.addEventListener("loadedmetadata", showFirst, { once: true });
  let mode = "idle", hold = null;
  const clipOf = (a)=> a && !a.paused && a.src && a.src.indexOf(cfg.sync.clip) >= 0 ? a : null;
  const playOnce = (k)=>{ mode = "once"; hold = cfg.segs[k]; v.playbackRate = 1; v.currentTime = hold[0]; v.play().catch(()=>{}); };
  const loopAll = ()=>{ mode = "all"; hold = null; v.loop = true; v.playbackRate = 1; v.currentTime = 0; v.play().catch(()=>{}); };
  (function tick(){
    if(!v.isConnected) return;
    const a = clipOf(typeof currentAudio !== "undefined" ? currentAudio : null);
    if(a && mode !== "all"){
      mode = "sync"; v.loop = false;
      const t = a.currentTime, st = cfg.sync.starts;
      if(t < st[0]){ if(!v.paused) v.pause(); if(v.currentTime > 0.1) v.currentTime = 0.02; }
      else{
        let k = st.length - 1; while(k > 0 && t < st[k]) k--;
        const end = k + 1 < st.length ? st[k + 1] : cfg.sync.end, seg = cfg.segs[k];
        const want = seg[0] + Math.min(1, (t - st[k]) / (end - st[k])) * (seg[1] - seg[0]);
        v.playbackRate = Math.max(.5, Math.min(3, (seg[1] - seg[0]) / (end - st[k])));
        if(Math.abs(v.currentTime - want) > .18) v.currentTime = want;
        if(v.paused) v.play().catch(()=>{});
      }
    } else if(mode === "sync"){ mode = "idle"; v.pause(); }
    if(mode === "once" && hold && v.currentTime >= hold[1] - .05){ v.pause(); mode = "idle"; }
    requestAnimationFrame(tick);
  })();
  const card = v.closest(".wh-stage") && v.closest(".wh-stage").querySelector(".wh-card");
  if(!card) return;
  new MutationObserver(list => {
    if(!v.isConnected || mode === "all") return;
    if(card.querySelectorAll(".wh-w.wh-hit").length >= cfg.actions){ loopAll(); return; }
    if(mode === "sync") return;
    for(const m of list){
      const t = m.target; if(!t.classList) continue;
      const w = t.closest(".wh-w"), was = " " + (m.oldValue || "") + " ";
      const gained = c => t.classList.contains(c) && was.indexOf(" " + c + " ") < 0;
      if(!w || !(gained("wh-spoken") || (t === w && gained("wh-hit")))) continue;
      const k = cfg.words[w.dataset.i];
      if(k != null){ playOnce(k); break; }
    }
  }).observe(card, { attributes: true, attributeFilter: ["class"], attributeOldValue: true, subtree: true });
}
new MutationObserver(()=> document.querySelectorAll("video.lesson-video:not([data-bound])").forEach(bindSceneVideo))
  .observe(document.documentElement, { childList: true, subtree: true });
/* GIFs that stay on their first frame and play one loop on cue (review 26 Dec).
   ms = one loop, from the GIF's frame delays. clip: plays as that VO starts. start: plays when the
   page opens. after_correct: plays again once the right-answer feedback has finished. */
/* Title screen (review 28 Dec): the cover plays once - it moves while the greeting plays and stops for
   good when the Play button appears (the button waits hidden, .sg-waiting, until then). If the
   greeting never plays, it stops 8 s after the page opens. */
(function coverOnce(){
  const b = document.getElementById("sgBtn"); if(!b) return;
  let seenWaiting = b.classList.contains("sg-waiting");
  const still = ()=>{ document.body.classList.add("cover-still"); mo.disconnect(); };
  const mo = new MutationObserver(()=>{
    if(b.classList.contains("sg-waiting")){ seenWaiting = true; return; }
    if(seenWaiting) still();
  });
  mo.observe(b, { attributes: true, attributeFilter: ["class"] });
  setTimeout(()=>{ if(!document.body.classList.contains("cover-still") && !b.classList.contains("sg-waiting")) still(); }, 8000);
})();
/* Page 10 (review 28 Dec): before the child's turn, a see-through copy of a right card glides with the
   hand from the tray to a clip, waits there a moment and fades - it shows the move without making it. */
function ghostSortDemo(tile, zone, done){
  const nh = $("nudgeHand"), sw = document.querySelector(".slide-stage");
  if(!tile || !zone || !nh || !sw || typeof nh.animate !== "function" ||
     (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches)){ done(); return; }
  if(typeof stopNudge === "function") stopNudge();
  const scale = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--scale")) || 1;
  const s = sw.getBoundingClientRect();
  const box = el => { const r = el.getBoundingClientRect();
    return { x:(r.left - s.left)/scale, y:(r.top - s.top)/scale, w:r.width/scale, h:r.height/scale }; };
  const t = box(tile), z = box(zone);
  const ghost = tile.cloneNode(true);
  ghost.removeAttribute("id"); ghost.classList.remove("is-reading", "is-nudge"); ghost.classList.add("rs-ghost");
  ghost.setAttribute("aria-hidden", "true");
  Object.assign(ghost.style, { position:"absolute", left:t.x + "px", top:t.y + "px", width:t.w + "px", height:t.h + "px",
    margin:"0", pointerEvents:"none", zIndex:String((parseInt(getComputedStyle(nh).zIndex, 10) || 50) - 1) });
  sw.appendChild(ghost);
  const dx = z.x + z.w/2 - (t.x + t.w/2), dy = z.y + z.h/2 - (t.y + t.h/2);
  const hx = t.x + t.w/2 - 48, hy = t.y + t.h - 26;     /* (29 Dec) the fingertip holds the card at its bottom edge */
  nh.classList.remove("nh-cursor", "nh-wait"); nh.style.left = hx + "px"; nh.style.top = hy + "px";
  nh.classList.add("nh-demo", "show");
  const D = 2800, at = (o, a, b, c)=> Object.assign({ offset:o }, a, b, c);
  const ga = ghost.animate([
    at(0,   { transform:"translate(0,0) scale(1)" },              { opacity:0 }),
    at(.16, { transform:"translate(0,0) scale(1.05)" },           { opacity:.62 }),
    at(.66, { transform:`translate(${dx}px,${dy}px) scale(1.05)` }, { opacity:.62 }),
    at(.84, { transform:`translate(${dx}px,${dy}px) scale(1.05)` }, { opacity:.62 }),
    at(1,   { transform:`translate(${dx}px,${dy}px) scale(.96)` },  { opacity:0 }) ],
    { duration:D, easing:"ease-in-out", fill:"forwards" });
  const ha = nh.animate([
    at(0,   { left:hx + "px", top:hy + "px" }), at(.16, { left:hx + "px", top:hy + "px" }),
    at(.66, { left:hx + dx + "px", top:hy + dy + "px" }), at(1, { left:hx + dx + "px", top:hy + dy + "px" }) ],
    { duration:D, easing:"ease-in-out" });
  state._handTravel = ha;
  let over = false;
  const finish = ()=>{ if(over) return; over = true; ga.cancel(); ghost.remove(); nh.classList.remove("nh-demo");
    if(state._handTravel === ha){ state._handTravel = null; if(typeof stopNudge === "function") stopNudge(); else nh.classList.remove("show"); }
    done(); };
  ha.onfinish = finish; ha.oncancel = finish;
}
const GIF_ONCE = {
  scn_meena_walks_to_school: { gif: "assets/Images/scn_meena_walks_to_school.gif", ms: 4530, clip: "vo_t2a_line" },
  scn_rohan_khana_animated: { gif: "assets/Images/scn_rohan_khana_animated.gif", ms: 2400, clip: "vo_t2b_line" },
  scn_bachche_maidan: { gif: "assets/Images/lesson-motion/bachche_maidan.gif", ms: 2660, clip: "vo_sent_g8_khelte", clip_done: true },   /* (29 Dec) after «शाबाश», as «बच्चे मैदान में खेलते हैं» is read */
};
const gifStill = k => "assets/Images/lesson-motion/stills/" + GIF_ONCE[k].gif.split("/").pop().replace(/\.gif$/, ".png");
const _gifBlobs = {};
function playGifOnce(el){
  const k = el.dataset.gifOnce, cfg = GIF_ONCE[k]; if(!cfg || !el.isConnected) return;
  clearTimeout(el._gifTimer);
  if(el._gifUrl){ URL.revokeObjectURL(el._gifUrl); el._gifUrl = null; }
  const blob = _gifBlobs[k];
  const url = blob ? (el._gifUrl = URL.createObjectURL(blob)) : cfg.gif + "?play=" + Date.now();
  el.onload = ()=>{ el.onload = null; el._gifTimer = setTimeout(()=>{ el.src = gifStill(k);
    if(el._gifUrl){ URL.revokeObjectURL(el._gifUrl); el._gifUrl = null; } }, cfg.ms - 40); };
  el.src = url;   /* a fresh URL makes the GIF start again from its first frame */
}
(function gifWatch(){
  const st = new WeakMap();
  (function tick(){
    const imgs = document.querySelectorAll("img[data-gif-once]");
    if(imgs.length){
      const a = typeof currentAudio !== "undefined" ? currentAudio : null;
      const playing = !!(a && !a.paused && !a.ended);
      const id = playing ? decodeURIComponent((a.src || "").split("/").pop() || "").replace(/\.[a-z0-9]+(\?.*)?$/i, "") : "";
      const busy = typeof _voiceBusy === "function" ? _voiceBusy() : playing;
      imgs.forEach(el => {
        const cfg = GIF_ONCE[el.dataset.gifOnce]; if(!cfg) return;
        let s = st.get(el);
        if(!s){ s = { clipOn: false, started: false, after: false, idleSince: 0 }; st.set(el, s);
          if(!_gifBlobs[el.dataset.gifOnce]) fetch(cfg.gif).then(r => r.ok ? r.blob() : null)
            .then(b => { if(b) _gifBlobs[el.dataset.gifOnce] = b; }).catch(()=>{}); }
        if(el.closest("[hidden]") || !el.getClientRects().length) return;
        if(cfg.clip){ const on = id === cfg.clip && (!cfg.clip_done || !!el.closest(".sc-stage")?.querySelector(".sc-card.sc-done"));
          if(on && !s.clipOn) playGifOnce(el); s.clipOn = on; }
        if(cfg.start && !s.started && el.complete){ s.started = true; playGifOnce(el); }
        if(cfg.after_correct && !s.after){
          const done = el.closest(".sc-stage")?.querySelector(".sc-card.sc-done");
          if(done && !busy){ if(!s.idleSince) s.idleSince = performance.now();
            if(performance.now() - s.idleSince > 350){ s.after = true; playGifOnce(el); } }
          else s.idleSince = 0;
        }
      });
    }
    requestAnimationFrame(tick);
  })();
})();
function lessonPhoto(img, emoji, imageClass, emojiClass, frameClass){
  if(img && SCENE_VIDEOS[img] && frameClass === "lesson-scene-photo")
    return '<span class="lesson-photo lesson-scene-photo has-video"><video class="lesson-video" data-scene="' + img + '" src="' +
      SCENE_VIDEOS[img].src + '" muted playsinline preload="auto" aria-hidden="true"></video></span>';
  const foreground = imgOrEmoji(img, emoji, imageClass, emojiClass);
  if(!img) return frameClass === "rp-pic" ? '<span class="rp-pic">' + foreground + "</span>" : foreground;
  const r = PHOTO_AR[img];
  /* Page 14: the children's scene is the animated GIF the team supplied (replaces the ball-pass motion). */
  if(frameClass === "lesson-scene-photo" && img === "scn_bachche_maidan")
    return '<span class="lesson-photo lesson-scene-photo"><img class="' + imageClass + '" src="' + gifStill(img) + '" data-gif-once="' + img + '" alt=""></span>';
  if(frameClass === "lesson-scene-photo" && GIF_ONCE[img])
    return '<span class="lesson-photo lesson-scene-photo' + (r ? ' has-ar" style="--ar:' + r : "") + '">' +
      foreground.replace(/src="[^"]*"/, 'src="' + gifStill(img) + '" data-gif-once="' + img + '"') + "</span>";
  const motion = frameClass === "lesson-scene-photo" ? lessonMotion(img) : "";
  return '<span class="lesson-photo ' + frameClass + (r ? ' has-ar" style="--ar:' + r : "") + '">' + foreground + motion + "</span>";
}
"""
    html = edit(html, anchor, helper + anchor, "shared lesson photo frame")
    html = edit(html,
        """'<span class="rp-pic">' + imgOrEmoji(o.img, o.emoji, "rp-img", "rp-emoji") + "</span>" """.strip(),
        'lessonPhoto(o.img, o.emoji, "rp-img", "rp-emoji", "rp-pic")', "rope card photo")
    html = edit(html,
        """'<span class="rp-clpic">' + imgOrEmoji(cl.img, cl.emoji, "rp-climg", "rp-clemoji") + "</span>" """.strip(),
        'lessonPhoto(cl.img, cl.emoji, "rp-climg", "rp-clemoji", "rp-clpic")', "rope clip photo")
    for args, frame in (
        ('d.scene_img, d.scene_emoji, "wh-simg", "wh-semoji"', "lesson-scene-photo"),
        ('d.scene_img, d.scene_emoji, "sc-img", "sc-emoji"', "lesson-scene-photo"),
        ('d.demo.img, null, "sc-img", "sc-emoji"', "lesson-scene-photo"),
        ('o.img, o.emoji, "sc-optpic", "sc-optemoji"', "sc-option-photo"),
        ('replacement.img, replacement.emoji, "sc-optpic", "sc-optemoji"', "sc-option-photo"),
    ):
        html = edit(html, f"imgOrEmoji({args})", f'lessonPhoto({args}, "{frame}")', frame)
    html = edit(html, '      wrap.classList.toggle("wh-narrated", Boolean(d.auto || d.steps));',
                '      wrap.classList.toggle("wh-narrated", Boolean(d.auto || d.steps));\n      wrap.classList.toggle("wh-guided-example", slide.id === "T3a" || slide.id === "T3b");', "guided example photo size")
    return html


def port_engine(html, card):
    # 1. title + card
    html = edit(html, "<title>SwiftPAL · HI03H05_L02_S01 · नाम वाले शब्द</title>",
                "<title>SwiftPAL · HI03H05_L02_S02 · काम वाले शब्द</title>", "title")
    m = re.search(r'(<script type="application/json" id="cardData">)(.*?)(</script>)', html, re.S)
    if not m:
        sys.exit("X  no cardData block")
    body = "\n" + json.dumps(card, ensure_ascii=False, indent=2) + "\n"
    html = html[:m.start(2)] + body + html[m.end(2):]

    html = edit(html,
        """  $("sgTitle").textContent = (CARD.title.hi || "").split(/[:：(]/)[0].trim();""",
        """  const coverTitle = $("sgTitle");
  const coverTitleText = (CARD.title.hi || "").split(/[:：(]/)[0].trim();
  coverTitle.textContent = coverTitleText;
  if(coverTitleText === "काम वाले शब्द"){
    const artwork = new Image(2172, 500);
    artwork.className = "lr-title-art";
    artwork.alt = coverTitleText;
    artwork.onload = () => coverTitle.replaceChildren(artwork);
    artwork.src = "assets/UI/cover-title-kaam-wale-shabd.png";
  }""",
        "cover title artwork")

    # 2. S02 styles
    html = edit(html, "/* == TRAIN STYLES :: END == */", S02_CSS + "\n/* == TRAIN STYLES :: END == */", "css")

    # 2b. S02 look: keep the landing colour when returning there from a tutorial.
    html = edit(html, "body.tut-page{background:#FFFFFF;}", "body.tut-page:not(.is-start){background:#FFFFFF;}", "tutorial backdrop")
    # The water theme uses the page colour around the stage.
    html = edit(html, '  --bg:#F2F7FA;   /* THE ONE page/stage background — off-white (whisper-warm so white cards stay visible). Change it HERE and it changes everywhere; no theme may override the stage background. Pure white = #FFFFFF. */', '  --bg:#A9E5E8;   /* page colour around the stage: calm underwater (see CALM UNDERWATER THEME at the end of the main stylesheet, which paints the stage itself). Was #F2F7FA. */', "bg colour")
    # 3. buildRope: a clip label may carry a picture (page 12)
    html = edit(html,
        """      s.innerHTML = (opts.clipLabels && opts.clipLabels[i]
                      ? '<span class="rp-cliplabel">' + opts.clipLabels[i] + "</span>" : "") +""",
        """      const cl = opts.clipLabels && opts.clipLabels[i];
      const clText = cl && typeof cl === "object" ? cl.text : cl;
      const clPic = cl && typeof cl === "object" && (cl.img || cl.emoji)
        ? '<span class="rp-clpic">' + imgOrEmoji(cl.img, cl.emoji, "rp-climg", "rp-clemoji") + "</span>" : "";
      s.innerHTML = (clText
                      ? '<span class="rp-cliplabel' + (clPic ? " has-pic" : "") + '">' + clPic + clText + "</span>" : "") +""",
        "buildRope clip labels")

    # 4. ROPE_SORT passes picture labels through
    html = edit(html,
        """clipLabels: d.clips.map(c => c.label || ""), cls: "rp-sort" + (d.rope_label ? " rp-labelled" : "") });""",
        """clipLabels: d.clips.map(c => (c.img || c.emoji) ? { text: c.label || "", img: c.img, emoji: c.emoji } : (c.label || "")),
        cls: "rp-sort" + (d.rope_label ? " rp-labelled" : "") + (d.clips.some(c => c.img || c.emoji) ? " rp-piclabels" : "") });""",
        "ROPE_SORT clip labels")

    # 5. SENTENCE_COMPLETE demo: rename the options first, then find the example's answer among
    #    them (S01's answer is one of its real options, so S01 behaves exactly as before)
    html = edit(html,
        """          const target = [...demo.querySelectorAll(".sc-opt")].find(el => el.dataset.word === d.demo.answer);
          if(!target){ readPractice(); return; }
          const box = demo.querySelector(".sc-blank");
          const demoCard = demo.querySelector(".sc-card");
          demo.inert = true;
          demo.classList.add("sc-demo");
          demo.querySelectorAll(".sc-opt").forEach(option=>{
            const replacement = d.demo.replacements?.[option.dataset.word];
            if(!replacement) return;
            option.dataset.word = replacement.word;
            option.innerHTML = imgOrEmoji(replacement.img, replacement.emoji, "sc-optpic", "sc-optemoji") +
              '<span class="sc-optlbl">' + replacement.word + "</span>";
          });""",
        """          demo.querySelectorAll(".sc-opt").forEach(option=>{
            const replacement = d.demo.replacements?.[option.dataset.word];
            if(!replacement) return;
            option.dataset.word = replacement.word;
            option.innerHTML = imgOrEmoji(replacement.img, replacement.emoji, "sc-optpic", "sc-optemoji") +
              '<span class="sc-optlbl">' + replacement.word + "</span>";
          });
          const target = [...demo.querySelectorAll(".sc-opt")].find(el => el.dataset.word === d.demo.answer);
          if(!target){ readPractice(); return; }
          const box = demo.querySelector(".sc-blank");
          const demoCard = demo.querySelector(".sc-card");
          demo.inert = true;
          demo.classList.add("sc-demo");""",
        "SENTENCE_COMPLETE demo order")

    # 6. word timings come from the card (S01's numbers belong to S01's recordings)
    html = edit(html,
        "const onsets = [0.76, 1.05, 0.67, 0.83];  /* where the word starts in vo_t1_w1..w4 (re-timed to the 2026-12-14 recordings) */",
        "const onsets = d.word_onsets || d.cards.map(()=> 0);  /* where the word starts in vo_t1_w1..w4: set per lesson in the card */",
        "NAAM_MEET onsets")
    m = re.search(r"  const WORD_HUNT_LINE_CUES = \{.*?\n  \};\n  const WORD_HUNT_SUMMARY_CUES = \{.*?\n  \};\n", html, re.S)
    if not m:
        sys.exit("X  word-hunt cue tables not found")
    html = html[:m.start()] + (
        "  /* Word onsets per clip, in seconds: CARD.word_cues.line / .summary, timed to this lesson's\n"
        "     recordings. A clip with no entry is spoken without the moving highlight. */\n"
        "  const WORD_HUNT_LINE_CUES = (CARD.word_cues && CARD.word_cues.line) || {};\n"
        "  const WORD_HUNT_SUMMARY_CUES = (CARD.word_cues && CARD.word_cues.summary) || {};\n") + html[m.end():]

    m = re.search(r"  const SENTENCE_ANSWER_CUES = \{.*?\n  \};\n", html, re.S)
    if not m:
        sys.exit("X  sentence cue table not found")
    html = html[:m.start()] + (
        "  const SENTENCE_ANSWER_CUES = (CARD.word_cues && CARD.word_cues.sentence) || {};\n") + html[m.end():]
    html = edit(html, "const LABEL_CUES = { vo_g5_prompt: [3.14, 3.98, 5.00] };",
                "const LABEL_CUES = (CARD.word_cues && CARD.word_cues.labels) || {};", "label cues")

    # 6b. reading: the action word can stay lit once it has been read, and a line whose recording does
    #     not exist yet is still walked word by word
    html = edit(html,
        """  function sayHighlighted(src, words, cues, next){
    const anchor = words.find(Boolean);
    if(!anchor || !cues){ say(src, next); return; }

    let active, frame = 0;""",
        """  function sayHighlighted(src, words, cues, next, keep){
    const anchor = words.find(Boolean);
    if(!anchor || !cues){ say(src, next); return; }

    let active, frame = 0;
    const A_ = CARD.assets || {};
    const unrecorded = Object.keys(A_.audio || {}).some(id => A_.audio[id] === src && !(A_.audio_dur || {})[id]);
    if(unrecorded){
      let k = 0;
      const mine = state.idx;
      (function walk(){
        if(!anchor.isConnected || state.idx !== mine) return;
        show(words[k]);
        if(k >= cues.length){ if(next) next(); return; }
        const wait = ((cues[k + 1] ?? cues[k] + 0.5) - cues[k]) * 1000;
        k++; setTimeout(walk, wait);
      })();
      return;
    }""", "sayHighlighted signature")
    html = edit(html,
        """    const show = (word)=>{
      if(word === active) return;
      active?.classList.remove("wh-spoken");
      word?.classList.add("wh-spoken");
      active = word;
    };
""",
        """    function show(word){
      if(word === active) return;
      active?.classList.remove("wh-spoken");
      word?.classList.add("wh-spoken");
      if(word && keep && keep.includes(word)) word.classList.add("wh-main");
      active = word;
    }
""", "sayHighlighted show")
    html = edit(html, "sayHighlighted(src, words, WORD_HUNT_LINE_CUES[a.line], next);",
        """/* the action word stays lit only where it is being taught, or once the child has found it */
        sayHighlighted(src, words, WORD_HUNT_LINE_CUES[a.line], next,
          words.filter((w, i)=> w && d.tokens[i].t && (d.auto || isFound(i))));""", "readLine keeps the action word")

    # 6c. T1: the card's sentence («राजू दौड़ता है») is read word by word, and its action word stays lit
    html = edit(html, """      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");
      const onsets = """,
        """      /* vo_t1_cN says «दौड़ना शब्द एक काम बताता है। राजू दौड़ता है।»: the word, a gap, then the sentence */
      const sayCat = (i, next)=>{
        const c = d.cards[i], cat = cards[i].querySelector(".rp-cat");
        if(cat && !cat.querySelector(".cat-w"))
          cat.innerHTML = c.cat.split(" ").map(w => '<span class="cat-w">' + w + "</span>").join(" ");
        const w = cat ? [...cat.querySelectorAll(".cat-w")] : [];
        sayHighlighted(clip(c.audio), [cards[i].querySelector(".rp-word"), null, ...w],
          ((CARD.word_cues || {}).cat || {})[c.audio], next, w.slice(1));
      };
      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");
      const onsets = """, "NAAM_MEET sentence reader")
    html = edit(html, """        state.replayAudio = ()=> liveSeq(d.cards.flatMap((c, i) => [
          { clip:clip(c.audio_word), el:cards[i], onset:onsets[i] }, { clip:clip(c.audio) }
        ]));""",
        """        state.replayAudio = ()=>{
          let i = 0;
          (function go(){
            if(!live() || i >= n) return;
            const j = i++;
            sayCardWord(clip(d.cards[j].audio_word), cards[j], ()=> sayCat(j, ()=> setTimeout(go, 220)), onsets[j]);
          })();
        };""", "NAAM_MEET replay")
    html = edit(html, """            f.classList.remove("nm-seq-hidden-c");
            say(clip(c.audio), ()=>{""", """            f.classList.remove("nm-seq-hidden-c");
            sayCat(i, ()=>{""", "NAAM_MEET live sentence")

    # 6b. S01 QA BUG_05 (S01r10q): explanation pages end with confetti. S01 keys them T1/T2/T3;
    #     S02 split T2 and T3 into a/b pages, so the list names S02's ids.
    # Page 11: each animal's own sound (assets/Audio) when its card is placed, and when its picture is tapped.
    html = edit(html, 'const allLabels = [...wrap.querySelectorAll(".rp-cliplabel")];',
                'const allLabels = [...wrap.querySelectorAll(".rp-cliplabel")];\n'
                '      const CLIP_SOUNDS = { kutta: ["assets/Audio/dragon-studio-free-dog-bark-419014.mp3", 1100],\n'
                '        murga: ["assets/Audio/dragon-studio-rooster-crowing-364473.mp3", 2400],\n'
                '        gaay: ["assets/Audio/u_jd81cxyq22-cow-mooing-343423.mp3", 2200] };\n'
                '      let soundUntil = 0;\n'
                '      const animalSound = (key)=>{ const s = CLIP_SOUNDS[key]; if(!s) return;\n'
                '        try{ const a = new Audio(s[0]); a.volume = .85; a.play().catch(()=>{}); }catch(e){}\n'
                '        soundUntil = Date.now() + s[1]; };\n'
                '      allLabels.forEach((el, i) => { const key = d.clips[i] && d.clips[i].key; if(!CLIP_SOUNDS[key]) return;\n'
                '        el.classList.add("has-sound");\n'
                '        el.addEventListener("click", (e)=>{ e.stopPropagation();\n'
                '          if(state.locked && !wrap.querySelector(".rp-done")) return;\n'
                '          if((typeof _voiceBusy === "function" ? _voiceBusy() : isPlaying) || Date.now() < soundUntil) return;\n'
                '          animalSound(key); el.classList.remove("rp-label-pop"); void el.offsetWidth; el.classList.add("rp-label-pop"); }); });',
                "G5 animal sounds: setup")
    html = edit(html, 'if(typeof sfxCorrect === "function") sfxCorrect();   // [S01r9m] SFX + green, no VO',
                'if(typeof sfxCorrect === "function") sfxCorrect();   // [S01r9m] SFX + green, no VO\n'
                '          animalSound(c.bin);',
                "G5 animal sounds: on placement")
    html = edit(html, 'if(wasGuided) setTimeout(unlock, 900); else say(clip("vo_shabash"), unlock);',
                'if(wasGuided) setTimeout(unlock, Math.max(900, soundUntil - Date.now()));\n'
                '            else setTimeout(()=> say(clip("vo_shabash"), unlock), Math.max(0, soundUntil - Date.now() + 150));',
                "G5 animal sounds: wait before shabash")
    # Review (26 Dec), G4: no option names read aloud - the children read the cards themselves.
    #   Hint 2 reads every option, then asks which one names a काम (vo_g4_hint2_all).
    html = edit(html, """        hint2: (k, t, done)=>{
          const el = tiles[k]; el.classList.add("is-reading");""", """        hint2: (k, t, done)=> d.silent_options
          ? liveSeq(d.cards.map((c, i) => ({ clip: clip(c.audio), el: tiles[i] })),
              (it)=> it.el.classList.add("is-reading"), ()=> say(A(slide, "hint2"), done))
          : (()=>{
          const el = tiles[k]; el.classList.add("is-reading");""", "G4 hint2 reads all options: open")
    html = edit(html, """say(A(slide, "hint2"), done); });
        },
        reveal: (k, t, done)=>{
          const pre = [];""", """say(A(slide, "hint2"), done); });
        })(),
        reveal: (k, t, done)=>{
          const pre = [];""", "G4 hint2 reads all options: close")
    html = edit(html, """      lockInput(host, true);
      sayPrompt(()=> liveSeq(""", """      lockInput(host, true);
      /* the prompt, then (review 28 Dec) the hand shows the move once with a see-through card, then the child's turn */
      if(d.silent_options) sayPrompt(()=>{ if(state.idx !== mineIdx) return;
        ghostSortDemo(tiles[d.cards.findIndex(c => c.bin)], zones[0], ()=>{
          if(state.idx !== mineIdx) return; lockInput(host, false); armed = true; hints.arm(); }); });
      else sayPrompt(()=> liveSeq(""", "G4 silent options")
    html = edit(html, "const _EXPLAIN_CONFETTI = { T1:1, T2:1, T3:1 };",
                "const _EXPLAIN_CONFETTI = { T1:1, T2a:1, T2b:1, T3a:1, T3b:1 };   /* S02 ids: T2, T3 are split into a/b */",
                "explanation confetti ids")

    # 6c. COVER: under the sea - a decorative layer behind everything on the cover card
    html = edit(html, '  <div class="start-gate" id="startGate">\n    <div class="sg-card">\n',
                '  <div class="start-gate" id="startGate">\n    <div class="sg-card">\n      <div class="cv-sea" aria-hidden="true"><div class="cv-light"></div><div class="cv-light r"></div><span class="reef-bubble" style="left:70px;width:5px;height:5px;animation-duration:5.50s;animation-delay:0.00s"></span><span class="reef-bubble" style="left:84px;width:8px;height:8px;animation-duration:5.96s;animation-delay:-1.31s"></span><span class="reef-bubble" style="left:98px;width:11px;height:11px;animation-duration:6.42s;animation-delay:-2.62s"></span><span class="reef-bubble" style="left:112px;width:14px;height:14px;animation-duration:6.88s;animation-delay:-3.93s"></span><span class="reef-bubble" style="left:126px;width:7px;height:7px;animation-duration:7.34s;animation-delay:-5.24s"></span><span class="reef-bubble" style="left:1210px;width:5px;height:5px;animation-duration:5.50s;animation-delay:-0.80s"></span><span class="reef-bubble" style="left:1224px;width:8px;height:8px;animation-duration:5.96s;animation-delay:-2.11s"></span><span class="reef-bubble" style="left:1238px;width:11px;height:11px;animation-duration:6.42s;animation-delay:-3.42s"></span><span class="reef-bubble" style="left:1252px;width:14px;height:14px;animation-duration:6.88s;animation-delay:-4.73s"></span><span class="reef-bubble" style="left:1266px;width:7px;height:7px;animation-duration:7.34s;animation-delay:-6.04s"></span><span class="reef-bubble tall" style="left:330px;width:14px;height:14px;animation-duration:11s;animation-delay:0.0s"></span><span class="reef-bubble tall" style="left:520px;width:9px;height:9px;animation-duration:13s;animation-delay:-2.7s"></span><span class="reef-bubble tall" style="left:860px;width:16px;height:16px;animation-duration:12s;animation-delay:-5.4s"></span><span class="reef-bubble tall" style="left:1010px;width:10px;height:10px;animation-duration:14s;animation-delay:-8.1s"></span><span class="reef-bubble tall" style="left:640px;width:12px;height:12px;animation-duration:15s;animation-delay:-10.8s"></span><div class="cv-sand"></div><div class="cv-turtle"><div class="cv-turtle-turn"><img class="cv-crawl-anchor" src="assets/Images/lesson-motion/turtle-crawl-anchor.png" alt=""><img class="cv-crawl-pull" src="assets/Images/lesson-motion/turtle-crawl-pull.png" alt=""><img class="cv-crawl-recover" src="assets/Images/lesson-motion/turtle-crawl-recover.png" alt=""><img class="cv-crawl-blink" src="assets/Images/lesson-motion/turtle-crawl-blink.png" alt=""></div></div><div class="cv-jelly a"><img src="assets/Images/lesson-motion/jelly-purple.png" alt=""></div><div class="cv-jelly b"><img src="assets/Images/lesson-motion/jelly-blue.png" alt=""></div><div class="cv-jelly c"><img src="assets/Images/lesson-motion/jelly-purple.png" alt=""></div><img class="cv-star" src="assets/kriya_mela/sealife/friend_starfish.png" alt=""></div>\n', "cover sea layer")

    # 7. the hub and the iframe game
    html = edit(html, '  land.onclick = ()=>{ const sg = $("startGate");',
                '  land.onclick = ()=>{ gameTeardown(); const sg = $("startGate");', "teardown from dev landing")
    with open(os.path.join(S02, "4_SOURCE", "engine_local", "hub_carousel.js"), encoding="utf-8") as source:
        hub_js = source.read()
    html = edit(html, "  /* ================================================================ the rope LANDING */",
                hub_js + IFRAME_MODULE + "  /* ================================================================ the rope LANDING */",
                "modules")
    html = apply_lesson_photos(html, card)
    html = edit(html, '      const lines = d.tokens.filter(t => t.br).length + 1;',
                '      const visualBreaks = slide.id === "G3" ? [4] : slide.id === "G6" ? [5, 9] : null;\n      const lines = (visualBreaks ? visualBreaks.length : d.tokens.filter(t => t.br).length) + 1;', 'word hunt line counts')
    html = edit(html, '      wrap.classList.toggle("wh-large", slide.id !== "G6");',
                '      wrap.classList.toggle("wh-large", slide.id !== "G6");\n      wrap.classList.toggle("wh-story-rows", slide.id === "G6");', 'left-align story rows')
    html = edit(html, '        if(t.br){ card.appendChild(line); line = document.createElement("div"); line.className = "wh-line"; return; }',
                '        // Visual reflow preserves token indices used by narration and answer hints.\n        if(visualBreaks ? visualBreaks.includes(i) : t.br){\n          card.appendChild(line); line = document.createElement("div"); line.className = "wh-line";\n        }\n        if(t.br) return;', 'word hunt line breaks')
    html = edit(html, '        b.innerHTML = lessonPhoto(o.img, o.emoji, "sc-optpic", "sc-optemoji", "sc-option-photo") +\n                      \'<span class="sc-optlbl">\' + o.word + "</span>";',
                '        b.innerHTML = \'<span class="sc-optlbl">\' + o.word + "</span>";', 'text-only sentence choices')
    html = edit(html, '            option.innerHTML = lessonPhoto(replacement.img, replacement.emoji, "sc-optpic", "sc-optemoji", "sc-option-photo") +\n              \'<span class="sc-optlbl">\' + replacement.word + "</span>";',
                '            option.innerHTML = \'<span class="sc-optlbl">\' + replacement.word + "</span>";', 'text-only demonstration choices')
    return html


def main():
    s01_html = open(S01_HTML, encoding="utf-8").read()
    m = re.search(r'<script type="application/json" id="cardData">(.*?)</script>', s01_html, re.S)
    s01_card = json.loads(m.group(1))
    card = build_card(s01_card)
    html = port_engine(s01_html, card)
    open(OUT_HTML, "w", encoding="utf-8").write(html)
    json.dump(card, open(CARD_JSON, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    missing = sorted(v for v, rel in card["assets"]["audio"].items()
                     if not os.path.exists(os.path.join(S02_BUILD, rel)))
    print("OK  %s  (%d slides)" % (os.path.relpath(OUT_HTML, S02), len(card["slides"])))
    print("    clip lengths measured: %d" % len(card["assets"]["audio_dur"]))
    print("    clips still to record: %d  %s" % (len(missing), " ".join(missing)))


if __name__ == "__main__":
    main()
