# HI03H05_L02_S02 · काम वाले शब्द (क्रिया) — implementation status

**Stage:** v3 — **packaged dev-ready 2026-12-04** → `Downloads/HI03H05_L02_S02_DEV_HANDOFF` (+ `.zip`). The open items below go to the developer and SME together.

| | |
|---|---|
| Review deck | `HI03H05_L02_S02_Built_Review_v3.pptx` — 17 pages + 3 gates; each slide's speaker notes hold its full recommendation |
| Recommendations | `recommendations/`: `…_Developer_Recommendations.html` (with photos), `…_Copy_Paste.txt`, `recommendations_content.json` and a zip. Same format as S01's; the findings section comes first. Generator: `build_recommendations.py` |
| Content | `../../scripts/build_skill_HI03H05_L02_S02.py` on `bhasha_moti_lib.py` |
| Game | `Swiftee_Kriya_Quest_Enhanced.html` (the user's game, with the lesson bridge). The original is in `_quarantine/game_kriya_quest_as_supplied/`; the earlier balloon game is in `_quarantine/game_balloons_v1/` |

## Flow (16 slides + landing)
Landing → «चलिए, शुरू करें!» → T1 · T2a · T2b · HUB → «चलिए, साथ में करें!» → T3a · T3b · G1–G8 → «अब आपकी बारी!» → game → celebration.

| Page | id | What |
|---|---|---|
| 1 | landing | «काम वाले शब्द», four action cards on the rope, ▶ button |
| 2 | T1 | दौड़ना · नाचना · लिखना · तैरना, each with its sentence form (राजू दौड़ता है …) |
| 3 | T2a | «मीना स्कूल जाती है।» (only this sentence) |
| 4 | T2b | «रोहन खाना खाता है।» (dictated «खेलता है»; read as खाता है — flagged) |
| 5 | HUB | circle «काम वाले शब्द» + arrows to दौड़ना · नाचना · लिखना · जाती है · खाता है → «इन्हें काम वाले शब्द कहते हैं।» |
| 6 | T3a | guided: «बंदर पेड़ पर चढ़ता है।» |
| 7 | T3b | guided: «बंदर केला खाता है।» |
| 8 | G1 | पतंग · **पीना** · घर |
| 9 | G2 | किताब · कुर्सी · **झूलना** |
| 10 | G3 | «दादी चाय बनाती हैं और अख़बार पढ़ती हैं।» |
| 11 | G4 | rope «काम वाले शब्द»: गेंद · **रोना** · छाता · **धोना** |
| 12 | G5 | कुत्ता / मुर्गा / गाय ↔ भौंकता है · बाँग देता है · घास चरती है |
| 13 | G6 | सोनू: उठता है · साफ़ करता है · नहाता है · नाश्ता करता है |
| 14 | G7 | «चिड़िया आसमान में ___ है।» → उड़ती |
| 15 | G8 | «बच्चे मैदान में ___ हैं।» → खेलते |
| 16 | GM | the user's game «स्विफ्टी — क्रिया का खज़ाना» |
| 17 | CEL | celebration |

**Repetition:** every practice page has its own everyday action words. Only «खाता है» appears twice, and both of those sentences are the user's.

## Changes to the supplied game (gameplay untouched)
- **Recorded VO.** A bridge script (at the end of the file) plays all 24 lines as recorded Hindi clips (`vo_gx_*`).
  - The lesson sends the text→clip map; opened alone, the game reads it from card.json.
  - A line that is not in the map falls back to browser speech.
  - The build reads the game's lines from the file, so editing the game's table and rebuilding records any new line.
- **Register:** «ढूँढ़ो / चुनो / तुमने» became «ढूँढ़िए / चुनिए / आपने».
- **Bug fixed:** the opening line was cut off by the next line. A line that arrives within 0.5 s now waits for the previous one.
- **Treasure panel:** inside the lesson it stays about 4 s, then the celebration opens.

## Verification (2026-12-04)
- **Build guards:**
  - flow (tutorial 4 · guided 10 · practice 1 · independent 1);
  - register (आप);
  - theme and word-ban guards (the game's own lines are exempt from the ban; see open item 1);
  - hints;
  - hub;
  - game bridge present.
- **`_verify_assets.py`: 0 FAIL / 0 WARN.** 166 clips, 31 images. The verifier now counts clips the game references by path.
- **Cold load in a fresh Chrome profile:** 16 slides, 0 JS errors.
- **Driven in headless Chrome, with voice order logged:**
  - **T2a and T2b:** the demos.
  - **HUB:** 19 s, centre «काम वाले शब्द», 5 cards, summary.
  - **T3a and T3b:** ghost-tap, wrong word repeats the ask.
  - **Lesson to game to celebration:** gate VO, then the game plays recorded clips, then the celebration after the treasure.
  - **The supplied game alone:** played through all 9 steps to the treasure. Every line came from a recording and browser speech was never used.
- **Capture tool fixed:** `capture_pages(.py/_cdp.js)` no longer crashes on SVG elements (the hub's arrows).

## Open for the SME (details in recommendations → Review findings)
1. The game's wrong-answer line is «यह नाम वाला शब्द है।». The lesson talks about action words only. It is kept as the game author wrote it.
2. Two readings of the notes:
   - «रोहन खाना खेलता है» was read as «खाता है».
   - The circle was asked to say «नाम वाले शब्द»; it was built as «काम वाले शब्द». It shows 5 words, with तैरना left out.
3. Some game words repeat the lesson's (दौड़ना, तैरता है, उड़ता है, पढ़ता है).
4. Inside the lesson, the game's «फिर खेलें» button is still shown.
5. Pages 14–15: the Hint-2 previews, and whether the blank takes the verb only or verb + है.
6. **Ear-check:** vo_name_dhona (wrapped), vo_g8_post (wrapped), plus the earlier list in recommendations.
