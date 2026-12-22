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
        "nudge": vo("vo_g7_demo_nudge", "तैरती पर टैप कीजिए।"),
        "instruction_hi": "सही काम वाला शब्द चुनकर वाक्य पूरा कीजिए।",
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
.rs-stage:has(.rp-piclabels) .rs-cell{ width:208px; min-width:0; height:100px; }
.rs-card.no-pic, .rs-n3 .rs-card.no-pic{ width:200px !important; min-width:0; padding:16px 10px; margin:0 7px; }
.rs-card.no-pic .rp-word{ font-size:34px; white-space:nowrap; }
.nm-card .rp-cat{ font-size:17px; white-space:nowrap; padding:0 9px; }
/* --- picture frames: the entire illustration fills the available area --- */
.lesson-photo{ position:relative; display:grid; place-items:center; overflow:hidden;
  line-height:0; }
.lesson-photo > img:is(.rp-img,.rp-climg,.wh-simg,.sc-img,.sc-optpic){ object-fit:fill; }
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
    conic-gradient(from -36deg,#6EB6AC 0 71deg,#FFF0CD 71deg 73deg,#E9B761 73deg 143deg,#FFF0CD 143deg 145deg,
    #E58B74 145deg 215deg,#FFF0CD 215deg 217deg,#88ABC9 217deg 287deg,#FFF0CD 287deg 289deg,#A9B879 289deg 359deg,#FFF0CD 359deg); }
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
/* == S02 ADDITIONS :: END == */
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


def apply_lesson_photos(html):
    anchor = "function letterCell(letter){"
    helper = """function lessonPhoto(img, emoji, imageClass, emojiClass, frameClass){
  const foreground = imgOrEmoji(img, emoji, imageClass, emojiClass);
  if(!img) return frameClass === "rp-pic" ? '<span class="rp-pic">' + foreground + "</span>" : foreground;
  return '<span class="lesson-photo ' + frameClass + '">' + foreground + "</span>";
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
        """      /* vo_t1_cN says «दौड़ना एक काम है। राजू दौड़ता है।»: the word, a gap, then the sentence */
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

    # 7. the hub and the iframe game
    html = edit(html, '  land.onclick = ()=>{ const sg = $("startGate");',
                '  land.onclick = ()=>{ gameTeardown(); const sg = $("startGate");', "teardown from dev landing")
    with open(os.path.join(S02, "4_SOURCE", "engine_local", "hub_carousel.js"), encoding="utf-8") as source:
        hub_js = source.read()
    html = edit(html, "  /* ================================================================ the rope LANDING */",
                hub_js + IFRAME_MODULE + "  /* ================================================================ the rope LANDING */",
                "modules")
    return apply_lesson_photos(html)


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
