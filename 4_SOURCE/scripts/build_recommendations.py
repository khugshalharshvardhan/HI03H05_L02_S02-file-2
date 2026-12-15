# -*- coding: utf-8 -*-
"""HI03H05_L02_S02 · काम वाले शब्द — end-to-end developer recommendations, in the same format as the
S01 (नाम वाले शब्द) recommendations package: an HTML page with page photos, a copy-paste text, the
content as JSON, and a zip. Page photos are this build's own review screenshots (_review_shots).

    python build_recommendations.py
"""
from pathlib import Path
import base64, html, json, zipfile, sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'recommendations'
SHOTS = ROOT / '_review_shots'
CODE = 'HI03H05_L02_S02'
DATE = '4 December 2026'
SECTIONS = []


def add(key, title, ppt, photo, areas, body):
    SECTIONS.append(dict(key=key, title=title, ppt=ppt, photo=photo, areas=areas, body=body.strip()))


# ------------------------------------------------------------------------------------------ findings
add('findings', 'Review findings · bugs, problems and the changes of 4 December', '—', None,
    'Whole lesson and game. Each item: where, what was wrong or asked, and what was done.', '''
Recommendation

How to read this list:
DONE = applied in the current build (the screenshots show it). FIXED = a bug corrected in the build. RECOMMENDED = needs an SME decision or developer work; not changed in the build.

A. The user's notes of 4 December — DONE:
1. Page 3 split into two slides with only the given sentences: «मीना स्कूल जाती है।» (Page 3) and «रोहन खाना खाता है।» (Page 4). The note said «रोहन खाना खेलता है» — read as «खाता है», because «खाना खेलता है» is not a sentence. Please confirm.
2. New recap slide (Page 5): a circle «काम वाले शब्द» in the middle; arrows reach out one by one to the five words already met (दौड़ना · नाचना · लिखना · जाती है · खाता है), each spoken; then “ये सभी शब्द कोई काम बताते हैं। इन्हें काम वाले शब्द कहते हैं।” The note said the circle reads «नाम वाले शब्द» — built as «काम वाले शब्द», which is what the slide explains. The note asked for five words; Page 2 has four and Pages 3–4 add two, so तैरना is left out (it also returns elsewhere). Please confirm both.
3. Page 4 of the old build split into two guided slides: «बंदर पेड़ पर चढ़ता है।» (Page 6) and «बंदर केला खाता है।» (Page 7), one target each, ghost-tap as before.
4. Repetition removed: every practice page now has its own everyday action words — पीना (Page 8), झूलना (9), बनाती हैं / पढ़ती हैं (10), रोना / धोना (11), भौंकता है / बाँग देता है / घास चरती है (12), उठता है / साफ़ करता है / नहाता है / नाश्ता करता है (13), उड़ती (14), खेलते (15). Only «खाता है» appears twice — both sentences are the user's.
5. The round-3 game is now the user's «स्विफ्टी — क्रिया का खज़ाना» (Swiftee_Kriya_Quest_Enhanced.html). The earlier balloon game is kept in _quarantine/game_balloons_v1/.

B. Changes made to the supplied game to fit the lesson — DONE (gameplay untouched):
6. Recorded voice: the game spoke through the browser's speech, which is silent on many tablets without a Hindi voice. A small bridge script at the end of the file now plays every line (24) as recorded Hindi audio; a line not in the recordings still falls back to browser speech.
7. Register: two lines used «तुम» — «…खज़ाना ढूँढ़ो। हर बार काम वाला शब्द चुनो।» and «शाबाश! तुमने सभी नौ…». Changed to «ढूँढ़िए / चुनिए / आपने» to match the lesson.
8. FIXED — the game's opening line was never heard: pressing «चलें» said “तीन पड़ाव पार करके खज़ाना ढूँढ़िए…” and the next line cut it off at once. A line now waits for the previous one if it comes within half a second.
9. Inside the lesson the game's treasure panel stays on screen about 4 seconds, then the celebration opens.

C. Fixed in the earlier review (1 December), still in place:
10. Page 2 bridges the dictionary form and the sentence form (“दौड़ना एक काम है। राजू दौड़ता है।”).
11. Page 11 line «…, यह शब्द कोई काम नहीं बताता।» (gender agreement).
12. Every intro read-out stops when its slide is left.
13. Capture tool made SVG-safe (the new arrows) — a tooling fix, not a lesson change.

D. RECOMMENDED — SME decision or developer work:
14. The game's wrong-answer line is «यह नाम वाला शब्द है।». The lesson itself never explains naming words (it talks about action words only, as S01 talks about naming words only). Kept as the game author wrote it — decide whether to change it to «यह शब्द कोई काम नहीं बताता।».
15. The game repeats some lesson words (दौड़ना, तैरता है, उड़ता है, पढ़ता है). As practice of what was taught this is fine; replace in the game's table if the SME wants all-new words.
16. In the lesson, the game's treasure panel shows «फिर खेलें» (replay). The lesson moves on automatically; the developer may hide that button when embedded.
17. Pages 14–15 Hint 2 reads every option in the blank, so a child hears sentences like «चिड़िया आसमान में पेड़ है।». Keep (comparison) or preview only the right option.
18. Pages 14–15: the blank takes «उड़ती» / «खेलते» while «है / हैं» stays in the sentence; elsewhere the action phrase is one unit.
19. Ear-check the fallback-voice clips listed in IMPLEMENTATION_STATUS.md.
''')

