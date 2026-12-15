
/* ============================================================================================
   «मात्राओं की रेल» — TRAIN MODULE SET                        [local to HI02H11_L02_S03]
   ============================================================================================
   Built to the SME's recommendations recorded verbatim in
   ../HI02H11_L02_S01/_SME_RECOMMENDATIONS.md (16 screens, deck of 2026-09-16).

   Everything here is ADDITIVE: new entries on SlideModules plus one CSS block. No existing
   module, helper or style is modified, so every other lesson on this engine line renders
   byte-identically. This is the kit's documented per-game route (engine_local/), not an edit
   to the shared engine.

   THREE ENGINE FACTS THIS CODE IS BUILT AROUND — change them at your peril:

   1. capture_pages.py injects `*{animation:none!important;transition:none!important}` to settle
      the renderer for review captures. So every element here is authored in its FINAL position
      with the entry motion applied as an added class. Kill the animation and you get the settled
      slide, not an empty one. (Four attempts were lost to this on the landing glow.)
   2. makeDraggable(tile, onDrop) hit-tests `.dd-zone` and calls onDrop(zone, tile). Coaches that
      accept a drop therefore carry `.dd-zone`; coaches that are only tap targets must NOT, or a
      stray drag would highlight them.
   3. A module that drives its own audio MUST set state.ownsAudio = true, or mountSlide's
      autoPlayChain fires the prompt concurrently and truncates the module's own chain.

   THE LADDER IS 3-ATTEMPT HERE, per the SME on all nine test screens, and it now lives in
   exactly ONE place - makeHints(). See its header for what had drifted and for the idle cue,
   which reads scaffold_rules.nudge_timeout_ms (declared by every card, read by nothing until now).
      wrong 1 -> shake + hint1 VO, explicitly NO hand
      wrong 2 -> shake + hint2 VO + hand on the CORRECT target
      3rd try correct -> confetti + glow, and SILENT (no praise for a twice-missed item)
   Implemented inside these modules rather than by changing the shared scaffold, so the blast
   radius stays inside this game. Reads scaffold_rules.max_attempts, default 3.
   ============================================================================================ */
