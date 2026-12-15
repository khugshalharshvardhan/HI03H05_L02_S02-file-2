# -*- coding: utf-8 -*-
"""«भाषा के मोती» — the Grade-3 grammar look and two new mechanics, added to THIS bundle's copy of
the G2 train module set (engine_local is per game; the shared engine is never edited).

Idempotent: re-running restores the pristine copy from _pristine/ first, then patches it.

  1. look-moti   CARD.look === "moti" turns the train shell into a row of pearl shells (सीपी):
                 no locomotive, no track, no whistle; the coach logic, the hint ladder, the input
                 lock and the per-item praise are UNCHANGED — that is the point of reusing them.
                 Word highlights become a whole-word pearl glow (these words carry no target matra).
  2. NAAM_MEET   the teach screen: four category cards (व्यक्ति · जानवर · चीज़ · जगह), each a
                 picture + word, lit and spoken one at a time, then the rule.
  3. WORD_HUNT   «मोती चुनिए»: a sentence/story as word chips; every naming word the child taps
                 becomes a pearl on the माला below. auto:true = the tutorial demo (zero input).
  4. landing     landing_hero.kind "moti": a string of word-pearls.
  5. ROPE LOOK   (SME review 2026-11-30) rope_modules.js + rope_styles.css: NAAM_MEET and WORD_HUNT
                 re-made on a rope with clips, ROPE_TAP, ROPE_SORT, the rope landing, no_heading;
                 tapfill_snippet.js adds data.tap_fill to SENTENCE_COMPLETE. See CHANGES.md.
"""
import io, os, shutil, sys

D = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(D, "_pristine")
os.makedirs(P, exist_ok=True)
for f in ("train_modules.js", "train_styles.css"):
    if not os.path.exists(os.path.join(P, f)):
        shutil.copy2(os.path.join(D, f), os.path.join(P, f))
    shutil.copy2(os.path.join(P, f), os.path.join(D, f))

js = io.open(os.path.join(D, "train_modules.js"), encoding="utf-8").read()
css = io.open(os.path.join(D, "train_styles.css"), encoding="utf-8").read()


def rep(a, b, n=1):
    global js
    c = js.count(a)
    if c != n:
        sys.exit("X  %d matches (want %d) for %r" % (c, n, a[:80]))
    js = js.replace(a, b)


# ---------------------------------------------------------------- 1 · the moti look
rep('''  function buildTrain(host, opts){
    const n = opts.coaches;
    const wrap = document.createElement("div");
    wrap.className = "tr-wrap";''',
'''  /* «भाषा के मोती» (G3 grammar): CARD.look === "moti" draws the same shell as pearl shells. */
  const MOTI = ()=> !!(typeof CARD === "object" && CARD && CARD.look === "moti");
  /* the whole word glows — these lessons test word CLASS, not a matra, so matraHL has nothing to
     mark; on every other look this is exactly the old matraHLSoon call */
  function hlWord(el, matra, opts){
    if(!el) return;
    if(MOTI()){ el.classList.add("w-glow"); return; }
    matraHLSoon(el, matra, opts);
  }
  function buildTrain(host, opts){
    const n = opts.coaches;
    const wrap = document.createElement("div");
    wrap.className = "tr-wrap" + (MOTI() ? " look-moti" : "");''')
rep('''    rail.appendChild(loco);

    const coaches = [];''', '''    if(!MOTI()) rail.appendChild(loco);

    const coaches = [];''')
rep('''    requestAnimationFrame(()=>{ wrap.classList.add("tr-enter"); sfxWhistle(); });''',
    '''    requestAnimationFrame(()=>{ wrap.classList.add("tr-enter");
      if(MOTI()){ if(typeof sfxPopSoft === "function") sfxPopSoft(); } else sfxWhistle(); });''')
rep('''      finish(){ coaches.forEach(c => c.el.classList.add("is-correct"));
        wrap.classList.add("tr-done"); sfxWhistle(); }''',
    '''      finish(){ coaches.forEach(c => c.el.classList.add("is-correct"));
        wrap.classList.add("tr-done");
        if(MOTI()){ if(typeof sfxSparkle === "function") sfxSparkle(); } else sfxWhistle(); }''')
# TRAIN_TAP: correct + reveal highlight the whole word on the moti look
rep('''            const w = wordOf(i);
            const m = d.coaches[i].matra;
            if(w && m) matraHLSoon(w, m, { glow:true, pulse:true });''',
    '''            const w = wordOf(i);
            const m = d.coaches[i].matra;
            if(w && (m || MOTI())) hlWord(w, m, { glow:true, pulse:true });''')
rep('''          const w = wordOf(correctIdx);
          if(w && d.coaches[correctIdx].matra) matraHLSoon(w, d.coaches[correctIdx].matra, {});''',
    '''          const w = wordOf(correctIdx);
          if(w && (d.coaches[correctIdx].matra || MOTI())) hlWord(w, d.coaches[correctIdx].matra, {});''')
# TRAIN_SORT: the dropped word's glow and the Hint-2 mark
rep('''          if(L) matraHLSoon(L, k.dataset.bin, {});''', '''          if(L) hlWord(L, k.dataset.bin, {});''')
rep('''              if(lbl) matraHLSoon(lbl, tile.dataset.bin, { glow:true });''',
    '''              if(lbl) hlWord(lbl, tile.dataset.bin, { glow:true });''')
# SENTENCE_COMPLETE: the filled word
rep('''        matraHLSoon(blank.querySelector(".sc-fill"), d.matra, { glow:true });''',
    '''        hlWord(blank.querySelector(".sc-fill"), d.matra, { glow:true });''')