# ------------------------------------------------------------------------------------------ pages
add('p01', 'Page 1 · Landing · काम वाले शब्द', '3', '01_landing.png',
    'Title; golden rope with four picture cards; mascot lower left; round play button bottom centre.', '''
Recommendation

Heading / On Screen:
Only the title “काम वाले शब्द”. Four action-picture cards arrive one by one from the left and settle on the rope: दौड़ना → नाचना → लिखना → तैरना. Round ▶ play button, usable at once, label “पाठ शुरू करें”.

Instruction VO:
“नमस्ते दोस्त, मैं हूँ स्विफ्टी। आज हम काम वाले शब्दों के बारे में जानेंगे।”

Developer Notes:
Arriving cards never pass over placed ones; reduced motion shows them in place. Soft rope/clip sounds below the VO.
''')

add('p02', 'Page 2 · Meet the action words · T1', '5', '02_NAAM_MEET.png',
    'No heading; one rope; four action cards arrive one by one; chip under each card shows the sentence form.', '''
Recommendation

On Screen / Animation:
Each card slides into focus (picture only), the word appears with its first VO line, the chip with the sentence form appears with the second, then the card moves to its place. After the fourth card the row re-centres.

VO — In This Order:
“आइए, देखें कि काम वाले शब्द क्या होते हैं।”
1. “यह है दौड़ना।” → «दौड़ना». “दौड़ना एक काम है। राजू दौड़ता है।” → chip «राजू दौड़ता है».
2. “यह है नाचना।” → «नाचना». “नाचना एक काम है। मीना नाचती है।” → chip «मीना नाचती है».
3. “यह है लिखना।” → «लिखना». “लिखना एक काम है। सीमा लिखती है।” → chip «सीमा लिखती है».
4. “यह है तैरना।” → «तैरना». “तैरना एक काम है। सोनू तैरता है।” → chip «सोनू तैरता है».

Completion:
Tutorial, no input. आगे after the fourth card.
''')

add('p03', 'Page 3 · Sentence tutorial 1 · T2a', '6', '03_WORD_HUNT.png',
    'No heading; rope with one clip at the top; «मीना स्कूल जाती है।»; picture of Meena walking to school.', '''
Recommendation

On Screen:
Only this sentence: «मीना स्कूल जाती है।» — «जाती है।» is one chip. Rope with one empty clip at the top; picture below (Meena with her school bag walking to school).

VO:
“आइए, इस वाक्य में काम वाला शब्द ढूँढें।” → “मीना स्कूल जाती है।”
«जाती है» lights and a copy hangs on the clip: “जाती है, यह बताता है कि मीना क्या करती है। यह काम वाला शब्द है।”
“इस वाक्य में काम वाला शब्द है: जाती है।”

Completion:
Automatic; आगे after the summary.
''')

