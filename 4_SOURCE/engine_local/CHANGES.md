# engine_local — HI03H05_L02_S01 changes

**Base.** The base is the G2 «मात्राओं की रेल» train-module set (engine `2026.08.04b-r4-unified`), kept in `_pristine/`. The shared `factories/*/engine` is never edited.

**Rebuild order:**
```
python patch_moti.py        # restores _pristine, then applies everything below
python inject_train.py      # writes the modules + styles into lesson_template.html
python ../../../scripts/build_skill_HI03H05_L02_S01.py
```

## 1 · First build (2026-11-26): the moti look
- **`CARD.look === "moti"`** draws the shells as pearl shells, with whole-word glow.
- **New modules:** NAAM_MEET (first form) and WORD_HUNT (pearl माला).

## 2 · SME review (2026-11-30): the rope look
Files: `rope_modules.js`, `rope_styles.css` and `tapfill_snippet.js`, all inserted by `patch_moti.py`.

- **Rope kit:** `buildRope`, `ropeCard`, `hang`, `flyCopy`, `liveSeq`.
- **`data.no_heading`.** Hides the top heading and moves Swiftee and the audio chip to the lower left. It works through a `mountSlide` wrapper, so every slide sets or clears the class.
- **NAAM_MEET.** Each card slides along the rope to a focus spot on the right; its word and category are revealed on two VO clips; it then moves to the row, and the row re-centres at the end. There is no rule line.
- **WORD_HUNT.** The rope with empty clips is at the top, the sentence below it, and the picture under that (or beside a multi-line story). Three modes:
  - `auto`: the tutorial demo;
  - `steps`: guided ghost-tap (`ask`, `early`, `explain`, plus `after`);
  - free hunt: the 3-rung ladder.

  Found words fly as copies to the next clip, and the rope is drawn clip by clip.
- **ROPE_TAP** (new). Picture cards on the rope. The prompt plays, then the names are read, then taps open. One counter for the screen.
- **ROPE_SORT** (new). Clips with a capacity, an optional rope label and clip labels.
  - `bin:null` marks a distractor: it stays in the tray and has its own Hint-3 «keep» line, then the first remaining naming card is guided.
  - Per-card counters.
  - Drops outside a clip, drops on a full clip, and taps are not counted.
- **Rope landing** (`landing_hero.kind "rope"`). Four picture cards enter with staggered timing; the round ▶ play button has aria-label «पाठ शुरू करें».
- **SENTENCE_COMPLETE `data.tap_fill`.** The tap is the answer. The VO plays: prompt → `line_pre` → 650 ms pause → `line_post` → option names.
- **Robustness.** Every callback, chain and safety timer checks that its slide is still on screen (`state.idx`), and read-throughs stop on a slide change.
- **Capture-safe.** Every screen is authored settled; live-chain states use `*seq-hidden*` classes, which the review capture strips. Test screens never pre-paint an answer. Category chips on test screens use `wh-cat-off`.
- **Stale preloads removed.** Two preload tags for another lesson's images (`pic_kaam`, `pic_naak`) were removed from `lesson_template.html`.

## 3 · Follow-up notes (2026-11-30): naming words only + the game in the lesson
- **«काम» removed.** The «काम» chip and every «… काम बताता है» line are gone. `bhasha_moti_lib.py` now fails the build on «काम» in any VO line or chip.
- **PLATFORM_GAME** (new; phase `practice`, after the «अब आपकी बारी!» gate):
  - `Game.html` opens in a full-stage iframe; the header, Swiftee and आगे are hidden while it runs.
  - When the game posts "ready", it receives `slide.data` (stages, cards, VO).
  - Game events become SwiftPAL signals (`game_card_correct`, `game_card_wrong`, `game_fall`, `game_stage_complete`, `game_complete`).
  - "complete" calls `completeSlide`, which opens the celebration.
  - Any `mountSlide` tears the overlay down (`gameTeardown`).

## 4 · HI03H05_L02_S02 (this copy, 2026-12-01)
- **Copied from S01** by `new_g3_lesson.py`; the fences were relabelled.
- **Picture clip labels.** A ROPE_SORT clip can carry `img`/`emoji` (Page 9 «कौन क्या करता है?»). This adds the `.rp-piclabels` layout and word-only cards (`.rs-card.no-pic`).
- **`SlideModules.IFRAME_GAME`** is an alias of the PLATFORM_GAME iframe shell, used for «काम के गुब्बारे» (Game.html).
- **Intro chains bound to their slide.** Every intro chain (ROPE_TAP, ROPE_SORT, WORD_HUNT auto/steps/free, tap-fill) checks `state.idx` before it continues, so leaving a slide early can no longer let its read-out talk over the next one. S01's packaged copy does not have this; the effect there is dev-nav only.
- **The «काम» chip** is teal (`.rp-k-k`).
