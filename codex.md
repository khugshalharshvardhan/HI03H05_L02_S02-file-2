# Kriya submarine game: art to generate with Codex

Run Codex from this folder (`HI03H05_L02_S02_file-2`). All paths below start here.

- **Part A: generate now.** Submarine and Swiftee in the lesson's 2D style.
- **Part B: wait.** Level-transition art. Generate only the option that has been chosen.
- **Part C: generate now.** Small sea creatures: the ones that carry the word bubbles, and the friends the submarine rescues.
- **Part D: generate now.** Word pictures for the ray-shooter game's capsules. The game shows an emoji until each file exists.

> Note: the game is now the ray shooter. It does not use the Part C sea creatures. Keep those files; they are not needed for now.

Do not edit any HTML, JS or existing image. Only add the new files listed here.

---

## Part A: 2D submarine set

### Instruction to paste into Codex

> Read `codex.md`, Part A. Open the reference images listed there. Generate the files A1 to A4 and save them in `3_BUILD/assets/kriya_mela/sub2d/` with the exact names, canvas sizes and alignment given. Run the checks at the end of Part A and fix anything that fails. A5 is optional. Do not change any other file.

### Reference images

| Use for | File |
|---|---|
| **Swiftee's design and art style (main reference)** | `3_BUILD/assets/UI/swifty_celebration.png` |
| Swiftee's face, close up | `3_BUILD/assets/UI/sw_head_neutral.webp` |
| Worried expression | `3_BUILD/assets/UI/sw_head_tryagain.webp` |
| Submarine's shape, pose and position only, **not its style** | `3_BUILD/assets/kriya_mela/underwater-3d/submarine-body.png` |

### Style (add to every prompt in Part A)

> Flat 2D children's-book cartoon, the same art style as the Swiftee reference. Clean, even, darker-toned outlines, flat colours with one soft cel-shadow and one small highlight. No 3D render, no glossy plastic or metal reflections, no photo texture, no gradients that look like lighting. Swiftee is a small white bird with a round head, one small feather tuft on top, large dark-blue eyes with white highlights, short thin blue eyebrows, a small orange-yellow beak, a mustard-yellow hoodie with the hood DOWN, a brown strap across the chest and a round smiley badge. Transparent background. No text, no letters, no watermark, no ground shadow.

### Rules for A1 to A3

- Canvas is exactly **680 x 551 px**, PNG with real transparency.
- The submarine faces **right**, with the same size and position as `submarine-body.png`, so the files can be stacked without moving.
- Draw **one complete master submarine first**, then make A1, A2 and A3 from it. Do not draw them separately, or they will not line up.
- The periscope joins the hull at a grey collar centred on **x = 450, y = 123**. The game spins the periscope around this point.
- The mechanical claw is drawn by the game and comes out of the lower front hull near **x = 571, y = 463**. Keep that spot plain.

### A1. `sub_body.png`

> A cute rounded yellow submarine in side view, facing right. Two round teal portholes, an orange tail fin and an orange lower fin, small rivets, a small headlight at the lower front, and a short grey collar on the top deck where a periscope would plug in. A large clear round window at the front shows Swiftee smiling, looking right, with both wings on a small steering wheel. NO periscope above the collar. NO propeller blades at the back, only the short shaft.

### A2. `sub_body_worried.png`

> Exactly the same image as `sub_body.png`. Change only Swiftee's face: worried eyebrows tilted up in the middle, wide eyes, small open frown. Every other pixel stays the same.

### A3. `sub_periscope.png`

> Only the periscope from the master submarine: a yellow pipe that rises from the collar, bends to the right and ends in a round teal lens with a yellow rim. The bottom of the pipe sits at x = 450, y = 123. Everything else on the 680 x 551 canvas is transparent.

### A4. `sub_wave.png`

Canvas **650 x 581 px**, transparent. Used in the treasure scene at the end.

> The complete submarine, with its periscope and orange propeller. Swiftee is in the round window, laughing with an open beak and waving one wing at the viewer.

### A5. `sub_propeller_sheet.png` (optional)

Without this file the game keeps its current propeller.

Canvas **1200 x 265 px**, transparent: 12 frames in one row, each exactly **100 x 265 px**.

> A flat 2D orange submarine propeller seen from the side, making one full turn over 12 frames. The hub stays at the same point in every frame. Blades get wider and narrower as they turn. The last frame leads smoothly back into the first.

Match the hub position to `3_BUILD/assets/kriya_mela/underwater-3d/propeller-sheet.png`. If the generated frames drift, draw one clean frame and build the sheet with a script.

### Checks

1. File names and canvas sizes are exact, and the corners are fully transparent.
2. A1 + A3 stacked at 0,0 look like one complete submarine, with no gap and no double pipe at the collar.
3. Switching between A1 and A2 changes only the face.
4. Next to `swifty_celebration.png`, Swiftee looks like the same character by the same artist.
5. No white or coloured fringe on a dark blue background.