add('p04', 'Page 4 · Sentence tutorial 2 · T2b', '7', '04_WORD_HUNT.png',
    'No heading; rope with one clip; «रोहन खाना खाता है।»; picture of Rohan eating.', '''
Recommendation

On Screen:
Only this sentence: «रोहन खाना खाता है।» (see finding 1). «खाता है।» is one chip; picture of Rohan eating from a plate.

VO:
“आइए, एक और वाक्य देखें।” → “रोहन खाना खाता है।”
“खाता है, यह बताता है कि रोहन क्या करता है। यह काम वाला शब्द है।”
“इस वाक्य में काम वाला शब्द है: खाता है।”

Completion:
Automatic; आगे after the summary.
''')

add('p05', 'Page 5 · Recap · काम वाले शब्द (circle and arrows) · HUB', '8', '05_WORD_HUB.png',
    'Circle «काम वाले शब्द» in the centre; five arrows to five picture-and-word cards.', '''
Recommendation

On Screen:
A circle in the middle reading «काम वाले शब्द». Five positions around it; nothing else on screen at the start.

Animation and VO — one word at a time:
“आइए, अब तक के काम वाले शब्द एक साथ देखें।”
For each word: an arrow draws from the circle, the card (picture + word) appears and is highlighted, and the word is spoken: “दौड़ना” → “नाचना” → “लिखना” → “जाती है” → “खाता है”.
Then the circle glows: “ये सभी शब्द कोई काम बताते हैं। इन्हें काम वाले शब्द कहते हैं।”

Why:
It gathers the dictionary forms (Page 2) and the sentence forms (Pages 3–4) under one name before practice begins.

Completion:
No input; आगे after the summary. Replay repeats the words and the summary without redrawing.
''')

add('p06', 'Page 6 · Guided 1 · «बंदर पेड़ पर चढ़ता है।» · T3a', '10', '06_WORD_HUNT.png',
    'No heading; rope with one clip; sentence; monkey-climbing picture; ghost hand.', '''
Recommendation

Mode:
Guided (the «चलिए, साथ में करें!» gate plays before this page). One target.

VO / Interaction:
“बंदर पेड़ पर चढ़ता है।” → “चढ़ता है पर टैप कीजिए।” — ghost hand on «चढ़ता है»; wait for the tap.
Correct tap → copy to the clip, “चढ़ता है, यह बताता है कि बंदर क्या करता है।” → “इस वाक्य में काम वाला शब्द है: चढ़ता है।”

Wrong Tap:
Any other word: soft shake + error cue, “चढ़ता है पर टैप कीजिए।” again; the ghost stays. No three-error ladder; nothing selected for the child.

Completion:
आगे after the summary.
''')

add('p07', 'Page 7 · Guided 2 · «बंदर केला खाता है।» · T3b', '11', '07_WORD_HUNT.png',
    'No heading; rope with one clip; sentence; monkey-eating-banana picture; ghost hand.', '''
Recommendation

VO / Interaction:
“बंदर केला खाता है।” → “खाता है पर टैप कीजिए।” + ghost hand → correct tap → “खाता है, यह बताता है कि बंदर क्या करता है।” → “इस वाक्य में काम वाला शब्द है: खाता है।”

Wrong Tap:
As Page 6.
''')

