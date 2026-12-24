# -*- coding: utf-8 -*-
"""Build HI03H05_L02_S02 — Grade 3 Hindi: काम वाले शब्द (क्रिया).

CONTENT ONLY — the flow, the ladder, templated lines and guards live in bhasha_moti_lib.py.

Curriculum (verbatim, curriculum/hindi_g3_skills.json, from Hindi_fusion master_G3.xlsx):
    HI03H05_L02_S02 · कहानी या वाक्यों में आने वाले काम वाले शब्द (क्रिया) पहचानता है।
Carried (labelled) from the old progression file, old code HI03H11_L03_S02:
    pedagogy  ट्यूटोरियल: क्रिया-शब्द उभारकर दिखाएँ · गाइडेड: वाक्य में काम वाले शब्द पर टैप ·
              स्वतंत्र: नई कहानी में स्वयं पहचाने;  interaction: एनिमेशन क्रिया को चलाकर दिखाता है
    misconceptions  (1) नाम/काम वाले शब्द गड्डमड्ड ('लड़का' को काम वाला शब्द)
                    (2) संज्ञा से जुड़ी क्रिया को नज़रअंदाज़ करना

THE USER'S NOTES OF 2026-12-04 (applied here):
  * the sentence tutorial keeps only the user's two sentences, ONE PER SLIDE:
      T2a «मीना स्कूल जाती है।»   T2b «रोहन खाना खाता है।»
    (dictated as «रोहन खाना खेलता है» — read as खाता है: «खाना खेलता है» is not a sentence; flagged)
  * NEW recap slide after them (HUB): a circle «काम वाले शब्द» in the middle, arrows to the words
    met so far, one by one, then «… इन्हें काम वाले शब्द कहते हैं।» (the note said «नाम वाले शब्द»
    for the circle — read as काम, which is what the slide explains; flagged)
  * Page 4 split in two: T3a «बंदर पेड़ पर चढ़ता है।»  T3b «बंदर केला खाता है।» (one target each)
  * no repetition: every practice page gets its OWN everyday action words (see the ledger below)
  * the round-3 game is the user's «स्विफ्टी — क्रिया का खज़ाना» (Swiftee_Kriya_Quest_Enhanced.html);
    the earlier balloon game is in _quarantine/game_balloons_v1/

Action-word ledger (lesson): दौड़ना नाचना लिखना तैरना (T1) · जाती है (T2a) · खाता है (T2b, T3b) ·
चढ़ता है (T3a) · पीना (G1) · झूलना (G2) · बनाती हैं पढ़ती हैं (G3) · रोना धोना (G4) ·
भौंकता है बाँग देता है चरती है (G5) · उठता है साफ़ करता है नहाता है नाश्ता करता है (G6) ·
उड़ती (G7) · खेलते (G8). Only «खाता है» appears twice — both sentences are the user's.

Run:  PYTHONUTF8=1 py -3.13 build_skill_HI03H05_L02_S02.py
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from bhasha_moti_lib import Lesson   # noqa: E402

GAME = "Swiftee_Kriya_Quest_Enhanced.html"

L = Lesson(
    code="HI03H05_L02_S02",
    title_hi="काम वाले शब्द", title_en="Action words (verbs)",
    skill_hi="कहानी या वाक्यों में आने वाले काम वाले शब्द (क्रिया) पहचानता है।",
    landing_vo="नमस्ते दोस्त, मैं हूँ स्विफ्टी। आज हम काम वाले शब्दों के बारे में जानेंगे।",
    landing_cards=[("दौड़ना", "obj_daudna", "🏃"), ("नाचना", "obj_nachna", "💃"),
                   ("लिखना", "obj_likhna", "✍️"), ("तैरना", "obj_tairna", "🏊")],
    recap="बहुत बढ़िया, दोस्त! आपने काम वाले शब्द पहचानना सीख लिया!",
    word_class="काम वाला शब्द",
    hand={"G1": True, "G2": True, "G3": True, "G4": True, "G5": True, "G6": True,
          "G7": False, "G8": False},
    gate_vo={"tutorial": "चलिए, शुरू करें!",
             "guided": "चलिए, साथ में करें!",
             "practice": "अब आपकी बारी! खेल में काम वाले शब्द चुनकर खज़ाने तक पहुँचिए।"},
    banned=["नाम"],      # the lesson's own lines talk about action words only
)

WHY = "यह शब्द कोई काम नहीं बताता।"
HUNT_H1 = "फिर से पढ़िए। वह शब्द ढूँढिए जो बताए कि कोई क्या करता है।"
HUNT_H2 = "काम वाला शब्द बताता है कि कोई क्या करता है।"


def game_lines(path):
    """Every line the supplied game speaks, read from the game itself so the recordings follow
    its text: say('…') literals, and the 9 question/correct lines from its D[] table (question
    text for steps 4-9 gets « काम वाला शब्द चुनिए।» appended, exactly as the game does)."""
    src = open(path, encoding="utf-8").read()
    table = src[src.index("const D=["):src.index("]];", src.index("const D=[")) + 2]   # the game's step table only
    rows = re.findall(r"\['([^']*)','([^']*)','([^']*)','(\w+)','([^']*)','([^']*)'\]", table)
    lines = {}
    for k, (verb, n1, n2, act, q, ok) in enumerate(rows):
        lines["q%d" % (k + 1)] = q if k < 3 else q + " काम वाला शब्द चुनिए।"
        lines["ok%d" % (k + 1)] = ok
    for n, t in enumerate(re.findall(r"say\('([^']+)'\)", src)):
        lines["s%d" % (n + 1)] = t
    for n, t in enumerate(re.findall(r"say\(attempt===1\?'([^']+)':\s*'([^']+)'\)", src)):
        lines["wrong1"], lines["wrong2"] = t
    uniq, seen = {}, set()
    for k, t in lines.items():
        if t not in seen:
            seen.add(t)
            uniq[k] = t
    return uniq


slides = [
    # ================================================================ tutorial
    L.meet("T1", "काम वाले शब्द", "आइए, देखें कि काम वाले शब्द क्या होते हैं।", [
        ("राजू दौड़ता है", "दौड़ना", "obj_daudna", "🏃", "यह है दौड़ना।", "दौड़ना एक काम है। राजू दौड़ता है।"),
        ("मीना नाचती है", "नाचना", "obj_nachna", "💃", "यह है नाचना।", "नाचना एक काम है। मीना नाचती है।"),
        ("सीमा लिखती है", "लिखना", "obj_likhna", "✍️", "यह है लिखना।", "लिखना एक काम है। सीमा लिखती है।"),
        ("सोनू तैरता है", "तैरना", "obj_tairna", "🏊", "यह है तैरना।", "तैरना एक काम है। सोनू तैरता है।"),
    ]),

    L.hunt_demo("T2a", "वाक्य में काम वाला शब्द देखिए।", "आइए, इस वाक्य में काम वाला शब्द ढूँढें।", [
        ("मीना",), ("स्कूल",), ("जाती है।", True, None, "jaati_hai"),
    ], [(2, "जाती है, यह बताता है कि मीना क्या करती है। यह काम वाला शब्द है।")],
        "इस वाक्य में काम वाला शब्द है: जाती है।",
        scene="scn_meena_jaati", scene_emoji="🎒"),

    L.hunt_demo("T2b", "वाक्य में काम वाला शब्द देखिए।", "आइए, एक और वाक्य देखें।", [
        ("रोहन",), ("खाना",), ("खाता है।", True, None, "khata_hai"),
    ], [(2, "खाता है, यह बताता है कि रोहन क्या करता है। यह काम वाला शब्द है।")],
        "इस वाक्य में काम वाला शब्द है: खाता है।",
        scene="scn_rohan_khana", scene_emoji="🍛"),

    L.hub("HUB", "काम वाले शब्द", "काम वाले शब्द", "आइए, अब तक के काम वाले शब्द एक साथ देखें।", [
        ("दौड़ना", "obj_daudna", "🏃", "दौड़ना"),
        ("नाचना", "obj_nachna", "💃", "नाचना"),
        ("लिखना", "obj_likhna", "✍️", "लिखना"),
        ("जाती है", "scn_meena_jaati", "🎒", "जाती है"),
        ("खाता है", "scn_rohan_khana", "🍛", "खाता है"),
    ], "ये सभी शब्द कोई काम बताते हैं। इन्हें काम वाले शब्द कहते हैं।"),

    # ================================================================ guided
    L.hunt_guided("T3a", "वाक्य में काम वाले शब्द पर टैप कीजिए।", [
        ("बंदर",), ("पेड़",), ("पर",), ("चढ़ता है।", True, None, "chadhta_hai"),
    ], [(3, "चढ़ता है पर टैप कीजिए।", "अभी चढ़ता है पर टैप कीजिए।",
         "चढ़ता है, यह बताता है कि बंदर क्या करता है।")],
        [], "इस वाक्य में काम वाला शब्द है: चढ़ता है।",
        scene="scn_bandar_ped", scene_emoji="🐒"),

    L.hunt_guided("T3b", "वाक्य में काम वाले शब्द पर टैप कीजिए।", [
        ("बंदर",), ("केला",), ("खाता है।", True, None, "khata_hai"),
    ], [(2, "खाता है पर टैप कीजिए।", "अभी खाता है पर टैप कीजिए।",
         "खाता है, यह बताता है कि बंदर क्या करता है।")],
        [], "इस वाक्य में काम वाला शब्द है: खाता है।",
        scene="scn_bandar_baag", scene_emoji="🍌"),

    L.tap("G1", "काम वाले शब्द पर टैप कीजिए।", "काम वाले शब्द पर टैप कीजिए।",
          [("पतंग", "patang", "obj_patang_full", "🪁"), ("पीना", "peena", "obj_peena", "🥛"),
           ("घर", "ghar", "obj_ghar", "🏠")], "पीना",
          "फिर से पढ़िए। काम वाले शब्द पर टैप कीजिए।",
          "जो शब्द बताए कि कोई क्या करता है, उस पर टैप कीजिए।",
          "पीना एक काम है। पीना पर टैप कीजिए।",
          "शाबाश! पीना एक काम है।"),

    L.tap("G2", "काम वाले शब्द पर टैप कीजिए।", "काम वाले शब्द पर टैप कीजिए।",
          [("किताब", "kitab", "obj_kitab", "📕"), ("कुर्सी", "kursi", "obj_kursi", "🪑"),
           ("झूलना", "jhoolna", "obj_jhoolna", "🎠")], "झूलना",
          "फिर से पढ़िए। काम वाले शब्द पर टैप कीजिए।",
          "जो शब्द बताए कि कोई क्या करता है, उस पर टैप कीजिए।",
          "झूलना एक काम है। झूलना पर टैप कीजिए।",
          "शाबाश! झूलना एक काम है।"),

    L.hunt("G3", "वाक्य में काम वाले शब्दों पर टैप कीजिए।",
           "वाक्य में काम वाले शब्दों पर टैप कीजिए।", [
        ("दादी", False, None, "dadi3", "दादी, " + WHY),
        ("चाय", False, None, "chaay", "चाय, " + WHY),
        ("बनाती हैं", True, None, "banati_hain", None,
         "बनाती हैं, यह बताता है कि दादी क्या करती हैं। बनाती हैं पर टैप कीजिए।"),
        ("और", False, None, "aur", "और, " + WHY),
        ("अख़बार", False, None, "akhbaar", "अख़बार, " + WHY),
        ("पढ़ती हैं।", True, None, "padhti_hain", None,
         "पढ़ती हैं, यह बताता है कि दादी क्या करती हैं। पढ़ती हैं पर टैप कीजिए।"),
    ], HUNT_H1, HUNT_H2, "शाबाश! आपने सारे काम वाले शब्द ढूँढ लिए।",
        scene="scn_dadi_chai", scene_emoji="👵"),

    L.sort("G4", "काम वाले शब्दों को रस्सी की क्लिप पर लगाइए।",
           "काम वाले शब्दों को रस्सी की क्लिप पर लगाइए।",
           [("kaam", "", 1), ("kaam", "", 1)], [
        ("गेंद", None, "obj_gend", "⚽", "gend", None, None, "गेंद, यह शब्द कोई काम नहीं बताता। इसे नीचे रहने दीजिए।"),
        ("रोना", "kaam", "obj_rona", "😢", "rona", "शाबाश! रोना एक काम है।",
         "रोना एक काम है। इसे क्लिप पर लगाइए।", None),
        ("छाता", None, "obj_chhata", "☂️", "chhata", None, None, "छाता, यह शब्द कोई काम नहीं बताता। इसे नीचे रहने दीजिए।"),
        ("धोना", "kaam", "obj_dhona", "🧼", "dhona", "शाबाश! धोना एक काम है।",
         "धोना एक काम है। इसे क्लिप पर लगाइए।", None),
    ], "फिर से पढ़िए। केवल काम वाले शब्दों को क्लिप पर लगाइए।",
       "सोचिए, क्या यह कोई काम बताता है?", rope_label="काम वाले शब्द"),

    L.sort("G5", "कौन क्या करता है? हर काम को सही क्लिप पर लगाइए।",
           "कौन क्या करता है? हर काम को सही क्लिप पर लगाइए।",
           [("kutta", "कुत्ता", 1, "obj_kutta", "🐕"), ("murga", "मुर्गा", 1, "obj_murga", "🐓"),
            ("gaay", "गाय", 1, "obj_gaay", "🐄")], [
        ("बाँग देता है", "murga", None, "", "baang_deta_hai", "शाबाश! मुर्गा बाँग देता है।",
         "बाँग देता है, यह मुर्गे का काम है। इसे मुर्गे वाली क्लिप पर लगाइए।", None),
        ("घास चरती है", "gaay", None, "", "ghaas_charti_hai", "शाबाश! गाय घास चरती है।",
         "घास चरती है, यह गाय का काम है। इसे गाय वाली क्लिप पर लगाइए।", None),
        ("भौंकता है", "kutta", None, "", "bhaunkta_hai", "शाबाश! कुत्ता भौंकता है।",
         "भौंकता है, यह कुत्ते का काम है। इसे कुत्ते वाली क्लिप पर लगाइए।", None),
    ], "फिर से पढ़िए। हर काम को सही क्लिप पर लगाइए।",
       "सोचिए, यह काम कौन करता है?", no_heading=True),

    L.hunt("G6", "कहानी में काम वाले शब्दों पर टैप कीजिए।",
           "कहानी में काम वाले शब्दों पर टैप कीजिए।", [
        ("सोनू", False, None, "sonu", "सोनू, " + WHY),
        ("सुबह", False, None, "subah", "सुबह, " + WHY),
        ("जल्दी", False, None, "jaldi", "जल्दी, " + WHY),
        ("उठता है।", True, None, "uthta_hai", None, "उठता है, यह बताता है कि सोनू क्या करता है। उठता है पर टैप कीजिए।"),
        "/",
        ("वह", False, None, "vah2", "वह, " + WHY),
        ("दाँत", False, None, "daant", "दाँत, " + WHY),
        ("साफ़ करता है", True, None, "saaf_karta_hai", None, "साफ़ करता है, यह बताता है कि सोनू क्या करता है। साफ़ करता है पर टैप कीजिए।"),
        ("और", False, None, "aur", "और, " + WHY),
        ("नहाता है।", True, None, "nahata_hai", None, "नहाता है, यह बताता है कि सोनू क्या करता है। नहाता है पर टैप कीजिए।"),
        "/",
        ("फिर", False, None, "phir", "फिर, " + WHY),
        ("वह", False, None, "vah2", "वह, " + WHY),
        ("नाश्ता करता है।", True, None, "naashta_karta_hai", None, "नाश्ता करता है, यह बताता है कि सोनू क्या करता है। नाश्ता करता है पर टैप कीजिए।"),
    ], HUNT_H1, HUNT_H2, "शाबाश! आपने कहानी के सारे काम वाले शब्द ढूँढ लिए।",
        scene="scn_sonu_subah", scene_emoji="🪥"),

    L.sentence("G7", "चिड़िया आसमान में ", " है।", "उड़ती", "scn_chidiya_aasman", "🐦", [
        ("पेड़", "ped", "obj_ped", "🌳"),
        ("उड़ती", "udti", "obj_chidiya", "🐦"),
        ("घोंसला", "ghonsla", "obj_ghonsla", "🪺"),
    ], "चित्र में चिड़िया आसमान में उड़ रही है। उड़ती पर टैप कीजिए।",
       "शाबाश! चिड़िया आसमान में उड़ती है।"),

    L.sentence("G8", "बच्चे मैदान में ", " हैं।", "खेलते", "scn_bachche_maidan", "⚽", [
        ("नाव", "naav", "obj_naav", "⛵"),
        ("खेलते", "khelte", "obj_khelna", "🤸"),
        ("पत्थर", "patthar", "obj_patthar", "🪨"),
    ], "चित्र में बच्चे मैदान में खेल रहे हैं। खेलते पर टैप कीजिए।",
       "शाबाश! बच्चे मैदान में खेलते हैं।"),

    # ================================================================ round 3 — the user's game
    L.external_game("GM", GAME, game_lines(os.path.join(L.bundle, GAME)), "s1"),

    L.celebration(),
]

if __name__ == "__main__":
    L.emit(slides)
