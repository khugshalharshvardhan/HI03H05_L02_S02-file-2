# HI03H05_L02_S02 · काम वाले शब्द (क्रिया)
## Developer handover v3 · 2026-12-04

**Skill:** कहानी या वाक्यों में आने वाले काम वाले शब्द (क्रिया) पहचानता है।

**Scope.** Grade 3 Hindi · LO HI03H05_L02 भाषा के मोती.
- 17 screens: landing, 14 lesson screens, **the game «स्विफ्टी — क्रिया का खज़ाना»**, and the celebration.
- Engine `2026.08.04b-r4-unified` with this lesson's own `engine_local`.
- The style matches S01 (नाम वाले शब्द): golden rope, picture clips, ghost-tap, and the 3-rung hint ladder.

**Status.** This is a build, not a change request. Everything below is implemented in `3_BUILD/`. `1_SPEC/IMPLEMENTATION_STATUS.md` covers it page by page.

**v3 notes, all done:**
1. T2 is split into two slides: «मीना स्कूल जाती है।» and «रोहन खाना खाता है।».
2. A new **circle slide (HUB)**: «काम वाले शब्द» sits in the centre, and arrows bring in the 5 words from the earlier slides one at a time. It ends on «इन्हें काम वाले शब्द कहते हैं।».
3. T3 is split into two slides: «बंदर पेड़ पर चढ़ता है।» and «बंदर केला खाता है।».
4. **No repetition.** Each practice page has its own everyday action words (पीना, झूलना, रोना, धोना, उठना, नहाना …).
5. **The game.** The user's game `Swiftee_Kriya_Quest_Enhanced.html` replaces the earlier balloon game. It runs inside the lesson after «अब आपकी बारी!».

---

## Read in this order

| # | File | What it is |
|---|---|---|
| 1 | **`1_SPEC/IMPLEMENTATION_STATUS.md`** | Flow, every page, game changes, verification, open items |
| 2 | **`2_BUILT_REVIEW_DECK/HI03H05_L02_S02_Built_Review_v3.pptx`** | 17 pages and 3 gates. Each slide's speaker notes hold the full recommendation for that page |
| 3 | **`1_SPEC/recommendations/…_Developer_Recommendations.html`** | End-to-end recommendations (findings first, then page by page, with photos). `…_Copy_Paste.txt` has the same text plain |
| 4 | **`3_BUILD/HI03H05_L02_S02.html`** | Play it. The game is page 16 |
| 5 | `1_SPEC/game/` | The game as supplied, `game_changes.diff`, and gameplay shots |

## The flow

Landing → «चलिए, शुरू करें!» → **T1 · T2a · T2b · HUB** (tutorial: watch only) → «चलिए, साथ में करें!» → **T3a · T3b · G1–G8** (guided) → «अब आपकी बारी!» → **the game** → celebration.

| Page | id | Module | What |
|---|---|---|---|
| 2 | T1 | NAAM_MEET | दौड़ना · नाचना · लिखना · तैरना, each with its sentence form |
| 3 | T2a | WORD_HUNT (auto demo) | «मीना स्कूल जाती है।» |
| 4 | T2b | WORD_HUNT (auto demo) | «रोहन खाना खाता है।» |
| 5 | HUB | WORD_HUB (new) | Circle «काम वाले शब्द» with SVG arrows to 5 word cards |
| 6–7 | T3a, T3b | WORD_HUNT (steps / ghost-tap) | The two बंदर sentences |
| 8–9 | G1, G2 | ROPE_TAP | Pick the action card among naming-word cards |
| 10 | G3 | WORD_HUNT (free hunt) | «दादी चाय बनाती हैं और अख़बार पढ़ती हैं।» |
| 11 | G4 | ROPE_SORT | Hang the action cards on the «काम वाले शब्द» rope; naming words stay out |
| 12 | G5 | ROPE_SORT | कुत्ता / मुर्गा / गाय ↔ भौंकता है · बाँग देता है · घास चरती है |
| 13 | G6 | WORD_HUNT | सोनू's morning: उठता है · साफ़ करता है · नहाता है · नाश्ता करता है |
| 14–15 | G7, G8 | SENTENCE_COMPLETE (tap-fill) | «चिड़िया आसमान में ___ है।» → उड़ती; «बच्चे मैदान में ___ हैं।» → खेलते |
| 16 | GM | IFRAME_GAME | The user's game |
| 17 | CEL | CELEBRATION | — |

**Every guided page has the hint ladder:**
- Hint 1 shakes.
- Hint 2 is a spoken clue.
- Hint 3 glows and locks the answer, with no praise after it.

## The game (`3_BUILD/Swiftee_Kriya_Quest_Enhanced.html`, page 16)

- **How it runs.** It opens full-screen inside the lesson in an iframe.
  - The lesson sends it a `swiftpal-game-config` postMessage carrying `vo_map` (text → recorded clip).
  - Opened alone over http, the game reads the same map from `card.json`.