add('p08', 'Page 8 · Pick the action word · G1', '12', '08_ROPE_TAP.png',
    'Instruction band; three picture cards on the rope.', '''
Recommendation

Question:
“काम वाले शब्द पर टैप कीजिए।” Cards: पतंग · पीना · घर (पीना shows a girl drinking water). Names read after the instruction; taps open after.

Correct:
पीना — “शाबाश! पीना एक काम है।”

Hints:
Hint 1: shake + “फिर से पढ़िए। काम वाले शब्द पर टैप कीजिए।”
Hint 2: read all three, then “जो शब्द बताए कि कोई क्या करता है, उस पर टैप कीजिए।”
Hint 3: glow पीना, lock the others, hand: “पीना एक काम है। पीना पर टैप कीजिए।” — silent success after it.
''')

add('p09', 'Page 9 · Pick the action word · G2', '13', '09_ROPE_TAP.png',
    'Instruction band; three picture cards on the rope.', '''
Recommendation

Question:
“काम वाले शब्द पर टैप कीजिए।” Cards: किताब · कुर्सी · झूलना (a boy on a swing).

Correct:
झूलना — “शाबाश! झूलना एक काम है।”

Hints:
As Page 8; Hint 3: “झूलना एक काम है। झूलना पर टैप कीजिए।”
''')

add('p10', 'Page 10 · Find action words in a sentence · G3', '14', '10_WORD_HUNT.png',
    'No heading; rope with two clips; dadi sentence; picture.', '''
Recommendation

Sentence:
«दादी चाय बनाती हैं और अख़बार पढ़ती हैं।» — targets «बनाती हैं», «पढ़ती हैं» (any order).

Hints:
Hint 1: “फिर से पढ़िए। वह शब्द ढूँढिए जो बताए कि कोई क्या करता है।”
Hint 2: “[word], यह शब्द कोई काम नहीं बताता।” then “काम वाला शब्द बताता है कि कोई क्या करता है।”
Hint 3: glow the next phrase + hand: “बनाती हैं, यह बताता है कि दादी क्या करती हैं। बनाती हैं पर टैप कीजिए।” (likewise पढ़ती हैं).

Completion:
“शाबाश! आपने सारे काम वाले शब्द ढूँढ लिए।” (silent if the last came through Hint 3).
''')

add('p11', 'Page 11 · Drag only the action words · G4', '15', '11_ROPE_SORT.png',
    'Rope «काम वाले शब्द» with two clips; four picture cards.', '''
Recommendation

On Screen:
“काम वाले शब्दों को रस्सी की क्लिप पर लगाइए।” Tray: गेंद · रोना · छाता · धोना (रोना = a crying boy, धोना = a girl washing hands).

Correct:
रोना and धोना to either clip: “शाबाश! रोना एक काम है।” / “शाबाश! धोना एक काम है।” गेंद and छाता stay in the tray; done after the two action words.

Hints (per card):
Hint 1: shake, back. “फिर से पढ़िए। केवल काम वाले शब्दों को क्लिप पर लगाइए।”
Hint 2: the card's name, then “सोचिए, क्या यह कोई काम बताता है?”
Hint 3 on a naming card: “गेंद, यह शब्द कोई काम नहीं बताता। इसे नीचे रहने दीजिए।” (or छाता), then guide the first remaining action card: “रोना एक काम है। इसे क्लिप पर लगाइए।”
''')

add('p12', 'Page 12 · Who does what? · G5', '16', '12_ROPE_SORT.png',
    'No heading; three picture clips (कुत्ता · मुर्गा · गाय); three action cards.', '''
Recommendation

On Screen:
Clips with picture + word: कुत्ता · मुर्गा · गाय. Text cards: «बाँग देता है» · «घास चरती है» · «भौंकता है».

VO:
“कौन क्या करता है? हर काम को सही क्लिप पर लगाइए।” then the three phrases.

Correct (matching line only):
“शाबाश! मुर्गा बाँग देता है।” / “शाबाश! गाय घास चरती है।” / “शाबाश! कुत्ता भौंकता है।”

Hints (per card):
Hint 1: “फिर से पढ़िए। हर काम को सही क्लिप पर लगाइए।”
Hint 2: the phrase, then “सोचिए, यह काम कौन करता है?”
Hint 3: “बाँग देता है, यह मुर्गे का काम है। इसे मुर्गे वाली क्लिप पर लगाइए।” (likewise गाय / कुत्ता).
''')

