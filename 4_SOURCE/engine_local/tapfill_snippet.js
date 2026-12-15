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
