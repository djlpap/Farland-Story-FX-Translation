# Farland Story FX: disc and code notes

For track 2 as 2048-byte sectors (TurboRip), md5 `841634169ec9637ff2a7aaae1733de18`.
All values are little endian.

## Addresses

| | |
|---|---|
| Program | iso `0x1000`-`0xC1000` (384 sectors), loaded at and started from RAM `0x8000` |
| RAM address | iso offset + `0x7000` (program only) |
| Disc address (LBA) | iso sector + 4395 |

There is no file system. The program holds tables of disc addresses instead.

## Voiced events (`tools/fsfx_extract.py`)

Table: iso `0xBC0BC` (RAM `0xC30BC`), 177 u32 LBAs. Each event starts with a 4096-byte header:

| offset | |
|---|---|
| `0x00` | number of records |
| `0x04` | header size, always `0x1000` |
| `0x0C` | total bytes of data |
| `0x10` | total sectors of data |
| `0x20` | records: u16 kind, u16 position, u32 size |
| `0xFC0` | 32 palette entries |

The data follows, packed in record order with no padding.

| kind | |
|---|---|
| 0 | one voice clip, ADPCM mono, low nibble first, 31468 Hz |
| 1 | speaker portrait: 32 u16 palette entries (Y8 U4 V4), then 64x64 pixels, a byte each, left pixel in the high byte of each u16 |
| 2 | looping BGM, same ADPCM |

Portrait position: 0 top left, 1 top right, 2 bottom left, 3 bottom right.
Totals: 1874 voice clips, 1305 portraits (138 different).

`voices/voice.srt` runs on this same timeline: cue time + 2.75 s = time since the start of the
first event's data. That is how `voices/subtitles.csv` was made.

## Code (RAM addresses, `tools/v810dis.py track2.iso START END`)

| | |
|---|---|
| `0x0A0AFC` | called from the startup code at `0x8020`, enters the game |
| `0x0C389C` | event script jump table, 106 handlers |
| `0x0210DC` | script dispatcher |
| `0x0241F2` | in the script command "event": starts a voiced event |
| `0x0246EE` | in the script command "wait_voice" |
| `0x01C58E` | open event n: read its header from disc |
| `0x01C670` | start loading the current record |
| `0x01C7B2` | **current record is loaded: play the voice or draw the portrait** (subtitle hook) |
| `0x1B0234` | pointer to the event header |
| `0x1B023C` | u16 current record number |

Script commands can be identified by debug strings left at iso `0x207F6`-`0x20F59`.

Following calls and code pointers from the entry point reaches about 46,000 instructions in
557 functions, with 5 indirect jumps. This is a lower bound: some code may not have been reached.
The BIOS entry at `0xFFF0000C` is called from 3 places.

## Not decoded yet

- Table of 425 (LBA, length) pairs at iso `0xBDB90`: contents not identified.
- LBA table at iso `0xBB71C` (206 entries) and `0xBBAAC` (24): contents not identified.
- FMV, maps, sprites, script bytecode operands.