add('p13', 'Page 13 · Action words in a story · G6', '17', '13_WORD_HUNT.png',
    'No heading; rope with four clips; three-line story; morning picture.', '''
Recommendation

Story:
“सोनू सुबह जल्दी उठता है।
वह दाँत साफ़ करता है और नहाता है।
फिर वह नाश्ता करता है।”
Targets: «उठता है», «साफ़ करता है», «नहाता है», «नाश्ता करता है».

Hints:
As Page 10, with the story's own lines (“उठता है, यह बताता है कि सोनू क्या करता है। उठता है पर टैप कीजिए।” …).

Completion:
“शाबाश! आपने कहानी के सारे काम वाले शब्द ढूँढ लिए।”
''')

add('p14', 'Page 14 · Complete the sentence · G7', '18', '14_SENTENCE_COMPLETE.png',
    'Sky picture; «चिड़िया आसमान में ___ है।»; options पेड़ · उड़ती · घोंसला.', '''
Recommendation

Flow:
“चित्र देखकर सही शब्द चुनकर वाक्य पूरा कीजिए।” → “चिड़िया आसमान में … है।” (pause at the blank) → option names → tap.

Correct:
उड़ती — “शाबाश! चिड़िया आसमान में उड़ती है।”

Hints:
Hint 1: “फिर से देखिए। चित्र देखकर सही शब्द चुनकर वाक्य पूरा कीजिए।”
Hint 2: previews (finding 17), then the instruction.
Hint 3: glow उड़ती + blank, no hand: “चित्र में चिड़िया आसमान में उड़ रही है। उड़ती पर टैप कीजिए।”
''')

add('p15', 'Page 15 · Complete the sentence · G8', '19', '15_SENTENCE_COMPLETE.png',
    'Playground picture; «बच्चे मैदान में ___ हैं।»; options नाव · खेलते · पत्थर.', '''
Recommendation

Flow:
As Page 14 with «बच्चे मैदान में ___ हैं।» and the picture of children playing football.

Correct:
खेलते — “शाबाश! बच्चे मैदान में खेलते हैं।”

Hint 3:
“चित्र में बच्चे मैदान में खेल रहे हैं। खेलते पर टैप कीजिए।” (glow + lock, no hand)
''')

add('game', 'Page 16 · Game · «स्विफ्टी — क्रिया का खज़ाना» (supplied)', '21', '16_IFRAME_GAME.png',
    'The supplied map game: three areas (बगीचा · नदी · गाँव), nine steps, balloons with three words, Swiftee acts each action out, treasure at the end.', '''
Recommendation

Placement:
After Page 15: «अब आपकी बारी!» (VO “अब आपकी बारी! खेल में काम वाले शब्द चुनकर खज़ाने तक पहुँचिए।”), then this game full screen, then the celebration. The game posts its own events (verb_popped, noun_tapped, round_complete, complete).

What it is (as supplied):
A map with three areas. At each of nine steps the child walks Swiftee to a balloon question (one action word + two naming words; from step 4 a sentence is shown too) and Swiftee then acts the chosen word out over an obstacle: दौड़ना, कूदना, चढ़ना, तैरता है, उड़ता है, खींचता है, पढ़ता है, बजाता है, खोलता है. Three wrong taps highlight the right balloon. The treasure opens after nine.

Changes made for the lesson (see findings 6–9):
Recorded Hindi VO for all 24 lines through a bridge script; two lines moved from «तुम» to «आप»; the opening line no longer cut off; the treasure stays visible about 4 s before the celebration.

Open points (findings 14–16):
Wrong-answer line «यह नाम वाला शब्द है।»; some words repeat the lesson's; «फिर खेलें» button inside the lesson.

Developer Notes:
Keep the gameplay as supplied. If the game's word table (const D) is edited, rebuild the lesson: the build script reads the game's lines from the file and records any new line automatically.
''')