(function(){
  "use strict";

  const A = (slide, key) => (typeof audioFor === "function" ? audioFor(slide, key) : null);
  const maxTries = () => ((CARD.scaffold_rules && CARD.scaffold_rules.max_attempts) || 3);

  /* Turn a bare clip ID into a playable path. `audioFor()` does this for ids that live in
     slide.audio, but several modules carry ids INSIDE slide.data (a MEET_PAIR example's line, a
     MATRA_INTRO pair's name, a MATRA_FILL slot's word) and those never pass through it.

     THIS EXISTS BECAUSE THE BUG SHIPPED. MEET_PAIR called `say(ex.audio_line)` with the raw id
     "vo_meet_pul", so the browser requested `/vo_meet_pul` — 404 — and the child heard SILENCE on
     the line that teaches the word, on all three example screens. It was invisible to every check
     we had: the clip exists on disk, the preloader fetches it correctly by id, the asset sweep
     found it, and say()'s 9s fallback timer meant the chain still advanced and the slide still
     completed. Only the browser's own network log showed the 404.
     Found by reading the network log of the packaged handoff copy. */
  function clip(idOrPath){
    if(!idOrPath) return null;
    if(idOrPath.indexOf("/") >= 0 || idOrPath.indexOf(".") >= 0) return idOrPath;  // already a path
    return "assets/Audio/" + idOrPath + "." + AUDIO_EXT;
  }

  /* SIGNS DRAWN, NOT TYPESET — S05 review (2026-10-08), on every screen showing ◌ः:
     "Correct the second card's symbol to ◌ः. Remove the extra horizontal stroke above the two
     dots", and "Keep the dotted circles neutral grey and the actual signs red". Typeset as
     U+25CC + ः, the lesson font joins the visarga to a stub of headline (the stroke the SME
     saw), and the whole cluster takes ONE colour, so the guide circle went red with the dots.
     For ं and ः the guide circle and the dots are drawn here instead, to the SME's own mockup:
     one solid dot above the circle; two dots, vertically aligned, to its right. Every other
     mark keeps the typeset «◌ा», so S03/S04 render as before. */
  function signHTML(m){
    if(m === "\u0902")
      return '<span class="sg-sign sg-anu" aria-label="◌ं"><span class="sg-ring"></span><i></i></span>';
    if(m === "\u0903")
      return '<span class="sg-sign sg-vis" aria-label="◌ः"><span class="sg-ring"></span><i></i><i></i></span>';
    return null;
  }
  const isSign = m => m === "\u0902" || m === "\u0903";

  /* Speak `src`, run `next` when it ENDS. Per-clip fallback timer so one missing or slow clip
     can never stall a chain — the same belt-and-braces sortSeqReveal uses.
     `src` may be a path OR a bare clip id; clip() normalises it, so no caller can reintroduce
     the 404-on-a-bare-id bug described above. */
  function say(src, next){
    let done = false;
    const go = () => { if(done) return; done = true; if(next) next(); };
    try { play(clip(src) || null, go); } catch(e){ go(); return; }
    setTimeout(go, 9000);
  }
  function sayAll(list, next){
    let i = 0;
    (function step(){ if(i >= list.length){ if(next) next(); return; } say(list[i++], step); })();
  }

  /* ---------------------------------------------------------------- procedural SFX */
  /* The SME asks for a train arrival sound, a soft pop as each matra lands and a sparkle when
     one is highlighted. The engine already synthesises its SFX with _tone() rather than
     shipping audio files, so these are built the same way — no new assets, nothing to 404. */
  const _t = (f, w, d, v) => { if(typeof _tone === "function") _tone(f, w, d, v); };
  const sfxWhistle = ()=> _t([430, 660, 560], "sine", 0.55, 0.075);   // two-tone arrival toot
  const sfxPopSoft = ()=> _t([720], "sine", 0.10, 0.07);
  const sfxSparkle = ()=> _t([1180, 1560], "sine", 0.22, 0.055);

  /* ================================================================ matra highlight */
  /* Colour ONLY the matra inside a rendered word — the SME's most repeated teach-screen note
     («Highlight only the ा matra in the word»), and the one thing the first build could not do
     for this skill.

     WHY THE ENGINE'S OWN METHOD CANNOT DO IT. RIGHT_SPACING_MATRAS + _matraClipCols clip a
     vertical PIXEL COLUMN range out of a duplicate of the word. That works for ा and ी, which
     occupy their own advance width to the right of the consonant. ु and ू are BELOW-BASE marks
     with ZERO advance: they sit under their consonant and share its columns. A column clip
     therefore selects the consonant and whatever follows. Forced on and measured, «पुल» put
     11,342 red pixels on the ल and «फूल» produced a 13-pixel sliver. Both are silently wrong,
     which is worse than no highlight, so the builder hard-fails if either matra is added to
     RIGHT_SPACING_MATRAS.

     WHAT WORKS: clip in TWO dimensions instead of one.
       1. Segment the word into grapheme clusters (Intl.Segmenter, 'hi'), so «पुल» → ["पु","ल"]
          and the mark is never separated from its base.
       2. For each cluster containing the target mark, take that cluster's x-range with a Range
          rect — exact, and it costs nothing that guessing at character widths would save.
       3. Intersect with the band BELOW the baseline (found with a zero-size inline-block strut,
          which sits exactly on it). Nothing else in these words descends, so the intersection
          contains the mark and only the mark.
     For a right-spacing matra the below-baseline band is empty, so mode "right" clips the
     cluster's x-range at FULL height minus the base's advance — measured the same way, by
     rendering the cluster without its mark. Both modes are exercised; भाग 2 (ए/ऐ) will need the
     third, "above", for े/ै, and the hook is here.

     Verified at 150px on पुल, फूल and मुकुट — the last of which correctly reddens BOTH marks.
     The overlay duplicates the whole word and is clipped, so it can never drift out of register
     with the original, at any size or weight. aria-hidden keeps the word read once. */
  const _segmenter = (typeof Intl !== "undefined" && Intl.Segmenter)
    ? new Intl.Segmenter("hi", { granularity: "grapheme" }) : null;

  function clustersOf(word){
    if(_segmenter) return [..._segmenter.segment(word)].map(s => s.segment);
    return [...word];                                   // never hit in Chromium; safe fallback
  }

  /* Measure the advance width of `txt` in the same computed font as `ref`. */
  function _advance(txt, ref){
    const m = document.createElement("span");
    const cs = getComputedStyle(ref);
    m.style.cssText = "position:absolute;visibility:hidden;white-space:pre;left:-9999px;" +
      "font:" + cs.font + ";font-family:" + cs.fontFamily + ";font-size:" + cs.fontSize +
      ";font-weight:" + cs.fontWeight + ";letter-spacing:" + cs.letterSpacing;
    m.textContent = txt;
    document.body.appendChild(m);
    const w = m.getBoundingClientRect().width;
    m.remove();
    return w;
  }

  /* How far `txt` PAINTS above its baseline, in the same computed font as `ref`.
     Canvas reports the real ink box (actualBoundingBoxAscent), which the DOM will not give us.
     The units match the element's own px font size, so this is directly comparable to the
     baseline offset measured with the strut in matraHL(). Used to tell an above-base mark
     (े, ै) from a below-base one (ु, ू) — both have zero advance, so width cannot separate
     them, but the ink rise can. */
  let _inkCv = null;
  function _inkAscent(txt, ref){
    if(!txt) return 0;
    const cs = getComputedStyle(ref);
    _inkCv = _inkCv || document.createElement("canvas").getContext("2d");
    _inkCv.font = cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
    const m = _inkCv.measureText(txt);
    return isFinite(m.actualBoundingBoxAscent) ? m.actualBoundingBoxAscent : 0;
  }

  /* THE MARK'S ACTUAL INK BOX, measured by rendering the cluster twice and diffing.

     The three heuristic modes (right / above / below) each guessed a BAND, and a band is always
     too generous in one axis. Caught in the review capture of सेब: clipping the full cluster
     WIDTH above the headline turned the whole shirorekha red under the hook, so the word read as
     "red bar + navy letters" instead of "navy letters + red mark".

     Rendering `से` and `स` at the same origin and taking the bounding box of the CHANGED pixels
     gives the mark's real extent in both axes — no guessing, no per-matra list, and it degrades
     gracefully: where the mark overlaps the consonant (the ए hook meets the shirorekha) both
     renders are ink, so those pixels do not differ and the box stays tight on the part that is
     actually distinct.

     Returns offsets relative to the drawing origin — x from the cluster's left edge, y from the
     BASELINE (negative = above it) — so the caller can place it against its own measurements. */
  let _mbCv = null, _mbCx = null;
  let _mkCv = null, _mkCx = null;
  /* ------------------------------------------------------------------ the mark's own pixels
     Returns a CANVAS whose opaque pixels are exactly the ink the matra adds to its consonant,
     drawn with the text origin at (ox, oy) — so the caller blits it at (clusterLeft, baseline).

     WHY A MASK AND NOT A BOX. ो is a hook above the consonant AND a bar to its right; ौ is the
     same with two hooks. Any single rectangle containing both parts also contains the consonant
     sitting between them, and the overlay paints every bit of ink inside its clip. Measured on
     this font at 100px: a bounding-box clip reddens 37% of म under ो and 42% under ौ, against
     0% for े and ै. Two boxes would fix ो and break on the next mark that is not two pieces.
     The diff is per-pixel already; using it directly is both exact and matra-agnostic.

     The mask is DILATED by one pixel. The diff's edge pixels are antialiased and partially
     transparent, so an undilated mask leaves a pale fringe of the original navy showing through
     around every red stroke — visible when magnified, which is how the band version's bugs were
     caught in the first place. */
  function _markMask(cluster, base, ref){
    if(!cluster || !base || cluster === base) return null;
    const cs = getComputedStyle(ref);
    const fpx = parseFloat(cs.fontSize) || 0;
    if(!fpx) return null;
    const W = Math.ceil(fpx * 3), H = Math.ceil(fpx * 3);
    if(!_mkCv){ _mkCv = document.createElement("canvas");
      _mkCx = _mkCv.getContext("2d", { willReadFrequently:true }); }
    if(_mkCv.width < W || _mkCv.height < H){ _mkCv.width = W; _mkCv.height = H; }
    const font = cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
    const ox = Math.round(fpx * 0.6), oy = Math.round(fpx * 2.0);
    function alpha(txt){
      _mkCx.clearRect(0, 0, _mkCv.width, _mkCv.height);
      _mkCx.font = font; _mkCx.textBaseline = "alphabetic"; _mkCx.fillStyle = "#000";
      _mkCx.fillText(txt, ox, oy);
      return _mkCx.getImageData(0, 0, W, H).data;
    }
    let A, B;
    try { A = alpha(cluster); B = alpha(base); } catch(e){ return null; }

    const on = new Uint8Array(W * H);
    let any = false;
    for(let i = 0, p = 3; i < W * H; i++, p += 4){
      if(Math.abs(A[p] - B[p]) > 40){ on[i] = 1; any = true; }
    }
    /* THE VISARGA'S HEADLINE STUB. This font draws ः with a short run of shirorekha over it, so
       «छः» minus «छ» includes a bar along the headline — the "extra horizontal stroke" the S05
       review saw in red. The mark is only the two dots, which sit well below the headline: drop
       the base's headline band from the mask. (No other mark is touched.) */
    if(cluster.indexOf("ः") >= 0){
      const cnt = new Uint32Array(H);
      for(let y = 0; y < H; y++){ let c = 0; const r = y * W * 4;
        for(let x = 0; x < W; x++) if(B[r + x * 4 + 3] > 100) c++;
        cnt[y] = c; }
      let yh = 0; for(let y = 1; y < H; y++) if(cnt[y] > cnt[yh]) yh = y;
      let ya = yh, yb = yh; const lim = cnt[yh] * 0.5;
      while(ya > 0 && cnt[ya - 1] > lim) ya--;
      while(yb < H - 1 && cnt[yb + 1] > lim) yb++;
      ya = Math.max(0, ya - Math.ceil(fpx * 0.04)); yb = Math.min(H - 1, yb + Math.ceil(fpx * 0.06));
      any = false;
      for(let y = 0; y < H; y++) for(let x = 0; x < W; x++){
        const i = y * W + x; if(y >= ya && y <= yb) on[i] = 0; else if(on[i]) any = true; }
      if(!any) return null;
    }

    const out = document.createElement("canvas");
    out.width = W; out.height = H;
    const octx = out.getContext("2d");
    const img = octx.createImageData(W, H);
    const d = img.data;
    for(let y = 0; y < H; y++){
      for(let x = 0; x < W; x++){
        const i = y * W + x;
        let hit = on[i];
        if(!hit){                                   // 1px dilation, 4-neighbourhood
          if(x > 0     && on[i - 1]) hit = 1;
          else if(x < W - 1 && on[i + 1]) hit = 1;
          else if(y > 0     && on[i - W]) hit = 1;
          else if(y < H - 1 && on[i + W]) hit = 1;
        }
        if(hit){ const q = i * 4; d[q] = d[q+1] = d[q+2] = 255; d[q+3] = 255; }
      }
    }
    octx.putImageData(img, 0, 0);
    return { canvas: out, ox: ox, oy: oy, w: W, h: H };
  }

  function _markBox(cluster, base, ref){
    if(!cluster || !base || cluster === base) return null;
    const cs = getComputedStyle(ref);
    const fpx = parseFloat(cs.fontSize) || 0;
    if(!fpx) return null;
    const W = Math.ceil(fpx * 3), H = Math.ceil(fpx * 3);
    if(!_mbCv){ _mbCv = document.createElement("canvas"); _mbCx = _mbCv.getContext("2d", { willReadFrequently:true }); }
    if(_mbCv.width < W || _mbCv.height < H){ _mbCv.width = W; _mbCv.height = H; }
    const font = cs.fontWeight + " " + cs.fontSize + " " + cs.fontFamily;
    const ox = Math.round(fpx * 0.6), oy = Math.round(fpx * 2.0);   // origin: pen x, baseline y
    function alpha(txt){
      _mbCx.clearRect(0, 0, _mbCv.width, _mbCv.height);
      _mbCx.font = font; _mbCx.textBaseline = "alphabetic"; _mbCx.fillStyle = "#000";
      _mbCx.fillText(txt, ox, oy);
      return _mbCx.getImageData(0, 0, W, H).data;
    }
    let A, B;
    try { A = alpha(cluster); B = alpha(base); } catch(e){ return null; }   // tainted canvas etc.
    let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
    for(let y = 0; y < H; y++){
      const row = y * W * 4;
      for(let x = 0; x < W; x++){
        const i = row + x * 4 + 3;
        if(Math.abs(A[i] - B[i]) > 40){
          if(x < x0) x0 = x; if(x > x1) x1 = x;
          if(y < y0) y0 = y; if(y > y1) y1 = y;
        }
      }
    }
    if(x1 < 0) return null;
    return { dx0: x0 - ox, dx1: x1 - ox + 1, dy0: y0 - oy, dy1: y1 - oy + 1 };
  }

  /* el: an element whose ONLY child is the word text. Rewrites it as .mh + clipped overlays. */
  function matraHL(el, matra, opts){
    if(!el || !matra) return false;
    const word = (el.dataset.mhWord || el.textContent || "").trim();
    if(!word || word.indexOf(matra) < 0) return false;
    el.dataset.mhWord = word;
    el.textContent = word;                              // reset if we are re-highlighting
    el.classList.add("mh");

    const clusters = clustersOf(word);
    const rect = el.getBoundingClientRect();
    if(!rect.width || !rect.height) return false;       // not laid out yet — caller retries

    /* baseline, via a zero-size inline-block strut: its top edge sits on the baseline */
    const strut = document.createElement("span");
    strut.style.cssText = "display:inline-block;width:0;height:0";
    el.appendChild(strut);
    const baseline = strut.getBoundingClientRect().top - rect.top;
    strut.remove();

    const tn = el.firstChild;
    if(!tn || tn.nodeType !== 3) return false;

    /* ONE mask canvas for the whole word, at device resolution. Every marked cluster stamps its
       own pixels into it, so a word carrying the matra twice needs one overlay, not two. */
    const dpr = Math.min(window.devicePixelRatio || 1, 3);
    let maskCv = null, maskCx = null;
    function maskCanvas(){
      if(maskCv) return maskCv;
      maskCv = document.createElement("canvas");
      maskCv.width  = Math.max(1, Math.round(rect.width  * dpr));
      maskCv.height = Math.max(1, Math.round(rect.height * dpr));
      maskCx = maskCv.getContext("2d");
      maskCx.scale(dpr, dpr);
      return maskCv;
    }

    let off = 0, made = 0;
    const ringAt = [];
    clusters.forEach(cl => {
      if(cl.indexOf(matra) >= 0){
        const r = document.createRange();
        r.setStart(tn, off); r.setEnd(tn, off + cl.length);
        const cb = r.getBoundingClientRect();
        let x0 = cb.left - rect.left, x1 = cb.right - rect.left, y0 = baseline, y1 = rect.height;

        /* WHICH BAND OF THE CLUSTER IS THE MARK? Three answers, and the code MEASURES rather
           than consulting a hard-coded list of matras, so a new matra needs no new branch.

             right-spacing (ा, ी)  — the mark owns its own ADVANCE to the right of the
                                     consonant, so it is the slice beyond the base's width,
                                     at full height.
             above-base   (े, ै)   — zero advance, but the cluster's ink rises ABOVE the
                                     consonant's. The mark is everything above the base's
                                     ink top (which in Devanagari IS the shirorekha).
             below-base   (ु, ू)   — zero advance, no extra rise: the mark hangs under the
                                     baseline and shares the consonant's columns.

           Measured on this font at 100px: े rises 27px and ै rises 31px above their base,
           while advance growth is 0 for both — which is exactly why the engine's own
           column-clip cannot touch them and why ु/ू and े/ै need opposite bands.
           Verified by rendering बेल / बैल / केला / पैसा at 150px: one red stroke for े, two
           for ै, consonant and shirorekha untouched. */
        const base = cl.split(matra).join("");

        /* EXACT PATH: stamp the mark's own pixels into the word-wide mask. */
        const mk = base ? _markMask(cl, base, el) : null;
        if(mk){
          maskCanvas();
          maskCx.drawImage(mk.canvas, x0 - mk.ox, baseline - mk.oy);
          const bb = _markBox(cl, base, el);
          if(bb) ringAt.push({ cx: x0 + (bb.dx0 + bb.dx1) / 2,
                               cy: baseline + (bb.dy0 + bb.dy1) / 2,
                               w: bb.dx1 - bb.dx0, h: bb.dy1 - bb.dy0 });
          made++;
          off += cl.length;
          return;
        }

        const mb = base ? _markBox(cl, base, el) : null;
        if(mb){
          /* exact: the mark's own ink box, 1px of padding so antialiasing is not shaved */
          const clusterLeft = x0;
          x0 = clusterLeft + mb.dx0 - 1;
          x1 = clusterLeft + mb.dx1 + 1;
          y0 = baseline + mb.dy0 - 1;
          y1 = baseline + mb.dy1 + 1;
        } else if(base){
          /* FALLBACK — only if the canvas diff is unavailable (tainted canvas, no 2d context).
             Coarser: a whole band in one axis, which is what shipped first and what turned the
             shirorekha red under an ए hook. */
          const grow = _advance(cl, el) - _advance(base, el);
          if(grow > 3){
            x0 = x0 + (x1 - x0) - grow; y0 = 0;                    // right-spacing
          } else {
            const fpx = parseFloat(getComputedStyle(el).fontSize) || 0;
            const rise = _inkAscent(cl, el) - _inkAscent(base, el);
            if(fpx && rise > fpx * 0.08){
              y0 = 0; y1 = Math.max(0, baseline - _inkAscent(base, el));   // above-base
            }
            /* else: leave y0 = baseline, y1 = rect.height — below-base */
          }
        }

        const ov = document.createElement("span");
        ov.className = "mh-ov" + (opts && opts.glow ? " mh-glow" : "");
        ov.setAttribute("aria-hidden", "true");
        /* THE OVERLAY'S TEXT LIVES IN AN ATTRIBUTE, NOT IN A TEXT NODE, and is painted by
           .mh-ov::before{content:attr(data-w)}. This is not a style preference — the engine's
           centerInkGlyph() measures a glyph with `span.textContent`, which CONCATENATES
           descendants. A plain text-node overlay would make «पुल» measure as «पुलपुल», so the
           engine would compute a double-width ink box and shrink the real word to fit it.
           A pseudo-element is invisible to textContent, so the two systems stop fighting. */
        ov.setAttribute("data-w", word);
        ov.style.clipPath = "polygon(" + x0 + "px " + y0 + "px," + x1 + "px " + y0 + "px," +
                            x1 + "px " + y1 + "px," + x0 + "px " + y1 + "px)";
        el.appendChild(ov);
        made++;
      }
      off += cl.length;
    });
    /* ---------------------------------------------------------------- the marker ring
       अं is a DOT. Measured on this font: the anusvara's ink is 17x16px at a 100px font, against
       105px tall for ो. At the sizes this engine actually renders labels — .tr-cardlbl is 21px,
       .sc-optlbl 24px — that is a red speck **3 to 4 pixels across**. A child cannot see it, and
       seeing it is the entire skill.

       So a small ring is drawn around the mark. Two things about it matter:

       1. IT IS PER LESSON, NOT PER MARK. Ringing only the marks that happen to be small would
          hand the child a shortcut: on a screen asking अं or अः, a ring around one and not the
          other IS the answer, and they would learn the ring instead of the mark. The card turns
          it on for the whole lesson (scaffold_rules.mark_ring) so every mark carries one.
       2. It is an ADDITION to "highlight only the matra strokes in red", which the SME wrote for
          marks you can see unaided. Flagged to them rather than assumed. */
    const wantRing = !!(CARD.scaffold_rules && CARD.scaffold_rules.mark_ring);
    if(maskCv && wantRing && ringAt.length){
      /* An ELLIPSE around the mark's own box, not a circle around its longest side. The visarga
         is two stacked dots — 12x25px on a tap coach — and a circle big enough to clear that is
         wider than the letter it belongs to. Padding is the same on both axes, so a round mark
         still gets a round ring. */
      const fpx = parseFloat(getComputedStyle(el).fontSize) || 0;
      const pad = Math.max(10, fpx * 0.12);
      ringAt.forEach(r => {
        const w = r.w + pad, h = r.h + pad;
        const ring = document.createElement("span");
        ring.className = "mh-ring";
        ring.setAttribute("aria-hidden", "true");
        ring.style.left   = (r.cx - w / 2) + "px";
        ring.style.top    = (r.cy - h / 2) + "px";
        ring.style.width  = w + "px";
        ring.style.height = h + "px";
        el.appendChild(ring);
      });
    }

    /* the single mask overlay, if the exact path produced anything */
    if(maskCv){
      const ov = document.createElement("span");
      ov.className = "mh-ov" + (opts && opts.glow ? " mh-glow" : "");
      ov.setAttribute("aria-hidden", "true");
      ov.setAttribute("data-w", word);
      let url = null;
      try { url = maskCv.toDataURL("image/png"); } catch(e){ url = null; }
      if(url){
        const u = "url(" + url + ")";
        ov.style.webkitMaskImage = u;   ov.style.maskImage = u;
        ov.style.webkitMaskSize  = "100% 100%"; ov.style.maskSize = "100% 100%";
        ov.style.webkitMaskRepeat = "no-repeat"; ov.style.maskRepeat = "no-repeat";
        el.appendChild(ov);
      } else {
        /* toDataURL threw (tainted canvas). Better a coarse mark than none: fall back to the
           mask's bounding box, which is what the box path would have produced anyway. */
        made = 0;
      }
    }

    if(made && opts && opts.pulse) el.classList.add("mh-pulse");
    if(made && typeof sfxSparkle === "function") sfxSparkle();
    return made > 0;
  }

  /* Retry until the element is actually laid out.

     matraHL needs a real getBoundingClientRect, and there are three ways it can be zero at the
     moment a module mounts: the slide is still mid slide-in, the webfont has not resolved so
     the glyph has no metrics yet, or the engine's own centerInkGlyph is mid-measure. A single
     rAF retry was NOT enough — verified on the built page, where a MEET_PAIR word came back
     with zero overlays and no error, which is exactly the silent-failure mode this lesson has
     been bitten by before. So: retry across several frames, then give up quietly.
     Also re-run after document.fonts.ready, because a font swap changes every measurement. */
  function matraHLSoon(el, matra, opts){
    let tries = 0;
    (function attempt(){
      if(!el || !el.isConnected) return;
      if(matraHL(el, matra, opts)) return;
      if(++tries > 10) return;
      (tries < 4 ? requestAnimationFrame : (f)=> setTimeout(f, 60))(attempt);
    })();
    if(document.fonts && document.fonts.ready){
      document.fonts.ready.then(()=>{
        if(el && el.isConnected && !el.querySelector(".mh-ov")) matraHL(el, matra, opts);
      });
    }
    /* A HIDDEN PAGE REPORTS ZERO RECTS. Chromium returns width 0 from getBoundingClientRect
       (and from a Range rect) while document.hidden is true — offsetWidth still reports the
       real box, but matraHL needs the Range rects, which do not survive it. So a lesson that
       mounts in a backgrounded tab would come back with the matra UNCOLOURED and no error,
       and the retry loop above would just burn its ten attempts against zeros.
       Caught on the bench: docHidden true, offsetWidth 80, rect width 0.
       Re-apply once the tab is actually looked at. */
    if(typeof document.hidden === "boolean"){
      const onShow = ()=>{
        if(document.hidden) return;
        document.removeEventListener("visibilitychange", onShow);
        if(el && el.isConnected && !el.querySelector(".mh-ov")) matraHLSoon(el, matra, opts);
      };
      if(document.hidden) document.addEventListener("visibilitychange", onShow);
    }
  }

  /* ---------------------------------------------------------------- the train shell */
  /* One locomotive + N coaches. Pure SVG/CSS: the train is UI chrome, and chrome is never
     generated art (house rule) — it also has to recolour per coach and animate, which a PNG
     cannot. Returns handles so each module can drive the coach states itself. */
  /* «भाषा के मोती» (G3 grammar): CARD.look === "moti" draws the same shell as pearl shells. */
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
    wrap.className = "tr-wrap" + (MOTI() ? " look-moti" : "");
    const rail = document.createElement("div");
    rail.className = "tr-rail";

    const loco = document.createElement("div");
    loco.className = "tr-loco";
    loco.innerHTML =
      '<svg viewBox="0 0 190 130" width="190" height="130" aria-hidden="true">' +
      '<rect x="8" y="46" width="104" height="52" rx="12" fill="#E8453C" stroke="#7A1F1A" stroke-width="5"/>' +
      '<rect x="104" y="20" width="62" height="78" rx="12" fill="#E8453C" stroke="#7A1F1A" stroke-width="5"/>' +
      '<rect x="116" y="34" width="38" height="30" rx="7" fill="#BFE3FF" stroke="#7A1F1A" stroke-width="5"/>' +
      '<rect x="20" y="26" width="26" height="26" rx="5" fill="#F7C948" stroke="#7A1F1A" stroke-width="5"/>' +
      '<rect x="2" y="92" width="176" height="12" rx="6" fill="#7A1F1A"/>' +
      '<circle cx="36" cy="110" r="17" fill="#3B3B4F" stroke="#1C1C2A" stroke-width="5"/>' +
      '<circle cx="36" cy="110" r="6" fill="#F7C948"/>' +
      '<circle cx="100" cy="110" r="17" fill="#3B3B4F" stroke="#1C1C2A" stroke-width="5"/>' +
      '<circle cx="100" cy="110" r="6" fill="#F7C948"/>' +
      '<circle cx="150" cy="110" r="14" fill="#3B3B4F" stroke="#1C1C2A" stroke-width="5"/>' +
      '</svg>' +
      '<span class="tr-steam" aria-hidden="true"><i></i><i></i><i></i></span>';
    if(!MOTI()) rail.appendChild(loco);

    const coaches = [];
    const PALETTE = ["c-rose", "c-green", "c-amber", "c-violet"];
    for(let i = 0; i < n; i++){
      const c = document.createElement("div");
      c.className = "tr-coach " + PALETTE[i % PALETTE.length];
      c.dataset.idx = String(i);
      const lbl = document.createElement("div");
      lbl.className = "tr-label";
      lbl.innerHTML = (opts.labels && opts.labels[i] != null) ? opts.labels[i] : "";
      const body = document.createElement("div");
      body.className = "tr-body" + (opts.dropZone ? " dd-zone" : "");
      if(opts.dropZone) body.dataset.idx = String(i);
      if(opts.bodies && opts.bodies[i] != null) body.innerHTML = opts.bodies[i];
      const car = document.createElement("div");
      car.className = "tr-car";
      car.appendChild(body);
      c.appendChild(lbl); c.appendChild(car);
      rail.appendChild(c);
      coaches.push({ el: c, body: body, label: lbl });
    }

    const track = document.createElement("div");
    track.className = "tr-track";
    wrap.appendChild(rail); wrap.appendChild(track);
    host.appendChild(wrap);

    /* ENTRY. The settled state is the DEFAULT (see engine fact 1); this class animates it in
       from the right. With animation disabled the train is simply already there.
       SME: "Add a soft train arrival / whistle SFX when the train enters." */
    requestAnimationFrame(()=>{ wrap.classList.add("tr-enter");
      if(MOTI()){ if(typeof sfxPopSoft === "function") sfxPopSoft(); } else sfxWhistle(); });

    return {
      wrap, loco, coaches,
      /* soft pulse + the guiding hand, used only at the 2nd wrong attempt */
      /* [28f] THE GUIDING HAND IS PHASE-GATED and the engine enforces it in ONE place:
         guided -> hand only after 2 failed attempts; practice/independent/mastery -> NO HAND,
         "regardless of whatever name we save it by". The engine's own note is explicit that a
         new mechanic must call handOnAnswer(), not pointNudgeAt() — ~25 direct callers bypassed
         the gate once already and a hand turned up in round 3.
         The coach GLOW is ours and is not phase-gated: it marks the answer in every phase, so a
         practice slide still escalates visually without breaking the ruling.
         NOTE this narrows the SME's "show hand nudge on the correct answer", which they asked
         for on every test screen — on practice screens the hand is withheld by the older ruling.
         Flagged for them rather than silently overridden. */
      nudge(i, slide){ const c = coaches[i]; if(!c) return;
        c.el.classList.add("is-nudge");
        revealHand(c.el, slide);
      },
      shake(i){ const c = coaches[i]; if(!c) return;
        c.el.classList.remove("is-shake"); void c.el.offsetWidth; c.el.classList.add("is-shake");
        setTimeout(()=> c.el.classList.remove("is-shake"), 520);
      },
      correct(i){ const c = coaches[i]; if(!c) return;
        c.el.classList.add("is-correct");
        if(typeof confettiCannon === "function") confettiCannon();
      },
      lock(i){ const c = coaches[i]; if(c) c.el.classList.add("is-locked"); },
      /* SME, on every sort screen: "all coaches glow, train gives a small whistle/steam
         animation, Next button becomes active". The steam puffs are CSS on .tr-done. */
      finish(){ coaches.forEach(c => c.el.classList.add("is-correct"));
        wrap.classList.add("tr-done");
        if(MOTI()){ if(typeof sfxSparkle === "function") sfxSparkle(); } else sfxWhistle(); }
    };
  }

  /* ==========================================================================================
     THE HINT ENGINE — one implementation, used by every test module in this lesson.

     The SME's ladder used to be hand-copied into five more modules and had drifted in all five:
       * `hint_shown` fired only from TRAIN_TAP. It is in signals_expected, so the dashboard
         reported zero hints on 8 of the 11 test screens — the help was given, never recorded.
       * state.scaffoldLevel was never raised outside TRAIN_TAP.
       * MATRA_FILL forgot Swiftee's `tryagain` face, so the child got audio but no character.
       * NOTHING anywhere read scaffold_rules.nudge_timeout_ms. The card declares 6s/8s and no
         code had ever looked at it: a child who simply sat still got nothing, for ever, on all
         eleven test screens. That is the real gap this block closes.

     THE LADDER (SME, every test screen):
       miss 1   -> shake + hint1 VO, explicitly NO hand
       miss 2   -> shake + hint2 VO, then the nudge on the CORRECT target
       miss 3+  -> hint2 and the nudge again; `hint_shown` is emitted ONCE, not per miss, or the
                   mastery signal ends up counting keystrokes instead of children
       solved on the last allowed attempt -> celebrate visually, SILENT (see finishSlide)

     ESCALATION IS PER SCREEN, NOT PER CARD. On sort/fill/build the counter used to be per card,
     so a child who missed card A once and card B once heard hint1 twice and never reached
     hint2 — never earning the help that [28f] says two failures have paid for. Level is now
     max(this card's misses, 2 once the SCREEN has seen 2), so the second miss anywhere escalates.

     THE IDLE HINT IS ONE EVENT, AND IT SITS BEHIND THE ENGINE'S OWN.
     The engine already replays the PROMPT after 7s of silence, exactly once per slide, on every
     test phase ([27b]/[27d]/[27f]) — a first cut of this block replayed the prompt too, at 6s,
     which simply talked over it. So this fires only AFTER the engine's one reminder has been
     spent, and it says something NEW: hint1, the thing a child who has already heard the
     question again still does not have. One event, then silence — [27f] is explicit that a
     reminder on a loop is nagging ("an unattended tab heard the prompt again every 7s forever").

     It never points at the answer. It is un-earned help — a timer, not two failed attempts — and
     [28i] bans the un-earned hand outside tutorial for exactly that reason. It pulses the whole
     tray, which says "your turn", not "this one".

     Its knob is scaffold_rules.idle_hint_ms, NOT nudge_timeout_ms. nudge_timeout_ms is the
     engine's HAND timer, and [28i] makes the engine refuse it outside tutorial, so the
     guided:6000/practice:8000 this card declares has never done anything and still does not.
     ========================================================================================== */
  let lastPointer = 0;
  document.addEventListener("pointerdown", ()=>{ lastPointer = Date.now(); }, true);

  /* which of the lesson's matras a cluster carries — used to mark a dragged अक्षर at Hint 2 */
  const ALL_MATRAS = "ािीुूृेैोौ";
  function matraIn(txt){
    for(const ch of (txt || "")) if(ALL_MATRAS.indexOf(ch) >= 0) return ch;
    return null;
  }

  /* ------------------------------------------------------------------ the Hint-3 hand
     ONE place decides whether the guiding hand appears, and it asks the SLIDE, not the phase.

     The SME's S03 review (2026-09-30) moved the «अब आपकी बारी!» gate to AFTER the last sentence
     screen, which makes word-build, the picture sort and all three sentences GUIDED. The engine's
     [28f] rule allows the hand in guided — but those five screens' own notes still say, in as
     many words: "Practice-Round Hand Nudge: Confirm with Ankita whether Hint 3 should include a
     hand drag nudge. Pending confirmation, use glow and lock without a hand."

     So the phase can no longer answer the question on its own. A slide carrying
     `data.hint3_hand: false` gets the glow and the lock and NO hand, in any phase; every other
     slide falls through to handOnAnswer(), which still enforces [28f] (never a hand in round 3).
     When Ankita rules, the change is one boolean per slide in the builder — no engine edit. */
  function revealHand(el, slide){
    if(!el || !slide) return;
    if(slide.data && slide.data.hint3_hand === false) return;
    if(typeof handOnAnswer === "function") handOnAnswer(el, slide);
  }

  /* "Disable all answer taps and drags while ANY VO is playing" — the SME's Developer Notes say
     ANY, and the per-item praise is a VO like any other. A child who drags the next card while
     «शाबाश! शेर शब्द में ए की मात्रा है» is still playing would talk over their own feedback. */
  function sayLocked(host, src, cb){
    if(!src){ if(cb) cb(); return; }
    lockInput(host, true);
    let done = false;
    const release = ()=>{ if(done) return; done = true; lockInput(host, false); if(cb) cb(); };
    say(src, release);
    setTimeout(release, 12000);                 // a clip that never ends must not freeze the tray
  }

  function pulseIdle(el){
    if(!el) return;
    el.classList.remove("tr-idlecue"); void el.offsetWidth; el.classList.add("tr-idlecue");
    setTimeout(()=> el.classList.remove("tr-idlecue"), 2000);
  }

  /* ------------------------------------------------------------------ input lock during VO
     "Disable all answer taps and drags while any VO is playing" appears in the Developer Notes
     of EVERY screen in the SME's review. Taps already check isPlaying; drags do not, because
     makeDraggable is shared engine code and gating it there would change every other lesson.
     state.revealing is the flag makeDraggable already refuses a grab on, so the lock rides on
     that plus pointer-events, and is always released in a finally-style callback — a lock left
     on is a dead screen, which is worse than the double-tap it prevents. */
  function lockInput(host, on){
    if(!host) return;
    host.classList.toggle("hint-locked", !!on);
    state.revealing = !!on;
  }

  /* ==========================================================================================
     THE HINT ENGINE — three rungs, one implementation, every test module.

     The SME's page-by-page review replaced the two-rung ladder with three:

       Hint 1  1st wrong  shake the chosen item and return it. NOTHING else — no matra
                          highlight, no glow, no hand. VO re-asks the question.
       Hint 2  2nd wrong  shake and return, then COMPARE. What is compared differs per screen
                          and the difference is deliberate, so it is a hook:
                            TRAIN_TAP  read all options L->R, highlight each one's matra, and
                                       LEAVE the highlights up so the child can compare.
                            SORT/BUILD read only the wrongly dropped item, highlight its matra.
                            SENTENCE   read the whole sentence with each option previewed in the
                                       blank, and highlight the matching detail in the scene.
                          Still no glow on the answer, still no hand.
       Hint 3  3rd wrong  REVEAL: glow the correct answer, lock the distractors, say what the
                          answer is — and then WAIT. The child still performs the action.
                          Nothing is ever placed or advanced automatically.

     After a Hint-3 completion the item celebrates in SILENCE: Hint 3 already said it. Note this
     is not the old `silent_on_late_correct`, which keyed on the attempt COUNT — this keys on
     whether the reveal was given, which is the thing the SME actually described.

     `hint_shown` is emitted once per RUNG reached, never per miss, or the mastery signal counts
     keystrokes instead of children.

     COUNTER SCOPE IS PER SCREEN, not universal — the notes are explicit and they differ:
       TRAIN_TAP, SENTENCE_COMPLETE  one counter for the screen. "Switching from पैर to बैल must
                                     not reset the counter."
       TRAIN_SORT                    one per card; a new card starts at zero; unfinished cards
                                     keep their counters when the child switches.
       WORD_BUILD                    one per correct अक्षर, plus one per BLANK for distractor
                                     drops, which must survive swapping one distractor for
                                     another.
     The module passes `scope(key)` to say which. A name-only tap, and a release outside any
     drop zone, are not attempts anywhere.
     ========================================================================================== */
  function makeHints(slide, hooks){
    hooks = hooks || {};
    const misses = new Map();
    let seen = 0, idleStep = 0, idleTimer = null, spentAt = 0;
    const announced = {};                       // one hint_shown per rung, not per miss
    /* A timer armed on this slide must not fire on the next one. mountSlide has no teardown
       hook to hang this on, so every tick re-checks that we are still the slide on screen. */
    const myIdx = (state && typeof state.idx === "number") ? state.idx : null;
    const stale = ()=> state.locked ||
                       (myIdx !== null && state.idx !== myIdx) ||
                       (hooks.host && !hooks.host.isConnected);

    const scope = (key)=> (hooks.scope ? hooks.scope(key) : "_");
    const at = (key)=> misses.get(scope(key)) || 0;
    /* Hint 3 has been given for this item — the caller celebrates it without a praise clip. */
    const revealed = (key)=> at(key) >= 3;

    /* Wrap a rung so the screen is inert while it speaks and live again the instant it stops,
       whatever happens in between. */
    function rung(fn){
      lockInput(hooks.host, true);
      let done = false;
      const release = ()=>{ if(done) return; done = true; lockInput(hooks.host, false); arm(); };
      try { fn(release); } catch(e){ release(); throw e; }
      setTimeout(release, 20000);              // a clip that never ends must not freeze the screen
    }

    function wrong(key, target){
      const k = scope(key);
      const n = (misses.get(k) || 0) + 1;
      misses.set(k, n); seen++;
      state.attempts = seen;
      stopIdle();
      if(typeof sfxWrongSoft === "function") sfxWrongSoft();
      if(typeof setSwMood === "function") setSwMood("tryagain");
      if(hooks.shake) hooks.shake(key, target);
      SwiftPAL.emit("answer_wrong",
        { slide_id: slide.id, phase: slide.phase, attempts: seen, item: String(k), item_misses: n });

      const rungNo = Math.min(n, 3);
      if(rungNo >= 2){
        state.scaffoldLevel = rungNo; state.hintUsed = true;
        if(!announced[rungNo]){ announced[rungNo] = true;
          SwiftPAL.emit("hint_shown",
            { slide_id: slide.id, phase: slide.phase, level: rungNo, item: String(k) }); }
      }

      if(rungNo === 1){
        /* "Do not highlight any word or matra. Do not show a hand nudge." */
        /* THE PICTURE ROUND puts the picture's NAME inside the rung: «फिर से सुनिए।» — "Play the
           current picture's name, then:" — «चित्र को सही मात्रा वाले डिब्बे में डालिए।». The S03
           build played the two lines as one clip with no name between them. `hint1Name(key)`
           supplies the item's name clip; `hint1_tail` is the line after it. Still played HERE,
           so the ladder is not forked into a module. */
        const nm = hooks.hint1Name ? hooks.hint1Name(key) : null;
        if(nm && A(slide, "hint1_tail"))
          rung(done => sayAll([A(slide, "hint1"), nm, A(slide, "hint1_tail")], done));
        else
          rung(done => say(A(slide, "hint1") || A(slide, "try_again"), done));
      } else if(rungNo === 2){
        rung(done => {
          if(hooks.hint2) hooks.hint2(key, target, done);
          else say(A(slide, "hint2") || A(slide, "hint"), done);
        });
      } else {
        /* "Wait for the child. Do not select the answer or advance automatically." */
        rung(done => {
          if(hooks.reveal) hooks.reveal(key, target, done);
          else say(A(slide, "hint3") || A(slide, "hint2"), done);
        });
      }
      return n;
    }

    /* Has the engine's own 7s prompt replay been spent? `_idleVoFired` is a plain `let` in the
       monolith's top-level scope, which this injected IIFE can read — but only if the injector
       put us in the same <script>, so the read is guarded. Unknown reads as "spent", which makes
       this cue LATER rather than earlier: the failure mode is silence, not two voices at once. */
    function engineReminderSpent(){
      try { return !!_idleVoFired; } catch(e){ return true; }
    }
    const idleMs = ()=> (CARD.scaffold_rules && CARD.scaffold_rules.idle_hint_ms) || 9000;
    function stopIdle(){ clearTimeout(idleTimer); idleTimer = null; }
    function arm(){
      stopIdle();
      const ms = idleMs();
      if(!ms || idleStep >= 1 || stale()) return;      // ONE idle hint per slide, ever
      idleTimer = setTimeout(()=>{
        if(stale()) return;
        /* Hold, do not fire, while anything is speaking, while a rung is running, before the
           engine has had its turn, or while the child is actually touching the screen — a drag
           does not go through touch(), so the pointer clock is what keeps this off a busy child. */
        if(isPlaying || state.revealing || state.demoRunning){ arm(); return; }
        /* the clock starts when the ENGINE's reminder is spent, not at mount, or the two land
           back to back and the child hears the question and a hint in one breath */
        if(!engineReminderSpent()){ arm(); return; }
        if(!spentAt) spentAt = Date.now();
        if((Date.now() - spentAt) < ms || (Date.now() - lastPointer) < ms){ arm(); return; }
        idleStep++;
        if(hooks.idle) hooks.idle();
        SwiftPAL.emit("idle_cue", { slide_id: slide.id, phase: slide.phase, step: idleStep });
        say(A(slide, "hint1") || A(slide, "hint"), ()=>{});
      }, Math.min(ms, 1500));                           // re-check often; fire on the real clock
    }

    return { wrong, revealed, at, arm, touch: arm, stop: stopIdle,
             lock: (on)=> lockInput(hooks.host, on),
             total: ()=> seen };
  }

  /* Play a list of clips in order, each gated on the previous ENDING, running `before` for each.
     Hint 2 is a read-through on every screen, and a fixed timer between lines truncates them —
     the trap [32b nocut] recorded when fixed 1400ms advances cut 27-35% off every reveal line. */
  function sequence(items, before, done){
    let i = 0;
    /* The "speaking now" lift is cleared when the NEXT item starts, never on a timer: a fixed
       timer cannot know a clip's length, so with real audio it goes dark mid-sentence while the
       voice is still reading that option. Cleared once more at the end. */
    const unlit = ()=> document.querySelectorAll(".is-reading")
                               .forEach(n => n.classList.remove("is-reading"));
    (function step(){
      unlit();
      if(i >= items.length){ if(done) done(); return; }
      const it = items[i++];
      if(before) before(it);
      say(it.clip, ()=> setTimeout(step, 220));
    })();
  }

  /* Finish a test slide. `silent` = solved on the final attempt -> celebrate visually only,
     which is the SME's "Correct Answer on 3rd Attempt … No VO." */
  function finishSlide(slide, train, silent, signal){
    state.locked = true;
    if(typeof stopNudge === "function") stopNudge();
    if(typeof sfxCorrect === "function") sfxCorrect();
    if(typeof setSwMood === "function") setSwMood("celebrate");
    train.finish();
    SwiftPAL.emit(signal || "train_first_try", {
      slide_id: slide.id, phase: slide.phase, value: true,
      first_try: state.attempts === 0, attempts: state.attempts + 1,
      latency_ms: Date.now() - state.slideStart
    });
    const unlock = ()=>{ setNavActive(true); $("navBtn").onclick = ()=> completeSlide(state.attempts === 0); };
    if(silent) setTimeout(unlock, 900); else say(A(slide, "correct"), unlock);
  }

  /* ================================================================ 1 · TRAIN_TAP */
  /* Tap the coach whose word carries the target matra.
     data: { coaches:[{word, correct?}], target } */
  SlideModules.TRAIN_TAP = {
    mount(host, slide){
      const d = slide.data;
      const correctIdx = d.coaches.findIndex(c => c.correct);
      const train = buildTrain(host, {
        coaches: d.coaches.length,
        labels: d.coaches.map(()=> ""),
        bodies: d.coaches.map(c => '<span class="tr-word ink-glyph">' + c.word + "</span>"),
        dropZone: false
      });
      state.ownsAudio = true;
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      setNavActive(false);
      const wordOf = (i)=> train.coaches[i].body.querySelector(".tr-word");

      const hints = makeHints(slide, {
        host:  host,
        /* SME: "Count wrong taps across BOTH incorrect options. Switching from पैर to बैल must
           not reset the counter." One counter for the screen. */
        scope: ()=> "_",
        shake: (k, i)=> { if(i != null) train.shake(i); },

        /* HINT 2 — "Read all three words, one by one, from left to right... Retain the matra
           highlights in all three words so the child can compare." The comparison IS the hint
           on this screen, which is why nothing glows and no hand appears. */
        hint2: (k, t, done)=> {
          sequence(d.coaches.map((c, i) => ({ clip: clip(c.audio), i: i })),
            (it)=>{
              const w = wordOf(it.i);
              const m = d.coaches[it.i].matra;
              if(w && m) matraHLSoon(w, m, {});          // stays up — deliberately not cleared
              train.coaches[it.i].el.classList.add("is-reading");
            },
            ()=> say(A(slide, "hint2"), done));
        },

        /* HINT 3 — "Give the सेब coach a soft glow. Lock पैर and बैल. After the VO finishes,
           allow only सेब to be selected. Wait for the child to tap it. Do not select the answer
           or advance automatically." */
        reveal: (k, t, done)=> {
          train.coaches.forEach((c, i) => { if(i !== correctIdx) train.lock(i); });
          const w = wordOf(correctIdx);
          if(w && (d.coaches[correctIdx].matra || MOTI())) hlWord(w, d.coaches[correctIdx].matra, {});
          train.nudge(correctIdx, slide);   // glow always; the HAND is phase-gated by [28f]
          say(A(slide, "hint3") || A(slide, "hint2"), done);
        },
        idle: ()=> pulseIdle(train.wrap)
      });

      train.coaches.forEach((c, i) => {
        c.el.classList.add("is-tappable");
        c.el.onclick = ()=>{
          /* state.revealing is the input lock a rung holds while it speaks */
          if(state.locked || isPlaying || state.revealing) return;
          if(i !== correctIdx && hints.revealed()){ train.shake(i); return; }   // locked by Hint 3
          hints.touch();
          if(typeof sfxTap === "function") sfxTap();
          if(i === correctIdx){
            /* "No additional VO is needed because Hint 3 has already explained the answer." */
            const silent = hints.revealed();
            train.correct(i);
            const w = wordOf(i);
            const m = d.coaches[i].matra;
            if(w && (m || MOTI())) hlWord(w, m, { glow:true, pulse:true });
            finishSlide(slide, train, silent, "train_tap_first_try");
          } else {
            hints.wrong("_", i);
          }
        };
      });
      /* instruction is VOICE only — the SME asks for no on-screen text on every test screen */
      say(A(slide, "prompt"), ()=> hints.arm());
    }
  };

  /* ================================================================ 2 · TRAIN_SORT */
  /* Drag cards into coaches. Three shapes, all one module:
       kind "word"    — coaches labelled by matra, cards are words (+picture)
       kind "matra"   — coaches labelled by WORD, cards are matras      (the reverse round)
       kind "picture" — coaches labelled by matra, cards are PICTURES ONLY, word still spoken
     data: { kind, bins:[{label, key}], cards:[{bin, word, img, emoji, audio}] } */
  SlideModules.TRAIN_SORT = {
    mount(host, slide){
      const d = slide.data;
      const train = buildTrain(host, {
        coaches: d.bins.length,
        labels: d.bins.map(b => b.label),
        bodies: d.bins.map(()=> ""),
        dropZone: true
      });
      const tray = document.createElement("div");
      tray.className = "tr-tray";
      /* The SME fixes the order when it matters — "Use these four picture options in this order:
         शेर, पेड़, गैस, पैर" — and a random shuffle would silently overrule them and make every
         review screenshot different from the one they signed off. `shuffle:false` keeps the
         authored order; anything else shuffles, as every earlier card expects. */
      const cards = d.shuffle === false ? d.cards.slice()
                                        : d.cards.slice().sort(()=> Math.random() - 0.5);
      cards.forEach(c => {
        const t = document.createElement("div");
        t.className = "tr-card k-" + d.kind;
        t.dataset.bin = c.bin;
        t.dataset.word = c.word || "";
        /* THIS CARD's praise line — "Correct Response VO — Play Only the Matching Line" */
        if(c.correct) t.dataset.correct = c.correct;
        if(c.audio) t.dataset.audio = c.audio;
        /* THIS CARD's reveal line. The SME writes "Play Only the Matching Line" on every
           multi-item screen — a screen-wide Hint 3 would name the wrong word to a child who is
           holding a different card, which is worse than saying nothing. */
        if(c.reveal) t.dataset.reveal = c.reveal;
        if(d.kind === "matra"){
          const sm = String(c.word || "").replace("◌", "");
          t.innerHTML = signHTML(sm) ? '<span class="tr-matra">' + signHTML(sm) + "</span>"
                                     : '<span class="tr-matra ink-glyph">' + c.word + "</span>";
        } else if(d.kind === "picture"){
          /* SME: pictures only, the word must NEVER be shown — but it must still be SPOKEN,
             which is what keeps this a listening task rather than picture matching. */
          t.innerHTML = imgOrEmoji(c.img, c.emoji, "tr-pic", "tr-emoji");
        } else {
          t.innerHTML = imgOrEmoji(c.img, c.emoji, "tr-pic", "tr-emoji") +
                        '<span class="tr-cardlbl">' + c.word + "</span>";
        }
        tray.appendChild(t);
      });
      host.appendChild(tray);

      state.ownsAudio = true;
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      setNavActive(false);

      let placed = 0;
      const need = cards.length;
      const binIdx = k => d.bins.findIndex(b => b.key === k);
      const lbl = (tile)=> tile.querySelector(".tr-cardlbl");
      let revealFor = null;              // the card Hint 3 is currently guiding, if any

      const hints = makeHints(slide, {
        host:  host,
        /* SME: "Maintain a SEPARATE wrong-attempt counter for each card. Each new card starts at
           zero. If the child switches cards, preserve each unfinished card's counter." */
        scope: (tile)=> tile,
        shake: (k, t)=> train.shake(t.shake),
        /* Hint 1 on the picture round names the picture (see makeHints) */
        hint1Name: (k)=> d.kind === "picture" ? clip(k.dataset.audio) : null,

        /* HINT 2 — "Read ONLY the wrongly dropped word" and mark its matra. Not the whole tray:
           on a sort screen the child already knows which card they are holding. */
        hint2: (k, t, done)=> {
          /* THE MATRA ROUND: "Do not announce the matra's name." Naming it IS the answer on a
             screen whose only content is the mark — so this rung is the shape cue alone. */
          if(d.kind === "matra"){
            k.classList.add("is-reading");
            say(A(slide, "hint2"), ()=>{ k.classList.remove("is-reading"); done(); });
            return;
          }
          let L = lbl(k);
          /* THE PICTURE ROUND: "During Hint 2, temporarily show the wrongly dropped picture's name
             and highlight its matra." The name stays until this card is placed correctly — the
             SME: "Remove temporary word support when its picture is correctly placed." It is the
             ONLY place a word appears on the pictures-only screen, and only for the card the
             child has already missed twice. */
          if(!L && d.kind === "picture" && k.dataset.word){
            L = document.createElement("span");
            L.className = "tr-cardlbl tr-templbl ink-glyph";
            L.textContent = k.dataset.word;
            k.appendChild(L);
          }
          if(L) hlWord(L, k.dataset.bin, {});
          else k.classList.add("is-reading");
          say(clip(k.dataset.audio), ()=> say(A(slide, "hint2"), done));
        },

        /* HINT 3 — glow the card and its coach, lock the wrong coach FOR THIS CARD, freeze the
           other unfinished cards, and wait. "Do not place the card automatically." */
        reveal: (k, t, done)=> {
          revealFor = k;
          [...tray.children].forEach(x => x.classList.toggle("is-frozen", x !== k && !x.classList.contains("snapped")));
          k.classList.add("is-nudge");
          train.nudge(t.nudge, slide);
          say(clip(k.dataset.reveal) || A(slide, "hint3") || A(slide, "hint2"), done);
        },
        idle:  ()=> pulseIdle(tray)
      });

      [...tray.children].forEach(tile => {
        tile.onclick = ()=>{ hints.touch(); if(d.kind === "matra") return;
          if(tile.dataset.audio && !isPlaying && !state.revealing)
          say(clip(tile.dataset.audio), ()=>{}); };
        makeDraggable(tile, (zone)=>{
          const body = zone.closest(".tr-body"); if(!body) return;
          const ci = parseInt(body.dataset.idx, 10);
          if(d.bins[ci].key === tile.dataset.bin){
            tile.classList.add("snapped");
            body.appendChild(tile);
            /* On the WORD round the card still shows its word once it is in the coach, so mark
               the matra the child just sorted on. Not on the picture round — the SME is
               explicit there that "the word should not be displayed at any point". */
            if(d.kind === "word"){
              const lbl = tile.querySelector(".tr-cardlbl");
              if(lbl) hlWord(lbl, tile.dataset.bin, { glow:true });
            }
            placed++;
            train.correct(ci);
            if(typeof sfxTap === "function") sfxTap();
            SwiftPAL.emit("matra_sort_item", { slide_id: slide.id, bin: tile.dataset.bin });
            const wasRevealed = hints.revealed(tile);
            if(revealFor === tile){ revealFor = null;
              [...tray.children].forEach(x => x.classList.remove("is-frozen")); }
            const tmp = tile.querySelector(".tr-templbl");
            if(tmp) tmp.remove();                 // the picture round's temporary name, now done
            /* Per-card praise, then — if that was the last card — the finish, which is SILENT:
               "Completion: No extra completion VO is required." And nothing at all after a
               reveal: "No additional VO is needed because Hint 3 has already explained it."
               A card with no praise clip (older cards) falls back to speaking its name. */
            const line = wasRevealed ? null
                       : clip(tile.dataset.correct) || clip(tile.dataset.audio);
            sayLocked(host, line, ()=>{
              if(placed >= need)
                finishSlide(slide, train, !A(slide, "correct"), "matra_sort_first_try");
            });
          } else {
            tile.style.transform = "";
            /* once Hint 3 has named this card's coach, the wrong coach simply refuses it */
            if(revealFor === tile){ train.shake(ci); return; }
            hints.wrong(tile, { shake: ci, nudge: binIdx(tile.dataset.bin) });
          }
        });
      });

      /* prompt first, then each card speaks itself, then the tray unlocks — the same
         listen-before-you-act contract sortSeqReveal gives the stock sort. */
      state.revealing = true;
      [...tray.children].forEach(t => t.classList.add("tr-seq-hidden"));
      say(A(slide, "prompt"), ()=>{
        const tiles = [...tray.children];
        let i = 0;
        (function step(){
          if(i >= tiles.length){ state.revealing = false; hints.arm(); return; }
          const t = tiles[i++]; t.classList.remove("tr-seq-hidden");
          if(d.kind === "matra"){ sfxPopSoft(); setTimeout(step, 420); return; }   // shown, not named
          say(clip(t.dataset.audio),
              ()=> setTimeout(step, 160));
        })();
      });
      setTimeout(()=>{ state.revealing = false;
        [...tray.children].forEach(t => t.classList.remove("tr-seq-hidden"));
        hints.arm(); }, 16000);
    }
  };

  /* ================================================================ 3 · MATRA_FILL */
  /* A word with a BLANK where its matra belongs; drag the right matra in.
     data: { slots:[{word, pre, post, matra, img, emoji, audio}], options:[matra,…] }
     `pre`/`post` are authored as the DRAWN halves of the word, so a reordering matra (ि) can
     never be inserted at the wrong visual position. For उ/ऊ they are simply the two halves. */
  SlideModules.MATRA_FILL = {
    mount(host, slide){
      const d = slide.data;
      const train = buildTrain(host, {
        coaches: d.slots.length,
        labels: d.slots.map(s => imgOrEmoji(s.img, s.emoji, "tr-slotpic", "tr-emoji")),
        bodies: d.slots.map((s, i) =>
          '<span class="tr-fill" data-i="' + i + '">' +
            '<span class="ink-glyph">' + s.pre + "</span>" +
            '<span class="tr-blank dd-zone" data-idx="' + i + '"></span>' +
            '<span class="ink-glyph">' + s.post + "</span>" +
          "</span>"),
        dropZone: false
      });
      const tray = document.createElement("div");
      tray.className = "tr-tray";
      d.options.forEach(m => {
        const t = document.createElement("div");
        t.className = "tr-card k-matra";
        t.dataset.matra = m;
        t.innerHTML = signHTML(m) ? '<span class="tr-matra">' + signHTML(m) + "</span>"
                                  : '<span class="tr-matra ink-glyph">◌' + m + "</span>";
        tray.appendChild(t);
      });
      host.appendChild(tray);

      state.ownsAudio = true;
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      setNavActive(false);
      let filled = 0;
      const hints = makeHints(slide, {
        host:  host,
        scope: (t)=> t,
        shake: (k, t)=> train.shake(t.shake),
        reveal: (k, t, done)=> { train.nudge(t.nudge, slide);
          say(A(slide, "hint3") || A(slide, "hint2"), done); },
        idle:  ()=> pulseIdle(tray)
      });

      [...tray.children].forEach(tile => {
        makeDraggable(tile, (zone)=>{
          const blank = zone.closest(".tr-blank"); if(!blank) return;
          if(blank.classList.contains("filled")) return;
          const i = parseInt(blank.dataset.idx, 10);
          const slot = d.slots[i];
          if(tile.dataset.matra === slot.matra){
            blank.classList.add("filled");
            blank.innerHTML = '<span class="ink-glyph tr-inmatra">' + slot.matra + "</span>";
            /* the completed word replaces the split form, so the child reads it whole */
            const holder = blank.closest(".tr-fill");
            setTimeout(()=>{
              holder.innerHTML = '<span class="ink-glyph tr-doneword">' + slot.word + "</span>";
              /* the completed word keeps the matra marked, so the child sees WHICH mark they
                 just supplied rather than only that the word is now whole */
              matraHLSoon(holder.querySelector(".tr-doneword"), slot.matra, { glow:true });
            }, 450);
            tile.style.transform = "";
            filled++;
            train.correct(i);
            if(typeof sfxCorrect === "function") sfxCorrect();
            SwiftPAL.emit("matra_fill_item", { slide_id: slide.id, word: slot.word });
            if(filled >= d.slots.length){
              finishSlide(slide, train, false, "matra_fill_first_try");
            } else {
              say(clip(slot.audio), ()=>{});
            }
          } else {
            tile.style.transform = "";
            hints.wrong(tile, { shake: i, nudge: i });
          }
        });
      });
      say(A(slide, "prompt"), ()=> hints.arm());
    }
  };

  /* ================================================================ 4 · MATRA_BUILD */
  /* The transformation teach: base word -> consonant highlighted -> matra travels in ->
     syllable -> full word. Autonomous, zero taps, आगे locked until the chain ends.
     Every step is gated on the previous CLIP ENDING, never a timer: [32b nocut] records fixed
     1400ms advances truncating 27-35% of every reveal line.
     data: { base_word, consonant, matra, syllable, result_word, result_img, result_emoji,
             travel: "down"|"left"|"right" } */
  SlideModules.MATRA_BUILD = {
    mount(host, slide){
      const d = slide.data;
      const wrap = document.createElement("div");
      wrap.className = "mb-stage";
      /* Laid out to the SME's own mockup (_SME_MOCKUPS/slide05_image5.png): each of the three
         panels is word → picture → caption, and the middle panel carries the equation with its
         own one-line explanation under it. The captions and the base picture were both missing
         from the first build. The base word has no picture of its own by design (पल / फल are
         the forms BEFORE the matra, not vocabulary), so that slot simply stays empty. */
      const cap = t => t ? '<span class="mb-cap">' + t + "</span>" : "";
      wrap.innerHTML =
        '<div class="mb-panel mb-p1">' +
          '<span class="ink-box"><span class="mb-word ink-glyph">' + d.base_word + "</span></span>" +
          /* `base_img_from`: the base picture is an ACTION, shown happening — S04 p.5 «खिलना»:
             "Show the opening action clearly through a short animation, rather than only a fully
             open flower." The bud sits on top of the open flower and dissolves into it while the
             base line plays. Without it the slot is one still picture, as before. */
          (d.base_img_from
            ? '<span class="mb-pic mb-bloom">' +
                imgOrEmoji(d.base_img, d.base_emoji, "mb-img mb-bloom-to", "mb-emoji") +
                imgOrEmoji(d.base_img_from, d.base_emoji, "mb-img mb-bloom-from", "mb-emoji") + "</span>"
            : (d.base_img || d.base_emoji
            ? '<span class="mb-pic">' + imgOrEmoji(d.base_img, d.base_emoji, "mb-img", "mb-emoji") + "</span>"
            : "")) +
          cap(d.cap_base) +
        "</div>" +
        '<div class="mb-arrow">→</div>' +
        '<div class="mb-panel mb-p2">' +
          '<span class="mb-eqrow">' +
            '<span class="mb-cons ink-glyph">' + d.consonant + "</span>" +
            '<span class="mb-plus">+</span>' +
            (signHTML(d.matra)
              ? '<span class="mb-matra mb-travel-' + (d.travel || "down") + '">' + signHTML(d.matra) + "</span>"
              : '<span class="mb-matra ink-glyph mb-travel-' + (d.travel || "down") + '">◌' + d.matra + "</span>") +
            '<span class="mb-eq">=</span>' +
            '<span class="mb-syl ink-glyph">' + d.syllable + "</span>" +
          "</span>" +
          cap(d.cap_mid) +
        "</div>" +
        '<div class="mb-arrow">→</div>' +
        '<div class="mb-panel mb-p3">' +
          '<span class="ink-box"><span class="mb-word mb-result ink-glyph">' + d.result_word + "</span></span>" +
          ((d.result_img || d.result_emoji)
            ? '<span class="mb-pic">' + imgOrEmoji(d.result_img, d.result_emoji, "mb-img", "mb-emoji") + "</span>"
            : "") +
          cap(d.cap_result) +
        "</div>";
      host.appendChild(wrap);

      const p1 = wrap.querySelector(".mb-p1"), p2 = wrap.querySelector(".mb-p2"), p3 = wrap.querySelector(".mb-p3");
      const cons = wrap.querySelector(".mb-cons"), mat = wrap.querySelector(".mb-matra");
      const syl = wrap.querySelector(".mb-syl"), res = wrap.querySelector(".mb-result");
      const arrows = [...wrap.querySelectorAll(".mb-arrow")];
      [p2, p3, ...arrows].forEach(e => e.classList.add("mb-seq-hidden"));
      [cons, mat, syl].forEach(e => e.classList.add("mb-seq-hidden"));

      /* PAINT THE MATRA HIGHLIGHT AT MOUNT AS WELL AS IN THE CHAIN.
         Live, panels 2 and 3 are `mb-seq-hidden` (opacity 0) until the audio reveals them, so
         the child never sees the red mark early — the teaching beat is unchanged. But the
         review capture STRIPS seq-hidden and freezes before any audio runs, so a highlight
         applied only in a play() callback photographs missing: the SME's deck showed «पुल»
         with no red ु even though the running game colours it. Painting here fixes the
         capture; matraHL is idempotent, so the chain re-applying it later is a no-op. */
      matraHLSoon(syl, d.matra, { glow:true });
      matraHLSoon(res, d.matra, { glow:true });

      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");
      state.replayAudio = null;

      const done = ()=>{
        state.demoRunning = false;
        state.replayAudio = ()=> sayAll([A(slide,"base"), A(slide,"onset"), A(slide,"result")], ()=>{});
        $("navBtn").onclick = ()=> completeSlide(true);
        setNavActive(true);
      };

      sayAll([A(slide, "prompt")], ()=>{
        p1.classList.add("mb-in");
        /* SME p.3/p.5: "Highlight the whole group when the VO says «ये सब बच्चे हैं»" and
           "Highlight the book's position when the VO says «मेज़ पर किताब रखी है»" — the base
           picture glows for exactly as long as the line that explains it is being spoken. */
        const basePic = p1.querySelector(".mb-pic");
        if(basePic) basePic.classList.add("mb-picglow");
        if(basePic && d.base_img_from) setTimeout(()=> basePic.classList.add("is-bloomed"), 500);
        say(A(slide, "base"), ()=>{                       // "यह शब्द है, पल।"
          if(basePic) basePic.classList.remove("mb-picglow");
          cons.classList.remove("mb-seq-hidden"); cons.classList.add("mb-in", "mb-hot");
          arrows[0].classList.remove("mb-seq-hidden"); p2.classList.remove("mb-seq-hidden");
          setTimeout(()=>{
            mat.classList.remove("mb-seq-hidden"); mat.classList.add("mb-in", "mb-fly");
            if(typeof sfxTap === "function") sfxTap();
            say(A(slide, "matra_name"), ()=>{             // "छोटी उ की मात्रा"
              syl.classList.remove("mb-seq-hidden"); syl.classList.add("mb-in", "mb-pop");
              /* the mockup shows «जा» with its ा already red — the syllable is the first place
                 the child sees the mark attached to a letter, so mark it here too */
              matraHLSoon(syl, d.matra, { glow:true });
              say(A(slide, "onset"), ()=>{                // "प के नीचे … तो बना पु।"
                arrows[1].classList.remove("mb-seq-hidden"); p3.classList.remove("mb-seq-hidden");
                res.classList.add("mb-in", "mb-pop");
                if(typeof sfxCorrect === "function") sfxCorrect();
                /* SME: "Highlight ा inside जाल" — the last step of every build screen, and the
                   one this lesson could not do before. Now it can (see matraHL). */
                matraHLSoon(res, d.matra, { glow:true, pulse:true });
                sayAll([A(slide, "result"), A(slide, "explain")], done);
              });
            });
          }, 260);
        });
      });
      setTimeout(()=>{ if(state.demoRunning) done(); }, 34000);   // never strand the slide
    }
  };

  /* ================================================================ 5 · MEET_PAIR */
  /* Two example words, one at a time, each with its picture and its matra called out.
     A separate module rather than a change to MEET_LETTER, so the 11 shipped MEET_LETTER
     games keep rendering byte-identically.
     data: { examples:[{word, matra, img, emoji, audio}] } */
  SlideModules.MEET_PAIR = {
    mount(host, slide){
      const d = slide.data;
      const wrap = document.createElement("div");
      wrap.className = "mp-stage";
      host.appendChild(wrap);
      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");

      const paint = (ex)=>{
        /* S05 review: p.4 "change it to «इस शब्द का चिह्न»", p.6 "Remove the «इस शब्द की
           मात्रा» label" and "No example image is required". `mark_label` absent = the S03 text. */
        const lab = (d.mark_label === undefined) ? "इस शब्द की मात्रा" : d.mark_label;
        const hasPic = !!(ex.img || ex.emoji);
        wrap.innerHTML =
          '<div class="mp-card' + (hasPic ? "" : " mp-nopic") + '">' +
            '<span class="ink-box"><span class="mp-word ink-glyph">' + ex.word + "</span></span>" +
            (hasPic ? '<span class="mp-pic">' + imgOrEmoji(ex.img, ex.emoji, "mp-img", "mp-emoji") + "</span>" : "") +
          "</div>" +
          (lab ? '<div class="mp-callout">' + lab + ' — ' +
                   (signHTML(ex.matra) ? '<span class="mp-matra">' + signHTML(ex.matra) + "</span>"
                                       : '<span class="mp-matra ink-glyph">◌' + ex.matra + "</span>") +
                 "</div>" : "");
        /* settled by default — `mp-in` only drives the fade, so a capture with animation
           disabled still shows a fully painted card and callout */
        wrap.querySelector(".mp-card").classList.add("mp-in");
        const none = document.createElement("span");      // absent picture / label: inert stand-in
        return { card: wrap.querySelector(".mp-card"),
                 word: wrap.querySelector(".mp-word"),
                 pic:  wrap.querySelector(".mp-pic") || none,
                 call: wrap.querySelector(".mp-callout") || none };
      };
      const show = (ex, after)=>{
        const { word, pic, call } = paint(ex);
        /* SME: "Word should appear first, then image should appear." The first build painted
           both at once, which loses the beat the note is asking for — the child should read
           the word before the picture tells them the answer. The picture is held back one
           clip; .mp-pic starts transparent and `mp-in` reveals it. */
        sfxPopSoft();
        say(clip(ex.audio_line), ()=>{                       // "पुल में छोटी उ की मात्रा है।"
          pic.classList.add("mp-in");
          sfxPopSoft();
          call.classList.add("mp-in");
          /* SME: "When the VO says the matra part, the ा should glow/highlight." Now real —
             the mark inside the word turns red and pulses. See matraHL(). */
          matraHLSoon(word, ex.matra, { glow:true, pulse:true });
          if(typeof handOnAnswer === "function") handOnAnswer(call, slide);
          say(clip(ex.matra_audio), ()=>{ if(typeof stopNudge === "function") stopNudge();
            setTimeout(after, 420); });
        });
      };
      /* PAINT EXAMPLE 1 SYNCHRONOUSLY, FULLY SETTLED. Everything after it is audio-driven, but
         the first example must exist in the DOM the instant the slide mounts — otherwise a
         frozen capture (and a reader on a slow connection) sees an empty card. Found in the
         review deck: all three MEET_PAIR pages photographed blank.
         It must also be COMPLETE, not half-painted: the picture and the matra highlight are
         normally held back a clip, and both are plain opacity rather than animation, so a
         capture would freeze them invisible. Reveal them here; show() repaints from scratch
         when the audio actually reaches this example, so the live beat is unaffected. */
      {
        const first = paint(d.examples[0]);
        first.pic.classList.add("mp-in");
        first.call.classList.add("mp-in");
        matraHLSoon(first.word, d.examples[0].matra, { glow:true });
      }
      let i = 0;
      const next = ()=>{
        if(i >= d.examples.length){
          state.demoRunning = false;
          state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
          $("navBtn").onclick = ()=> completeSlide(true);
          setNavActive(true);
          return;
        }
        show(d.examples[i++], next);
      };
      say(A(slide, "prompt"), next);
      setTimeout(()=>{ if(state.demoRunning){ state.demoRunning = false; setNavActive(true);
        $("navBtn").onclick = ()=> completeSlide(true); } }, 40000);
    }
  };

  /* ================================================================ 6 · CONTRAST_PAIR */
  /* The minimal pair taught head to head — «फुल / फूल». The curriculum row asks for exactly
     this: «मिलते-जुलते जोड़े (फूल/फल) विपर्यय राउंड में», and names the error it prevents
     («'फूल' को 'फुल' पढ़ता है»). Autonomous teach, zero taps.
     data: { left:{word,matra,label}, right:{word,matra,img,emoji,label} } */
  SlideModules.CONTRAST_PAIR = {
    mount(host, slide){
      const d = slide.data;
      const wrap = document.createElement("div");
      wrap.className = "cp-stage";
      const side = (s, cls)=>
        '<div class="cp-side ' + cls + '">' +
          '<span class="ink-box"><span class="cp-word ink-glyph">' + s.word + "</span></span>" +
          '<span class="cp-matra">◌' + s.matra + "</span>" +
          '<span class="cp-lbl">' + (s.label || "") + "</span>" +
        "</div>";
      wrap.innerHTML = side(d.left, "cp-a") + '<div class="cp-vs">≠</div>' + side(d.right, "cp-b");
      host.appendChild(wrap);
      const a = wrap.querySelector(".cp-a"), b = wrap.querySelector(".cp-b"), vs = wrap.querySelector(".cp-vs");
      [a, b, vs].forEach(e => e.classList.add("mb-seq-hidden"));

      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");
      /* The contrast IS the two marks, so highlighting them is not decoration here — a child
         who cannot see which mark differs cannot learn फुल ≠ फूल. Both are highlighted as
         their side is revealed. */
      const aw = a.querySelector(".cp-word"), bw = b.querySelector(".cp-word");
      /* painted at mount for the capture; both sides are mb-seq-hidden live (see MATRA_BUILD) */
      matraHLSoon(aw, d.left.matra,  { glow:true });
      matraHLSoon(bw, d.right.matra, { glow:true });
      say(A(slide, "prompt"), ()=>{
        a.classList.remove("mb-seq-hidden"); a.classList.add("mb-in");
        matraHLSoon(aw, d.left.matra, { glow:true });
        say(A(slide, "left"), ()=>{
          vs.classList.remove("mb-seq-hidden"); vs.classList.add("mb-in");
          b.classList.remove("mb-seq-hidden"); b.classList.add("mb-in");
          matraHLSoon(bw, d.right.matra, { glow:true, pulse:true });
          say(A(slide, "right"), ()=>{
            say(A(slide, "explain"), ()=>{
              state.demoRunning = false;
              state.replayAudio = ()=> sayAll([A(slide,"left"), A(slide,"right")], ()=>{});
              $("navBtn").onclick = ()=> completeSlide(true);
              setNavActive(true);
            });
          });
        });
      });
      setTimeout(()=>{ if(state.demoRunning){ state.demoRunning = false; setNavActive(true);
        $("navBtn").onclick = ()=> completeSlide(true); } }, 30000);
    }
  };

  /* ================================================================ 8 · MATRA_INTRO */
  /* The SME's screen 1, which the first build did not implement.

     Their note asks for the LETTER AND ITS MATRA SHOWN AS A PAIR, one pair at a time:
        "Show the letter and its corresponding matra symbol as a pair, one by one.
         Each pair should light up/highlight when its VO plays.
         Keep only one pair active at a time.
         Sequence: आ → ा · इ → ि · ई → ी"
     The stock INTRO module draws a row of bare symbols, so the built screen showed «◌ु ◌ू»
     with no letters at all — the child was never told which VOWEL each mark stands for, which
     is the whole point of the screen. For this skill the sequence is उ → ◌ु and ऊ → ◌ू.

     Also per the note: the Next button stays locked "only after all pairs have been shown and
     spoken", and a soft pop plays as each mark appears.
     data: { pairs:[{letter, matra, audio}] } */
  SlideModules.MATRA_INTRO = {
    mount(host, slide){
      const d = slide.data;
      const wrap = document.createElement("div");
      wrap.className = "mi-stage";
      /* `names` (S05 review, the new screen after the intro): each card carries the sign's
         NAME under it — «अनुस्वार», «विसर्ग» — hidden until the clip that says it. Sequence per
         card: «अं में एक बिंदी है।» with the dot lit → «इस बिंदी को अनुस्वार कहते हैं।» as the name
         appears; the earlier card dims while the next one speaks; both stay up at the end. */
      if(d.names) wrap.classList.add("mi-names");
      wrap.innerHTML = d.pairs.map((p, i) =>
        '<div class="mi-pair" data-i="' + i + '">' + (d.names ? '<div class="mi-row">' : "") +
          '<span class="ink-box"><span class="mi-letter ink-glyph">' + p.letter + "</span></span>" +
          '<span class="mi-arrow">→</span>' +
          '<span class="ink-box"><span class="mi-matra' + (signHTML(p.matra) ? '">' + signHTML(p.matra)
                                                                  : ' ink-glyph">◌' + p.matra) + "</span></span>" +
          (d.names ? '</div><div class="mi-name mi-seq-hidden">' + (p.name || "") + "</div>" : "") +
        "</div>").join("");
      host.appendChild(wrap);
      const pairs = [...wrap.querySelectorAll(".mi-pair")];

      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");

      /* SETTLED BY DEFAULT: every pair is painted and visible from the start, and `is-on` only
         adds the highlight. A capture with animation frozen therefore shows the whole screen,
         not one pair — the failure mode that shipped three blank teach pages last round. */
      const done = ()=>{
        state.demoRunning = false;
        pairs.forEach(p => p.classList.remove("is-dim"));
        state.replayAudio = ()=> sayAll([].concat(...d.pairs.map(p => [clip(p.audio), clip(p.audio2)])).filter(Boolean), ()=>{});
        $("navBtn").onclick = ()=> completeSlide(true);
        setNavActive(true);
      };
      let i = 0;
      const step = ()=>{
        if(i >= pairs.length){ done(); return; }
        const k = i++;
        pairs.forEach((p, n) => p.classList.toggle("is-dim", n !== k));
        pairs[k].classList.add("is-on");
        sfxPopSoft();
        if(d.pairs[k].audio2){
          pairs[k].classList.add("is-lit");                        // the dot(s) light
          say(clip(d.pairs[k].audio), ()=>{
            const nm = pairs[k].querySelector(".mi-name");
            if(nm) nm.classList.remove("mi-seq-hidden");             // the name appears
            sfxPopSoft();
            say(clip(d.pairs[k].audio2), ()=> setTimeout(step, 420));
          });
          return;
        }
        say(clip(d.pairs[k].audio), ()=> setTimeout(step, 320));
      };
      say(A(slide, "prompt"), ()=> say(A(slide, "instruction"), step));
      setTimeout(()=>{ if(state.demoRunning) done(); }, 30000);
    }
  };

  /* ================================================================ 7 · POEM_SEARCH */
  /* «मात्रा खोजो» — a poem card, a draggable magnifying glass that magnifies whatever word is
     under it, N sequential rounds over the same poem, and THE GHOST.
     data: { lines:[[word,…],…], rounds:[{matra, targets:[word,…]}] }
     The target list is authored per round and every word carrying an in-scope matra MUST be in
     one — a child who taps a correct word that is not listed would be marked wrong, which is
     how the sibling's poem screen was caught. The builder audits this.

     THE GHOST WAS SPECIFIED IN FULL BY THE SME AND WAS MISSING FROM THE FIRST BUILD. Their
     note is unusually precise about it, and about the fact that it is a GUIDE rather than
     decoration — the same note deletes the old scenic art ("Remove extra decorative elements
     like: Ravi, kite, girl, tree") and keeps only the poem card, the lens, the targets and the
     ghost. All seven behaviours they list are implemented below and labelled SME-GHOST:
        entry flight · idle cue · happy bounce · thinking face · 2nd-attempt drift to a real
        target · round-completion fly-across with a sparkle trail · final spin.
     It is drawn rather than generated art because it has to fly to an arbitrary word position
     and change expression; a PNG can do neither. */
  SlideModules.POEM_SEARCH = {
    mount(host, slide){
      const d = slide.data;
      const wrap = document.createElement("div");
      wrap.className = "ps-stage";
      const card = document.createElement("div");
      card.className = "ps-card";
      d.lines.forEach(line => {
        const ln = document.createElement("div"); ln.className = "ps-line";
        line.forEach(w => {
          const sp = document.createElement("span");
          sp.className = "ps-w ink-glyph"; sp.textContent = w; sp.dataset.w = w;
          ln.appendChild(sp);
        });
        card.appendChild(ln);
      });
      wrap.appendChild(card);

      /* round progress: the SME wants no instruction TEXT, but with six words to find over two
         rounds and no counter a child cannot tell a round ended. Dots carry it without words. */
      const dots = document.createElement("div");
      dots.className = "ps-dots";
      card.appendChild(dots);
      const paintDots = ()=>{
        const r = d.rounds[Math.min(round, d.rounds.length - 1)];
        dots.innerHTML = r.targets.map((_, i) =>
          '<span class="ps-dot' + (i < found ? " on" : "") + '"></span>').join("");
      };

      const lens = document.createElement("div");
      lens.className = "ps-lens";
      lens.innerHTML = '<svg viewBox="0 0 90 90" width="90" height="90" aria-hidden="true">' +
        '<circle cx="36" cy="36" r="27" fill="rgba(191,227,255,.42)" stroke="#0B3D8C" stroke-width="6"/>' +
        '<rect x="56" y="56" width="28" height="11" rx="5" transform="rotate(45 56 56)" fill="#0B3D8C"/></svg>';
      wrap.appendChild(lens);

      /* ---- SME-GHOST: the character itself ---- */
      const ghost = document.createElement("div");
      ghost.className = "ps-ghost";
      ghost.innerHTML =
        '<svg viewBox="0 0 74 74" width="74" height="74" aria-hidden="true">' +
          '<path d="M10 40a27 27 0 0 1 54 0v24c0 3-3 4-5 2l-5-5-6 5c-2 2-4 2-6 0l-5-5-6 5c-2 2-4 2-6 0l-5-5-5 5c-2 2-5 1-5-2z" ' +
                'fill="#F3F8FF" stroke="#7FA8E8" stroke-width="3.5" stroke-linejoin="round"/>' +
          '<circle class="gh-eye" cx="28" cy="36" r="5" fill="#0B3D8C"/>' +
          '<circle class="gh-eye" cx="47" cy="36" r="5" fill="#0B3D8C"/>' +
          '<ellipse class="gh-mouth" cx="37" cy="49" rx="6" ry="4.5" fill="#0B3D8C"/>' +
        "</svg>";
      wrap.appendChild(ghost);
      host.appendChild(wrap);

      state.ownsAudio = true;
      setNavActive(false);
      let round = 0, found = 0;
      const words = [...card.querySelectorAll(".ps-w")];

      /* Move the ghost to a point in stage coordinates. The stage is the offset parent, so a
         plain translate is enough and the CSS transition does the flight. */
      const stageBox = ()=> wrap.getBoundingClientRect();
      function ghostTo(clientX, clientY, opts){
        const s = stageBox();
        const x = clientX - s.left - 37, y = clientY - s.top - 37;
        ghost.style.transform = "translate(" + x + "px," + y + "px)";
        ghost.classList.add("gh-on");
        if(opts && opts.dim) ghost.classList.add("gh-dim"); else ghost.classList.remove("gh-dim");
      }
      function ghostToEl(el, dy){
        const b = el.getBoundingClientRect();
        ghostTo(b.left + b.width / 2, b.top + (dy == null ? -14 : dy));
      }
      const ghostFace = (mood)=>{
        ghost.classList.toggle("gh-think", mood === "think");
        const mouth = ghost.querySelector(".gh-mouth");
        if(!mouth) return;
        if(mood === "happy"){ mouth.setAttribute("ry", "6"); mouth.setAttribute("rx", "7"); }
        else if(mood === "think"){ mouth.setAttribute("ry", "2"); mouth.setAttribute("rx", "4"); }
        else { mouth.setAttribute("ry", "4.5"); mouth.setAttribute("rx", "6"); }
      };
      function sparkleAt(el){
        const s = stageBox(), b = el.getBoundingClientRect();
        const sp = document.createElement("span");
        sp.className = "ps-spark"; sp.textContent = "✨";
        sp.style.left = (b.left - s.left + b.width / 2 - 8) + "px";
        sp.style.top  = (b.top  - s.top  - 14) + "px";
        wrap.appendChild(sp);
        setTimeout(()=> sp.remove(), 1400);
      }

      /* ---- SME-GHOST 1: entry. "a small ghost floats in from one side, briefly circles the
         magnifying glass, then fades slightly or moves to a corner." ---- */
      let idleTimer = null, lastAct = Date.now();
      function ghostEntry(){
        const lb = lens.getBoundingClientRect();
        ghostTo(lb.left - 130, lb.top + 10);
        setTimeout(()=> ghostTo(lb.left + lb.width / 2, lb.top - 44), 420);   // circle the lens
        setTimeout(()=> ghostTo(lb.left + lb.width + 6, lb.top + 30), 1180);
        setTimeout(()=>{ ghost.classList.add("gh-dim", "gh-float"); }, 1900);
      }
      /* ---- SME-GHOST 2: idle cue. "If the child is idle for a few seconds, the ghost appears
         near the magnifying glass and gently moves toward the poem." ---- */
      function bumpIdle(){ lastAct = Date.now(); }
      idleTimer = setInterval(()=>{
        if(state.locked) return;
        if(Date.now() - lastAct < 7000) return;
        const tgt = words.find(x => d.rounds[round].targets.indexOf(x.dataset.w) >= 0 &&
                                    !x.classList.contains("ps-hit"));
        ghost.classList.remove("gh-dim");
        if(tgt) ghostToEl(tgt, -40); else ghostToEl(card, -30);
        setTimeout(()=> ghost.classList.add("gh-dim"), 2200);
        bumpIdle();
      }, 2500);

      /* the word under the lens grows — this is HOW the child scans, not decoration */
      const magnify = ()=>{
        const r = lens.getBoundingClientRect();
        const cx = r.left + r.width * 0.40, cy = r.top + r.height * 0.40;
        words.forEach(w => {
          const b = w.getBoundingClientRect();
          const near = Math.hypot(b.left + b.width / 2 - cx, b.top + b.height / 2 - cy) < 78;
          w.classList.toggle("ps-mag", near && !w.classList.contains("ps-hit"));
        });
      };
      let lx = 0, ly = 0, drag = false, sx = 0, sy = 0;
      const sc = ()=> parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--scale")) || 1;
      const down = e => { drag = true; const p = e.touches ? e.touches[0] : e; sx = p.clientX; sy = p.clientY; bumpIdle(); e.preventDefault(); };
      const move = e => { if(!drag) return; const p = e.touches ? e.touches[0] : e;
        lx += (p.clientX - sx) / sc(); ly += (p.clientY - sy) / sc(); sx = p.clientX; sy = p.clientY;
        lens.style.transform = "translate(" + lx + "px," + ly + "px)"; magnify(); bumpIdle(); e.preventDefault(); };
      const up = ()=> { drag = false; };
      lens.addEventListener("mousedown", down); lens.addEventListener("touchstart", down, {passive:false});
      document.addEventListener("mousemove", move); document.addEventListener("touchmove", move, {passive:false});
      document.addEventListener("mouseup", up); document.addEventListener("touchend", up);

      const startRound = ()=>{
        found = 0;
        paintDots();
        say(A(slide, "round" + (round + 1)), ()=>{});
      };
      const hints = makeHints(slide, {
        host: host,
        /* ---- SME-GHOST 6: 1st wrong. "Ghost briefly appears with a thinking expression.
           No hand nudge." ---- */
        scope: (w)=> w,
        shake: (k, w)=>{
          w.classList.remove("ps-mag"); w.classList.add("ps-miss");
          setTimeout(()=> w.classList.remove("ps-miss"), 520);
          ghost.classList.remove("gh-dim");
          ghostFace("think"); ghostToEl(w, -44);
          setTimeout(()=>{ ghostFace("idle"); ghost.classList.add("gh-dim"); }, 1600);
        },
        /* ---- SME-GHOST 7: 2nd wrong. "Ghost floats toward one correct target word. It gently
           points/pulses near that word. This acts as the hint instead of adding extra text."
           The ghost is OURS and is not phase-gated, so it still guides on this practice screen;
           the engine's HAND stays withheld here under [28f], enforced by handOnAnswer(). ---- */
        reveal: (k, t, done)=>{
          const r2 = d.rounds[round];
          const tgt = words.find(x => r2.targets.indexOf(x.dataset.w) >= 0
                                      && !x.classList.contains("ps-hit"));
          if(!tgt) return;
          ghost.classList.remove("gh-dim");
          ghostFace("idle"); ghostToEl(tgt, -46);
          ghost.classList.remove("gh-bounce"); void ghost.offsetWidth;
          ghost.classList.add("gh-bounce");
          sparkleAt(tgt);
          revealHand(tgt, slide);
          say(A(slide, "hint3") || A(slide, "hint2"), done);
        }
      });

      words.forEach(w => {
        w.onclick = ()=>{
          if(state.locked) return;
          bumpIdle();
          const r = d.rounds[round];
          if(w.classList.contains("ps-hit")) return;
          if(r.targets.indexOf(w.dataset.w) >= 0){
            w.classList.remove("ps-mag"); w.classList.add("ps-hit");
            /* the found word keeps its matra marked, so the poem becomes a record of the hunt */
            matraHLSoon(w, r.matra, { glow:true });
            if(typeof sfxTap === "function") sfxTap();
            found++;
            paintDots();
            /* ---- SME-GHOST 3: "Ghost pops up happily near the correct word. Small sparkle
               appears. Ghost can do a short happy bounce and disappear." ---- */
            ghost.classList.remove("gh-dim", "gh-float");
            ghostFace("happy"); ghostToEl(w, -46);
            sparkleAt(w); sfxSparkle();
            ghost.classList.remove("gh-bounce"); void ghost.offsetWidth;
            ghost.classList.add("gh-bounce");
            setTimeout(()=>{ ghostFace("idle"); ghost.classList.add("gh-dim", "gh-float"); }, 1300);
            SwiftPAL.emit("poem_word_found", { slide_id: slide.id, word: w.dataset.w, matra: r.matra });
            if(found >= r.targets.length){
              if(typeof sfxCorrect === "function") sfxCorrect();
              if(typeof confettiCannon === "function") confettiCannon();
              card.classList.add("ps-round-done");
              setTimeout(()=> card.classList.remove("ps-round-done"), 900);
              /* ---- SME-GHOST 4: round completion. "Ghost flies across the selected words
                 with a sparkle trail." ---- */
              const hits = words.filter(x => r.targets.indexOf(x.dataset.w) >= 0);
              ghost.classList.remove("gh-dim");
              hits.forEach((h, k) => setTimeout(()=>{ ghostToEl(h, -44); sparkleAt(h); }, 260 + k * 420));
              round++;
              if(round >= d.rounds.length){
                state.locked = true;
                clearInterval(idleTimer);
                if(typeof setSwMood === "function") setSwMood("celebrate");
                /* ---- SME-GHOST 5: final. "Ghost appears once in the centre, celebrates with
                   a small spin/sparkle. Magnifying glass gives a final glow." ---- */
                setTimeout(()=>{
                  const cb = card.getBoundingClientRect();
                  ghostFace("happy");
                  ghostTo(cb.left + cb.width / 2, cb.top + cb.height / 2);
                  ghost.classList.remove("gh-float"); void ghost.offsetWidth;
                  ghost.classList.add("gh-spin");
                  lens.classList.add("ps-lens-done");
                  sfxSparkle();
                }, 260 + hits.length * 420);
                SwiftPAL.emit("poem_search_complete", { slide_id: slide.id, attempts: state.attempts });
                say(A(slide, "correct"), ()=>{ setNavActive(true);
                  $("navBtn").onclick = ()=> completeSlide(state.attempts === 0); });
              } else {
                setTimeout(startRound, 260 + hits.length * 420 + 400);
              }
            }
          } else {
            /* The ghost IS this screen's ladder feedback — SME-GHOST 6 and 7 replace the shake
               and the coach glow. So the ghost moves are passed in as makeHints' shake/nudge
               hooks rather than hand-rolled here: same behaviour the SME signed off, one ladder.
               No `idle` hook and no arm(): this module runs its OWN idle ghost (SME-GHOST 2),
               and two idle cues on one screen would talk over each other. */
            hints.wrong(w, w);
          }
        };
      });

      paintDots();
      say(A(slide, "prompt"), startRound);
      requestAnimationFrame(()=>{ magnify(); ghostEntry(); });
    }
  };

  /* ================================================================ 9 · WORD_BUILD */
  /* «चित्र देखकर सही अक्षर से शब्द पूरा कीजिए» — the SME's rewrite of MATRA_FILL.

     THE DIFFERENCE FROM MATRA_FILL, which matters: the child no longer drags a bare MATRA into
     a gap between two consonants. They drag a whole AKSHARA — the consonant with its matra
     already attached (से, पै, के). That is a deliberate move up a level: by this screen the
     child should be reading `से` as one unit, not assembling स + े. It is the consolidated-
     alphabetic step, and it is also why the blank sits FIRST in the coach (`_ब`, `_र`, `_ला`)
     rather than in the middle.

     Distractors are required: options carry 1-2 aksharas that match no picture, so a child who
     guesses by elimination still has to read.

     data: { slots:[{word, post, answer, img, emoji, audio}], options:[akshara,…] }
       `post` is what stays visible in the coach after the blank; `answer` is the akshara card
       that completes it. word === answer + post, and the builder asserts exactly that. */
  SlideModules.WORD_BUILD = {
    mount(host, slide){
      const d = slide.data;
      const train = buildTrain(host, {
        coaches: d.slots.length,
        labels: d.slots.map(s => imgOrEmoji(s.img, s.emoji, "tr-slotpic", "tr-emoji")),
        bodies: d.slots.map((s, i) =>
          '<span class="wb-word" data-i="' + i + '">' +
            '<span class="wb-blank dd-zone" data-idx="' + i + '"></span>' +
            '<span class="ink-glyph wb-post">' + s.post + "</span>" +
          "</span>"),
        dropZone: false
      });

      const tray = document.createElement("div");
      tray.className = "tr-tray";
      /* shuffled, or the answers sit in coach order and the screen tests nothing */
      (d.shuffle === false ? d.options.slice()
                           : d.options.slice().sort(()=> Math.random() - 0.5)).forEach(a => {
        const t = document.createElement("div");
        t.className = "tr-card k-akshara";
        t.dataset.akshara = a;
        t.innerHTML = '<span class="wb-akshara ink-glyph">' + a + "</span>";
        tray.appendChild(t);
      });
      host.appendChild(tray);

      state.ownsAudio = true;
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      setNavActive(false);
      let filled = 0;
      const answers = d.slots.map(s => s.answer);
      let revealSlot = -1;               // the blank Hint 3 is currently guiding, if any

      const hints = makeHints(slide, {
        host:  host,
        /* SME: a counter per CORRECT अक्षर (से, पै, मे), preserved when the child switches — and
           a SEPARATE one per BLANK for the distractors, which "must not reset" when the child
           swaps one distractor for another. So the key is the akshara when it is an answer, and
           the blank index when it is not. */
        scope: (t)=> (answers.indexOf(t.akshara) >= 0 ? "a:" + t.akshara : "b:" + t.slot),
        shake: (k, t)=> train.shake(t.slot),

        /* HINT 2 — "Read ONLY the wrongly dropped अक्षर", enlarge it and mark its matra. */
        hint2: (k, t, done)=> {
          const el = t.tile;
          el.classList.add("is-reading");
          const g = el.querySelector(".wb-akshara");
          if(g && t.matra) matraHLSoon(g, t.matra, {});
          say(clip(d.option_audio && d.option_audio[t.akshara]), ()=> {
            el.classList.remove("is-reading");
            say(A(slide, "hint2"), done);
          });
        },

        /* HINT 3 — glow the correct अक्षर and its blank, lock everything else, and wait.
           "Do not complete the word automatically." */
        reveal: (k, t, done)=> {
          revealSlot = t.slot;
          const want = d.slots[t.slot].answer;
          [...tray.children].forEach(x =>
            x.classList.toggle("is-frozen", x.dataset.akshara !== want && !x.classList.contains("tr-seq-hidden")));
          const right = [...tray.children].find(x => x.dataset.akshara === want);
          if(right) right.classList.add("is-nudge");
          train.nudge(t.slot, slide);
          say(clip(d.slots[t.slot].reveal) || A(slide, "hint3") || A(slide, "hint2"), done);
        },
        idle:  ()=> pulseIdle(tray)
      });

      [...tray.children].forEach(tile => {
        /* tapping an option speaks it — the SME's "optional word support VO", and the only way
           a child who cannot yet read `पै` can tell the cards apart.
           "A sound-only tap does not count as an answer attempt." */
        tile.onclick = ()=>{ hints.touch();
          if(!isPlaying && !state.revealing && d.option_audio && d.option_audio[tile.dataset.akshara])
            say(clip(d.option_audio[tile.dataset.akshara]), ()=>{}); };

        makeDraggable(tile, (zone)=>{
          const blank = zone.closest(".wb-blank"); if(!blank) return;
          if(blank.classList.contains("filled")) return;
          const i = parseInt(blank.dataset.idx, 10);
          const slot = d.slots[i];

          if(tile.dataset.akshara === slot.answer){
            blank.classList.add("filled");
            tile.style.transform = "";
            tile.classList.add("tr-seq-hidden");        // spent, but keeps the tray from reflowing
            filled++;
            train.correct(i);
            if(typeof sfxCorrect === "function") sfxCorrect();
            /* the split form is replaced by the WHOLE word, so the child reads it complete —
               and the matra is marked inside it, which is the point of the lesson */
            const holder = blank.closest(".wb-word");
            holder.innerHTML = '<span class="ink-glyph wb-done">' + slot.word + "</span>";
            matraHLSoon(holder.querySelector(".wb-done"), slot.matra, { glow:true });
            SwiftPAL.emit("word_build_item", { slide_id: slide.id, word: slot.word });
            const wasRevealed = revealSlot === i;
            if(wasRevealed){ revealSlot = -1;
              [...tray.children].forEach(x => x.classList.remove("is-frozen", "is-nudge")); }
            /* «शाबाश! सेब बन गया।» / «शाबाश! मेज़ बन गई।» — per word, gender and all; silent
               after a reveal; and no completion VO once the third word is made. */
            const line = wasRevealed ? null : clip(slot.correct) || clip(slot.audio);
            sayLocked(host, line, ()=>{
              if(filled >= d.slots.length)
                finishSlide(slide, train, !A(slide, "correct"), "word_build_first_try");
            });
          } else {
            tile.style.transform = "";
            if(revealSlot === i && tile.dataset.akshara !== slot.answer){ train.shake(i); return; }
            hints.wrong({ akshara: tile.dataset.akshara, slot: i },
                        { tile: tile, slot: i, akshara: tile.dataset.akshara,
                          matra: matraIn(tile.dataset.akshara) });
          }
        });
      });
      say(A(slide, "prompt"), ()=> hints.arm());
    }
  };

  /* ================================================================ 10 · SENTENCE_COMPLETE */
  /* «सही शब्द चुनकर वाक्य पूरा कीजिए» — the screen that turns decoding into MEANING.

     This is the only screen in the lesson where the right answer cannot be found from the matra
     alone: all three options are real words the child can read, and only the SENTENCE says which
     one belongs. That is the whole point — it is the step NIPUN's Grade 2 goal actually names
     (read *with comprehension*), and it is why the distractors are deliberately readable rather
     than nonsense.

     Layout follows the SME's mockup: scene illustration on the left, sentence with a dashed
     blank on the right, three picture options underneath.

     data: { scene_img, scene_emoji, sentence_pre, sentence_post, answer,
             options:[{word, img, emoji, audio}] } */
  SlideModules.SENTENCE_COMPLETE = {
    mount(host, slide){
      const d = slide.data;
      const wrap = document.createElement("div");
      wrap.className = "sc-stage";
      wrap.innerHTML =
        '<div class="sc-scene">' + imgOrEmoji(d.scene_img, d.scene_emoji, "sc-img", "sc-emoji") + "</div>" +
        '<div class="sc-right">' +
          '<div class="sc-card">' +
            '<span class="ink-glyph sc-pre">' + d.sentence_pre + "</span>" +
            '<span class="sc-blank dd-zone"></span>' +
            '<span class="ink-glyph sc-post">' + d.sentence_post + "</span>" +
          "</div>" +
          '<div class="sc-opts"></div>' +
        "</div>";
      host.appendChild(wrap);

      const optRow = wrap.querySelector(".sc-opts");
      const blank = wrap.querySelector(".sc-blank");
      const card = wrap.querySelector(".sc-card");
      const scene = wrap.querySelector(".sc-scene");

      d.options.forEach(o => {
        const b = document.createElement("div");
        b.className = "sc-opt";
        b.dataset.word = o.word;
        if(o.audio) b.dataset.audio = o.audio;
        /* the WHOLE SENTENCE with this option in the blank. Hint 2 on this screen reads all
           three — the SME's stated exception, because this screen tests meaning, not the matra.
           Without it the rung plays three nulls and the child hears silence where the compare is. */
        if(o.sent) b.dataset.sent = o.sent;
        /* .ink-box, not a bare .ink-glyph. The engine centres every ink-glyph inside its PARENT,
           and the parent here is the whole option card — picture above, label below. Measured:
           the label was stamped translateY(-41px), straight onto the picture. Same trap as the
           MATRA_BUILD result word. Any word in a column needs this wrapper. */
        b.innerHTML = imgOrEmoji(o.img, o.emoji, "sc-optpic", "sc-optemoji") +
                      '<span class="ink-box"><span class="sc-optlbl ink-glyph">' +
                      o.word + "</span></span>";
        optRow.appendChild(b);
      });

      state.ownsAudio = true;
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      setNavActive(false);
      const rightOpt = ()=> [...optRow.children].find(x => x.dataset.word === d.answer);
      const hints = makeHints(slide, {
        host:  host,
        /* SME: "Use ONE wrong-attempt counter for this sentence blank. Switching between बैल and
           पैन must not reset the counter." */
        scope: ()=> "_",
        shake: (k, el)=>{ if(!el) return;
          el.classList.remove("sc-shake"); void el.offsetWidth; el.classList.add("sc-shake");
          setTimeout(()=> el.classList.remove("sc-shake"), 520); },

        /* HINT 2 — the sentence-completion EXCEPTION, and the notes say why: this screen tests
           meaning, so the hint reads the whole sentence with each option PREVIEWED in the blank,
           and highlights the matching detail in the scene. The preview is neutral — no success
           feedback — and the blank is emptied again afterwards. */
        hint2: (k, t, done)=> {
          scene.classList.add("sc-scenehl");
          sequence([...optRow.children].map(el => ({ clip: clip(el.dataset.sent), el: el })),
            (it)=>{
              blank.innerHTML = '<span class="ink-glyph sc-preview">' + it.el.dataset.word + "</span>";
              it.el.classList.add("is-reading");
            },
            ()=>{
              blank.innerHTML = "";                       // "restore the empty blank"
              scene.classList.remove("sc-scenehl");
              say(A(slide, "hint2"), done);
            });
        },

        /* HINT 3 — glow the answer and the blank, lock the other two, and wait.
           "Do not fill the blank automatically." */
        reveal: (k, t, done)=> {
          const r = rightOpt();
          [...optRow.children].forEach(x => x.classList.toggle("is-frozen", x !== r));
          if(r) r.classList.add("is-nudge");
          blank.classList.add("is-nudge");
          if(r) revealHand(r, slide);
          say(A(slide, "hint3") || A(slide, "hint2"), done);
        },
        idle:  ()=> pulseIdle(optRow)
      });

      const settle = (el)=>{
        state.locked = true;
        blank.classList.add("filled");
        blank.innerHTML = '<span class="ink-glyph sc-fill">' + d.answer + "</span>";
        hlWord(blank.querySelector(".sc-fill"), d.matra, { glow:true });
        el.classList.add("is-correct");
        card.classList.add("sc-done");
        if(typeof sfxCorrect === "function") sfxCorrect();
        if(typeof confettiCannon === "function") confettiCannon();
        if(typeof setSwMood === "function") setSwMood("celebrate");
        if(typeof stopNudge === "function") stopNudge();
        SwiftPAL.emit("sentence_complete", {
          slide_id: slide.id, phase: slide.phase, value: true,
          first_try: hints.total() === 0, attempts: hints.total() + 1,
          latency_ms: Date.now() - state.slideStart
        });
        hints.stop();
        const unlock = ()=>{ setNavActive(true);
          $("navBtn").onclick = ()=> completeSlide(hints.total() === 0); };
        /* 3rd-attempt win celebrates but says nothing — the lesson-wide rule */
        if(hints.revealed()) setTimeout(unlock, 900);
        else say(A(slide, "correct"), unlock);
      };

      /* DRAG, NOT TAP. The SME's note is explicit in two places — «the option card SNAPS INTO
         the blank space» and, on a miss, «option RETURNS TO ITS ORIGINAL POSITION». Neither
         sentence means anything for a tap. It also keeps the gesture consistent with every
         other card in the lesson. Tapping a card still SPEAKS it, which is how a child who
         cannot yet read `पैन` tells the options apart. */
      /* TAP-TO-FILL (data.tap_fill) — S01 review 2026-11-30: tap the option; prompt, the sentence
         with a pause at the blank (line_pre … line_post), then the option names; taps open after. */
      if(d.tap_fill){
        let armed = false;
        [...optRow.children].forEach(el => {
          el.classList.add("sc-tap");
          el.onclick = ()=>{
            if(!armed || state.locked || isPlaying || state.revealing) return;
            if(hints.revealed() && el !== rightOpt()){
              el.classList.remove("sc-shake"); void el.offsetWidth; el.classList.add("sc-shake"); return; }
            hints.touch();
            if(typeof sfxTap === "function") sfxTap();
            if(el.dataset.word === d.answer){ settle(el); return; }
            hints.wrong("_", el);
          };
        });
        const readOpts = (done)=> sequence([...optRow.children].map(el => ({ clip: clip(el.dataset.audio), el: el })),
          (it)=> it.el.classList.add("is-reading"), done);
        const mineSc = state.idx, ok = ()=> state.idx === mineSc;
        say(A(slide, "prompt"), ()=> ok() && say(A(slide, "line_pre"), ()=> ok() && setTimeout(()=> ok() && say(A(slide, "line_post"),
          ()=> ok() && readOpts(()=>{ if(ok()){ armed = true; hints.arm(); } })), 650)));
        return;
      }
      [...optRow.children].forEach(el => {
        el.onclick = ()=>{ hints.touch();
          if(!state.locked && !isPlaying && !state.revealing && el.dataset.audio)
            say(clip(el.dataset.audio), ()=>{}); };

        makeDraggable(el, (zone)=>{
          if(state.locked || state.revealing) return;
          if(!zone.classList.contains("sc-blank")) return;
          if(typeof sfxTap === "function") sfxTap();
          el.style.transform = "";
          if(el.dataset.word === d.answer){ settle(el); return; }
          if(hints.revealed()) return;                   // locked by Hint 3

          hints.wrong("_", el);
        });
      });

      say(A(slide, "prompt"), ()=> hints.arm());
    }
  };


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


  /* ================================================================================================
     «नाम वाले शब्द» — THE ROPE LOOK (SME review of 2026-11-30, HI03H05_L02_S01)
     Pearls, shells and the माला are gone. Every collection is now a ROPE with CLIPS and picture-and-
     word CARDS hanging from them. Inserted by patch_moti.py inside the train-module IIFE, so it uses
     the same helpers (say, sayAll, clip, makeHints, revealHand, sayLocked, lockInput, sequence…).

       rope kit        buildRope · ropeCard · hang · flyCopy
       no_heading      slide.data.no_heading hides the top heading and puts Swiftee lower left
       NAAM_MEET       cards slide along the rope into focus, word then category revealed on cue
       WORD_HUNT       rope at the top, sentence below, picture under it; auto (tutorial demo),
                       steps (guided ghost-tap, T3) or free hunt with the 3-rung ladder
       ROPE_TAP        three picture cards on the rope, tap the naming word (G1, G2)
       ROPE_SORT       drag picture cards onto clips: G4 one labelled rope, nouns only (distractors
                       stay in the tray); G5 three category clips, two cards each
       renderRopeLanding   title + rope + four cards entering one by one + a round ▶ play button

     CAPTURE RULE (engine fact 1 in this file's header): every screen is authored SETTLED — the
     final state is the default, and the live chain hides/moves things with classes containing
     "seq-hidden", which the review capture strips. Test screens never pre-paint an answer.
     ================================================================================================ */

  const _sc = ()=> parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--scale")) || 1;
  const _glyphs = (el)=>{ if(typeof centerAllGlyphs === "function") try { centerAllGlyphs(el); } catch(e){} };
  function shakeEl(el, cls){ if(!el) return; cls = cls || "rp-shake";
    el.classList.remove(cls); void el.offsetWidth; el.classList.add(cls);
    setTimeout(()=> el.classList.remove(cls), 520); }

  /* ---------------------------------------------------------------- no heading (T1–T3, G3, G5, G6) */
  function noHeadSync(i){
    const s = CARD.slides[i], st = document.getElementById("stage");
    if(st) st.classList.toggle("no-head", !!(s && s.data && s.data.no_heading));
  }
  /* the platform game overlay belongs to ONE slide; any mount removes it */
  function gameTeardown(){
    document.querySelectorAll(".pg-box").forEach(b => b.remove());
    const st = document.getElementById("stage"); if(st) st.classList.remove("game-on");
    if(window.__pgMsg){ window.removeEventListener("message", window.__pgMsg); window.__pgMsg = null; }
  }
  (function wrapMount(){
    try {
      if(typeof mountSlide !== "function" || mountSlide.__rope) return;
      const orig = mountSlide;
      const w = function(i){ gameTeardown(); noHeadSync(i); return orig.apply(this, arguments); };
      w.__rope = true;
      mountSlide = w;              // the engine's own calls resolve the global binding -> this wrapper
    } catch(e){}
  })();

  /* ---------------------------------------------------------------- rope kit */
  /* A quadratic rope across the box: y(t) = top + 4·sag·t(1−t), x(t) = t (linear for a symmetric
     control point), so a clip at x sits exactly on the drawn line. */
  const ROPE_TOP = 14;
  const ropeY = (t, sag)=> ROPE_TOP + 4 * sag * t * (1 - t);
  function buildRope(host, opts){
    const n = opts.n || 0, sag = (opts.sag != null) ? opts.sag : 22;
    const xs = opts.xs || Array.from({ length: n }, (_, i) => (i + 0.5) / n);
    const el = document.createElement("div");
    el.className = "rp-rope" + (opts.cls ? " " + opts.cls : "");
    const d = "M0 " + ROPE_TOP + " Q500 " + (ROPE_TOP + 2 * sag) + " 1000 " + ROPE_TOP;
    el.innerHTML = '<svg class="rp-svg" viewBox="0 0 1000 80" preserveAspectRatio="none" aria-hidden="true">' +
      '<path class="rp-guide" d="' + d + '"/><path class="rp-line" pathLength="1000" d="' + d + '"/></svg>' +
      '<span class="rp-knot rp-knot-l"></span><span class="rp-knot rp-knot-r"></span>';
    if(opts.label){
      const lb = document.createElement("div");
      lb.className = "rp-ropelabel";
      lb.innerHTML = '<span class="ink-glyph">' + opts.label + "</span>";
      el.appendChild(lb);
    }
    const slots = xs.map((x, i) => {
      const s = document.createElement("div");
      s.className = "rp-slot" + (opts.ghost ? " rp-ghost-on" : "");
      s.style.left = (x * 100) + "%";
      s.style.top = (ropeY(x, sag) - 10) + "px";
      const cl = opts.clipLabels && opts.clipLabels[i];
      const clText = cl && typeof cl === "object" ? cl.text : cl;
      const clPic = cl && typeof cl === "object" && (cl.img || cl.emoji)
        ? '<span class="rp-clpic">' + imgOrEmoji(cl.img, cl.emoji, "rp-climg", "rp-clemoji") + "</span>" : "";
      s.innerHTML = (clText
                      ? '<span class="rp-cliplabel' + (clPic ? " has-pic" : "") + '">' + clPic + '<span class="ink-box"><span class="ink-glyph">' + clText + "</span></span></span>" : "") +
                    '<span class="rp-clip" aria-hidden="true"><i></i></span>' +
                    '<div class="rp-hang"></div>';
      el.appendChild(s);
      return { el: s, hang: s.querySelector(".rp-hang"), x: x };
    });
    host.appendChild(el);
    const line = el.querySelector(".rp-line");
    /* how much of the rope is DRAWN (0..1) — hunts grow it clip by clip; others draw it in full */
    function setProgress(f){ line.style.strokeDashoffset = String(Math.round(1000 * (1 - Math.max(0, Math.min(1, f))))); }
    setProgress(opts.progress != null ? opts.progress : 1);
    return { el, slots, xs, sag, setProgress, line };
  }
  /* a picture-and-word card; any part may be missing */
  function ropeCard(o){
    const c = document.createElement("div");
    const pic = !!(o.img || o.emoji);
    c.className = "rp-card" + (pic ? " has-pic" : " no-pic") + (o.cls ? " " + o.cls : "");
    c.innerHTML = (pic ? '<span class="rp-pic">' + imgOrEmoji(o.img, o.emoji, "rp-img", "rp-emoji") + "</span>" : "") +
      '<span class="ink-box rp-wbox"><span class="rp-word ink-glyph">' + o.word + "</span></span>" +
      (o.cat ? '<span class="rp-cat rp-k-' + catKey(o.cat) + '">' + o.cat + "</span>" : "");
    return c;
  }
  const CATS = { "व्यक्ति": "p", "जानवर": "a", "चीज़": "t", "जगह": "l", "काम": "k" };
  const catKey = (c)=> CATS[c] || "x";
  function hang(slot, card, swing){
    slot.hang.appendChild(card);
    slot.el.classList.add("rp-full");
    if(swing !== false){ card.classList.remove("rp-swing"); void card.offsetWidth; card.classList.add("rp-swing"); }
    _glyphs(card);
  }
  /* fly a word copy from `fromEl` to `toEl` inside `box` (position:relative), then call done */
  function flyCopy(box, fromEl, toEl, word, done){
    try {
      const sc = _sc(), B = box.getBoundingClientRect(), a = fromEl.getBoundingClientRect(), b = toEl.getBoundingClientRect();
      const g = document.createElement("div");
      g.className = "rp-fly";
      g.innerHTML = '<span class="ink-glyph">' + word + "</span>";
      g.style.left = ((a.left - B.left + a.width / 2) / sc) + "px";
      g.style.top = ((a.top - B.top + a.height / 2) / sc) + "px";
      box.appendChild(g);
      void g.offsetWidth;
      g.style.left = ((b.left - B.left + b.width / 2) / sc) + "px";
      g.style.top = ((b.top - B.top + b.height / 2) / sc) + "px";
      setTimeout(()=>{ g.remove(); done(); }, 470);
    } catch(e){ done(); }
  }
  /* `sequence` bound to the slide that started it: leaving the slide stops the read-through
     (a name list must never keep talking over the next screen) */
  function liveSeq(items, before, done){
    const mine = state.idx;
    let i = 0;
    const unlit = ()=> document.querySelectorAll(".is-reading").forEach(n => n.classList.remove("is-reading"));
    (function step(){
      if(state.idx !== mine) return;
      unlit();
      if(i >= items.length){ if(done) done(); return; }
      const it = items[i++];
      if(before) before(it);
      say(it.clip, ()=> setTimeout(step, 220));
    })();
  }
  const pop = ()=>{ if(typeof sfxPopSoft === "function") sfxPopSoft(); };
  const sparkle = ()=>{ if(typeof sfxSparkle === "function") sfxSparkle(); };

  /* ================================================================ NAAM_MEET (rope) */
  /* Page 2. Zero input. One rope; each card slides in from the right along the rope into the
     FOCUS spot (picture only), the word appears as the VO names it, the category as the VO says
     it, then the card moves LEFT to its place. Placed cards stay; only the current one glows.
     When all four are up the row re-centres. The rule line was removed by the SME.
       data: { cards:[{cat, word, img, emoji, audio_word, audio}] }
     Focus spot: right of the compact row, so an arriving card never crosses a placed one. */
  SlideModules.NAAM_MEET = {
    mount(host, slide){
      noHeadSync(state.idx);
      const d = slide.data, n = d.cards.length;
      const wrap = document.createElement("div");
      wrap.className = "nm-stage";
      host.appendChild(wrap);
      const SAG = 20;
      const rope = buildRope(wrap, { n: 0, sag: SAG, cls: "rp-meet" });
      const fin = d.cards.map((_, i) => (i + 0.5) / n);
      const work = d.cards.map((_, i) => 0.09 + i * 0.165);
      const FOCUS = 0.84;
      const cards = d.cards.map((c, i) => {
        const f = document.createElement("div");
        f.className = "nm-float";
        f.style.setProperty("--fx", (fin[i] * 100) + "%");  f.style.setProperty("--fy", (ropeY(fin[i], SAG) - 10) + "px");
        f.style.setProperty("--wx", (work[i] * 100) + "%"); f.style.setProperty("--wy", (ropeY(work[i], SAG) - 10) + "px");
        f.style.setProperty("--ox", (FOCUS * 100) + "%");   f.style.setProperty("--oy", (ropeY(FOCUS, SAG) - 10) + "px");
        f.innerHTML = '<span class="rp-clip" aria-hidden="true"><i></i></span>';
        const card = ropeCard({ word: c.word, img: c.img, emoji: c.emoji, cat: c.cat, cls: "nm-card" });
        f.appendChild(card);
        rope.el.appendChild(f);
        return f;
      });
      _glyphs(wrap);

      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");
      const done = ()=>{
        state.demoRunning = false;
        cards.forEach(f => { f.className = "nm-float"; });
        state.replayAudio = ()=> sayAll(d.cards.reduce((a, c)=> a.concat([clip(c.audio_word), clip(c.audio)]), []), ()=>{});
        $("navBtn").onclick = ()=> completeSlide(true);
        setNavActive(true);
      };
      /* live chain: everything starts off-stage; word + category hidden */
      cards.forEach(f => f.classList.add("nm-seq-hidden-off", "nm-seq-hidden-w", "nm-seq-hidden-c"));
      let k = 0;
      const mine = state.idx;
      const live = ()=> state.idx === mine;
      const next = ()=>{
        if(!live()) return;
        if(k >= n){
          cards.forEach(f => f.classList.remove("nm-seq-hidden-work", "is-on"));   // re-centre the row
          sparkle();
          setTimeout(()=>{ if(live()) done(); }, 700);
          return;
        }
        const i = k++, f = cards[i], c = d.cards[i];
        cards.forEach(x => x.classList.remove("is-on"));
        f.classList.remove("nm-seq-hidden-off"); f.classList.add("nm-seq-hidden-focus", "is-on");
        pop();
        setTimeout(()=>{
          if(!live()) return;
          f.classList.remove("nm-seq-hidden-w"); _glyphs(f);
          say(clip(c.audio_word), ()=>{
            if(!live()) return;
            f.classList.remove("nm-seq-hidden-c");
            say(clip(c.audio), ()=>{
              if(!live()) return;
              f.classList.remove("nm-seq-hidden-focus"); f.classList.add("nm-seq-hidden-work");
              setTimeout(next, 650);
            });
          });
        }, 700);
      };
      say(A(slide, "prompt"), ()=> setTimeout(next, 200));
      setTimeout(()=>{ if(live() && state.demoRunning) done(); }, 60000);
    }
  };

  /* ================================================================ WORD_HUNT (rope) */
  /* Pages 3, 4, 7, 10. The collection rope is at the TOP with one empty clip per naming word;
     the sentence/story sits below it and the picture under the sentence (or beside a multi-line
     story). The rope is drawn clip by clip as words are found; a COPY of each found word flies up
     and hangs on the next clip — the word itself stays in the sentence, highlighted.

       data: { tokens:[{w, t?, cat?, audio?, why?, reveal?} | {br:true}], scene_img?, scene_emoji?,
               auto?, demo?:[{i, audio}],                       // Page 3 — the tutorial demo
               steps?:[{i, ask, early, explain}], after?:[{i, audio}],   // Page 4 — guided ghost-tap
               hint3_hand? }
       audio: prompt?, line, summary? (auto/steps), hint1, hint2, correct (free hunt) */
  SlideModules.WORD_HUNT = {
    mount(host, slide){
      noHeadSync(state.idx);
      const d = slide.data, a = slide.audio || {};
      const lines = d.tokens.filter(t => t.br).length + 1;
      const wrap = document.createElement("div");
      wrap.className = "wh-stage" + (lines > 1 ? " wh-multi" : " wh-single");
      host.appendChild(wrap);
      const targets = d.tokens.map((t, i) => (t.t ? i : -1)).filter(i => i >= 0);
      const nT = targets.length;
      const xs = targets.map((_, k) => (k + 0.5) / nT);
      const rope = buildRope(wrap, { n: nT, xs: xs, sag: nT > 3 ? 16 : 20, ghost: true, progress: 0, cls: "rp-hunt rp-n" + nT });

      const body = document.createElement("div");
      body.className = "wh-body";
      wrap.appendChild(body);
      const card = document.createElement("div");
      card.className = "wh-card";
      let line = document.createElement("div"); line.className = "wh-line";
      const chips = [];
      d.tokens.forEach((t, i) => {
        if(t.br){ card.appendChild(line); line = document.createElement("div"); line.className = "wh-line"; return; }
        const sp = document.createElement("span");
        sp.className = "wh-w";
        sp.dataset.i = String(i);
        sp.innerHTML = '<span class="ink-box"><span class="wh-txt ink-glyph">' + t.w + "</span></span>" +
                       (t.cat ? '<span class="wh-cat wh-cat-off rp-k-' + catKey(t.cat) + '">' + t.cat + "</span>" : "");
        line.appendChild(sp);
        chips[i] = sp;
      });
      card.appendChild(line);
      let scene = null;
      if(d.scene_img || d.scene_emoji){
        scene = document.createElement("div");
        scene.className = "wh-scene";
        scene.innerHTML = imgOrEmoji(d.scene_img, d.scene_emoji, "wh-simg", "wh-semoji");
      }
      if(lines > 1 && scene){ body.appendChild(scene); body.appendChild(card); }
      else { body.appendChild(card); if(scene) body.appendChild(scene); }

      state.ownsAudio = true;
      setNavActive(false);
      const mine = state.idx;
      const live = ()=> state.idx === mine;
      let found = 0;
      const isFound = (i)=> chips[i] && chips[i].classList.contains("wh-hit");
      const ropeAt = (k)=> (k >= nT ? 1 : Math.min(1, xs[k - 1] + 0.5 / nT * 0.35));
      /* mark the word found and hang its copy on the next free clip */
      function collect(i, animate, cb){
        const c = chips[i], slot = rope.slots[found];
        c.classList.add("wh-hit");
        const cat = c.querySelector(".wh-cat"); if(cat) cat.classList.remove("wh-cat-off", "wh-seq-hidden");
        found++;
        const k = found;
        const put = ()=>{
          if(slot){
            const rc = ropeCard({ word: d.tokens[i].w.replace(/[।,?!]/g, ""), cat: d.tokens[i].cat, cls: "wh-rcard" });
            hang(slot, rc, animate !== false);
          }
          rope.setProgress(ropeAt(k));
          pop();
          if(cb) cb();
        };
        if(animate !== false && slot) flyCopy(wrap, c, slot.el, d.tokens[i].w.replace(/[।,?!]/g, ""), put);
        else put();
      }
      const markNot = (i)=>{ const c = chips[i]; if(!c) return; c.classList.add("wh-not");
        const cat = c.querySelector(".wh-cat"); if(cat) cat.classList.remove("wh-cat-off", "wh-seq-hidden"); };
      _glyphs(wrap);

      /* ---------------- AUTO: the tutorial demo (Page 3) ---------------- */
      if(d.auto){
        state.demoRunning = true;
        if(typeof setSwMood === "function") setSwMood("teach");
        const steps = d.demo || [];
        /* settled for a frozen capture: the demo's end state is painted, then hidden by
           *seq-hidden* classes the live chain removes */
        steps.forEach(s => { const c = chips[s.i]; if(!c) return;
          const cat = c.querySelector(".wh-cat"); if(cat){ cat.classList.remove("wh-cat-off"); cat.classList.add("wh-seq-hidden"); }
          c.classList.add(d.tokens[s.i].t ? "wh-hit" : "wh-not", d.tokens[s.i].t ? "wh-seq-hidden-hit" : "wh-seq-hidden-not"); });
        targets.forEach((ti, k) => {
          const rc = ropeCard({ word: d.tokens[ti].w.replace(/[।,?!]/g, ""), cat: d.tokens[ti].cat, cls: "wh-rcard rp-seq-hidden-card" });
          hang(rope.slots[k], rc, false);
        });
        rope.setProgress(1); rope.el.classList.add("rp-seq-hidden-line");
        const preHung = rope.slots.map(s => s.hang.firstChild);
        const finish = ()=>{
          state.demoRunning = false;
          state.replayAudio = ()=> say(A(slide, "line") || A(slide, "prompt"), ()=>{});
          $("navBtn").onclick = ()=> completeSlide(true);
          setNavActive(true);
        };
        let k = 0, pk = 0;
        const step = ()=>{
          if(!live()) return;
          wrap.querySelectorAll(".wh-w.is-reading").forEach(x => x.classList.remove("is-reading"));
          if(k >= steps.length){ say(A(slide, "summary"), ()=> setTimeout(()=>{ if(live()) finish(); }, 300)); return; }
          const s = steps[k++], c = chips[s.i];
          if(c){
            c.classList.add("is-reading");
            c.classList.remove("wh-seq-hidden-hit", "wh-seq-hidden-not");
            const cat = c.querySelector(".wh-cat"); if(cat) cat.classList.remove("wh-seq-hidden");
            if(d.tokens[s.i].t && preHung[pk]){
              const slotEl = rope.slots[pk].el, rc = preHung[pk];
              pk++;
              const kk = pk;
              if(kk === 1){ rope.el.classList.remove("rp-seq-hidden-line"); rope.setProgress(0); }
              flyCopy(wrap, c, slotEl, d.tokens[s.i].w.replace(/[।,?!]/g, ""), ()=>{
                rc.classList.remove("rp-seq-hidden-card"); rc.classList.remove("rp-swing"); void rc.offsetWidth; rc.classList.add("rp-swing");
                rope.setProgress(ropeAt(kk)); pop(); });
            }
          }
          say(clip(s.audio), ()=> setTimeout(step, 380));
        };
        say(A(slide, "prompt"), ()=>{ if(!live()) return; say(A(slide, "line"), ()=>{ if(live()) setTimeout(step, 300); }); });
        setTimeout(()=>{ if(live() && state.demoRunning){
          wrap.querySelectorAll('[class*="seq-hidden"]').forEach(e => e.className = e.className.replace(/\S*seq-hidden\S*/g, "").trim());
          rope.setProgress(1); finish(); } }, 60000);
        return;
      }

      /* ---------------- STEPS: guided ghost-tap (Page 4) ----------------
         The child taps the word the VO asks for, with a ghost hand on it from the start (the
         explicit guided exception to the Hint-3-only hand). A tap on a LATER naming word is not an
         error: «अभी बंदर पर टैप कीजिए।». A tap on a non-name shakes it, a soft error cue, and the
         current request is repeated. Nothing is selected for the child, and there is no 3-rung
         ladder on this page. */
      if(d.steps){
        state.replayAudio = ()=>{ if(cur) say(clip(cur.ask), ()=> showHand()); };
        let k = -1, cur = null, busy = true;
        const showHand = ()=>{ if(cur && live() && chips[cur.i]) { if(typeof pointNudgeAt === "function") pointNudgeAt(chips[cur.i], true); } };
        const hideHand = ()=>{ if(typeof stopNudge === "function") stopNudge(); };
        const ask = ()=>{ busy = true; say(clip(cur.ask), ()=>{ if(!live()) return; busy = false; showHand(); }); };
        const nextStep = ()=>{
          if(!live()) return;
          k++;
          if(k >= d.steps.length){ cur = null; afterSteps(); return; }
          cur = d.steps[k];
          ask();
        };
        const afterSteps = ()=>{
          busy = true;
          const list = (d.after || []).slice();
          (function go(){
            if(!live()) return;
            if(!list.length){
              say(A(slide, "summary"), ()=>{
                if(!live()) return;
                state.locked = true;
                if(typeof setSwMood === "function") setSwMood("celebrate");
                SwiftPAL.emit("word_hunt_complete", { slide_id: slide.id, phase: slide.phase, guided: true,
                  first_try: true, attempts: 1, latency_ms: Date.now() - state.slideStart });
                state.replayAudio = ()=> say(A(slide, "line"), ()=>{});
                $("navBtn").onclick = ()=> completeSlide(true);
                setNavActive(true);
              });
              return;
            }
            const it = list.shift(), c = chips[it.i];
            if(c){ c.classList.add("is-reading"); markNot(it.i); }
            say(clip(it.audio), ()=>{ if(c) c.classList.remove("is-reading"); setTimeout(go, 250); });
          })();
        };
        chips.forEach((c, i) => { if(!c) return;
          c.onclick = ()=>{
            if(busy || !cur || state.locked || isPlaying || state.revealing) return;
            if(isFound(i)) return;
            if(typeof sfxTap === "function") sfxTap();
            if(i === cur.i){
              busy = true; hideHand();
              c.classList.add("is-reading");
              SwiftPAL.emit("word_hunt_found", { slide_id: slide.id, word: d.tokens[i].w, guided: true });
              collect(i, true);
              sparkle();
              say(clip(cur.explain), ()=>{ c.classList.remove("is-reading"); setTimeout(nextStep, 300); });
            } else if(d.tokens[i].t){
              busy = true; hideHand();
              say(clip(cur.early), ()=>{ if(!live()) return; busy = false; showHand(); });
            } else {
              busy = true;
              shakeEl(c, "wh-shake");
              if(typeof sfxWrongSoft === "function") sfxWrongSoft();
              SwiftPAL.emit("answer_wrong", { slide_id: slide.id, phase: slide.phase, item: d.tokens[i].w, guided: true });
              setTimeout(()=> ask(), 450);
            }
          };
        });
        say(A(slide, "line"), ()=>{ if(live()) setTimeout(nextStep, 250); });
        return;
      }

      /* ---------------- FREE HUNT with the 3-rung ladder (Pages 7, 10) ----------------
         one wrong-tap counter for the screen; Hint 2 explains why THAT word is not a name; Hint 3
         glows the next unfound target (sentence order), freezes the rest, hand, waits. */
      state.replayAudio = ()=> say(A(slide, "line") || A(slide, "prompt"), ()=>{});
      let revealFor = -1, armed = false;
      const unfreeze = ()=> chips.forEach(c => c && c.classList.remove("wh-frozen", "wh-nudge"));
      const hints = makeHints(slide, {
        host: host,
        scope: ()=> "_",
        shake: (k, i)=> shakeEl(chips[i], "wh-shake"),
        hint2: (k, i, done)=>{
          const t = d.tokens[i] || {}, c = chips[i];
          if(c) c.classList.add("is-reading");
          const after = ()=>{ if(c) c.classList.remove("is-reading"); say(A(slide, "hint2"), done); };
          if(t.why) say(clip(t.why), after); else after();
        },
        reveal: (k, i, done)=>{
          const ti = targets.find(x => !isFound(x));
          if(ti == null){ done(); return; }
          revealFor = ti;
          chips.forEach((c, n) => { if(c && n !== ti && !isFound(n)) c.classList.add("wh-frozen"); });
          chips[ti].classList.add("wh-nudge");
          revealHand(chips[ti], slide);
          say(clip(d.tokens[ti].reveal) || A(slide, "hint3") || A(slide, "hint2"), done);
        },
        idle: ()=> pulseIdle(card)
      });
      chips.forEach((c, i) => { if(!c) return;
        c.onclick = ()=>{
          if(!armed || state.locked || isPlaying || state.revealing) return;
          if(isFound(i)) return;
          if(revealFor >= 0 && i !== revealFor){ shakeEl(c, "wh-shake"); return; }
          hints.touch();
          if(typeof sfxTap === "function") sfxTap();
          if(d.tokens[i].t){
            const wasReveal = (revealFor === i);
            revealFor = -1; unfreeze();
            if(typeof stopNudge === "function") stopNudge();
            lockInput(host, true);
            collect(i, true, ()=>{});
            sparkle();
            SwiftPAL.emit("word_hunt_found", { slide_id: slide.id, word: d.tokens[i].w });
            if(found >= nT){
              state.locked = true;
              hints.stop();
              rope.el.classList.add("rp-done");
              if(typeof sfxCorrect === "function") sfxCorrect();
              if(typeof setSwMood === "function") setSwMood("celebrate");
              SwiftPAL.emit("word_hunt_complete", { slide_id: slide.id, phase: slide.phase,
                first_try: hints.total() === 0, attempts: hints.total() + 1,
                latency_ms: Date.now() - state.slideStart });
              const unlock = ()=>{ if(!live()) return; lockInput(host, false); setNavActive(true);
                $("navBtn").onclick = ()=> completeSlide(hints.total() === 0); };
              /* the found word is spoken, then the praise — silent if Hint 3 named this last word */
              say(clip(d.tokens[i].audio), ()=>{ if(wasReveal) setTimeout(unlock, 700);
                else say(A(slide, "correct"), unlock); });
            } else {
              say(clip(d.tokens[i].audio), ()=>{ if(live()) lockInput(host, false); });
              setTimeout(()=>{ if(live()) lockInput(host, false); }, 8000);
            }
          } else {
            hints.wrong("_", i);
          }
        };
      });
      say(A(slide, "prompt"), ()=>{ if(!live()) return; say(A(slide, "line"), ()=>{ if(!live()) return; armed = true; hints.arm(); }); });
    }
  };

  /* ================================================================ ROPE_TAP */
  /* Pages 5, 6: three picture-and-word cards on the rope; tap the naming word.
       data: { cards:[{word, img, emoji, audio, correct?}], hint3_hand }
       audio: prompt, hint1, hint2, hint3, correct
     Prompt, then the three names read in order; taps open only after that. One counter. */
  SlideModules.ROPE_TAP = {
    mount(host, slide){
      noHeadSync(state.idx);
      const d = slide.data, ci = d.cards.findIndex(c => c.correct);
      const wrap = document.createElement("div");
      wrap.className = "rt-stage";
      host.appendChild(wrap);
      const rope = buildRope(wrap, { n: d.cards.length, sag: 18, cls: "rp-tap" });
      const cards = d.cards.map((c, i) => {
        const k = ropeCard({ word: c.word, img: c.img, emoji: c.emoji, cls: "rt-card" });
        hang(rope.slots[i], k);
        return k;
      });
      state.ownsAudio = true; setNavActive(false);
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      const readAll = (done)=> liveSeq(d.cards.map((c, i) => ({ clip: clip(c.audio), el: cards[i] })),
        (it)=> it.el.classList.add("is-reading"), done);
      let armed = false;
      const hints = makeHints(slide, {
        host: host, scope: ()=> "_",
        shake: (k, i)=> shakeEl(cards[i]),
        hint2: (k, t, done)=> readAll(()=> say(A(slide, "hint2"), done)),
        reveal: (k, t, done)=>{
          cards.forEach((c, i) => { if(i !== ci) c.classList.add("is-frozen"); });
          cards[ci].classList.add("is-nudge");
          revealHand(cards[ci], slide);
          say(A(slide, "hint3") || A(slide, "hint2"), done);
        },
        idle: ()=> pulseIdle(wrap)
      });
      cards.forEach((c, i) => {
        c.classList.add("is-tappable");
        c.onclick = ()=>{
          if(!armed || state.locked || isPlaying || state.revealing) return;
          if(i !== ci && hints.revealed()){ shakeEl(c); return; }
          hints.touch();
          if(typeof sfxTap === "function") sfxTap();
          if(i === ci){
            const silent = hints.revealed();
            state.locked = true; hints.stop();
            if(typeof stopNudge === "function") stopNudge();
            c.classList.remove("is-nudge"); c.classList.add("is-correct");
            cards.forEach((x, n) => { if(n !== ci) x.classList.add("is-done-other"); });
            sparkle(); if(typeof sfxCorrect === "function") sfxCorrect();
            if(typeof setSwMood === "function") setSwMood("celebrate");
            SwiftPAL.emit("train_tap_first_try", { slide_id: slide.id, phase: slide.phase, value: true,
              first_try: hints.total() === 0, attempts: hints.total() + 1, latency_ms: Date.now() - state.slideStart });
            const mineT = state.idx;
            const unlock = ()=>{ if(state.idx !== mineT) return; setNavActive(true); $("navBtn").onclick = ()=> completeSlide(hints.total() === 0); };
            if(silent) setTimeout(unlock, 900); else say(A(slide, "correct"), unlock);
          } else {
            hints.wrong("_", i);
          }
        };
      });
      const mineTap = state.idx;
      say(A(slide, "prompt"), ()=>{ if(state.idx !== mineTap) return; readAll(()=>{ armed = true; hints.arm(); }); });
    }
  };

  /* ================================================================ ROPE_SORT */
  /* Pages 8, 9: drag picture-and-word cards onto rope clips.
       data: { rope_label?, clips:[{key, label?, cap}], cards:[{word, img, emoji, audio, bin|null,
               correct?, reveal?, keep?}], hint3_hand }
       audio: prompt, hint1, hint2
     A card with bin:null is a distractor (Page 8: action words) — it never needs a place and stays
     in the tray; the screen is done when every card WITH a bin is clipped. One counter PER CARD.
       wrong 1  shake, back to the tray, hint1
       wrong 2  read only that word, then hint2
       wrong 3  a naming card: glow it + its clip, hand, only that card + clip accept, its reveal line
                a distractor: its «… इसे नीचे रहने दीजिए।» line, then guide the first remaining
                naming card in tray order as above
     A drop outside the clips, on a full clip, or a tap (name only) is never counted. */
  SlideModules.ROPE_SORT = {
    mount(host, slide){
      noHeadSync(state.idx);
      const d = slide.data;
      const wrap = document.createElement("div");
      wrap.className = "rs-stage rs-n" + d.clips.length;
      host.appendChild(wrap);
      const rope = buildRope(wrap, { n: d.clips.length, sag: 14, label: d.rope_label,
        clipLabels: d.clips.map(c => (c.img || c.emoji) ? { text: c.label || "", img: c.img, emoji: c.emoji } : (c.label || "")), cls: "rp-sort" + (d.rope_label ? " rp-labelled" : "") + (d.clips.some(c => c.img || c.emoji) ? " rp-piclabels" : "") });
      const zones = rope.slots.map((s, i) => {
        const z = s.hang;
        z.classList.add("dd-zone", "rs-zone");
        z.dataset.key = d.clips[i].key; z.dataset.cap = String(d.clips[i].cap || 1);
        for(let p = 0; p < (d.clips[i].cap || 1); p++){
          const pt = document.createElement("div"); pt.className = "rs-pt"; z.appendChild(pt);
        }
        return z;
      });
      const tray = document.createElement("div");
      tray.className = "rs-tray";
      wrap.appendChild(tray);
      const tiles = d.cards.map((c, i) => {
        const cell = document.createElement("div"); cell.className = "rs-cell";
        const t = ropeCard({ word: c.word, img: c.img, emoji: c.emoji, cls: "rs-card" });
        t.dataset.idx = String(i);
        cell.appendChild(t); tray.appendChild(cell);
        return t;
      });
      _glyphs(wrap);

      state.ownsAudio = true; setNavActive(false);
      state.replayAudio = ()=> say(A(slide, "prompt"), ()=>{});
      const need = d.cards.map((c, i) => (c.bin ? i : -1)).filter(i => i >= 0);
      const placed = new Set();
      let guide = -1, guideZone = null, armed = false;
      const freeZoneFor = (key)=> zones.find(z => z.dataset.key === key && !z.classList.contains("filled"));
      const unguide = ()=>{
        guide = -1; guideZone = null;
        tiles.forEach(t => t.classList.remove("is-frozen", "is-nudge"));
        zones.forEach(z => z.classList.remove("is-nudge"));
      };
      const hints = makeHints(slide, {
        host: host,
        scope: (k)=> String(k),
        shake: (k)=> shakeEl(tiles[k]),
        hint2: (k, t, done)=>{
          const el = tiles[k]; el.classList.add("is-reading");
          say(clip(d.cards[k].audio), ()=>{ el.classList.remove("is-reading"); say(A(slide, "hint2"), done); });
        },
        reveal: (k, t, done)=>{
          const pre = [];
          let tgt = k;
          if(!d.cards[k].bin){
            if(d.cards[k].keep) pre.push(clip(d.cards[k].keep));
            tgt = need.find(i => !placed.has(i));
          }
          if(tgt == null){ sayAll(pre, done); return; }
          const z = freeZoneFor(d.cards[tgt].bin);
          guide = tgt; guideZone = z;
          tiles.forEach((el, i) => { if(i !== tgt && !placed.has(i)) el.classList.add("is-frozen"); });
          tiles[tgt].classList.add("is-nudge");
          if(z) z.classList.add("is-nudge");
          revealHand(tiles[tgt], slide);
          sayAll(pre.concat([clip(d.cards[tgt].reveal)]), done);
        },
        idle: ()=> pulseIdle(tray)
      });
      function place(i, zone){
        const t = tiles[i];
        const pt = [...zone.querySelectorAll(".rs-pt")].find(p => !p.firstChild);
        (pt || zone).appendChild(t);
        t.classList.add("snapped", "rs-placed");
        t.style.transform = "";
        t.classList.remove("rp-swing"); void t.offsetWidth; t.classList.add("rp-swing");
        placed.add(i);
        if(zone.querySelectorAll(".rs-placed").length >= (+zone.dataset.cap || 1)) zone.classList.add("filled");
        _glyphs(t);
      }
      function onDrop(zone, tile){
        if(!armed || state.locked || state.revealing) return;
        const i = +tile.dataset.idx, c = d.cards[i];
        if(placed.has(i)) return;
        if(guide >= 0 && (i !== guide || (guideZone && zone !== guideZone))){ shakeEl(tile); return; }
        hints.touch();
        if(c.bin && c.bin === zone.dataset.key){
          const wasGuided = (guide === i) || hints.revealed(String(i));
          unguide();
          if(typeof stopNudge === "function") stopNudge();
          place(i, zone);
          sparkle();
          SwiftPAL.emit("matra_sort_item", { slide_id: slide.id, word: c.word, first_try: hints.at(String(i)) === 0 });
          const all = need.every(n => placed.has(n));
          if(all){
            state.locked = true; hints.stop();
            if(typeof sfxCorrect === "function") sfxCorrect();
            if(typeof setSwMood === "function") setSwMood("celebrate");
            rope.el.classList.add("rp-done");
            tiles.forEach((el, n) => { if(!placed.has(n)) el.classList.add("is-done-other"); });
            SwiftPAL.emit("matra_sort_first_try", { slide_id: slide.id, phase: slide.phase, value: true,
              first_try: hints.total() === 0, attempts: hints.total() + 1, latency_ms: Date.now() - state.slideStart });
            const unlock = ()=>{ if(state.idx !== mineIdx) return; setNavActive(true); $("navBtn").onclick = ()=> completeSlide(hints.total() === 0); };
            if(wasGuided) setTimeout(unlock, 900); else say(clip(c.correct), unlock);   // no completion VO
          } else if(!wasGuided){
            sayLocked(host, clip(c.correct), ()=>{});
          }
        } else {
          hints.wrong(i, i);
        }
      }
      tiles.forEach((t, i) => {
        makeDraggable(t, onDrop, {
          onTap: ()=>{ if(armed && !state.locked && !isPlaying && !state.revealing && !placed.has(i))
                         sayLocked(host, clip(d.cards[i].audio), ()=>{}); }
        });
      });
      /* prompt, then every card's name in tray order; no grabs until the names are read */
      const mineIdx = state.idx;
      lockInput(host, true);
      say(A(slide, "prompt"), ()=> state.idx !== mineIdx ? null : liveSeq(d.cards.map((c, i) => ({ clip: clip(c.audio), el: tiles[i] })),
        (it)=> it.el.classList.add("is-reading"),
        ()=>{ if(state.idx !== mineIdx) return; lockInput(host, false); armed = true; hints.arm(); }));
      setTimeout(()=>{ if(state.idx === mineIdx && !armed){ lockInput(host, false); armed = true; hints.arm(); } }, 30000);
    }
  };


  /* ================================================================ PLATFORM_GAME (round 3) */
  /* After «अब आपकी बारी!»: the run-and-jump game (Game.html) fills the whole stage in an iframe.
     The lesson card is the single source of its words, pictures and VO: when the game says
     "ready" it gets slide.data by postMessage. The game reports its events (correct/wrong cards,
     falls, stages) as SwiftPAL signals; «आगे» inside the game sends "complete", which completes
     this slide and opens the celebration. */
  SlideModules.PLATFORM_GAME = {
    mount(host, slide){
      noHeadSync(state.idx);
      gameTeardown();
      const d = slide.data, mine = state.idx;
      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      $("navBtn").style.display = "none";
      if(typeof stopAudio === "function") try { stopAudio(); } catch(e){}
      const st = document.getElementById("stage");
      st.classList.add("game-on");
      const box = document.createElement("div");
      box.className = "pg-box";
      const fr = document.createElement("iframe");
      fr.className = "pg-frame";
      fr.title = "खेल";
      fr.setAttribute("allow", "autoplay");
      fr.src = d.src + "?embed=1";
      box.appendChild(fr);
      st.appendChild(box);
      const send = ()=>{ try { fr.contentWindow.postMessage({ type: "swiftpal-game-config", config: d }, "*"); } catch(e){} };
      window.__pgMsg = (e)=>{
        const m = e.data;
        if(!m || m.type !== "swiftpal-game" || state.idx !== mine) return;
        if(m.event === "ready"){ send(); return; }
        const p = Object.assign({ slide_id: slide.id, phase: slide.phase }, m); delete p.type;
        SwiftPAL.emit("game_" + m.event, p);
        if(m.event === "complete"){
          /* the game's own treasure panel + final line play first (about 4 s), then the celebration */
          setTimeout(()=>{ if(state.idx !== mine) return;
            state.demoRunning = false;
            gameTeardown();
            $("navBtn").style.display = "";
            completeSlide(true); }, 4200);
        }
      };
      window.addEventListener("message", window.__pgMsg);
      fr.addEventListener("load", send);
    }
  };

  /* any iframe game (S02 «काम के गुब्बारे») uses the same shell: config by postMessage, "complete" → next */
  SlideModules.IFRAME_GAME = SlideModules.PLATFORM_GAME;


  /* ================================================================ WORD_HUB (S02, 2026-12-04) */
  /* A recap the SME asked for after the sentence slides: a circle «काम वाले शब्द» in the middle;
     arrows reach out ONE BY ONE to the words already met (picture + word), each explained; then
     «… इन्हें काम वाले शब्द कहते हैं।». Zero input; आगे after the summary. Settled by default for
     the capture (every arrow and card painted); the live chain hides them with *seq-hidden*.
       data: { center, words:[{word, img, emoji, audio}] }   audio: prompt, summary */
  SlideModules.WORD_HUB = {
    mount(host, slide){
      noHeadSync(state.idx);
      const d = slide.data, n = d.words.length, mine = state.idx, live = ()=> state.idx === mine;
      const BW = 1000, BH = 480, CX = 500, CY = 300, CR = 96;
      const SPOTS = [[130, 130], [130, 390], [500, 66], [870, 130], [870, 390], [500, 470]];
      const wrap = document.createElement("div");
      wrap.className = "hb-stage";
      let svg = '<svg class="hb-svg" viewBox="0 0 ' + BW + ' ' + BH + '" aria-hidden="true"><defs>' +
        '<marker id="hbHead" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">' +
        '<path d="M0 0 L10 5 L0 10 z" fill="#2E9E8F"/></marker></defs>';
      d.words.forEach((w, i) => {
        const [tx, ty] = SPOTS[i], dx = tx - CX, dy = ty - CY, L = Math.hypot(dx, dy);
        const x1 = CX + dx / L * (CR + 6), y1 = CY + dy / L * (CR + 6);
        const x2 = tx - dx / L * 86, y2 = ty - dy / L * 78;
        svg += '<line class="hb-arrow" data-i="' + i + '" x1="' + x1.toFixed(1) + '" y1="' + y1.toFixed(1) +
               '" x2="' + x2.toFixed(1) + '" y2="' + y2.toFixed(1) + '" marker-end="url(#hbHead)" pathLength="100"/>';
      });
      wrap.innerHTML = svg + '</svg><div class="hb-center"><span class="ink-glyph">' + d.center + '</span></div>';
      const cards = d.words.map((w, i) => {
        const c = ropeCard({ word: w.word, img: w.img, emoji: w.emoji, cls: "hb-card" });
        c.style.left = (SPOTS[i][0] / BW * 100) + "%"; c.style.top = (SPOTS[i][1] / BH * 100) + "%";
        wrap.appendChild(c);
        return c;
      });
      host.appendChild(wrap);
      _glyphs(wrap);
      const arrows = [...wrap.querySelectorAll(".hb-arrow")];
      const center = wrap.querySelector(".hb-center");
      state.ownsAudio = true; state.demoRunning = true; setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");
      cards.forEach(c => c.classList.add("hb-seq-hidden"));
      arrows.forEach(a => a.classList.add("hb-seq-hidden"));
      const done = ()=>{
        state.demoRunning = false;
        state.replayAudio = ()=> sayAll(d.words.map(w => clip(w.audio)).concat([A(slide, "summary")]), ()=>{});
        $("navBtn").onclick = ()=> completeSlide(true);
        setNavActive(true);
      };
      let k = 0;
      const step = ()=>{
        if(!live()) return;
        cards.forEach(c => c.classList.remove("is-on"));
        if(k >= n){
          center.classList.add("is-on"); sparkle();
          say(A(slide, "summary"), ()=>{ if(live()) setTimeout(done, 300); });
          return;
        }
        const i = k++;
        arrows[i].classList.remove("hb-seq-hidden"); arrows[i].classList.add("hb-draw");
        setTimeout(()=>{ if(!live()) return;
          cards[i].classList.remove("hb-seq-hidden"); cards[i].classList.add("is-on", "rp-swing"); pop();
          say(clip(d.words[i].audio), ()=> setTimeout(step, 350));
        }, 450);
      };
      say(A(slide, "prompt"), ()=>{ if(live()) setTimeout(step, 250); });
      setTimeout(()=>{ if(live() && state.demoRunning){
        wrap.querySelectorAll('[class*="seq-hidden"]').forEach(e => e.setAttribute("class", e.getAttribute("class").replace(/\S*seq-hidden\S*/g, "").trim()));
        done(); } }, 60000);
    }
  };

  /* ================================================================ the rope LANDING */
  /* SME brief (deck slide 3): one title «नाम वाले शब्द»; a golden rope; four picture cards
     (मीना → कुत्ता → गेंद → स्कूल) arrive one by one from the left, settle with one small swing;
     a round yellow-orange ▶ play button, usable at once, labelled «पाठ शुरू करें». Reduced motion:
     the cards are simply there. */
  function renderRopeLanding(){
    const hero = CARD.landing_hero, el = document.getElementById("sgHero");
    if(!hero || hero.kind !== "rope" || !el || el.dataset.rope) return;
    el.dataset.rope = "1";
    el.innerHTML = "";
    const box = document.createElement("div");
    box.className = "lr-box";
    const cells = hero.cells || [];
    const rope = buildRope(box, { n: 0, sag: 16, cls: "rp-landing" });
    cells.forEach((c, i) => {
      const x = (i + 0.5) / cells.length;
      const f = document.createElement("div");
      f.className = "lr-float";
      f.style.left = (x * 100) + "%";
      f.style.top = (ropeY(x, 16) - 10) + "px";
      f.style.animationDelay = (0.35 + i * 0.65) + "s";
      f.innerHTML = '<span class="rp-clip" aria-hidden="true"><i></i></span>';
      f.appendChild(ropeCard({ word: c.word, img: c.img, emoji: c.emoji, cls: "lr-card" }));
      rope.el.appendChild(f);
    });
    el.appendChild(box);
    el.classList.add("show", "lr-show");
    const content = el.closest && el.closest(".sg-content");
    if(content) content.classList.add("has-hero", "lr-content");
    const t = document.getElementById("sgTitle"); if(t) t.classList.add("lr-title");
    const b = document.getElementById("sgBtn");
    if(b && !b.dataset.play){
      b.dataset.play = "1";
      b.classList.add("lr-play");
      b.setAttribute("aria-label", "पाठ शुरू करें");
      b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.2v13.6c0 .8.9 1.3 1.6.8l10.2-6.8c.6-.4.6-1.2 0-1.6L9.6 4.4C8.9 3.9 8 4.4 8 5.2z"/></svg>';
    }
    _glyphs(box);
  }
  if(document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", ()=> setTimeout(renderRopeLanding, 0));
  else setTimeout(renderRopeLanding, 0);
  window.addEventListener("load", renderRopeLanding);

  /* ================================================================ the train LANDING
     SME, landing note, every round since round 3: "Show only two matra boxes/cards … The matras can
     be shown inside two train bogies so that the lesson visually continues as a «मात्राओं की रेल»
     journey. Bring the train onto the screen with a smooth right-to-left animation. The two
     bogies can appear one by one with a soft pop." The engine's landing only knows concept tiles,
     and its boot() renders nothing for a kind it does not know — so `landing_hero.kind: "train"`
     is drawn here, with the SAME train shell the tap and sort screens use, rather than as new art.
     Chrome is never generated art (house rule), and a painted train would not match the one the
     child meets thirty seconds later. */
  function renderTrainLanding(){
    const hero = CARD.landing_hero, el = document.getElementById("sgHero");
    if(!hero || hero.kind !== "train" || !el || el.dataset.train) return;
    el.dataset.train = "1";
    el.innerHTML = "";
    const cells = hero.cells || [];
    const train = buildTrain(el, {
      coaches: cells.length,
      labels: cells.map(()=> ""),
      bodies: cells.map(c => {
        const m = String(c.letter || "").replace("◌", "");
        return signHTML(m) ? '<span class="tr-landmatra">' + signHTML(m) + "</span>"
                           : '<span class="tr-landmatra ink-glyph">' + c.letter + "</span>";
      }),
      dropZone: false
    });
    train.wrap.classList.add("tr-landing");
    /* one bogie at a time — the SME's "soft pop" — after the train has pulled in */
    train.coaches.forEach((c, i) => {
      c.el.classList.add("tr-landpop");
      c.el.style.animationDelay = (0.9 + i * 0.45) + "s";
    });
    el.classList.add("show");
    const box = el.closest && el.closest(".sg-content");
    if(box) box.classList.add("has-hero", "has-train");
    const t = document.getElementById("sgTitle"); if(t) t.classList.add("compact");
  }
  if(document.readyState === "loading")
    document.addEventListener("DOMContentLoaded", ()=> setTimeout(renderTrainLanding, 0));
  else setTimeout(renderTrainLanding, 0);
  window.addEventListener("load", renderTrainLanding);

  /* QA SEAM. matraHL is the one piece of this file whose output cannot be judged by reading it —
     every bug it has had (the reddened shirorekha, the 37%-reddened consonant under ो) was found
     by rendering a word and measuring pixels. Exposing it lets that be done against the shipped
     build without mounting a slide and without a debug build. Read-only; nothing here calls it. */
  if(typeof SwiftPAL === "object" && SwiftPAL) SwiftPAL.matraHL = matraHL;

})();
