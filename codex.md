# Kriya submarine game: art to generate with Codex

Run Codex from this folder (`HI03H05_L02_S02_file-2`). All paths below start here.

- **Part A: generate now.** Submarine and Swiftee in the lesson's 2D style.
- **Part B: wait.** Level-transition art. Generate only the option that has been chosen.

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