add('p17', 'Page 17 · Final celebration · CEL', '22', '17_CELEBRATION.png',
    'Full-page Swiftee celebration after the game.', '''
Recommendation

VO:
“बहुत बढ़िया, दोस्त! आपने काम वाले शब्द पहचानना सीख लिया!”

Flow:
After the game. Play once; fire lesson_completed once.
''')

add('transitions', 'Review cover and phase transitions', '1, 2, 4, 9, 20', None,
    'Reviewer slides and the three Swiftee peek gates.', '''
Recommendation

Tutorial Gate — PPT slide 4:
«चलिए, शुरू करें!» between the landing and Page 2; VO says exactly the title.

Guided Gate — PPT slide 9:
«चलिए, साथ में करें!» before Page 6 (the first guided page); VO says exactly the title.

Independent Gate — PPT slide 20:
«अब आपकी बारी!» after Page 15, before the game. VO: “अब आपकी बारी! खेल में काम वाले शब्द चुनकर खज़ाने तक पहुँचिए।”

Navigation:
Never let a gate's audio or timer unlock आगे on an activity. Page IDs: T1, T2a, T2b, HUB, T3a, T3b, G1–G8, GM, CEL.
''')

COMMON = '''Recommendation — Overall Developer Notes

Style: this lesson follows the rope look the SME ratified on S01 — rope, clips and hanging picture-and-word cards; no top heading on Pages 2–7, 10, 12, 13 (VO only, Swiftee lower left); Pages 6–7 guided ghost-tap; tap-to-fill on Pages 14–15; Page 5 is the «काम वाले शब्द» recap circle; Page 16 is the supplied game.

Action words only: as S01 talks only about naming words, S02 talks only about action words. Never explain a naming word («… नाम है»). A wrong tap hears “यह शब्द कोई काम नहीं बताता।”

An action word is one unit with its helper: «पढ़ती है», «चढ़ता है», «साफ़ करता है» are single chips/targets; «है» alone is never a separate trap.

Bridge the two forms: the dictionary form («दौड़ना») and the sentence form («दौड़ता है») are linked on Page 2 — keep that link in any rewrite.

Hint ladder (guided scored pages): 1st error clarify, 2nd stronger spoken clue, 3rd reveal with restricted interaction. Hand at Hint 3 on Pages 8–13; glow/lock without a hand on Pages 14–15; Pages 6–7 ghost-tap are the guided exception. No automatic placement after Hint 3; success visuals without repeated praise after a Hint-3 answer.

Counters: one per screen on Pages 8, 9, 10, 13, 14, 15; one per card on Pages 11 and 12. Background taps, taps during VO, name-only taps and outside drops do not count.

Keep आगे disabled until the page's completion condition and its feedback finish. Cancel timers, animation callbacks and speech when a page is left.

No repetition: each practice page uses its own everyday action words (ledger in the findings).

Use “आप/कीजिए” throughout; the mascot is «स्विफ्टी». SFX brief and below VO.'''

INTRO = '''यह फ़ाइल HI03H05_L02_S02 (काम वाले शब्द) की end-to-end recommendations है, उसी ढाँचे में जो नाम वाले शब्द (S01) की फ़ाइल में था: developer instructions English में, बच्चे को सुनाई/दिखाई देने वाला text और VO हिन्दी में।

सबसे पहले “Review findings” section है — 4 दिसंबर के आपके notes पर क्या बदला (DONE), supplied game में lesson के लिए क्या बदला, कौन से bug ठीक हुए (FIXED), और क्या SME/developer के फ़ैसले के लिए बाकी है (RECOMMENDED)।

हर page की तस्वीर इसी build का current screen है (fixes के बाद)। “PPT slide” review deck की position है; पूरा block उसी slide के Notes pane में डाला जा सकता है।'''