The game picks up the new set by itself once **A1, A2, A3 and A4** are all in the folder. No code change is needed.

---

## Part B: level transitions (do not generate yet)

Waiting for a choice between the options below. The game has four places: coral reef, sunken ship, pearl cave, deep sea.

**Style for every option:**

> Painted underwater game background for children aged 8 to 9, matching the colours and level of detail of `3_BUILD/assets/kriya_mela/underwater-3d/cave.jpg` and `ocean.jpg`. No characters, no submarine, no text.

Save in `3_BUILD/assets/kriya_mela/transition/`.

### Option 1: swim through an underwater cave

The submarine enters a cave, it goes dark, and it comes out in the next place.

- `cave_entrance.png`, 1600 x 750, transparent:
  > A large rocky cave mouth in side view, taller than the picture, with seaweed and small corals on the rock. The opening is on the left and leads into darkness on the right. The right edge is solid dark navy `#021a2d`.
- `cave_inside.jpg`, 2666 x 750:
  > The inside of a dark underwater tunnel with rock above and below, glowing blue and purple crystals, and a clear path through the middle. The left and right edges match so it can repeat.
- `cave_exit.png`, 1600 x 750, transparent:
  > The same cave seen from the exit side. The left edge is solid dark navy `#021a2d`. The opening is on the right and is transparent.

### Option 2: a curtain of seaweed and coral

Tall plants sweep across the screen and the new place is behind them.

- `seaweed_curtain.png`, 2000 x 750, transparent:
  > A thick wall of tall seaweed, kelp and coral seen close to the camera, full height. The middle 1400 px is completely covered with no gaps. The left and right ends thin out into separate plants.

### Option 3: a bubble whirlpool

The submarine is pulled into a glowing whirlpool and comes out in the next place.

- `whirlpool.png`, 1400 x 1400, transparent:
  > A round underwater whirlpool seen from the front, made of swirling white and turquoise water and many bubbles, with a bright centre. It is perfectly centred so it can spin.

### Extra for any option: a new deep-sea background

Level 4 is currently the level 1 background made darker.

- `deep.jpg`, 1333 x 750:
  > The deep ocean floor, dark indigo blue, with softly glowing jellyfish far away, glowing plants and tall rocks at the edges. The middle is calm and empty so word bubbles are easy to read. The sandy floor is in the bottom 60 px.

---

## Part C: sea creatures (carriers and friends)

The game already works without these files: it uses the fish and pufferfish from `underwater-3d/` until all three files of a group exist. Then it switches by itself.

### Instruction to paste into Codex

> Read `codex.md`, Part C. Open the reference images listed in Part A. Generate the files C1 to C6 and save them in `3_BUILD/assets/kriya_mela/sealife/` with the exact names, canvas sizes and facing direction given. Run the checks at the end of Part C. Do not change any other file.

### Style (add to every prompt in Part C)

> Flat 2D children's-book cartoon, the same art style as the Swiftee reference `3_BUILD/assets/UI/swifty_celebration.png`. Clean, even, darker-toned outlines, flat colours with one soft cel-shadow and one small highlight. Cute, friendly face with big eyes and a small smile. Simple shapes that are still clear at 60 to 90 px wide. Transparent background. No text, no letters, no watermark, no ground shadow, no bubbles, no water, nothing else in the picture.

### Rules

- PNG with real transparency. The creature fills the canvas with about 8 px of empty space on each side.
- Keep the colours calm and soft. These creatures sit next to the words and must never be brighter than the word bubbles.
- None of them may look like any word in the game (no fish, frog, bird, cow, horse or monkey), so they never give away an answer.
- The game shrinks these to 60 to 90 px. Check that each one still reads clearly at that size.

### Carriers: each swims under a word bubble and holds it up

Canvas **240 x 180 px**. They face **LEFT** (towards the submarine). The top of the body is flat or gently rounded so a bubble can sit on it.

- **C1. `carrier_turtle.png`**
  > A small sea turtle swimming, seen from the side, facing left, with a soft green shell and its front flippers stretched forward.
- **C2. `carrier_seahorse.png`**
  > A small yellow-orange seahorse, seen from the side, facing left, with a curled tail. Stretch it a little wider than usual so it fits the canvas.
- **C3. `carrier_ray.png`**
  > A small friendly manta ray, seen slightly from above, facing left, with soft blue-grey wings spread out flat.

### Friends: one is rescued at the end of each level and swims behind the submarine

Canvas **240 x 240 px**. They face **RIGHT** (the way the submarine travels). Happy expression.

- **C4. `friend_starfish.png`**
  > A small pink-coral starfish with a happy face, one arm raised as if waving.
- **C5. `friend_octopus.png`**
  > A small round purple baby octopus with a happy face, its tentacles curled softly underneath.
- **C6. `friend_whale.png`**
  > A small round light-blue baby whale with a happy face and a little water spout on top, facing right.

