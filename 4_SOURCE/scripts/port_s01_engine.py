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
  3. S01's word-timing tables, which belong to S01's recordings, now come from the card
     (CARD.word_cues / data.word_onsets), so S02 highlights nothing until its own clips are timed.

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
OLD_ENGINE = os.path.join(S02, "4_SOURCE", "engine_local", "s02_engine_before_port.html")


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
    by["G3"]["audio"]["summary"] = vo("vo_g3_summary", "इस वाक्य में दो काम वाले शब्द हैं—बनाती हैं और पढ़ती हैं।")
    # S01 review: a worked example before the first sentence page. The example's answer sits in a
    # distractor's place, so the demo never shows where उड़ती is.
    by["G7"]["data"]["demo"] = {
        "pre": "मछली पानी में ", "post": " है।", "answer": "तैरती",
        "img": "scn_machli_paani",
        "intro": vo("vo_g7_demo_intro", "आइए जानते हैं कि सही शब्द चुनकर वाक्य पूरा कैसे करना है।", "wav"),
        "question": vo("vo_g7_demo_question", "देखिए, मछली पानी में क्या करती है?"),
        "recap": vo("vo_g7_demo_recap", "मछली पानी में तैरती है।"),
        "replacements": {
            "पेड़": {"word": "तैरती", "img": "obj_tairna", "emoji": "🏊"},
            "उड़ती": {"word": "किताब", "img": "obj_kitab", "emoji": "📕"},
            "घोंसला": {"word": "गेंद", "img": "obj_gend", "emoji": "⚽"},
        },
    }
    card["_emoji_fallback"]["scn_machli_paani"] = "🐟"
    # the submarine game speaks its own lines; the old map game's VO table no longer applies
    by["GM"]["data"].pop("vo_map", None)
    by["GM"]["data"]["src"] = "Swiftee_Kriya_Quest_Enhanced.html"
    # word timings: S01's belong to S01's recordings; S02's are filled after its VO is final
    card.setdefault("word_cues", {"line": {}, "summary": {}})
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
.rs-cell:has(.rs-card.no-pic){ width:208px; min-width:0; height:auto; }
.rs-card.no-pic, .rs-n3 .rs-card.no-pic{ width:200px !important; min-width:0; padding:16px 10px; margin:0 7px; }
.rs-card.no-pic .rp-word{ font-size:34px; white-space:nowrap; }
.nm-card .rp-cat{ font-size:17px; white-space:nowrap; padding:0 9px; }
/* --- WORD_HUB (page 5): «काम वाले शब्द» circle + arrows to the words met so far --- */
.hb-stage{ position:relative; width:1000px; height:480px; margin:0 auto; flex:0 0 auto; }
.hb-svg{ position:absolute; inset:0; width:100%; height:100%; overflow:visible; }
.hb-arrow{ stroke:#2E9E8F; stroke-width:5; stroke-linecap:round; fill:none; stroke-dasharray:100; stroke-dashoffset:0; }
.hb-arrow.hb-seq-hidden{ opacity:0; }
.hb-arrow.hb-draw{ animation:hbDraw .45s ease-out both; }
@keyframes hbDraw{ from{ stroke-dashoffset:100; } to{ stroke-dashoffset:0; } }
.hb-center{ position:absolute; left:50%; top:62.5%; width:192px; height:192px; margin:-96px 0 0 -96px; border-radius:50%;
  display:flex; align-items:center; justify-content:center; text-align:center; padding:18px;
  background:radial-gradient(circle at 35% 30%,#E6FBF6,#BDEDE2 70%); border:6px solid #2E9E8F;
  box-shadow:0 10px 24px rgba(20,90,80,.18); font-family:var(--font-hi); font-size:34px; font-weight:800; color:#13574E; line-height:1.25; }
.hb-center.is-on{ box-shadow:0 0 0 10px rgba(46,158,143,.25),0 10px 24px rgba(20,90,80,.18); }
.hb-card{ position:absolute; transform:translate(-50%,-50%); width:150px; padding:8px; }
.hb-card .rp-img{ width:86px; height:86px; }
.hb-card .rp-word{ font-size:28px; }
.hb-card.hb-seq-hidden{ visibility:hidden; }
.hb-card.is-on{ border-color:#2E9E8F; box-shadow:0 0 0 6px rgba(46,158,143,.28),0 6px 14px rgba(90,60,20,.12); }
.stage.tut .hb-stage{ transform:scale(.88); transform-origin:top center; margin-bottom:-58px; }
@media (prefers-reduced-motion:reduce){ .hb-arrow.hb-draw{ animation:none; } }
/* --- IFRAME_GAME (page 16): the submarine game fills the stage --- */
body:has(.pg-box.pg-iframe){ background:#06324f; }
.pg-box.pg-iframe{ background:#06324f; }
.pg-frame{ width:100%; height:100%; border:0; display:block; animation:gameSessionArrive .38s ease-out both; }
@keyframes gameSessionArrive{ from{opacity:0} to{opacity:1} }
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
      stage.appendChild(box);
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

    # 7. the hub and the iframe game
    hub = open(OLD_ENGINE, encoding="utf-8").read().replace("\r", "")
    hm = re.search(r"  /\* =+ WORD_HUB \(S02.*?\n  SlideModules\.WORD_HUB = \{.*?\n  \};\n", hub, re.S)
    if not hm:
        sys.exit("X  WORD_HUB not found in the pre-port S02 engine")
    hub_js = hm.group(0).replace("      _glyphs(wrap);\n", "")
    html = edit(html, "  /* ================================================================ the rope LANDING */",
                hub_js + IFRAME_MODULE + "  /* ================================================================ the rope LANDING */",
                "modules")
    return html


def main():
    s01_html = open(S01_HTML, encoding="utf-8").read()
    m = re.search(r'<script type="application/json" id="cardData">(.*?)</script>', s01_html, re.S)
    s01_card = json.loads(m.group(1))
    if not os.path.exists(OLD_ENGINE):
        os.makedirs(os.path.dirname(OLD_ENGINE), exist_ok=True)
        open(OLD_ENGINE, "w", encoding="utf-8").write(open(OUT_HTML, encoding="utf-8").read())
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