css = '''*{box-sizing:border-box}body{margin:0;background:#f2f5f8;color:#14283b;font-family:"Nirmala UI","Segoe UI",Arial,sans-serif;line-height:1.7;font-size:16px}main{max-width:1100px;margin:auto;padding:40px 28px 100px}h1{font-size:34px;line-height:1.25;margin:0 0 14px;color:#102e4c}h2{font-size:25px;line-height:1.4;color:#123b61;margin:0 0 8px}h3{font-size:17px;margin:24px 0 7px;color:#173f67}p{margin:0 0 12px;white-space:pre-line}.intro,.common,article,.mapping{background:white;padding:30px 34px;margin:22px 0;border-radius:10px;border:1px solid #dce4ec}figure{margin:20px 0}figure img{display:block;max-width:100%;height:auto;border:1px solid #d7e2eb;border-radius:6px}figcaption{font-size:13px;color:#52677a;margin:8px 0}.locator{background:#edf4fb;padding:14px 18px;border-left:4px solid #3173a8;margin:16px 0 24px}.meta{font-size:14px;color:#4d6379}nav{display:flex;flex-wrap:wrap;gap:8px;margin:20px 0}a{color:#155b91}nav a{background:#e8f1f8;text-decoration:none;padding:6px 11px;border-radius:5px}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:9px 12px;text-align:left;border-bottom:1px solid #dce4ec;vertical-align:top}th{background:#edf3f8}button{background:#155e94;color:white;border:0;border-radius:5px;padding:9px 14px;cursor:pointer;font:inherit;font-size:14px}.tools{display:flex;justify-content:space-between;align-items:center;gap:12px}.block{margin:0 0 16px}#findings{border-left:6px solid #e0a43a}@media(max-width:650px){main{padding:20px 12px}.intro,.common,article,.mapping{padding:20px 18px}h1{font-size:28px}}@media print{body{background:white;font-size:11pt}main{padding:0}.intro,.common,article,.mapping{border:0;padding:0;margin:0 0 20pt}article,.common,.mapping{break-before:page}nav,button{display:none}@page{size:A4;margin:17mm}}'''


def image_uri(fname):
    return 'data:image/png;base64,' + base64.b64encode((SHOTS / fname).read_bytes()).decode()


def gate_uri(fname):
    return 'data:image/png;base64,' + base64.b64encode((SHOTS / '_gates' / fname).read_bytes()).decode()


def body_html(body):
    parts = []
    for block in body.split('\n\n'):
        lines = block.splitlines()
        if block == 'Recommendation':
            continue
        if len(lines) > 1 and (lines[0].endswith(':') or ' — ' in lines[0]):
            parts.append('<div class="block"><h3>' + html.escape(lines[0].rstrip(':')) + '</h3><p>' + html.escape('\n'.join(lines[1:])) + '</p></div>')
        else:
            parts.append('<p>' + html.escape(block) + '</p>')
    return ''.join(parts)


title = 'काम वाले शब्द Developer Recommendations'
parts = ['<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' + title + '</title><style>' + css + '</style></head><body><main>',
         '<header><p class="meta">' + CODE + ' · Grade 3 Hindi · ' + DATE + '</p><h1>काम वाले शब्द<br>Developer Recommendations</h1></header>',
         '<section class="intro"><p>' + html.escape(INTRO) + '</p></section>',
         '<div><button onclick="window.print()">Print / Save as PDF</button></div>',
         '<nav><a href="#mapping">Page mapping</a><a href="#common">Overall notes</a>' + ''.join('<a href="#' + s['key'] + '">' + html.escape(s['title'].split(' · ')[0]) + '</a>' for s in SECTIONS) + '</nav>',
         '<section class="mapping" id="mapping"><h2>कौन सी recommendation कहाँ डालें</h2><table><thead><tr><th>Lesson page / section</th><th>PPT slide</th><th>पहचान</th></tr></thead><tbody>']