### Checks

- There are exactly 6 files in `3_BUILD/assets/kriya_mela/sealife/`, with the names above.
- Carriers are 240 x 180 and face left. Friends are 240 x 240 and face right.
- The corners are fully transparent (alpha 0) and there is no white or checkerboard fringe around the edges.
- All six look like one set and match Swiftee's flat 2D style. Nothing looks 3D or glossy.

---

## Part D: word pictures for the capsules

The ray-shooter game shows a picture above the word in each capsule, and in the radar in level 1. These 14 words have no picture yet, so the game shows an emoji. When a file below exists, the game uses it instead by itself.

### Instruction to paste into Codex

> Read `codex.md`, Part D. Open the reference images listed there. Generate the files D1 to D14 and save them in `3_BUILD/assets/kriya_mela/words/` with the exact names and canvas size given. Run the checks at the end of Part D and fix anything that fails. Do not change any other file.

### Reference images (match these exactly)

| Use for | File |
|---|---|
| **Art style for children doing an action (main reference)** | `3_BUILD/assets/kriya_mela/underwater-3d/run.png` |
| Art style, more children | `3_BUILD/assets/kriya_mela/underwater-3d/dance.png`, `read.png`, `sleep.png`, `drink.png` |
| Art style for objects | `3_BUILD/assets/kriya_mela/underwater-3d/ball.png`, `book.png`, `tree.png` |

### Style (add to every prompt in Part D)

> The same art style as the reference pictures: a soft, lightly 3D children's-cartoon illustration with smooth painted shading, rounded friendly shapes, warm natural colours and a gentle highlight. Children look Indian, aged 7 to 9, with the same proportions, big friendly eyes and the clothing style of the references. One single subject, centred, seen clearly, filling about 90% of the canvas. Transparent background. No text, no letters, no numbers, no watermark, no ground, no ground shadow, no background scenery, no frame.

### Rules

- Canvas is exactly **480 x 480 px**, PNG with real transparency.
- The picture must still be easy to recognise at **80 px** wide, so keep it simple, with one clear silhouette.
- **Actions** (marked ACTION) show one child clearly doing the action, in a full-body pose. **Objects** (marked OBJECT) show the object alone, with no child.
- Each picture must show only its own word. In the game, actions and objects appear side by side, and the child has to tell them apart. For example, `khelna.png` must not look like a toy, and `baithna.png` must show the child sitting, not just a chair.

### Files

| # | File | Word | Type | Prompt |
|---|---|---|---|---|
| D1 | `seb.png` | सेब | OBJECT | One shiny red apple with a short brown stem and one green leaf. |
| D2 | `baithna.png` | बैठना | ACTION | A girl sitting on a small wooden chair, hands on her knees, smiling, seen from the side at a slight angle so the sitting pose is obvious. |
| D3 | `khilauna.png` | खिलौना | OBJECT | A colourful wooden toy train with three small carriages, red, yellow and blue. |
| D4 | `pencil.png` | पेंसिल | OBJECT | One yellow pencil with a pink eraser and a sharpened tip, lying at a slight diagonal. |
| D5 | `koodna.png` | कूदना | ACTION | A boy jumping high in the air with both knees bent and arms raised, clearly off the ground, happy face. |
| D6 | `joote.png` | जूते | OBJECT | A pair of children's sports shoes, blue with white soles and laces, side by side. |
| D7 | `sadak.png` | सड़क | OBJECT | A short stretch of grey road with a white dashed centre line, seen from slightly above, running away from the viewer, as a small rounded tile with grassy edges. No cars, no people. |
| D8 | `takiya.png` | तकिया | OBJECT | One soft, plump white pillow with a light-blue patterned cover. |
| D9 | `bistar.png` | बिस्तर | OBJECT | A small single bed with a wooden frame, a folded blanket and a pillow, seen from the side at a slight angle. Nobody on it. |
| D10 | `phool.png` | फूल | OBJECT | One bright marigold-orange flower with a short green stem and two leaves. |
| D11 | `mor.png` | मोर | OBJECT | A peacock standing, seen from the side, with its colourful tail feathers spread open behind it. |
| D12 | `gilaas.png` | गिलास | OBJECT | One clear glass tumbler, three-quarters full of water, with a soft highlight. |
| D13 | `botal.png` | बोतल | OBJECT | One blue plastic water bottle with a white cap. |
| D14 | `khelna.png` | खेलना | ACTION | Two children playing tag in a fun pose: one running and laughing, the other reaching out to touch them. No toy, no ball. |

### Checks

- There are exactly 14 files in `3_BUILD/assets/kriya_mela/words/`, with the names above.
- Every file is 480 x 480 with fully transparent corners (alpha 0) and no white or checkerboard fringe.
- Placed next to `run.png` and `ball.png`, all 14 look like the same set.
- Shrink each one to 80 px wide: it is still easy to tell what it is.