- **What it is.** This is the user's game; its gameplay, art and layout are untouched.
  - Swiftee walks a map through 3 stops: बगीचा → नदी → गाँव.
  - There are 3 questions per stop (9 words in all).
  - Swiftee acts out each right answer.
  - It ends on the treasure: «9 / 9 काम वाले शब्द».
- **What was changed.** All the changes are in a "SwiftPAL lesson bridge" `<script>` at the end of the file, plus two text lines; see `1_SPEC/game/game_changes.diff`.
  1. **Recorded VO.** `say(text)` plays `vo_gx_*` clips (24 lines). If a line is not in the map, it falls back to browser speech.
  2. **Register आप:** «ढूँढ़ो/चुनो/तुमने» became «ढूँढ़िए/चुनिए/आपने».
  3. **Bug fix:** the opening line was cut off by the next one. A line that arrives within 0.5 s now waits for the previous line to finish.
- **Messages.**
  - The game posts `started`, `round_complete` and `complete` to the parent.
  - On `complete`, the lesson waits about 4.2 s on the treasure panel, then opens the celebration.
- **Editing the game's words.** Edit the game's `D` table, then rerun the builder. It reads the new lines from the file, adds them to `vo_map` and the VO script, and `gen_tts.py --only` records them.

## Open items (decide with the SME)

1. **Game wrong-answer line.** The game says «यह नाम वाला शब्द है।». The lesson otherwise mentions action words only, and S01 bans «काम» the same way. It was kept as the game author wrote it.
2. **Two readings of the dictated notes:**
   - «रोहन खाना खेलता है» was built as «खाता है».
   - The circle was dictated as «नाम वाले शब्द» but built as «काम वाले शब्द». It shows 5 words, with तैरना left out.
3. **Repeated words.** Some game words repeat the lesson's: दौड़ना, तैरता है, उड़ता है, पढ़ता है.
4. **«फिर खेलें».** Inside the lesson, the game's «फिर खेलें» button (`location.reload()`) still shows on the treasure panel. Hide it when embedded if wanted.
5. **Pages 14–15:**
   - The Hint-2 wording.
   - Whether the blank takes the verb only (current) or verb + है.
6. **Ear-check these fallback-voice clips** (re-recorded with Kore/Puck or wrapped after truncation):
   - vo_g8_post · vo_name_dhona · vo_name_patthar
   - vo_name_ped · vo_name_udti · vo_ok_g5_bhaunkta_hai

## What is in the folder

```
1_SPEC/               IMPLEMENTATION_STATUS.md, recommendations/ (HTML + txt + json),
                      game/ (game as supplied, game_changes.diff, gameplay shots)
2_BUILT_REVIEW_DECK/  HI03H05_L02_S02_Built_Review_v3.pptx
3_BUILD/              HI03H05_L02_S02.html + Swiftee_Kriya_Quest_Enhanced.html + card.json + assets/ (runnable)
4_SOURCE/             scripts/ (build_skill_HI03H05_L02_S02.py, bhasha_moti_lib.py, rope_notes.py,
                      build_recommendations.py), engine_local/ (rope_modules.js incl. WORD_HUB,
                      rope_styles.css, tapfill_snippet.js, patch_moti.py, inject_train.py, CHANGES.md,
                      _pristine/), art/ (ART_BRIEF.md + prompts), _verify_assets.py, _vo_script.json
5_SCREENSHOTS/        17 pages + _gates/ (tutorial / guided / round-3 gates)
```

## Running it

```bash
cd 3_BUILD
python -m http.server 8000
```

- Open `http://127.0.0.1:8000/HI03H05_L02_S02.html` over http, not as a file.
- Add `?slide=14` to jump to the game (slide indices start at 0).
- `Swiftee_Kriya_Quest_Enhanced.html` also runs on its own.

**Rebuild.** Work inside the factory, in `FLN_Content_Factory/G3/HI03H05_L02_S02`:
1. Run `engine_local/patch_moti.py`.
2. Run `engine_local/inject_train.py`.
3. Run `scripts/build_skill_HI03H05_L02_S02.py`.

Never hand-edit the lesson HTML. Never edit the shared `factories/*/engine/*`.

## State of the build

| | |
|---|---|
| Voice-over | 166 clips (lesson + 24 game lines) · `_verify_assets.py` **0 FAIL / 0 WARN** |
| Images | 31 (the game draws its own world) |
| JS errors | None. Cold load in a fresh Chrome profile: all 16 slides mount and every asset resolves |
| Driven in the browser | T2a/T2b demos; the HUB (19 s, 5 cards); T3a/T3b ghost-tap; the lesson ladders; gate → game (recorded clips) → celebration. The game played through all 9 steps to the treasure with 0 browser-speech lines |

## Engine note

S02's `engine_local` binds every intro chain to its own slide (`liveSeq` / `state.idx` guards). This prevents a stale VO from an earlier slide playing after a quick dev-nav jump. S01's packaged engine does not have this fix yet. It only shows up when jumping between slides quickly.