for s in SECTIONS:
    parts.append('<tr><td><a href="#' + s['key'] + '">' + html.escape(s['title']) + '</a></td><td>' + s['ppt'] + '</td><td>' + html.escape(s['areas']) + '</td></tr>')
parts += ['</tbody></table></section><section class="common" id="common"><h2>Overall Developer Notes</h2>' + body_html(COMMON) + '</section>']
plain = [title + '\n' + CODE + '\n' + DATE + '\n', INTRO, '\nPAGE MAPPING\n'] + [s['title'] + ' → PPT slide ' + s['ppt'] for s in SECTIONS] + ['\n' + COMMON]
for s in SECTIONS:
    parts.append('<article id="' + s['key'] + '"><div class="tools"><h2>' + html.escape(s['title']) + '</h2><button class="copy" data-key="' + s['key'] + '">Copy recommendation</button></div><p class="meta">PPT slide ' + s['ppt'] + '</p>')
    if s['photo']:
        parts.append('<figure><img src="' + image_uri(s['photo']) + '" alt="' + html.escape(s['title']) + '"><figcaption>Current screen of this build (after the fixes)</figcaption></figure>')
    elif s['key'] == 'transitions':
        for f, label in [('gate_tutorial.png', 'Tutorial gate · PPT 4'), ('gate_guided.png', 'Guided gate · PPT 7'), ('gate_round3.png', 'Independent gate · PPT 17')]:
            parts.append('<figure><img src="' + gate_uri(f) + '" alt="' + label + '"><figcaption>' + label + '</figcaption></figure>')
    parts.append('<div class="locator"><strong>कहाँ बदलाव करना है</strong><br>' + html.escape(s['areas']) + '</div>' + body_html(s['body']) + '</article>')
    plain += ['\n' + '=' * 72 + '\n' + s['title'] + '\nPPT slide: ' + s['ppt'] + '\nकहाँ बदलाव करना है: ' + s['areas'] + '\n\n' + s['body']]
payload = {s['key']: s['body'] for s in SECTIONS}
parts.append('<script type="application/json" id="copydata">' + json.dumps(payload, ensure_ascii=False).replace('</', r'<\/') + '</script><script>const data=JSON.parse(document.getElementById("copydata").textContent);document.querySelectorAll(".copy").forEach(b=>b.addEventListener("click",async()=>{try{await navigator.clipboard.writeText(data[b.dataset.key]);b.textContent="Copied";setTimeout(()=>b.textContent="Copy recommendation",1800)}catch(e){const t=document.createElement("textarea");t.value=data[b.dataset.key];document.body.append(t);t.select();document.execCommand("copy");t.remove();b.textContent="Copied"}}));</script></main></body></html>')
OUT.mkdir(exist_ok=True)
(OUT / (CODE + '_Developer_Recommendations.html')).write_text(''.join(parts), encoding='utf-8')
(OUT / (CODE + '_Recommendations_Copy_Paste.txt')).write_text('\n'.join(plain), encoding='utf-8-sig')
(OUT / 'recommendations_content.json').write_text(json.dumps(SECTIONS, ensure_ascii=False, indent=2), encoding='utf-8')
with zipfile.ZipFile(OUT / (CODE + '_Recommendations_and_Photos.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
    for name in [CODE + '_Developer_Recommendations.html', CODE + '_Recommendations_Copy_Paste.txt']:
        z.write(OUT / name, name)
    for s in SECTIONS:
        if s['photo']:
            z.write(SHOTS / s['photo'], 'Page_Photos/' + s['photo'])
    for f in ['gate_tutorial.png', 'gate_guided.png', 'gate_round3.png']:
        z.write(SHOTS / '_gates' / f, 'Page_Photos/' + f)
print(json.dumps({'sections': len(SECTIONS), 'characters': sum(len(s['body']) for s in SECTIONS)}, ensure_ascii=False))
