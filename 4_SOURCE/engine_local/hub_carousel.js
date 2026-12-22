  /* ================================================================ WORD_HUB (S02, page 5) */
  function playCarouselSwirl(ms){
    if(ms <= 0 || isMuted || document.hidden) return;
    const context = _ac();
    if(!context || context.state !== "running") return;

    const start = context.currentTime, duration = ms / 1000;
    const gain = context.createGain();
    gain.gain.setValueAtTime(0,start);
    gain.gain.linearRampToValueAtTime(.20,start + .16 * duration);
    gain.gain.exponentialRampToValueAtTime(.0001,start + duration);
    gain.connect(context.destination);

    // A soft current with low, gently rising bubbles.
    const buffer = context.createBuffer(1,Math.ceil(context.sampleRate * duration),context.sampleRate);
    const samples = buffer.getChannelData(0);
    for(let i = 0; i < samples.length; i++) samples[i] = 2 * Math.random() - 1;
    const current = context.createBufferSource(), filter = context.createBiquadFilter();
    current.buffer = buffer;
    filter.type = "lowpass";
    filter.Q.value = .6;
    filter.frequency.setValueAtTime(360,start);
    filter.frequency.linearRampToValueAtTime(880,start + .24 * duration);
    filter.frequency.exponentialRampToValueAtTime(230,start + duration);
    current.connect(filter).connect(gain);
    current.start(start);
    current.stop(start + duration);

    for(const [index,freq] of [310,395,360].entries()){
      const from = start + duration * [.12,.31,.57][index];
      const to = from + duration * .23;
      const bubble = context.createOscillator(), level = context.createGain();
      bubble.type = "sine";
      bubble.frequency.setValueAtTime(freq,from);
      bubble.frequency.exponentialRampToValueAtTime(freq * 1.43,to);
      level.gain.setValueAtTime(.0001,from);
      level.gain.exponentialRampToValueAtTime(.42,from + duration * .045);
      level.gain.exponentialRampToValueAtTime(.0001,to);
      bubble.connect(level).connect(gain);
      bubble.start(from);
      bubble.stop(to);
    }
    current.onended = () => gain.disconnect();
    return () => gain.disconnect();
  }

  SlideModules.WORD_HUB = {
    mount(host, slide){
      noHeadSync(state.idx);
      const d = slide.data, mine = state.idx;
      const width = 1000, height = 480, cx = 500, cy = 358;
      const spots = [[130,130], [130,390], [500,72], [870,130], [870,390], [500,439]];
      const reduced = matchMedia("(prefers-reduced-motion: reduce)");
      const pause = ms => new Promise(resolve => setTimeout(resolve, ms));
      const wrap = document.createElement("div");
      wrap.className = "hb-stage";
      wrap.innerHTML = `<svg class="hb-svg" viewBox="0 0 ${width} ${height}" aria-hidden="true"></svg>` +
        '<div class="hb-wheel"><div class="hb-rotor" aria-hidden="true"></div>' +
        '<div class="hb-center">' + d.center + '</div></div>';
      const wheel = wrap.querySelector(".hb-wheel"), rotor = wrap.querySelector(".hb-rotor");
      wheel.style.top = cy + "px";
      const track = wrap.querySelector(".hb-svg"), center = wrap.querySelector(".hb-center");
      const live = () => wrap.isConnected && state.idx === mine;
      const finalScale = .72;
      let turn = 0, finished = false;
      const entries = d.words.map((word, i) => {
        const [x, y] = spots[i];
        // The painted wedges start with teal centered at twelve o’clock.
        const angle = i * (360 / d.words.length) - 90;
        const radians = angle * Math.PI / 180;
        const thumbnail = document.createElement("span");
        thumbnail.className = "hb-thumb";
        thumbnail.style.left = (50 + 35 * Math.cos(radians)) + "%";
        thumbnail.style.top = (50 + 35 * Math.sin(radians)) + "%";
        thumbnail.innerHTML = imgOrEmoji(word.img, word.emoji, "hb-mini-img", "hb-mini-emoji");
        rotor.appendChild(thumbnail);

        const card = ropeCard({word:word.word, img:word.img, emoji:word.emoji, cls:"hb-card hb-seq-hidden"});
        card.style.left = x + "px";
        card.style.top = y + "px";
        wrap.appendChild(card);

        const line = document.createElementNS("http://www.w3.org/2000/svg", "line");
        line.classList.add("hb-line","hb-seq-hidden");
        for(const [key,value] of Object.entries({x1:cx,y1:cy,x2:x,y2:y})) line.setAttribute(key,value);
        track.appendChild(line);
        return {word, card, thumbnail, line, angle, x, y};
      });
      host.appendChild(wrap);
      state.ownsAudio = true;
      state.demoRunning = true;
      setNavActive(false);
      if(typeof setSwMood === "function") setSwMood("teach");

      const reveal = ({card, thumbnail, line}) => {
        card.classList.remove("hb-seq-hidden");
        line.classList.remove("hb-seq-hidden");
        thumbnail.classList.add("hb-seq-hidden");
      };
      async function turnTo({angle, x, y}){
        const heading = Math.atan2(y - cy, x - cx) * 180 / Math.PI;
        let distance = ((heading - angle - turn) % 360 + 360) % 360;
        if(distance < 28) distance += 360;
        turn += distance;
        const duration = reduced.matches ? 0 : Math.round(540 + distance * 1.35);
        wheel.style.setProperty("--hb-turn-duration", duration + "ms");
        wheel.style.setProperty("--hb-turn", turn + "deg");
        const stop = playCarouselSwirl(duration);
        try{ await pause(duration + 55); }
        finally{ stop?.(); }
      }
      async function release(entry, index){
        const {card, thumbnail, word} = entry;
        const start = thumbnail.getBoundingClientRect();
        const end = (card.querySelector(".rp-pic") || card).getBoundingClientRect();
        const board = wrap.getBoundingClientRect(), scale = board.width / width;
        const fromX = (start.left + start.width / 2 - board.left) / scale;
        const fromY = (start.top + start.height / 2 - board.top) / scale;
        const toX = (end.left + end.width / 2 - board.left) / scale;
        const toY = (end.top + end.height / 2 - board.top) / scale;

        thumbnail.classList.add("hb-seq-hidden");
        wheel.style.setProperty("--hb-scale", 1 - (1 - finalScale) * (index + 1) / entries.length);
        if(reduced.matches || !scale || !end.height || !Element.prototype.animate){
          reveal(entry);
          return;
        }
        const flight = document.createElement("div");
        flight.className = "hb-flight";
        flight.setAttribute("aria-hidden","true");
        Object.assign(flight.style,{
          left:(end.left - board.left) / scale + "px", top:(end.top - board.top) / scale + "px",
          width:end.width / scale + "px", height:end.height / scale + "px",
        });
        flight.innerHTML = imgOrEmoji(word.img, word.emoji, "hb-flight-img", "hb-mini-emoji");
        wrap.appendChild(flight);

        const midX = (fromX + toX) / 2;
        const midY = (fromY + toY) / 2 - Math.min(70, Math.hypot(toX - fromX, toY - fromY) * .32);
        const initialScale = start.height / end.height;
        const direction = Math.sign(toX - fromX);
        const frames = Array.from({length:25}, (_, i) => {
          const t = i / 24, u = 1 - t;
          const x = u * u * fromX + 2 * u * t * midX + t * t * toX;
          const y = u * u * fromY + 2 * u * t * midY + t * t * toY;
          const tilt = direction * Math.sin(Math.PI * t) * 8;
          const size = initialScale + (1 - initialScale) * t;
          return {transform:`translate(${x-toX}px,${y-toY}px) rotate(${tilt}deg) scale(${size})`, offset:t};
        });
        try{
          await flight.animate(frames, {duration:630,easing:"cubic-bezier(.31,.02,.19,1)",fill:"forwards"}).finished.catch(()=>{});
          if(!live() || finished) return;
          reveal(entry);
          await flight.animate([{opacity:1},{opacity:0}], {duration:175,easing:"ease-out",fill:"forwards"}).finished.catch(()=>{});
        }finally{ flight.remove(); }
      }

      const done = ()=>{
        if(!live() || finished) return;
        finished = true;
        entries.forEach(reveal);
        wheel.style.setProperty("--hb-scale", finalScale);
        center.classList.add("is-on");
        state.demoRunning = false;
        state.replayAudio = ()=> liveSeq(entries.map(({word,card}) => ({clip:clip(word.audio),el:card})), null,
          ()=>{ if(live()) say(A(slide, "summary")); }, live);
        $("navBtn").onclick = ()=> completeSlide(true);
        setNavActive(true);
      };
      let i = 0;
      const step = async ()=>{
        if(!live() || finished) return;
        entries.forEach(({card}) => card.classList.remove("is-on"));
        if(i === entries.length){
          center.classList.add("is-on");
          sparkle();
          say(A(slide, "summary"), ()=>{ if(live()) setTimeout(done, 300); });
          return;
        }
        const index = i++, entry = entries[index];
        await turnTo(entry);
        if(!live() || finished) return;
        await release(entry,index);
        if(!live() || finished) return;
        entry.card.classList.add("is-on");
        pop();
        sayCardWord(clip(entry.word.audio), entry.card, ()=>{ if(live()) setTimeout(step, 320); });
      };
      say(A(slide, "prompt"), ()=>{ if(live()) setTimeout(step, 250); });
      setTimeout(done, 60000);
    }
  };