# ---------------------------------------------------------------- 2/3/4 · new modules + landing
NEW = r'''
  /* ================================================================ the moti LANDING */
  function renderMotiLanding(){
    const hero = CARD.landing_hero, el = document.getElementById("sgHero");
    if(!hero || hero.kind !== "moti" || !el || el.dataset.moti) return;
    el.dataset.moti = "1";
    el.innerHTML = "";
    const m = document.createElement("div");
    m.className = "ml-mala";
    m.innerHTML = '<svg class="ml-thread" viewBox="0 0 1000 120" preserveAspectRatio="none" aria-hidden="true">' +
      '<path d="M20 18 Q500 150 980 18" fill="none" stroke="#C9A86A" stroke-width="6" stroke-linecap="round"/></svg>';
    (hero.cells || []).forEach((c, i) => {
      const p = document.createElement("span");
      p.className = "ml-pearl";
      p.style.animationDelay = (0.4 + i * 0.4) + "s";
      p.innerHTML = '<span class="ink-glyph">' + c.word + "</span>";
      m.appendChild(p);
    });
    el.appendChild(m);
    el.classList.add("show");
    const box = el.closest && el.closest(".sg-content");
    if(box) box.classList.add("has-hero");
    const t = document.getElementById("sgTitle"); if(t) t.classList.add("compact");
  }
  if(document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", ()=> setTimeout(renderMotiLanding, 0));
  else setTimeout(renderMotiLanding, 0);
  window.addEventListener("load", renderMotiLanding);

'''
ROPE = io.open(os.path.join(D, "rope_modules.js"), encoding="utf-8").read()
rep('''  /* ================================================================ the train LANDING''',
    NEW + ROPE + '''  /* ================================================================ the train LANDING''')

# ---------------------------------------------------------------- 5 · SENTENCE_COMPLETE tap-to-fill
# S01 review (2026-11-30): Pages 11-12 keep their layout, but the child TAPS the option (every VO
# now says «… पर टैप कीजिए»); the sentence is read with a pause at the blank, then the option
# names, before taps open. Behind data.tap_fill (tapfill_snippet.js), so the drag version is
# untouched for any card without the flag.
SC_ANCHOR = '''      [...optRow.children].forEach(el => {
        el.onclick = ()=>{ hints.touch();'''
rep(SC_ANCHOR, io.open(os.path.join(D, "tapfill_snippet.js"), encoding="utf-8").read() + SC_ANCHOR)

css += r'''

/* ============================================================== «भाषा के मोती» (G3 grammar) */
/* the shell look — same geometry as the train, no locomotive, no track */
.tr-wrap.look-moti .tr-track{ display:none; }
.tr-wrap.look-moti .tr-rail{ gap:30px; }
.look-moti .tr-car{ border-radius:30px 30px 46px 46px; padding:11px; border:4px solid #CDB8E8;
  background:linear-gradient(160deg,#FFFFFF 0%,#F4ECFF 55%,#E9DDFB 100%) !important;
  box-shadow:0 8px 18px rgba(90,60,140,.14); }
.look-moti .tr-car::after{ content:""; position:absolute; left:50%; top:-15px; bottom:auto; right:auto;
  width:26px; height:26px; margin-left:-13px; border-radius:50%;
  background:radial-gradient(circle at 35% 32%,#FFFFFF 0%,#F1EAF7 45%,#CFC1E3 100%);
  box-shadow:0 2px 5px rgba(80,60,120,.28); }
.look-moti .tr-body{ border-radius:20px 20px 32px 32px; }
.look-moti .tr-label{ background:#FFF7E6; border-color:#E8C77A; color:#6B4A12; }
.look-moti.tr-enter .tr-rail{ animation:motiRise .75s cubic-bezier(.22,.9,.3,1) both; }
@keyframes motiRise{ from{ opacity:0; transform:translateY(26px) scale(.96); } to{ opacity:1; transform:none; } }
@media (prefers-reduced-motion:reduce){ .look-moti.tr-enter .tr-rail{ animation:none; } }
.w-glow{ color:#7A3FC0 !important; text-shadow:0 0 14px rgba(167,120,230,.55); }

/* the moti landing */
.ml-mala{ position:relative; display:flex; justify-content:center; gap:22px; padding:30px 18px 8px; width:min(860px,92vw); }
.ml-thread{ position:absolute; left:0; top:6px; width:100%; height:110px; z-index:0; }
.ml-pearl{ position:relative; z-index:1; min-width:120px; height:84px; padding:0 20px; border-radius:999px;
  display:flex; align-items:center; justify-content:center; border:3px solid #CDB8E8;
  background:radial-gradient(circle at 30% 28%,#FFFFFF 0%,#F4EEFA 45%,#DCCEF0 100%);
  box-shadow:0 5px 12px rgba(80,60,120,.22); font-family:var(--font-hi); font-size:34px; font-weight:800;
  color:#5B2EA0; animation:whPop .5s cubic-bezier(.34,1.56,.64,1) both; }
.ml-pearl:nth-child(odd){ margin-top:14px; }
@media (prefers-reduced-motion:reduce){ .ml-pearl{ animation:none; } }
'''

css += io.open(os.path.join(D, "rope_styles.css"), encoding="utf-8").read()
css += "\n.sc-opt.sc-tap{ cursor:pointer; }\n"

io.open(os.path.join(D, "train_modules.js"), "w", encoding="utf-8").write(js)
io.open(os.path.join(D, "train_styles.css"), "w", encoding="utf-8").write(css)
print("OK  moti look + rope look (NAAM_MEET, WORD_HUNT, ROPE_TAP, ROPE_SORT, landing) + tap-fill patched")
