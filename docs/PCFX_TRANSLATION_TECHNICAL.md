# Farland Story FX: how the English is put on the PC-FX disc

A full description of the disc patch `farland-story-fx-english-v4.xdelta`: where every text and picture is, how the
message boxes over speech and films are drawn, how the menus, battles and credits are replaced, and how to change any of it.

The game's own text and the menu graphics were found and first translated by **Djlpap** (releases 1 and 2, 2020 and 2021).
**hasnopants** revised that text in R4. This patch keeps Djlpap's menu graphics, uses a wording checked again against the
Japanese, and adds what the earlier patches could not reach: voiced speech, films and the staff roll.

The patch is [`farland-story-fx-english-v4.xdelta`](../farland-story-fx-english-v4.xdelta) in this repository. The files named
`tools/pcfx_patch.py`, `src/...`, `assets/...` and `data/*.csv` below belong to the separate port project the patch is built from,
and are not in this repository. Nothing but the patch and the original disc is needed to play.

Contents

1. [Overview](#1-overview)
2. [The disc, addresses and tools](#2-the-disc-addresses-and-tools)
3. [The main text](#3-the-main-text)
4. [The menu graphics](#4-the-menu-graphics)
5. [Hooks: how new code gets into the game](#5-hooks-how-new-code-gets-into-the-game)
6. [The message box](#6-the-message-box)
7. [Boxes over speech](#7-boxes-over-speech)
8. [Boxes over films](#8-boxes-over-films)
9. [The staff roll](#9-the-staff-roll)
10. [Memory map of the new part](#10-memory-map-of-the-new-part)
11. [Building and changing the patch](#11-building-and-changing-the-patch)
12. [Testing, limits and mistakes to avoid](#12-testing-limits-and-mistakes-to-avoid)
- [Appendix A: every text of the game](#appendix-a-every-text-of-the-game)

---

## 1. Overview

The Japanese is stored in four different ways, so there are four methods.

| What the player sees | How the disc holds it | Method |
|---|---|---|
| Menus, items, names, battle messages, spells | Shift-JIS text | English written over it, or moved and its pointers changed (section 3) |
| Unit menu and main menu | Pictures: 8x8 tiles | Tiles redrawn (section 4) |
| Speech in 177 scenes | Only as voice recordings, no text at all | New code draws a box in time with each voice clip (sections 5 to 7) |
| 12 films | Only as sound and video | The same box, timed by the frame counter (section 8) |
| Staff roll | A tile map, with the Japanese as pictures | New code recognizes each line and draws English tiles (section 9) |

No file on the disc moves and its size stays the same. The films, voices and maps themselves are not touched. 131 of the
227,993 sectors differ.

## 2. The disc, addresses and tools

The patch is for **track 2** as made by TurboRip: 2048 bytes a sector, 466,929,664 bytes.

| | MD5 |
|---|---|
| Original track 2 | `841634169ec9637ff2a7aaae1733de18` |
| With this patch (v4) | `bf872acb2cf76fffd773e53331d9d6d3` |
| Djlpap release 1 | `ce52b9398fdcbce4d30faa4c37216514` |
| Djlpap release 2 | `abb9fa416be4d8c0e1414601fcf19b64` |

The console's processor is a NEC V810. All values are little endian: the pointer `0x0000CE43` is `43 CE 00 00` in a hex editor.

**Two kinds of address.** The whole program is one block, ISO `0x1000` to `0xC1000`. The console loads it at RAM `0x8000`.

    RAM address = ISO offset + 0x7000        (only for the program, ISO 0x1000 to 0xC1000)

Pointers in the game always hold RAM addresses, and a hex editor always shows ISO offsets. "ISO" and "RAM" in this document
mean these two. Data outside the program, such as the spell files, is read to other places, so the rule does not hold there.

There is no file system. The program holds tables of disc addresses, where disc address = ISO sector + 4395.

**The free space.** ISO `0x39000` to `0x79000` (RAM `0x40000` to `0x80000`, 256 KB) holds only `FF`. It is loaded with the
program and the game was never seen to use it. All new code and text is there.

**Video hardware used**

| Part | What it does here | Ports |
|---|---|---|
| Two HuC6270 chips (VDC) | Tile layers and sprites. The second one draws the game's windows, and our box | `0x400`, `0x500` |
| HuC6261 (VCE) | Palettes, order of the layers, blending ("cellophane") | `0x300` |
| HuC6272 (KING) | Maps, films, disc, sound | `0x600` |

Colors are 16 bits: 8 bits brightness, 4 bits U, 4 bits V.

## 3. The main text

### Where it is

These are Djlpap's ranges, checked on the original disc. Appendix A lists every text one by one.

| ISO | What |
|---|---|
| `0x5E39`-`0x622C` | Stage names, save and load messages |
| `0x89E9`-`0x8A9F` | Status window: Name, Level, H.P. and so on |
| `0xAC99`-`0xACBC` | Sell, Equip, Remove |
| `0xCFB0`-`0xD105` | Item effects ("healed 000 HP!") |
| `0xFB65`-`0xFD6C` | Stage names again, for the title box of a stage |
| `0xFD71`-`0x10AEE` | Descriptions of weapons and items |
| `0x10AF4`-`0x11222` | Weapon bonuses, class changes, who can use an item |
| `0x19BE2`-`0x19C7C` | Turn boxes, treasure chests |
| `0x28AF0`-`0x28D1F` | Battle results: damage, EXP, level up |
| `0x2E8D0`-`0x2E8FF` | "attacks!", "casts a spell!" |
| `0x3190F`-`0x3191F` | Message speed: Fast, Norm, Slow |
| `0x32AFB`-`0x32B35` | Shop questions |
| `0xBA0A9`-`0xBA213` | Save file lines, "choose a unit" |
| `0xBA302`-`0xBA3AB` | Weapon window |
| `0xBA46D`-`0xBA523` | Item window |
| `0xBBB0D`-`0xBBF97` | Names of weapons and items |
| `0xBBF9A`-`0xBC0A7` | Names of characters (first copy) |
| `0xBEA69`-`0xBEB7C` | Names of characters (second copy) |
| `0xBEB80`-`0xBED98` | Classes |
| `0xBF102`-`0xBF12D` | Settings window |
| `0xBF68F`-`0xBF7CF` | Shop window |
| `0x1AC58080` on | Spells: 46 places outside the program, 122 texts |

Spells are stored once for each battle file that uses them, so the same spell stands at several places. All of them must be
changed. They lie in files read later, not in the program, and no pointer to them was found. They always have to fit.

### How it is encoded

Japanese is Shift-JIS, two bytes for a full-size letter and one for a half-size one. Plain ASCII also works and shows 8x16
letters from the console's own font. That is why English needs no new font here: an English letter takes one byte and a
Japanese one two, so 6 Japanese letters leave room for 12 English ones.

A text ends with `00`. These bytes are commands, not letters:

| Bytes | |
|---|---|
| `0A` | New line |
| `09` | Stands in two texts; its meaning was not worked out |
| `03` `04` `05` `06` | Styles of letters and numbers |
| `0B` + a letter | Color, for example `0B 46` |
| `0B 30 30 37 38`, `08 31 30 30 30` | Timing (`0078`, `1000`) |
| `1F 18` | Height of a line |

Some texts hold a row of zeros, such as `000`. The program writes numbers over exactly those bytes, so the zeros must stay at
the same place in the text, counted from the start. 17 places are like this, and the tool stops if one has moved.

### Method 1: the English fits

It is written over the Japanese and the rest is filled with `00`. 580 of the 726 places are done this way. Example, the
first weapon:

    ISO 0xBBB0D  before  83 8D 83 93 83 4F 83 5C 81 5B 83 68 00    ロングソード
                 after   4C 6F 6E 67 20 53 77 6F 72 64 00 00 00    Long Sword

In the 17 number texts the rest is filled with spaces instead, because the program finds some zeros by counting back from the end.

### Method 2: the English is too long

Release 1 and 2 had to shorten these ("Awaken Magic"). Now the text is put in the free space and whatever pointed to the
old place is changed. 146 places are done this way. The old Japanese stays where it was, unused.

**A pointer in a table.** 121 of them, between RAM `0xC0FF4` and `0xC5A4C`. Stage 1:

    ISO 0xB9FF4  before  43 CE 00 00    points to RAM 0xCE43  (ISO 0x5E43)  魔導の目覚め
                 after   6C 6D 05 00    points to RAM 0x56D6C (ISO 0x4FD6C) The Magic Awakening

**An address made by two instructions.** 26 of them. The V810 cannot load 32 bits at once, so the code uses `movhi` for the
upper half and `movea` for the lower. The half words at +2 and +6 are the address:

    ISO 0x2713E  before  E0 BC 03 00  E7 A0 F7 FA    0x40000 - 0x0509 = RAM 0x2FAF7  (ISO 0x28AF7)
                 after   E0 BC 05 00  E7 A0 52 79    0x50000 + 0x7952 = RAM 0x57952

`movea` counts its half as signed. If the lower half is `0x8000` or more, the upper half must be one higher:

    upper = (address + 0x8000) >> 16        lower = address & 0xFFFF

To find what points to a text by hand: add `0x7000` to its ISO offset, turn the bytes round, and search for those four bytes.
If nothing is found it is probably a `movhi`/`movea` pair. `src/gametext_places.h` already lists all of them.

### Rules the game sets

- Descriptions have two lines of 30 columns and the game breaks them anywhere, even inside a word. The tool fills the first
  line with spaces up to column 30 so that a whole word starts the second. A line of exactly 30 letters runs straight on:
  `Very common sword. Arc's firstweapon.` is right.
- Class change items get one line. The game needs the other two.
- Battle messages without animation are built in 60 bytes, and the second line starts at byte 30.
- A spell follows "casts a spell!", so it brings its own new line and two spaces.
- The routine at RAM `0x371D8` copies a name and rounds its length up to an even number, for two-byte letters. English
  names can be odd, which left a stray character. One byte turns that off: ISO `0x30222`, `A1` to `A0`
  (`addi 1` becomes `addi 0`).

## 4. The menu graphics

The words of the unit menu and the main menu are pictures. Djlpap found and redrew them in 2020, and **the 13 words in this
patch are byte for byte the ones from release 2**.

![The English menu words](menu-tiles-english.png)

### The sheet

| | |
|---|---|
| Palette | ISO `0x9CB98` (RAM `0xA3B98`), 16 colors, loaded to VCE palette entries `0xC0` to `0xCF` by the code at RAM `0xAEEC` |
| Tiles | ISO `0x9CBB8`-`0x9E7B8` (RAM `0xA3BB8`), `0x1C00` bytes, 224 tiles, 16 to a row |
| Goes to | Second video chip, VRAM `0x2000` (tile numbers from `0x200`), by the code at RAM `0x1B68A` |

A tile is 8x8 dots with 16 colors, 32 bytes, in the usual PC Engine format:

    bytes  0-15   for each of the 8 rows: plane 0, plane 1
    bytes 16-31   for each of the 8 rows: plane 2, plane 3
    color of a dot = plane0 + 2 * plane1 + 4 * plane2 + 8 * plane3      left dot = bit 7

### The words

One word is one row of the sheet, `0x200` bytes. The upper half of the letters comes first, then the lower half. In the
first eight words each half is 6 tiles (48x16 dots) and the last 4 tiles of the row are frames and icons. In the other
five each half is 8 tiles (64x16 dots).

| ISO | Djlpap's notes | Japanese | English | Tiles |
|---|---|---|---|---|
| `0x9CDB8` | `0x9CDC8`, `0x9CDB8` | 移動 | Move | 6+6 |
| `0x9CFB8` | `0x9CFC8`, `0x9CFB8` | 攻／回 | Atk/❤ | 6+6 |
| `0x9D1B8` | `0x9D1C8`, `0x9D1B8` | ためる | Collect | 6+6 |
| `0x9D3B8` | `0x9D3C8`, `0x9D3B8` | 買物 | Shop | 6+6 |
| `0x9D5B8` | `0x9D5C8`, `0x9D5B8` | 武器 | Weapon | 6+6 |
| `0x9D7B8` | `0x9D7C8`, `0x9D7B8` | 道具 | Item | 6+6 |
| `0x9D9B8` | `0x9D9C8`, `0x9D9B8` | 交換 | Swap⚔ | 6+6 |
| `0x9DBB8` | `0x9DBE8`, `0x9DBC8` | 待機 | Standby | 6+6 |
| `0x9DDB8` | `0x9DDC8`, `0x9DDB8` | ターン終了 | End Turn | 8+8 |
| `0x9DFB8` | `0x9DFA8`, `0x9DF98` | ユニット一覧 | Party | 8+8 |
| `0x9E1B8` | `0x9E1A8`, `0x9E128` | セーブ | Save | 8+8 |
| `0x9E3B8` | `0x9E3A8`, `0x9E398` | ロード | Load | 8+8 |
| `0x9E5B8` | `0x9E5A8`, `0x9E598` | 環境設定 | Settings | 8+8 |

The two addresses in the notes are `0x10` apart because of the format: `0x9CDB8` is where planes 0 and 1 of the first tile
begin, `0x9CDC8` where planes 2 and 3 begin. The first column is the exact start of each word. It differs from the notes by
up to `0x90` in the rows from Standby on.

### The near and far icons

Three small 8x16 pictures, each two tiles one above the other, stand at ISO `0x9CF38`, `0x9CF78` and `0x9D138`. The game
puts them together in pairs: 1 + 2 is near (直接), 3 + 2 far (間接), and 1 with 3 both. These are the only tiles
that differ from release 2, by 45 bytes.

### Editing them

1. Open the ISO in **Tile Molester** as 4 bits per pixel, planar, PC Engine, 8x8, 16 tiles wide, and go to `0x9CDB8`.
   Djlpap's Photoshop files are in `Graphics/` of this repository, one 48x16 or 64x16 picture for each word.
2. Or change `assets/menu_tiles.bin` of the port project, which the tool puts in. It is a list of blocks: ISO offset (4 bytes),
   length (2 bytes), then that many bytes.

## 5. Hooks: how new code gets into the game

Speech, films and credits need new code. The game is made to run it by changing a few instructions. There are 11 such places,
plus the one byte for name lengths.

**Changing a call.** `jal` calls a routine and is 4 bytes. It holds the distance to the target, not its address:

    distance = target - address of the jal, 26 bits
    first half word  = 0xAC00 | distance >> 16 & 0x3FF        second half word = distance & 0xFFFF

    RAM 0x1CB00  before  FF AF 8E FA    jal 0x1C58E  (the game's "open scene")
                 after   02 AC 00 35    jal 0x40000  (ours; 0x40000 - 0x1CB00 = 0x23500)

The new routine does its part and calls or jumps on to the game's own routine, so nothing of the original is lost.

**Changing the start of a routine.** Two routines are called from many places. There the first 6 bytes are replaced with a
jump (`jr`, 4 bytes) and a `mov r0, r0` that does nothing. The new code ends by doing the replaced instructions itself
and jumping back behind them.

| ISO | RAM | Before | After | Leads to | Purpose |
|---|---|---|---|---|---|
| `0x15B00` | `0x1CB00` | `FF AF 8E FA` | `02 AC 00 35` | `open` | A scene starts |
| `0x15BB4` | `0x1CBB4` | `FF AF FE FB` | `02 AC F6 35` | `play` | A record of the scene is played |
| `0x15C62` | `0x1CC62` | `FF AF C2 F8` | `02 AC E0 34` | `close` | A scene ends |
| `0x15B3A` | `0x1CB3A` | `74 44 E3 DF 00 00` | `02 A8 E2 34 00 00` | `scene step` | Runs all the time in a scene: turns pages |
| `0x21A6C` | `0x28A6C` | `7C 44 E3 DF 00 00` | `01 A8 6C 76 00 00` | `fade` | Every screen: talk in the dark |
| `0x6F4C` | `0xDF4C` | `00 AC 90 07` | `03 AC FA 22` | `film sound` | A film's sound starts |
| `0x6F7E` | `0xDF7E` | `FF AF 1E FC` | `03 AC 1A 23` | `film step` | Runs all the time in a film |
| `0x70CA` | `0xE0CA` | `00 AC 98 00` | `03 AC AA 22` | `film end` | A film ends |
| `0x7114` | `0xE114` | `00 AC 4E 00` | `03 AC 60 22` | `film end` | the same, other way out |
| `0x7124` | `0xE124` | `00 AC 3E 00` | `03 AC 50 22` | `film end` | the same, other way out |
| `0xD5E8` | `0x145E8` | `01 AC 90 45` | `02 AC CC C1` | `stage map` | A map is copied to video memory: staff roll |
| `0x30222` | `0x37222` | `A1` | `A0` | | Length of names (section 3) |

**Interrupts.** The game's screen interrupt uses the same video ports as our code. If it came between choosing a register
and writing to it, the write would go to the wrong place. So our code holds interrupts off around each access, but only for one
row of tiles at a time, or sound and films would stutter. The V810 of the PC-FX does this through its status word:

    stsr PSW, r26 ; ori 0x1000, r26, r1 ; ldsr r1, PSW        off
    ldsr r26, PSW                                             back to what it was

The short instructions `CLI` and `SEI` exist only on the Virtual Boy's V810. On the PC-FX they are invalid and crash the game.

The routines of the game that are used, so that ours never talk to the hardware in a new way:

| RAM | |
|---|---|
| `0xA0530` | Copy to video memory: r6 VRAM address, r7 data, r8 half words, r9 chip (0 or 1) |
| `0xA056C` | Read one half word of video memory: r6 address, r7 chip |
| `0xA0B54` | Write palette colors: r6 first entry, r7 data, r8 how many |
| `0xA0A70` | Write the order of the layers (VCE registers 8 and 9): r6 points to two half words |
| `0xA0028`, `0xA0010` | Turn layers on, off: r6 bits of VCE register 0 |
| `0xA04CC` | Copy to KRAM: r6 KRAM address, r7 data, r8 half words |

## 6. The message box

Speech and films use the same routine, `draw` (RAM `0x404F4`). It gets text already broken into lines and works in four steps.

**1. Draw it in memory.** The box is 30 tiles wide and 3, 5 or 6 tiles high for 1, 2 or 3 lines. A buffer of 30 x 6 tiles at
RAM `0x41088` is filled with color 1, then the edge is drawn in color 2, then the letters in color 3.

Letters are 8x16, from the free Shinonome font, moved to the left edge of their cell. A table holds how far each one goes, 2 to
9 dots, so an `i` takes less room than an `m`. Lines are 14 dots apart. Text starts 8 dots from the edge, which leaves
224 dots for a line.

**2. Load the colors.** Three colors at VCE palette entries `0xF1` to `0xF3`:

| | Value (Y8 U4 V4) | |
|---|---|---|
| 1 | `0x28B7` | dark blue, the box |
| 2 | `0xC849` | yellow, the edge |
| 3 | `0xFF88` | white, the letters |

**3. Copy the tiles** to the second video chip, VRAM `0x4000` (tile numbers from `0x400`), a row at a time.

**4. Write the map**, rows 23 to 28, columns 1 to 30. A map entry is the palette in the upper 4 bits and the tile number in
the rest. A low box stands at the bottom and the rows above it stay empty. What an empty place holds is read from the map
before the first box and used again to take the box away. Between two boxes that follow each other nothing is cleared, so
there is no flicker.

`clear` puts the empty value back in those rows.

## 7. Boxes over speech

### How the game plays a scene

A scene is a list of records: voice clips (kind 0), portraits (1) and music (2). Three calls matter: open scene *n*, play the
current record, end the scene. There is no text anywhere, so the Japanese was taken from the voice clips with speech
recognition and then translated. It has not been checked by ear.
`data/subtitles.csv` has one row for each of the 1,874 clips: scene (`event`), number of the clip in it (`voice`),
its length in seconds, Japanese and English.

### What the hooks do

1. **`open`** stores the scene number and sets the counter of voice clips to 0.
2. **`play`** looks at the kind of the current record. It lets the game play it. If it was a voice clip, it calls `show`, then
   counts it. Because clips are counted as they are played, a line can never belong to the wrong voice.
3. **`show`** finds the text. `scenes` (RAM `0x42728`) is a table of 177 pointers. Each clip begins with its size, so the code
   steps over as many as the counter says. If there is no English, the box is taken away.
4. **`close`** takes the box away before the game ends the scene.

A line stays until the next voice clip or the end of the scene.

### In front of the portraits

The game draws portraits in front of the windows, so they would cover the box. The order of the layers is two half words at
RAM `0x16F2CE`: `0x0156 0x2374` normally. While a box is up it is `0x0157 0x2364`, which swaps the two. This is only done
if the game's value is the expected one, and `hide` puts the game's own value back.

### Long lines

A box holds 3 lines. 16 clips need more. They are cut into two boxes, best after a sentence and near the middle. The second box comes
when its share of the clip has been played: `scene step` runs all the time during a scene and compares the frame counter
at RAM `0x1B308C` with the time stored for the next page.

### Talk in the dark

Many scenes begin or end with the screen black while people already speak. The game makes it black with a black sheet in front of
*everything* ("front cellophane", color `0x0088`), and the box would be behind it.

`fade` runs in the screen interrupt, where the game writes these values. If the sheet is fully black, a box is up and a voice is playing, it writes
others: the sheet goes behind, and every layer except the text is blended with it to black.

| VCE register | `0x0D` | `0x0E` | `0x0F` | `0x10` | `0x11` |
|---|---|---|---|---|---|
| Game, fully black | `0x0088` | `0xC000` | 0 | 0 | 0 |
| Ours, while someone speaks | `0x0088` | `0x5554` | `0xFFFF` | 0 | 0 |

The game's own values in RAM at `0x1B304C` are not changed, so its fades go on as if nothing had happened.

### Format of a clip

    byte    size of this clip, this byte included; 1 = no English
    then for each box:
    byte    time until the next box, in units of 4 frames; 0 = last one
    byte    number of lines
    text    ASCII, 0A between lines, 00 at the end

The first clip of the game, at ISO `0x3B9EC`:

    23 00 01 57 65 20 63 61 6E ... 2E 00      0x23 bytes, last box, 1 line, "We can finally see the village."

## 8. Boxes over films

All 12 films are played by the routine at RAM `0xDE24`. While one runs, the game waits in a loop, and that is where our code is called.

1. **`film sound`** runs when the film's sound starts. It stores the frame counter as time zero and finds the list of this film
   (`films`, RAM `0x5367C`, 12 pointers; the film's number is at RAM `0x16FA20`).
2. **`film step`** runs over and over. It takes the frames since time zero. When the next line is due it draws it, and when its end
   has passed it takes it away.
3. **`film end`** is on all three ways out of a film, so no box can stay behind.

**What is different from speech**

- The layer with the text is off during a film. It is turned on for each line and off again (bit `0x100` of VCE register 0).
  It already lies in front of the film, so the order is not changed.
- In films the game counts palettes from 0, elsewhere from `0xC0`. The same three colors are therefore palette 15 in a film and
  palette 3 in a scene.
- The film itself is not changed. It keeps running behind the box, which is not possible with subtitles burnt into the video
  without coding all films anew.

**Timing.** The screen shows 31468 / 526 = 59.83 frames a second. `data/films.csv` has start and end in seconds from the
moment the game starts reading the film. The sound starts 36 to 41 frames later, measured for each film (`SOUND_AT` in the tool), and that
is taken off. There are 293 lines, all in one box each.

**Format of a line**

    half word   first frame
    half word   last frame
    half word   size of this entry, always even
    byte        number of lines
    text        ASCII, 0A between lines, 00 at the end
    The list ends with FFFF.

The first line of the opening, at ISO `0x4C6AC`:

    78 00  A3 01  48 00  02  41 20 62 61 ...      frames 120 to 419, 0x48 bytes, 2 lines, "A baleful star rose..."

## 9. The staff roll

After film 12 the game shows the credits as if they were a stage map. The Japanese is only in the tiles, and there is no text to change.

**What the game does.** The routine at RAM `0x144C0` builds a map of 64x64 tile numbers on the stack and copies it to KRAM
`0x10000`. Such a map holds 4 pages of 16 lines. A line is 2 rows of 32 tiles (256x16 dots). Lines are added while the screen is dark.

**What we do.** The hook at `0x145E8` runs just before that copy, for every map in the game.

1. For each of the 64 lines it works out a hash (FNV-1a, 32 bits) of the 64 tile numbers:

        hash = 2166136261
        for each of the 128 bytes:  hash = (hash xor byte) * 16777619

2. It looks the hash up in `roll` (RAM `0x561A8`), which has 98 entries. No match means that the line is left alone. That is the case for
   every ordinary stage map.
3. For a match it draws the English line in memory with the same letters as the box, in white.
4. Each tile that is not empty is copied to KRAM and gets the next free number from `0x880` on, which the roll does not use.
   Tiles here are 8x8 with 256 colors, 64 bytes, a byte for each dot, and the two dots of each half word are swapped.
5. The new numbers are written into the map, and the game copies it as usual.

The hash of a line is its `id` in `data/credits.csv`, for example `C3D13DF09` for プログラム. Lines are centered; `|` splits a line into
two columns and `-` empties it.

**Format of `roll`**

    word                  number of lines (62 00 00 00 = 98)
    then for each line:   word hash, word pointer to its text
    a text:               byte x, letters, 00 ; byte x, letters, 00 ; ... FF

    59 "Programming" 00 FF                          one part, at x = 0x59
    08 "Tomio Kawakami" 00  80 "(Field)" 00  FF     two columns, at x = 8 and 128

## 10. Memory map of the new part

97,486 bytes in all. ISO is always `0x7000` less. The addresses are those of v4; they move when the text changes.

| RAM | ISO | Bytes | |
|---|---|---|---|
| `0x40000` | `0x39000` | 2,472 | Code: `open`, `scene step` (`0x4001C`), `fade` (`0x400D8`), `close` (`0x40142`), `play` (`0x401AA`), `film sound` (`0x40246`), `film step` (`0x40298`), `film end` (`0x40374`), `film hide` (`0x403DC`), `show` (`0x40414`), `page` (`0x404B2`), `draw` (`0x404F4`), `hide` (`0x406EA`), `clear` (`0x40726`), `write map row` (`0x4075A`), `write row of tiles` (`0x40786`), `stage map` (`0x407B4`) |
| `0x409A8` | `0x399A8` | 40 | Variables, below |
| `0x409D0` | `0x399D0` | 44 | Heights of boxes, colors, order of layers, values for the dark |
| `0x409FC` | `0x399FC` | 96 | Widths of the 95 letters |
| `0x40A5C` | `0x39A5C` | 1,520 | Font, 95 letters of 16 bytes |
| `0x4104C` | `0x3A04C` | 60 | Work space for a map row |
| `0x41088` | `0x3A088` | 5,792 | Work space for the box and for a line of the staff roll |
| `0x42728` | `0x3B728` | 69,460 | Lines of the 177 scenes |
| `0x5367C` | `0x4C67C` | 11,052 | Lines of the 12 films |
| `0x561A8` | `0x4F1A8` | 3,012 | Staff roll |
| `0x56D6C` | `0x4FD6C` | 3,938 | Game texts that were too long |
| `0x57CCE` | `0x50CCE` | | End. Free up to `0x80000`: 164,658 bytes |

Variables, words from RAM `0x409A8`:

| | | | |
|---|---|---|---|
| +0 | scene | +20 | frame at which the film's sound started |
| +4 | voice clips so far | +24 | last frame of the film line shown |
| +8 | 1 = a box is up | +28 | text of the next page |
| +12 | what an empty place of the map holds | +32 | frames until the next page, 0 = none |
| +16 | next film line | +36 | frame at which this page came |

Useful places of the game:

| RAM | |
|---|---|
| `0x1B308C` | Counts screen frames |
| `0x1AF228`, `0x1B023C` | Number of records in the scene, the current one. The list is at `0x1AF248` |
| `0x1B54E4` | A voice is playing |
| `0x16FA20` | Current film, from 0 |
| `0x16F2CE` | Order of the layers |
| `0x1B304C` | Values of the fade |
| `0x16F8FB`, `0x16F8FD` | Stage and turn, from 0 |
| `0x16E9A8` | 48 units of 28 bytes: +14 level, +16 highest HP, +18 HP, +22 ATK, DEF, INT, MAG DEF, AGL |

The last row is the same layout as in Djlpap's save game notes: Arc's level at `0x3592` in the save is +14 of a unit that begins
at `0x3584`, and the next units (Rantia, Alicia) follow every `0x1C` bytes.

## 11. Building and changing the patch

`tools/pcfx_patch.py` does everything above. It needs Python 3 and `xdelta3`.

    python3 tools/pcfx_patch.py track2.iso data OUT_FOLDER

It checks the MD5 of the disc, breaks and packs all lines, assembles the new code with a small V810 assembler of its own,
checks at every hook that the original bytes are there, and writes the patched `track2-english.iso` and
`farland-story-fx-english.xdelta`. Words at the end pick parts: scene numbers, `films`, `menus`, `staff`.

| To change | Edit |
|---|---|
| A line of speech | `english` in `data/subtitles.csv` |
| A line in a film, or its timing | `data/films.csv` |
| A menu text, item, name or battle message | `english` in `data/gametext.csv` (`limit` is the most it can have) |
| The staff roll | `data/credits.csv` |
| Menu pictures | `assets/menu_tiles.bin` |
| Size, place and colors of the box | `LEFT`, `WIDTH`, `MAX_ROWS`, `BOTTOM`, `COLORS` at the top of the tool |

Save the sheets as "CSV UTF-8". Only plain English letters, digits and signs can be used. A line that does not fit is named by the tool.

**With only a hex editor** on the patched ISO: any text can be overwritten if it does not get longer. In speech and film lines keep
the bytes before the text, and keep the `00` at its end in place (fill with spaces, `20`). Game texts can be moved into the free space from
ISO `0x50CCE` on, by changing the pointer as in section 3.

## 12. Testing, limits and mistakes to avoid

**Tested in Mednafen 1.29**, with a stand-in for the BIOS and next to the original disc: title menu, unit and main menu, party
list, weapon window, a shop, settings, battles with and without animation, the opening film and first scene, part of film 2, two later scenes, talk in the
dark, and the last stage from its first turn through both fights with the last boss, films 10 to 12 and all pages of the staff roll. Save
states were edited to get there quickly.

Saving and loading in the game work too; Djlpap tested them.

**Not tested in Mednafen:** most spells and items, and the stages between the first and the last. The
rest was run only in this project's own emulation. It has not been run on a console.

**Limits**

- The patch is for the original disc only, not for one that already has R2 or R4.
- A box holds 3 lines, a clip two boxes. A longer line is left out and named by the tool.
- The free space was unused in every scene, film and stage looked at. That is not proof for the whole game.
- Emulator save states hold the program as it was when they were made. After patching, start from the disc or from a save made in the
  game, or the old code runs on.

**Mistakes made on the way**

| What was seen | Why |
|---|---|
| Crash at the first film subtitle, sound repeating | `SEI`/`CLI`, which the PC-FX does not have |
| The map showed through while people spoke in the dark | Wrong value `0x9554` in VCE register `0x0E`; `0x5554` puts the sheet behind |
| A stray character after some names in quick battles | Name length rounded up to even |
| Battles stayed black in Mednafen | The cue sheet lacked the later audio tracks; the original disc did the same |

More on the format of the scenes and on the program is in [FORMATS.md](FORMATS.md).

---

## Appendix A: every text of the game

From `data/gametext.csv` and `src/gametext_places.h`: 610 texts at 726 places. "Size" is the room of the Japanese in bytes. **M** means
that the English was too long and has been moved (section 3). `{0B}` is a byte in hex and `\n` a new line. A text that stands at several
places has all its ISO offsets listed.

### Stage names, save and load messages

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x5E38` | 10 |  | `\n{09}未使用\n\n` | `\n{09}Unused\n\n` |
| `0x5E43` | 12 | M | 魔導の目覚め | The Magic Awakening |
| `0x5E50` | 12 | M | ドワーフの村 | Dwarf Village |
| `0x5E5D` | 14 |  | 裏切りの果てに | Betrayal's End |
| `0x5E6C` | 8 | M | 精霊の森 | Spirit Forest |
| `0x5E75`, `0xFBB4` | 20 |  | ラメ・ニクト城の攻防 | Battle at Rame Nikt |
| `0x5E8A` | 8 | M | 封印の島 | Sealed Island |
| `0x5E93` | 8 | M | 眠りの街 | The Sleeping Town |
| `0x5E9C` | 18 |  | 古より目覚めしもの | Ancient Awakening |
| `0x5EAF` | 8 | M | 迷いの城 | The Maze Castle |
| `0x5EB8` | 10 | M | 黒き闇の牙 | Fangs of Darkness |
| `0x5EC3` | 14 |  | 聖なるものたち | The Holy Ones |
| `0x5ED2` | 10 | M | 力求めし者 | Power Seeker |
| `0x5EDD` | 4 | M | 魔城 | Demon Castle |
| `0x5EE2` | 4 | M | 魔界 | Demon World |
| `0x5EE7` | 14 |  | 新たなる旅立ち | A New Journey |
| `0x5EF6` | 16 | M | よみがえる魔たち | Resurrected Demons |
| `0x5F07` | 8 | M | 前線基地 | Frontline Base |
| `0x5F10` | 8 | M | 嘆きの村 | Village of Sorrow |
| `0x5F19` | 8 | M | 幻影の城 | Phantom Castle |
| `0x5F22` | 10 | M | 騒乱の雪原 | Chaotic Snowy Field |
| `0x5F2D` | 16 |  | ドラゴン・ロード | Dragon Road |
| `0x5F3E` | 8 | M | 最後の砦 | Last Fortress |
| `0x5F47` | 12 | M | 悲しみの迷城 | Labyrinth of Sadness |
| `0x5F54` | 14 | M | うたかたの魔界 | Fleeting Demon World |
| `0x5F63` | 10 | M | 魔王の魔界 | Demon Lord's Realm |
| `0x5F6E` | 46 |  | セーブファイルが破壊されているので、削除します | `The save file is damaged and will be deleted. ` |
| `0x5F9D` | 19 |  | ` 最初から\n 続きから` | ` New Game\n Continue` |
| `0x5FB1` | 12 |  | ` はい いいえ` | ` Yes    No  ` |
| `0x5FBE` | 36 |  | ` セーブするファイルを選んで ください` | `Choose a file to save to.           ` |
| `0x5FE3` | 43 |  | ` このファイルにセーブして\n よろしいですか？` | `Save to this file?                         ` |
| `0x600F` | 37 |  | ` ロードするファイルを選んで  ください` | `Choose a file to load.               ` |
| `0x6035` | 43 |  | ` このファイルをロードして\n よろしいですか？` | `Load this file?                            ` |
| `0x6061` | 39 |  | ` ロードできるファイルが\n 見つかりません` | ` No save files found.                  ` |
| `0x6089` | 43 |  | ` バックアップＲＡＭに  異常が見つかりました` | ` There is a problem    with the backup RAM.` |
| `0x60B5` | 43 |  | ` バックアップＲＡＭが  初期化されていません` | ` The backup RAM is     not initialized.    ` |
| `0x60E1` | 44 |  | ` バックアップＲＡＭの 容量が00000 足りません` | ` Backup RAM is full.  Short 00000 bytes.    ` |
| `0x610E` | 52 |  | `セーブできませんが よろしいですか？   は い   いいえ` | `Unable to save. Are you sure?         Yes     No    ` |

### Status window

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x89E6` | 9 |  | ` {0B}F終了{0B}F` | ` {0B}FEnd {0B}F` |
| `0x89F0` | 9 |  | ` {0B}F可能{0B}F` | ` {0B}FFree{0B}F` |
| `0x89FA` | 9 |  | ` {0B}3不能{0B}F` | ` {0B}3N/A {0B}F` |
| `0x8A04` | 9 |  | ` {0B}F気合{0B}F` | ` {0B}FZeal{0B}F` |
| `0x8A0E` | 9 |  | ` {0B}3気絶{0B}F` | ` {0B}3KO  {0B}F` |
| `0x8A18` | 9 |  | ` {0B}7待機{0B}F` | ` {0B}7Idle{0B}F` |
| `0x8A22` | 27 |  | `名前       ﾚﾍﾞﾙ  体力  行動` | `Name       Level HP    Actn` |
| `0x8A4A` | 6 |  | クラス | `Class ` |
| `0x8A51` | 6 |  | レベル | `Level ` |
| `0x8A58` | 6 |  | 経験値 | `EXP.  ` |
| `0x8A5F` | 4 |  | 体力 | H.P. |
| `0x8A64` | 4 |  | 行動 | Actn |
| `0x8A69` | 6 |  | 攻撃力 | `ATK   ` |
| `0x8A7A` | 6 |  | 防御力 | `DEF.  ` |
| `0x8A81` | 4 |  | 知力 | MAG. |
| `0x8A90` | 8 |  | 魔法防御 | MAG.DEF. |
| `0x8A99` | 6 |  | 敏捷さ | `AGI.  ` |

### Weapon commands

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xAC98` | 12 |  | ` 売る  装備 ` | ` Sell Equip ` |
| `0xACA5` | 12 |  | ` 売る はずす` | ` Sell Remove` |
| `0xACB2` | 2 |  | は | `  ` |
| `0xACB5` | 8 |  | になった | promoted |

### Item effects

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xCFB9` | 6 |  | `  回復` | `  HEAL` |
| `0xCFC0` | 6 |  | `  復活` | `  LIFE` |
| `0xCFC7` | 6 |  | `  特殊` | ` SPELL` |
| `0xCFCE` | 20 |  | の体力が000 回復した | ` healed 000 HP!` |
| `0xCFE3` | 28 |  | は体力が満タンなので使えない | 's HP is already full! |
| `0xD000` | 22 |  | の体力最大値が00増えた | 's max HP: up 00! |
| `0xD017` | 18 |  | の敏捷さが00増えた | 's AGI up 00! |
| `0xD02A` | 18 |  | の攻撃力が00増えた | 's ATK up 00! |
| `0xD03D` | 18 |  | の防御力が00増えた | 's DEF up 00! |
| `0xD050` | 16 |  | の知力が00増えた | 's MAG +00! |
| `0xD061` | 22 |  | の魔法防御力が00増えた | 's MAG.DEF up 00! |
| `0xD078` | 28 |  | はちょっといい気分になった！ | ` is feeling pretty good!` |
| `0xD095` | 22 |  | は眠ってしまった・・・ | ` fell asleep...` |
| `0xD0AC` | 20 |  | を使う相手がいません | ` has no valid target` |
| `0xD0C1` | 12 |  | は気がついた | ` is revived!` |
| `0xD0CE` | 28 |  | `\n\n\n\n\n{09}持ち物はありません\n\n\n\n` | `\n\n\n\n\n{09}No items\n\n\n\n` |
| `0xD0EB` | 27 |  | `  名前          個数  種類 ` | `  Name          No.   Type ` |

### Stage names (title box)

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xFB60` | 20 |  | `    魔導の目覚め    ` | The Magic Awakening |
| `0xFB75` | 20 |  | `    ドワーフの村    ` | Dwarf Village |
| `0xFB8A` | 20 |  | `   裏切りの果てに   ` | Betrayal's End |
| `0xFB9F` | 20 |  | `      精霊の森      ` | Spirit Forest |
| `0xFBC9` | 20 |  | `      封印の島      ` | Sealed Island |
| `0xFBDE` | 20 |  | `      眠りの街      ` | The Sleeping Town |
| `0xFBF3` | 20 |  | ` 古より目覚めしもの ` | Ancient Awakening |
| `0xFC08` | 20 |  | `      迷いの城      ` | The Maze Castle |
| `0xFC1D` | 20 |  | `     黒き闇の牙     ` | Fangs of Darkness |
| `0xFC32` | 20 |  | `   聖なるものたち   ` | The Holy Ones |
| `0xFC47` | 20 |  | `     力求めし者     ` | Power Seeker |
| `0xFC5C` | 20 |  | `        魔城        ` | Demon Castle |
| `0xFC71` | 20 |  | `        魔界        ` | Demon World |
| `0xFC86` | 20 |  | `   新たなる旅立ち   ` | A New Journey |
| `0xFC9B` | 20 |  | `  よみがえる魔たち  ` | Resurrected Demons |
| `0xFCB0` | 20 |  | `      前線基地      ` | Frontline Base |
| `0xFCC5` | 20 |  | `      嘆きの村      ` | Village of Sorrow |
| `0xFCDA` | 20 |  | `      幻影の城      ` | Phantom Castle |
| `0xFCEF` | 20 |  | `     騒乱の雪原     ` | Chaotic Snowy Field |
| `0xFD04` | 20 |  | `  ドラゴン・ロード  ` | Dragon Road |
| `0xFD19` | 20 |  | `      最後の砦      ` | Last Fortress |
| `0xFD2E` | 20 |  | `    悲しみの迷城    ` | Labyrinth of Sadness |
| `0xFD43` | 20 |  | `   うたかたの魔界   ` | Fleeting Demon World |
| `0xFD58` | 20 |  | `     魔王の魔界     ` | Demon Lord's Realm |

### Descriptions of weapons and items

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xFD71` | 44 |  | ごく一般的な剣。アークが最初から持っている。 | Very common sword. Arc's first weapon. |
| `0xFD9E` | 30 |  | 幅広の剣。威力もそこそこ高い。 | A wide sword with fair power. |
| `0xFDBD` | 52 |  | 大きめの剣。片手でも使えるが、主に両手で持って使う。 | A large two handed sword. Can be used with one hand. |
| `0xFDF2` | 38 | M | 騎士が使う槍。本当は馬に騎乗して使う。 | A knight's lance, meant to be used on horseback. |
| `0xFE19` | 36 | M | 小剣。価格は安いが、威力もそれなり。 | A small sword. Cheap, with power to match. |
| `0xFE3E` | 32 | M | 風の精霊、シルフの加護がある弓。 | A bow blessed by Sylph, spirit of the wind. |
| `0xFE5F` | 22 |  | 小さくコンパクトな弓。 | A small compact bow. |
| `0xFE76` | 32 | M | 大きめの弓で、威力もかなりある。 | A large bow with plenty of power. |
| `0xFE97` | 38 |  | 機械仕掛けで連続して矢を発射できる弓。 | A mechanical bow that shoots rapidly. |
| `0xFEBE` | 36 | M | 銀でできた魔法の弓。魔法効果がある。 | A magic bow made of silver. Has a magical effect. |
| `0xFEE3` | 54 | M | 吟遊詩人が持つ竪琴。味方を励まし、敵の心に攻撃できる。 | A bard's harp. Cheers allies and attacks enemy hearts. |
| `0xFF1A` | 40 | M | 三つ叉の矛。突き刺す威力はかなりのもの。 | Three-pronged spear with great piercing power. |
| `0xFF43` | 54 |  | 雷神の宿った槍。離れた敵に電撃で攻撃することができる。 | Holds the thunder god. Shocks enemies from a distance. |
| `0xFF7A` | 32 |  | 普通の槍。特別なことは何もない。 | An ordinary spear. |
| `0xFF9B` | 52 |  | その名の通り、ごく小さな剣。ないよりマシという程度。 | Just a tiny blade. Better than nothing. |
| `0xFFD0` | 36 |  | 片手で使う手斧。投げることもできる。 | One-handed axe. Can be thrown. |
| `0xFFF5` | 22 |  | 両手で使う戦闘用の斧。 | A two-handed axe. |
| `0x1000C` | 54 |  | 長い柄の先に斧や槍のついたもの。豪快に振り回して使う。 | A polearm that combines a spear and an axe head. |
| `0x10043` | 18 | M | 鎚矛。僧侶が使う。 | A mace used by monks. |
| `0x10056` | 24 | M | 大きな金槌のようなもの。 | It is like a large hammer. |
| `0x1006F` | 40 | M | 突き専用の細身の剣。エルフが好んで使う。 | A slender sword for thrusting. A favorite of the elves. |
| `0x10098` | 32 | M | 森で採れる、薬用効果の高い植物。 | A healing plant found in the forest. |
| `0x100B9` | 50 |  | 力尽きた者を甦らせ、さらに体力も完全に回復させる。 | Revives the fallen and fully restores their HP. |
| `0x100EC` | 24 | M | 火の魔法が封じられた杖。 | A rod with fire magic sealed inside. |
| `0x10105` | 52 |  | 魔王に対抗する力を持った剣。隠された力があるらしい。 | Can oppose the Demon Lord. Said to hide a power. |
| `0x1013A` | 52 | M | 風の精霊ジンが宿る細身の剣。敵の魔法防御力を減らす。 | Slim sword of Djinn, spirit of wind. Cuts enemy MAG.DEF. |
| `0x1016F` | 46 | M | 地の精霊タイタンが宿る剣。敵の攻撃力を減らす。 | Sword of Titan, spirit of earth. Cuts enemy ATK. |
| `0x1019E` | 54 |  | 大地母神フリッガの祝福を授かった槍。敵の知力を減らす。 | Blessed by Frigga, the earth mother. Cuts enemy MAG. |
| `0x101D5` | 48 | M | 火の精霊イフリートが宿る剣。敵の防御力を減らす。 | Sword of Ifrit, spirit of fire. Cuts enemy DEF. |
| `0x10206` | 54 |  | その名の通り、ポリポリと歯応えがあって、栄養価も高い。 | Crunchy, just like it sounds, and very nutritious. |
| `0x1023D` | 32 | M | 妖精が持つ小さな透き通った丸薬。 | A small clear pill carried by fairies. |
| `0x1025E` | 42 | M | 幅広の斧。非常に重いが、投げることも可能。 | A wide axe. Very heavy, but it can be thrown. |
| `0x10289` | 24 | M | 氷の魔法が封じられた杖。 | A rod with ice magic sealed inside. |
| `0x102A2` | 52 |  | 強力な電撃弾を発する杖。近距離でも遠距離でも使える。 | Fires strong electric bolts, both near and far. |
| `0x102D7` | 52 |  | 激しい爆発の魔法を秘めた杖。強力なため遠距離で使う。 | Holds violent explosion magic. Used from long range. |
| `0x1030C` | 54 |  | 強力な魔力を持った杖。炎の精霊が封じられているらしい。 | A powerful staff. Said to hold a spirit of flame. |
| `0x10343` | 30 |  | ドカティが隠していた小さな鍵。 | A small key hidden by Docati. |
| `0x10362` | 52 |  | 夢魔サッキュバスの魔力がこもった丸薬。使うと・・・？ | A pill with the power of a Succubus. If used...? |
| `0x10397` | 40 | M | 善意の赤い羽。使うと何が起こるのだろう？ | A red feather of goodwill. What happens if you use it? |
| `0x103C0` | 36 |  | 古い時代に作られた魔力を持った竪琴。 | A magical lyre made in ancient times. |
| `0x103E5` | 40 | M | 刃のない、突き専用の細剣。貫通力が高い。 | A thrusting sword with no edge. High piercing power. |
| `0x1040E` | 50 |  | 悪しきドラゴンを倒すために作られたという伝説の槍。 | A legendary spear, made to slay an evil dragon. |
| `0x10441` | 16 | M | 上位魔術師の証。 | Mark of a senior magician. |
| `0x10452` | 22 | M | 騎士であることの象徴。 | The symbol of a knight. |
| `0x10469` | 56 | M | 月の女神アルテミスが持っていた弓。秘めた力を持っている。 | Bow of the moon goddess Artemis. Has a hidden power. |
| `0x104A2` | 20 | M | 精霊の力を宿した弓。 | A bow with a spirit's power. |
| `0x104B7` | 26 | M | 持つ者に力強さを与える斧。 | An axe granting great might. |
| `0x104D2` | 16 | M | 吟遊詩人の象徴。 | The symbol of a bard. |
| `0x104E3` | 14 | M | 魔を祓うお札。 | A charm that wards off evil. |
| `0x104F2` | 28 | M | 幸運を呼び込むといわれる靴。 | Shoes said to bring good luck. |
| `0x1050F` | 30 | M | 様々な学問について書かれた本。 | A book about many fields of study. |
| `0x1052E` | 46 |  | 長い棒と、スパイク付きの鉄球を鎖でつないだ物。 | A spiked iron ball chained to a long rod. |
| `0x1055D` | 48 |  | 長い竿状の柄の先に斧の刃が付いた物。攻撃力高し。 | An axe blade on a long pole. High attack power. |
| `0x1058E` | 42 | M | 異国の戦士が使っていたという強力な投げ斧。 | A strong throwing axe used by foreign warriors. |
| `0x105B9` | 52 | M | ギターに似た弦楽器。その音色は遠くまでも届くという。 | Strings like a guitar. Its sound is said to carry far. |
| `0x105EE` | 52 | M | 食べると、体中に力がわき上がってくる不思議な木の実。 | A strange fruit that fills your body with strength. |
| `0x10623` | 22 | M | 守りの力がこもった石。 | A stone filled with protective power. |
| `0x1063A` | 14 | M | 銀でできた槍。 | A spear made of silver. |
| `0x10649` | 44 | M | セイレーン族が使う槍の中でも、特に強力な物。 | An especially strong spear used by the Sirens. |
| `0x10676` | 38 | M | 両手で使う、身長くらいもある巨大な剣。 | A huge two-handed sword, as tall as a person. |
| `0x1069D` | 28 | M | 棒と分銅を鎖でつないだ武器。 | A rod and a weight joined by a chain. |
| `0x106BA` | 44 | M | 麦から作ったお酒。力尽きた者を気がつかせる。 | Liquor made from grain. Brings the fallen around. |
| `0x106E7` | 20 |  | メイスの大きなもの。 | A larger mace. |
| `0x106FC` | 52 |  | 聖なる力を持った槍。ランス系の武器では、かなり強力。 | A spear with holy power. Very strong for a lance. |
| `0x10731` | 52 |  | 薬草の成分を濃縮して丸く固めた物。体力を完全に回復。 | Concentrated herbs in a pill. Fully restores HP. |
| `0x10766` | 34 |  | メデューサを倒すために作られた槍。 | A spear made to defeat Medusa. |
| `0x10789` | 38 | M | 大神オーディンが使っていたとされる槍。 | A spear said to be used by the great god Odin. |
| `0x107B0` | 48 | M | 山奥でしか取れない不思議なキノコ。体力がつく！！ | Strange mushroom from deep mountains. Builds stamina!! |
| `0x107EA` | 46 | M | 魔界の力が込められた斧。恐るべき衝撃波を放つ。 | Axe with demon world power. Fires fearsome shock waves. |
| `0x1081B` | 34 | M | 雪女の力の源。他の者には使えない。 | Source of a Yuki-onna's power. No one else can use it. |
| `0x1083E` | 48 | M | 古い神々を祭るための錫杖。秘めた力を持っている。 | A staff for honoring old gods. Has a hidden power. |
| `0x1086F` | 44 | M | 雷神が作ったという杖。秘めた力を持っている。 | A staff made by the thunder god. Has a hidden power. |
| `0x1089C` | 52 | M | 炎を自在に操ることができる杖。秘めた力を持っている。 | A staff that controls fire at will. Has a hidden power. |
| `0x108D1` | 34 | M | 空に浮かぶ星から作られたという杖。 | A staff said to be made from a star in the sky. |
| `0x108F4` | 42 | M | 戦いの女神が宿る槍。秘めた力を持っている。 | Spear that holds a goddess of war. Has a hidden power. |
| `0x1091F` | 52 | M | 星の光を封じ込めた不思議な杖。秘めた力を持っている。 | Rod with starlight sealed inside. Has a hidden power. |
| `0x10955` | 34 | M | 騎士団が訓練用に使っている重い槍。 | A heavy lance that knights use for training. |
| `0x10979` | 54 | M | 火の魔人が手にしていたという斧。秘めた力を持っている。 | An axe once held by a fire demon. Has a hidden power. |
| `0x109B0` | 56 | M | ドラゴンの鱗から鍛え上げられた剣。秘めた力を持っている。 | Sword forged from dragon scales. Has a hidden power. |
| `0x109E9` | 38 | M | 別名、幻影の剣。秘めた力を持っている。 | Also called the Phantom Sword. Has a hidden power. |
| `0x10A10` | 24 | M | 上位の聖職者が持つ錫杖。 | A staff held by high clergy. |
| `0x10A29` | 46 | M | 名も知れぬ神が鍛えた槍。秘めた力を持っている。 | Spear forged by a nameless god. Has a hidden power. |
| `0x10A58` | 52 | M | 真の戦士だけに受け継がれた斧。秘めた力を持っている。 | Axe passed down to true warriors. Has a hidden power. |
| `0x10A8D` | 44 | M | 不思議な異世界の楽器。秘めた力を持っている。 | Odd instrument from another world. Has a hidden power. |
| `0x10ABA` | 54 | M | 使う者の神聖な力を増幅させる杖。秘めた力を持っている。 | Staff that amplifies holy power. Has a hidden power. |

### Weapon bonuses, class changes, who can use it

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x10AF4` | 13 |  | 直接打撃力+13 | Near ATK +13 |
| `0x10B02` | 13 |  | 直接打撃力+18 | Near ATK +18 |
| `0x10B10` | 13 |  | 直接打撃力+23 | Near ATK +23 |
| `0x10B1E`, `0x10BF9` | 28 |  | 直接打撃力+12、間接打撃力+10 | Near ATK +12 Far ATK +10 |
| `0x10B3B`, `0x10BDE` | 13 |  | 直接打撃力+10 | Near ATK +10 |
| `0x10B49` | 26 |  | 間接打撃力+38、間接効果+15 | Far ATK +38 Far EFF +15 |
| `0x10B64` | 13 |  | 間接打撃力+12 | Far ATK +12 |
| `0x10B72` | 13 |  | 間接打撃力+20 | Far ATK +20 |
| `0x10B80` | 13 |  | 間接打撃力+25 | Far ATK +25 |
| `0x10B8E` | 26 |  | 間接打撃力+26、間接効果+19 | Far ATK +26 Far EFF +19 |
| `0x10BA9` | 11 | M | 直接効果+14 | Near EFF +14 |
| `0x10BB5`, `0x10EE6` | 13 |  | 直接打撃力+28 | Near ATK +28 |
| `0x10BC3` | 26 |  | 直接打撃力+14、間接効果+20 | Near ATK +14 Far EFF +20 |
| `0x10BEC` | 12 |  | 直接打撃力+8 | Near ATK +8 |
| `0x10C16` | 28 |  | 直接打撃力+25、間接打撃力+19 | Near ATK +25 Far ATK +19 |
| `0x10C33`, `0x110D0` | 13 |  | 直接打撃力+38 | Near ATK +38 |
| `0x10C41` | 12 |  | 直接打撃力+6 | Near ATK +6 |
| `0x10C4E` | 13 |  | 直接打撃力+12 | Near ATK +12 |
| `0x10C5C`, `0x10FA7` | 13 |  | 直接打撃力+20 | Near ATK +20 |
| `0x10C6A`, `0x10FB5` | 16 |  | HPが20回復する。 | Restores 20 HP. |
| `0x10C7C` | 11 | M | 直接効果+20 | Near EFF +20 |
| `0x10C88` | 26 |  | 直接打撃力+45、直接効果+45 | Near ATK +45 Near EFF +45 |
| `0x10CA3`, `0x10CAF`, `0x10CBB`, `0x10CC7`, `0x10D37` | 11 |  | 間接効果+34 | Far EFF +34 |
| `0x10CD3` | 16 |  | HPが50回復する。 | Restores 50 HP. |
| `0x10CE4` | 16 |  | HPが30回復する。 | Restores 30 HP. |
| `0x10CF5` | 28 |  | 直接打撃力+19、間接打撃力+15 | Near ATK +19 Far ATK +15 |
| `0x10D12` | 11 |  | 間接効果+25 | Far EFF +25 |
| `0x10D1E` | 24 |  | 直接効果+30、間接効果+30 | Near EFF +30 Far EFF +30 |
| `0x10D43` | 24 |  | 直接効果+38、間接効果+38 | Near EFF +38 Far EFF +38 |
| `0x10D5F` | 24 |  | 直接効果+26、間接効果+26 | Near EFF +26 Far EFF +26 |
| `0x10D78` | 13 |  | 直接打撃力+27 | Near ATK +27 |
| `0x10D86` | 13 |  | 直接打撃力+39 | Near ATK +39 |
| `0x10D94` | 50 | M | LV10以上のマジシャンをソーサラーにクラスチェンジ。 | Turns a Magician of LV10 or more into a Sorcerer. |
| `0x10DC7` | 46 | M | LV10以上のファイターをナイトにクラスチェンジ。 | Turns a Fighter of LV10 or more into a Knight. |
| `0x10DF6`, `0x1111F` | 13 |  | 間接打撃力+36 | Far ATK +36 |
| `0x10E04` | 46 |  | LV10以上のエルフをシャーマンにクラスチェンジ。 | Turns an Elf of LV10 or more into a Shaman. |
| `0x10E33` | 48 |  | LV10以上のドワーフをスパルタンにクラスチェンジ。 | Turns a Dwarf of LV10 or more into a Spartan. |
| `0x10E64` | 46 |  | LV10以上のセイレーンをバードにクラスチェンジ。 | Turns a Siren of LV10 or more into a Bard. |
| `0x10E93` | 30 |  | 使うと魔法防御力が 5増加する。 | Raises MAG.DEF by 5. |
| `0x10EB2` | 26 |  | 使うと敏捷さが 5増加する。 | Raises AGI by 5. |
| `0x10ECD` | 24 |  | 使うと知力が 5増加する。 | Raises MAG by 5. |
| `0x10EF4` | 13 |  | 直接打撃力+30 | Near ATK +30 |
| `0x10F02` | 28 |  | 直接打撃力+38、間接打撃力+29 | Near ATK +38 Far ATK +29 |
| `0x10F1F` | 24 |  | 直接効果+20、間接効果+20 | Near EFF +20 Far EFF +20 |
| `0x10F38` | 26 |  | 使うと攻撃力が 5増加する。 | Raises ATK by 5. |
| `0x10F53` | 26 |  | 使うと防御力が 5増加する。 | Raises DEF by 5. |
| `0x10F6E` | 28 |  | 直接打撃力+23、間接打撃力+21 | Near ATK +23 Far ATK +21 |
| `0x10F8B` | 13 |  | 直接打撃力+24 | Near ATK +24 |
| `0x10F99`, `0x11098`, `0x110C2`, `0x1112D` | 13 |  | 直接打撃力+36 | Near ATK +36 |
| `0x10FC6` | 26 |  | 直接打撃力+16、直接効果+10 | Near ATK +16 Near EFF +10 |
| `0x10FE1` | 28 |  | 直接打撃力+34、間接打撃力+28 | Near ATK +34 Far ATK +28 |
| `0x10FFF` | 28 |  | 直接打撃力+30、間接打撃力+26 | Near ATK +30 Far ATK +26 |
| `0x1101C` | 26 |  | 直接打撃力+38、間接効果+38 | Near ATK +38 Far EFF +38 |
| `0x11041` | 28 |  | 直接打撃力+42、間接打撃力+40 | Near ATK +42 Far ATK +40 |
| `0x11061`, `0x11154` | 22 |  | 直接打撃力+20、効果+20 | Near ATK +20 EFF +20 |
| `0x11078`, `0x11084` | 11 |  | 間接効果+38 | Far EFF +38 |
| `0x11090` | 7 |  | 効果+37 | EFF +37 |
| `0x110A6` | 11 |  | 間接効果+36 | Far EFF +36 |
| `0x110B3` | 13 |  | 直接打撃力+26 | Near ATK +26 |
| `0x110DE` | 13 |  | 直接打撃力+34 | Near ATK +34 |
| `0x110EC` | 50 |  | LV10以上のクレリックをプリーストにクラスチェンジ。 | Turns a Cleric of LV10 or more into a Priest. |
| `0x1113B` | 24 |  | 直接効果+36、間接効果+36 | Near EFF +36 Far EFF +36 |
| `0x11178` | 4 |  | ﾛｰﾄﾞ | LORD |
| `0x1117D` | 5 |  | ｸﾚﾘｯｸ | CLERC |
| `0x11183` | 6 |  | ﾏｼﾞｼｬﾝ | MAGICN |
| `0x1118A` | 5 |  | ｿｰｻﾗｰ | SRCER |
| `0x11190` | 7 |  | ｳｨｻﾞｰﾄﾞ | WIZARD |
| `0x11198` | 5 |  | ﾌｧｲﾀｰ | FGHTR |
| `0x1119E` | 3 |  | ﾅｲﾄ | KNT |
| `0x111A2` | 6 |  | ﾌﾟﾘｰｽﾄ | PRIEST |
| `0x111A9` | 7 |  | ﾋﾞｼｮｯﾌﾟ | BISHOP |
| `0x111B1` | 4 |  | ﾒｲｼﾞ | MAGE |
| `0x111B6` | 7 |  | ﾚﾃﾞｨﾅｲﾄ | `LDYKN  ` |
| `0x111BE` | 5 |  | ﾄﾞﾜｰﾌ | DWARF |
| `0x111C4` | 6 |  | ｽﾊﾟﾙﾀﾝ | SPARTN |
| `0x111CB` | 7 |  | ﾊﾞｰｻｰｶｰ | BERSERK |
| `0x111D3` | 5 |  | ｾｲﾚｰﾝ | SIREN |
| `0x111D9` | 5 |  | ﾊｲｴﾙﾌ | HIELF |
| `0x111DF` | 5 |  | ﾊﾞｰﾄﾞ | `BARD ` |
| `0x111E5` | 6 |  | ﾜﾙｷｭｰﾚ | VALKYR |
| `0x111EC` | 3 |  | ｴﾙﾌ | ELF |
| `0x111F0` | 5 |  | ｼｬｰﾏﾝ | SHAMN |
| `0x111F6` | 4 |  | 雪女 | YUKI |
| `0x111FB` | 10 |  | が使えます | ` CAN USE` |
| `0x11206` | 14 |  | 誰も使えません | No one can use |
| `0x11215` | 14 |  | 全員が使えます | `All can use   ` |

### Turn boxes and treasure chests

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x19BE2` | 6 |  | ターン | `Turn  ` |
| `0x19BEB` | 14 |  | `  魔軍の行動  ` | `Enemy's Turn  ` |
| `0x19BFA` | 14 |  | アーク達の行動 | `Player's Turn ` |
| `0x19C09` | 8 |  | ステージ | `Stage   ` |
| `0x19C14` | 16 |  | 宝箱をみつけた！ | `Treasure Chest! ` |
| `0x19C27` | 12 |  | を手に入れた | acquired! |
| `0x19C34` | 24 |  | しかし、これ以上持てない | `Can't hold      any more` |
| `0x19C4D` | 8 |  | ＧＯＬＤ | ` gold` |
| `0x19C58` | 15 |  | `     手に入れた` | `     acquired!` |
| `0x19C68` | 20 |  | 宝箱はからっぽだった | `Chest is empty!     ` |

### Battle results

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x28AF7` | 6 | M | `は\n  {04}` | ` gains {04}` |
| `0x28AFE` | 22 |  | `{03}の経験値を得た！{0B}0078` | `{03} EXP!{0B}0078` |
| `0x28B1C` | 14 | M | `は\n  レベルが{04}` | ` reaches level {04}` |
| `0x28B2B` | 16 |  | `{03}になった！{0B}0078` | `{03}!{0B}0078` |
| `0x28B43` | 14 |  | `{03}を得た！{0B}0078` | `{03} found!{0B}0078` |
| `0x28B59` | 22 |  | `{03}ＧＯＬＤを得た！{0B}0078` | `{03} gold found!{0B}0078` |
| `0x28B76` | 23 | M | `は連れ去られた！！{0B}0078` | `\n  was carried off!{0B}0078` |
| `0x28B8E` | 18 |  | `の{02}ｸﾘﾃｨｶﾙﾋｯﾄ！\n  {05}` | `\n  critical hit! {05}` |
| `0x28BA1` | 6 | M | `は\n  {03}` | `\n  deals {03}` |
| `0x28BA8` | 28 |  | `{03}のダメージを与えた！！{0B}0078` | `{03} damage!{0B}0078` |
| `0x28BCC` | 19 |  | `は力尽きた！！{0B}0078` | ` has fallen!{0B}0078` |
| `0x28BE0` | 25 | M | `は攻撃をかわした！！{0B}0078` | `\n  dodged the attack!{0B}0078` |
| `0x28BFA` | 25 |  | `は行動力を回復した！{0B}0078` | `\n  can act again!{0B}0078` |
| `0x28C14` | 21 |  | `は気がついた！！{0B}0078` | ` is revived!{0B}0078` |
| `0x28C2A` | 11 | M | `は\n  体力が` | `\n  recovers ` |
| `0x28C36` | 17 |  | `回復した！！{0B}0078` | ` HP!{0B}0078` |
| `0x28C4F` | 19 | M | `は全快した！！{0B}0078` | `\n  is fully healed!{0B}0078` |
| `0x28C63` | 18 | M | `{06}{08}1000体力の上限が` | `{06}{08}1000Max HP up by ` |
| `0x28C76`, `0x28C96`, `0x28CB6`, `0x28CD4`, `0x28CF6`, `0x28D16` | 16 |  | `{03}上がった！{0B}0078` | `{03} points!{0B}0078` |
| `0x28C87` | 14 | M | `{06}{08}1000攻撃力が` | `{06}{08}1000ATK up by ` |
| `0x28CA7` | 14 | M | `{06}{08}1000防御力が` | `{06}{08}1000DEF up by ` |
| `0x28CC7` | 12 | M | `{06}{08}1000知力が` | `{06}{08}1000MAG up by ` |
| `0x28CE5` | 16 | M | `{06}{08}1000魔法防御が` | `{06}{08}1000MAG.DEF up by ` |
| `0x28D07` | 14 | M | `{06}{08}1000敏捷さが` | `{06}{08}1000AGI up by ` |

### Attacks

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x2E8D4` | 8 | M | の攻撃！ | ` attacks!` |
| `0x2E8DD` | 8 | M | の魔法！ | ` casts a spell!` |
| `0x2E8E6` | 14 |  | の必殺攻撃！！ | : deadly blow! |
| `0x2E8F5` | 14 | M | の必殺魔法！！ | : deadly magic! |

### Settings values and other windows

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x3190E` | 6 |  | ` 速い ` | ` Fast ` |
| `0x31915` | 6 |  | ` 普通 ` | ` Norm ` |
| `0x3191C` | 6 |  | ` 遅い ` | ` Slow ` |
| `0x3192C` | 12 | M | の回復魔法！ | : healing magic! |
| `0x31939` | 20 |  | は行動力を回復した！ | ` can act again` |
| `0x3194E` | 16 |  | は気がついた！！ | ` is revived!` |
| `0x3195F` | 20 |  | は体力を000 回復した | ` healed 000 HP!` |
| `0x31974` | 14 |  | は全快した！！ | ` fully healed!` |
| `0x3198E` | 8 | M | の攻撃！ | ` attacks!` |
| `0x31997` | 18 |  | は攻撃をかわした！ | ` dodged!` |
| `0x319AA` | 14 |  | `{0B}7ｸﾘﾃｨｶﾙﾋｯﾄ!! ` | `{0B}7Critical!! ` |
| `0x319B9` | 2 | M | は | ` takes` |
| `0x319BC` | 22 |  | `{0B}Fのダメージを受けた！` | `{0B}F damage!` |
| `0x319D3` | 12 |  | は力尽きた！ | ` has fallen!` |
| `0x319E0` | 6 |  | の体力 | 's HP |
| `0x319F6` | 2 | M | は | ` gains` |
| `0x319F9` | 14 |  | の経験値を得た | ` EXP!` |
| `0x31A08` | 10 | M | はレベルが | ` is now level` |
| `0x31A13` | 8 |  | になった | ! |
| `0x31A1C` | 12 |  | 体力の上限が | Max HP up by |
| `0x31A29`, `0x31A3B`, `0x31A4D`, `0x31A5D`, `0x31A73`, `0x31A85` | 8 |  | 上がった | ` points!` |
| `0x31A32` | 8 | M | 攻撃力が | ATK up by |
| `0x31A44` | 8 | M | 防御力が | DEF up by |
| `0x31A56` | 6 | M | 知力が | MAG up by |
| `0x31A66` | 12 | M | 魔法防御力が | MAG.DEF up by |
| `0x31A7C` | 8 | M | 敏捷さが | AGI up by |
| `0x31A8E` | 8 |  | を得た！ | ` found!` |
| `0x31A97` | 16 |  | ＧＯＬＤを得た！ | ` gold found!` |

### Shop questions

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x32AFA` | 24 |  | ` 買いますか  はい いいえ` | ` Purchase?   Yes  No    ` |
| `0x32B13` | 16 |  | お金が足りません | Not enough money |
| `0x32B24` | 18 |  | これ以上持てません | Can't hold more |

### Save files, weapon and item windows

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xBA0A8` | 63 |  | `{0B}fファイル１ファイル１  ステージ 00 ターン 000アークのレベル 00` | `{0B}f   File 1    File 1      Stage 00   Turn 000     Arc Level 00` |
| `0xBA0E8` | 63 |  | `{0B}fファイル２ファイル２  ステージ 00 ターン 000アークのレベル 00` | `{0B}f   File 2    File 2      Stage 00   Turn 000     Arc Level 00` |
| `0xBA1FC` | 28 |  | ユニットを選んでください 0/0 | `Select a unit.           0/0` |
| `0xBA302` | 20 |  | の武器を選んで下さい | : choose a weapon. |
| `0xBA317` | 31 |  | `\n        武器を持っていません\n\n` | `\n        No weapons\n\n` |
| `0xBA337` | 30 |  | ` 交換する武器を選んでください ` | ` Choose a weapon to exchange  ` |
| `0xBA356` | 20 |  | 聖剣は渡せません！！ | Can't give this away |
| `0xBA36B`, `0xBA4E7` | 43 |  | `0000ｺﾞｰﾙﾄﾞです 売りますか？  は い  いいえ ` | `0000 Gold      Sell Weapon?  Yes    No     ` |
| `0xBA397` | 20 |  | その武器は売れません | `Can't sell weapon!  ` |
| `0xBA46C` | 54 |  | `道具を選んでください  0/0\n      所持金   00000ゴールド` | `Choose an item.       0/0\n       Money   00000 Gold` |
| `0xBA4A3` | 54 |  | `道具はありません         \n      所持金   00000ゴールド` | `No items                 \n       Money   00000 Gold` |
| `0xBA4DA` | 12 |  | 使う見る売る | Use InfoSell |
| `0xBA513` | 20 |  | その道具は売れません | `Can't sell item!    ` |

### Names of weapons and items

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xBBB0D` | 12 |  | ロングソード | Long Sword |
| `0xBBB1A` | 14 |  | ブロードソード | Broad Sword |
| `0xBBB29` | 16 |  | バスタードソード | Bastard Sword |
| `0xBBB3A` | 6 |  | ランス | Lance |
| `0xBBB41` | 14 |  | ショートソード | Short Sword |
| `0xBBB50` | 14 |  | シルヴァンボウ | Sylvan Bow |
| `0xBBB5F` | 12 |  | ショートボウ | Short Bow |
| `0xBBB6C` | 10 |  | ロングボウ | Long Bow |
| `0xBBB77` | 10 |  | リピーター | Repeater |
| `0xBBB82` | 12 |  | シルバーボウ | Silver Bow |
| `0xBBB8F` | 6 |  | ハープ | Harp |
| `0xBBB96` | 12 |  | トライデント | Trident |
| `0xBBBA3` | 14 |  | サンダースピア | Thunder Spear |
| `0xBBBB2` | 6 |  | スピア | Spear |
| `0xBBBB9` | 6 |  | ダガー | Dagger |
| `0xBBBC0` | 14 |  | ハンドアックス | Hand Axe |
| `0xBBBCF` | 14 |  | バトルアックス | Battle Axe |
| `0xBBBDE` | 10 |  | ハルバード | Halberd |
| `0xBBBE9` | 6 |  | メイス | Mace |
| `0xBBBF0` | 14 |  | ウォーハンマー | Warhammer |
| `0xBBBFF` | 8 |  | レイピア | Rapier |
| `0xBBC08` | 4 |  | 薬草 | Herb |
| `0xBBC0D` | 10 |  | エリクサー | Elixir |
| `0xBBC18` | 16 |  | ファイヤーロッド | Fire Rod |
| `0xBBC29` | 4 | M | 聖剣 | Holy Sword |
| `0xBBC2E` | 12 |  | シルフィード | Sylpheed |
| `0xBBC3B` | 16 |  | タイタニアソード | Titania Sword |
| `0xBBC4C` | 10 |  | グングニル | Gungnir |
| `0xBBC57` | 10 |  | ラ・フレア | La Flare |
| `0xBBC62` | 12 |  | カボチャの種 | Pumpkin Seed |
| `0xBBC6F` | 8 | M | 妖精の涙 | Fairy Tear |
| `0xBBC78` | 16 |  | ブロードアックス | Broad Axe |
| `0xBBC89` | 12 |  | アイスロッド | Ice Rod |
| `0xBBC96` | 12 |  | ライトニング | Lightning |
| `0xBBCA3` | 14 |  | バーニンロッド | Burning Rod |
| `0xBBCB2` | 14 |  | フレイムバード | Flame Bird |
| `0xBBCC1` | 12 |  | ドカティの鍵 | Docati's Key |
| `0xBBCCE` | 6 | M | 愛の夢 | Dream of Love |
| `0xBBCD5` | 6 | M | 赤い羽 | Red Feather |
| `0xBBCDC` | 4 |  | リラ | Lyre |
| `0xBBCE1` | 10 |  | エストック | Estoc |
| `0xBBCEC` | 14 |  | ドラゴンランス | Dragon Lance |
| `0xBBCFB` | 10 | M | 魔術師の杖 | Magician's Staff |
| `0xBBD06` | 12 | M | 騎士のランス | Knight's Lance |
| `0xBBD13` | 14 |  | アルテミスの弓 | Artemis Bow |
| `0xBBD22` | 8 | M | 精霊の弓 | Spirit Bow |
| `0xBBD2B` | 8 | M | 剛力の斧 | Mighty Axe |
| `0xBBD34` | 14 |  | 吟遊詩人の竪琴 | Bard's Harp |
| `0xBBD43` | 12 | M | 魔除けのお札 | Warding Charm |
| `0xBBD50` | 8 | M | 幸運の靴 | Lucky Shoes |
| `0xBBD59` | 8 | M | 知識の書 | Book of Wisdom |
| `0xBBD62` | 16 |  | モーニングスター | Morning Star |
| `0xBBD73` | 14 |  | ポールアックス | Pole Axe |
| `0xBBD82` | 10 |  | トマホーク | Tomahawk |
| `0xBBD8D` | 8 |  | リュート | Lute |
| `0xBBD96` | 6 | M | 力の実 | Power Fruit |
| `0xBBD9D` | 6 | M | 守護石 | Guardian Stone |
| `0xBBDA4` | 14 |  | シルバーランス | Silver Lance |
| `0xBBDB3` | 10 |  | ジャベリン | Javelin |
| `0xBBDBE` | 14 |  | グレートソード | Great Sword |
| `0xBBDCD` | 8 |  | フレイル | Flail |
| `0xBBDD6` | 10 |  | ウイスキー | Whiskey |
| `0xBBDE1` | 12 |  | ヘビーメイス | Heavy Mace |
| `0xBBDEE` | 14 |  | ホーリーランス | Holy Lance |
| `0xBBDFD` | 4 |  | 丸薬 | Pill |
| `0xBBE02` | 16 |  | メデューサキラー | Medusa Killer |
| `0xBBE13` | 14 |  | オーディンの槍 | Odin's Spear |
| `0xBBE22` | 14 |  | マッシュルーム | Mushroom |
| `0xBBE31` | 4 |  | 直接 | Near |
| `0xBBE36` | 4 |  | 間接 | Far |
| `0xBBE3B` | 10 |  | 直接／間接 | Near/Far |
| `0xBBE46` | 8 | M | 忍び装束 | Ninja Garb |
| `0xBBE4F` | 14 |  | ドラゴンブレス | Dragon Breath |
| `0xBBE5E` | 6 | M | 吸血牙 | Vampire Fang |
| `0xBBE65` | 8 | M | 怨念の魂 | Vengeful Soul |
| `0xBBE6E` | 14 |  | イービルソード | Evil Sword |
| `0xBBE7D` | 10 | M | 黒水晶の杖 | Dark Crystal Rod |
| `0xBBE88` | 14 |  | デモンアックス | Demon Axe |
| `0xBBE97` | 12 |  | 忌まわしき物 | Abomination |
| `0xBBEA4`, `0xBBEAD` | 8 | M | 雪の結晶 | Snow Crystal |
| `0xBBEB6` | 10 | M | 神秘の錫杖 | Mystic Staff |
| `0xBBEC1` | 8 | M | 雷神の杖 | Raijin's Staff |
| `0xBBECA` | 14 |  | フレイムスター | Flame Star |
| `0xBBED9` | 8 | M | 星屑の杖 | Stardust Staff |
| `0xBBEE2` | 8 | M | 戦神の槍 | War God's Spear |
| `0xBBEEB` | 12 |  | スターロッド | Star Rod |
| `0xBBEF8` | 8 | M | 死者の剣 | Dead Man's Sword |
| `0xBBF01` | 12 |  | ヘビーランス | Heavy Lance |
| `0xBBF0E` | 10 | M | 暗黒の呪符 | Dark Talisman |
| `0xBBF19` | 8 | M | 紅蓮の斧 | Crimson Axe |
| `0xBBF22` | 14 |  | ドラゴンソード | Dragon Sword |
| `0xBBF31` | 16 |  | ミラージュソード | Mirage Sword |
| `0xBBF42` | 10 |  | 聖なる錫杖 | Holy Staff |
| `0xBBF4D` | 12 |  | ゴッドランス | God Lance |
| `0xBBF5A` | 10 | M | 狂戦士の斧 | Berserker Axe |
| `0xBBF65` | 12 | M | エレキギター | Electric Guitar |
| `0xBBF72` | 14 |  | ライトセプター | Light Scepter |
| `0xBBF81` | 8 | M | 死の王錫 | Scepter of Death |
| `0xBBF8A` | 14 |  | アイテム最大値 | Items Maximum |

### Names of characters (first copy)

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xBBF9A` | 6 |  | アーク | Arc |
| `0xBBFA1` | 10 |  | ランティア | Rantia |
| `0xBBFAC` | 8 |  | アリシア | Alicia |
| `0xBBFB5` | 8 |  | ゴダール | Godard |
| `0xBBFBE` | 8 |  | ドカティ | Docati |
| `0xBBFC7` | 8 |  | ディーノ | Dino |
| `0xBBFD0` | 6 |  | パミラ | Pamela |
| `0xBBFD7` | 8 |  | ルシーダ | Lucida |
| `0xBBFE0` | 6 |  | イワン | Ivan |
| `0xBBFE7` | 6 |  | ミリア | Milia |
| `0xBBFEE` | 8 |  | アリーナ | Arena |
| `0xBBFF7` | 6 |  | リーサ | Lisa |
| `0xBBFFE` | 6 |  | ウィル | Will |
| `0xBC005` | 4 |  | カイ | Kai |
| `0xBC00A` | 4 |  | メル | Mel |
| `0xBC00F` | 8 |  | フェリオ | Ferio |
| `0xBC018` | 6 |  | ライア | Raia |
| `0xBC01F` | 10 |  | お雪ちゃん | Yuki-chan |
| `0xBC02A` | 8 |  | エレノア | Eleanor |
| `0xBC033` | 8 |  | イマイラ | Imeira |
| `0xBC03C` | 10 |  | ウォルター | Walter |
| `0xBC047` | 8 |  | カイゼル | Kaiser |
| `0xBC050` | 4 |  | ギル | Gil |
| `0xBC055` | 8 |  | ザヴェル | Zavel |
| `0xBC05E` | 8 |  | ディヴァ | Diva |
| `0xBC067` | 8 |  | デミトス | Demitos |
| `0xBC070` | 8 |  | ハイゼン | Heisen |
| `0xBC079` | 8 |  | メガデス | Megadeth |
| `0xBC082` | 6 |  | モハド | Mohad |
| `0xBC089` | 4 |  | 兵士 | Unit |
| `0xBC08E` | 8 |  | 魔軍隊長 | Captain |
| `0xBC097` | 16 |  | ドッペルゲンガー | Doppelganger |

### Names of characters (second copy)

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xBEA69` | 6 |  | アーク | Arc |
| `0xBEA70` | 10 |  | ランティア | Rantia |
| `0xBEA7B` | 8 |  | アリシア | Alicia |
| `0xBEA84` | 8 |  | ゴダール | Godard |
| `0xBEA8D` | 8 |  | ドカティ | Docati |
| `0xBEA96` | 8 |  | ディーノ | Dino |
| `0xBEA9F` | 6 |  | パミラ | Pamela |
| `0xBEAA6` | 8 |  | ルシーダ | Lucida |
| `0xBEAAF` | 6 |  | イワン | Ivan |
| `0xBEAB6` | 6 |  | ミリア | Milia |
| `0xBEABD` | 8 |  | アリーナ | Arena |
| `0xBEAC6` | 6 |  | リーサ | Lisa |
| `0xBEACD` | 6 |  | ウィル | Will |
| `0xBEAD4` | 4 |  | カイ | Kai |
| `0xBEAD9` | 4 |  | メル | Mel |
| `0xBEADE` | 8 |  | フェリオ | Ferio |
| `0xBEAE7` | 6 |  | ライア | Raia |
| `0xBEAEE` | 10 |  | お雪ちゃん | Yuki-chan |
| `0xBEAF9` | 8 |  | エレノア | Eleanor |
| `0xBEB02` | 8 |  | イマイラ | Imeira |
| `0xBEB0B` | 10 |  | ウォルター | Walter |
| `0xBEB16` | 8 |  | カイゼル | Kaiser |
| `0xBEB1F` | 4 |  | ギル | Gil |
| `0xBEB24` | 8 |  | ザヴェル | Zavel |
| `0xBEB2D` | 8 |  | ディヴァ | Diva |
| `0xBEB36` | 8 |  | デミトス | Demitos |
| `0xBEB3F` | 8 |  | ハイゼン | Heisen |
| `0xBEB48` | 8 |  | メガデス | Megadeth |
| `0xBEB51` | 6 |  | モハド | Mohad |
| `0xBEB58` | 6 | M | 魔軍兵 | Demon Soldier |
| `0xBEB5F` | 8 | M | 魔軍隊長 | Demon Captain |
| `0xBEB68` | 16 |  | ドッペルゲンガー | Doppelganger |
| `0xBEB7A` | 4 | M | 村人 | Villager |

### Classes

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xBEB80` | 6 |  | ロード | Lord |
| `0xBEB87` | 10 |  | クレリック | Cleric |
| `0xBEB92`, `0xBEC63` | 10 |  | マジシャン | Magician |
| `0xBEB9D`, `0xBEC6E` | 10 |  | ソーサラー | Sorcerer |
| `0xBEBA8` | 10 |  | ウィザード | Wizard |
| `0xBEBB3`, `0xBEC51` | 10 |  | ファイター | Fighter |
| `0xBEBBE`, `0xBEC5C` | 6 |  | ナイト | Knight |
| `0xBEBC5` | 10 |  | プリースト | Priest |
| `0xBEBD0` | 10 |  | ビショップ | Bishop |
| `0xBEBDB` | 6 |  | メイジ | Mage |
| `0xBEBE2` | 12 |  | レディナイト | Lady Knight |
| `0xBEBEF` | 8 |  | ドワーフ | Dwarf |
| `0xBEBF8` | 10 |  | スパルタン | Spartan |
| `0xBEC03`, `0xBEC93` | 12 |  | バーサーカー | Berserker |
| `0xBEC10` | 10 |  | セイレーン | Siren |
| `0xBEC1B` | 10 |  | ハイエルフ | High Elf |
| `0xBEC26` | 6 |  | バード | Bard |
| `0xBEC2D`, `0xBECA0` | 12 |  | ワルキューレ | Valkyrie |
| `0xBEC3A` | 6 |  | エルフ | Elf |
| `0xBEC41` | 10 |  | シャーマン | Shaman |
| `0xBEC4C` | 4 | M | 雪女 | Yuki-onna |
| `0xBEC79`, `0xBEC86` | 12 |  | ダークエルフ | Dark Elf |
| `0xBECAD` | 4 | M | 忍者 | Ninja |
| `0xBECB2` | 8 |  | ゴースト | Ghost |
| `0xBECBB` | 10 |  | バンパイア | Vampire |
| `0xBECC6` | 10 |  | フェアリー | Fairy |
| `0xBECD1` | 8 |  | デーモン | Demon |
| `0xBECDA` | 12 |  | サッキュバス | Succubus |
| `0xBECE7` | 8 |  | ゴーレム | Golem |
| `0xBECF0` | 8 |  | ハーピー | Harpy |
| `0xBECF9` | 14 | M | `{02}ｼﾞｬｯｸ･ｵｰ･ﾗﾝﾀﾝ` | Jack-o'-Lantern |
| `0xBED08` | 10 |  | スケルトン | Skeleton |
| `0xBED13` | 13 |  | `{02}ｳｨﾙ･ｵｰ･ｳｨｽﾌﾟ` | Will-o'-Wisp |
| `0xBED21` | 8 |  | ドラゴン | Dragon |
| `0xBED2A` | 10 |  | メデューサ | Medusa |
| `0xBED35` | 12 |  | サイクロプス | Cyclops |
| `0xBED42` | 10 |  | スペクター | Specter |
| `0xBED4D` | 12 |  | リザードマン | Lizard Man |
| `0xBED5A` | 8 |  | アサシン | Assassin |
| `0xBED63` | 6 | M | 黒騎士 | Black Knight |
| `0xBED6A` | 16 |  | ダークプリンセス | Dark Princess |
| `0xBED7B` | 4 | M | 女王 | Queen |
| `0xBED80` | 8 | M | 妖魔将軍 | Demon General |
| `0xBED89` | 4 | M | 魔王 | Demon Lord |
| `0xBED8E` | 6 | M | 大魔王 | Demon Overlord |
| `0xBED95` | 4 |  | 少女 | Girl |

### Settings and shop windows

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0xBF102` | 14 |  | `高速モード    ` | `High speed    ` |
| `0xBF111` | 14 |  | `バトルアニメ  ` | `Battle Ani.   ` |
| `0xBF120` | 14 |  | メッセージ速度 | `Message speed ` |
| `0xBF6ED` | 21 |  | `所持金  65535ゴールド` | ` Money  65535 Gold   ` |
| `0xBF7B8` | 30 |  | XX個:00000XX個:00000XX個:00000 | XXx :00000XXx :00000XXx :00000 |

### Spells

| ISO | Size | | Japanese | English |
|---|---|---|---|---|
| `0x1AC5807D`, `0x1ACA487F` | 19 |  | `\n  ヒールを唱えた！` | `\n  Heal!` |
| `0x1AC5FAA8`, `0x1AC630AA`, `0x1AC90B40`, `0x1AC9CA0A`, `0x1ACAC2A8`, `0x1ACAF8AA`, `0x1ACDD342`, `0x1ACE9208` | 16 |  | ファイアーボール | `\n  Fireball!` |
| `0x1AC5FAB9`, `0x1AC630BB`, `0x1AC90B51`, `0x1AC922B2`, `0x1AC9CA1B`, `0x1ACAC2B9`, `0x1ACAF8BB`, `0x1ACDD353`, `0x1ACDEAB2`, `0x1ACE9219` | 14 |  | フリーズエッジ | `\n  Freeze Edge` |
| `0x1AC630CA`, `0x1ACAF8CA` | 14 |  | フレイムバード | `\n  Flame Bird!` |
| `0x1AC630D9`, `0x1AC90B60`, `0x1AC922C1`, `0x1AC9CA3D`, `0x1ACAF8D9`, `0x1ACDD362`, `0x1ACDEAC1`, `0x1ACE923B` | 18 |  | サンダージャベリン | `\n  Thunder Javelin` |
| `0x1AC630EC`, `0x1AC90B73`, `0x1AC9CA50`, `0x1ACAF8EC`, `0x1ACDD375`, `0x1ACE924E` | 27 |  | `\n  フレアストームを唱えた！` | `\n  Flare Storm!` |
| `0x1AC63108`, `0x1ACAF908` | 25 |  | `\n  フレアソウルを唱えた！` | `\n  Flare Soul!` |
| `0x1AC64FAC`, `0x1AC8CDD0`, `0x1ACB17B4`, `0x1ACD95D0` | 16 |  | クラッシュビート | `\n  Crash Beat!` |
| `0x1AC64FBD`, `0x1AC8CDE1`, `0x1ACB17C5`, `0x1ACD95E1` | 10 |  | 励ましの歌 | `\n  Rally!` |
| `0x1AC64FC8`, `0x1AC8CDEC`, `0x1ACB17D0`, `0x1ACD95EC` | 10 |  | ビブラート | `\n  Vibrato` |
| `0x1AC6F1C9`, `0x1ACBB9C9` | 19 |  | `\n  キュアを唱えた！` | `\n  Cure!` |
| `0x1AC71C1C`, `0x1ACBE41C` | 8 |  | 赤い羽根 | ` Feather` |
| `0x1AC7337B`, `0x1ACBFB7B` | 15 |  | `\n  魅惑のキッス` | `\n  Enchant Kiss` |
| `0x1AC74A9B`, `0x1ACC12A1` | 16 |  | ブラックウェイブ | `\n  Black Wave!` |
| `0x1AC7AB5D`, `0x1ACC735D` | 14 |  | カオスアタック | `\n  Chaos Blow!` |
| `0x1AC7D54C`, `0x1ACA1866`, `0x1ACC9D4C`, `0x1ACEE068` | 19 |  | `\n  イフリートの召喚` | `\n  Summon Ifrit!` |
| `0x1AC7D560`, `0x1ACA187A`, `0x1ACC9D60`, `0x1ACEE07C` | 17 |  | `\n  フリッガの召喚` | `\n  Summon Frigga!` |
| `0x1AC7D572`, `0x1ACA188C`, `0x1ACC9D72`, `0x1ACEE08E` | 13 |  | `\n  ジンの召喚` | `\n  Call Djinn` |
| `0x1AC7D580`, `0x1ACA189A`, `0x1ACC9D80`, `0x1ACEE09C` | 17 |  | `\n  タイタンの召喚` | `\n  Summon Titan!` |
| `0x1AC8234E`, `0x1ACCEB4E` | 27 |  | `\n  カースドバレットを唱えた` | `\n  Cursed Bullet!` |
| `0x1AC8236A`, `0x1ACCEB6A` | 27 |  | `\n  ダークダンサーを唱えた！` | `\n  Dark Dancer!` |
| `0x1AC82398`, `0x1ACCEB98` | 10 |  | 連れさる手 | `\n  Snatch!` |
| `0x1AC87610`, `0x1ACD3E10` | 19 |  | `\n  雪の精霊を呼んだ` | `\n  Snow Spirit!` |
| `0x1AC87624`, `0x1ACD3E24` | 23 |  | `\n  「雪だるまさーん！」` | `\n  "Snowman!"` |
| `0x1AC89103`, `0x1ACD5903` | 13 |  | `\n  雷竜の召喚` | `\n  Volt Drake` |
| `0x1AC89111`, `0x1ACD5911` | 15 |  | `\n  戦乙女の召喚` | `\n  Valkyrie!` |
| `0x1AC90B8F`, `0x1ACDD391` | 27 |  | `\n  プラネットレイを唱えた！` | `\n  Planet Ray!` |
| `0x1AC90BAB`, `0x1ACDD3AD` | 25 |  | `\n  スターゲートを唱えた！` | `\n  Stargate!` |
| `0x1AC93D18`, `0x1ACE051A` | 17 |  | `\n  カースを唱えた` | `\n  Curse!` |
| `0x1AC93D2A`, `0x1ACE052C` | 27 |  | `\n  ブラックフォグを唱えた！` | `\n  Black Fog!` |
| `0x1AC95C48`, `0x1ACE244A` | 27 |  | `\n  ヘルファイアーを唱えた！` | `\n  Hell Fire!` |
| `0x1AC95C64`, `0x1ACE2466` | 27 |  | `\n  ドラゴンダンスを唱えた！` | `\n  Dragon Dance!` |
| `0x1AC95C80`, `0x1ACE2482` | 25 |  | `\n  レーザーメスを唱えた！` | `\n  Laser Scalpel!` |
| `0x1AC9785B`, `0x1ACE405D` | 15 |  | `\n  神への祈り！` | `\n  Holy Prayer!` |
| `0x1AC9786B`, `0x1ACE406D` | 23 |  | `\n  リカヴァーを唱えた！` | `\n  Recover!` |
| `0x1AC997CD`, `0x1ACE5FD3` | 21 |  | `\n  神の加護を唱えた！` | `\n  Divine Grace!` |
| `0x1AC997E3`, `0x1ACE5FE9` | 23 |  | `\n  リザレクトを唱えた！` | `\n  Resurrection!` |
| `0x1AC9CA2A`, `0x1ACE9228` | 18 |  | ライトニングボルト | `\n  Lightning Bolt!` |
| `0x1AC9CA6C`, `0x1ACE926A` | 27 |  | `\n  エレックバーンを唱えた！` | `\n  Electric Burn!` |
| `0x1AC9EC20`, `0x1ACEB422` | 29 |  | `\n  ヒートブリザードを唱えた！` | `\n  Heat Blizzard!` |
| `0x1AC9EC3E`, `0x1ACEB440` | 17 |  | `\n  地を打つ鉄拳！` | `\n  Iron Fist!` |
| `0x1AC9EC50`, `0x1ACEB452` | 25 |  | `\n  デスブレイドを唱えた！` | `\n  Death Blade!` |
