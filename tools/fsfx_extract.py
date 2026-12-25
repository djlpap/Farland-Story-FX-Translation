#!/usr/bin/env python3
"""Extract the voiced events from Farland Story FX (PC-FX), track 2, 2048-byte sectors.

  python fsfx_extract.py track2.iso out                 everything (audio takes a few minutes)
  python fsfx_extract.py track2.iso out --event 0       one event
  python fsfx_extract.py track2.iso out --no-audio      portraits and events.csv only
  python fsfx_extract.py track2.iso out --no-audio --cues voices/voice.srt --english voices/eng.docx
                                                        also writes subtitles.csv

Python 3 standard library only. Formats are described in docs/FORMATS.md.
"""
import argparse, array, bisect, csv, hashlib, html, os, re, struct, sys, wave, zipfile, zlib

SECTOR = 2048
TRACK2_LBA = 4395            # the game stores absolute disc addresses; track 2 starts here
EVENT_TABLE = 0xBC0BC        # iso offset of 177 u32 LBAs
NUM_EVENTS = 177
RATE = 31468
MD5 = '841634169ec9637ff2a7aaae1733de18'
VOICE, PORTRAIT, BGM = 0, 1, 2
KIND = {VOICE: 'voice', PORTRAIT: 'portrait', BGM: 'bgm'}
POSITION = ['top-left', 'top-right', 'bottom-left', 'bottom-right']
SRT_OFFSET = 2.75            # voice.srt time + this = seconds from the first event's data

STEPS = [16, 17, 19, 21, 23, 25, 28, 31, 34, 37, 41, 45, 50, 55, 60, 66, 73, 80, 88, 97, 107, 118,
         130, 143, 157, 173, 190, 209, 230, 253, 279, 307, 337, 371, 408, 449, 494, 544, 598, 658,
         724, 796, 876, 963, 1060, 1166, 1282, 1411, 1552]
MOVE = [-1, -1, -1, -1, 2, 4, 6, 8]


def _adpcm_table():
    table = []
    for i, step in enumerate(STEPS):
        step = 1522 if step == 1552 else step      # hardware quirk, see voices/pcfx-adpcm.inc
        row = []
        for n in range(16):
            delta = step * ((n & 7) + 1) * 2
            row.append((-delta if n & 8 else delta, max(0, min(48, i + MOVE[n & 7]))))
        table.append(row)
    return table


ADPCM = _adpcm_table()


def decode_adpcm(data):
    out = array.array('h')
    pred, idx = 0, 0
    for byte in data:
        for n in (byte & 15, byte >> 4):
            delta, idx = ADPCM[idx][n]
            pred = max(-0x4000, min(0x3FFF, pred + delta))
            out.append(pred)
    if sys.byteorder == 'big':
        out.byteswap()
    return out.tobytes()


def write_wav(path, data):
    with wave.open(path, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(decode_adpcm(data))


def yuv_to_rgb(c):
    """PC-FX palette entry: 8-bit Y, 4-bit U, 4-bit V."""
    y, u, v = c >> 8, ((c >> 4) & 15) * 16 - 128, (c & 15) * 16 - 128
    return bytes(max(0, min(255, int(x))) for x in (y + 1.402 * v, y - .344 * u - .714 * v, y + 1.772 * u))


def write_portrait(path, data):
    """32 palette entries then 64x64 pixels, one byte each."""
    pal = b''.join(yuv_to_rgb(c) for c in struct.unpack_from('<32H', data))
    pixels = bytearray(4096)
    pixels[0::2], pixels[1::2] = data[65::2], data[64::2]    # left pixel is the high byte
    rows = b''.join(b'\0' + pixels[y * 64:y * 64 + 64] for y in range(64))
    def chunk(tag, body):
        return struct.pack('>I', len(body)) + tag + body + struct.pack('>I', zlib.crc32(tag + body))
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 64, 64, 8, 3, 0, 0, 0))
                + chunk(b'PLTE', pal) + chunk(b'IDAT', zlib.compress(rows)) + chunk(b'IEND', b''))


def read_events(iso):
    """-> list of (event, base offset, [(index, kind, position, offset, size)])"""
    events = []
    iso.seek(EVENT_TABLE)
    for ev, lba in enumerate(struct.unpack('<%dI' % NUM_EVENTS, iso.read(4 * NUM_EVENTS))):
        base = (lba - TRACK2_LBA) * SECTOR
        iso.seek(base)
        head = iso.read(2 * SECTOR)
        if len(head) < 2 * SECTOR:
            raise SystemExit('Event %d is outside the image: is this the 2048-byte track 2 ISO?' % ev)
        count, header_size, _, total, _ = struct.unpack_from('<5I', head)
        if header_size != 2 * SECTOR or 32 + 8 * count > 0xFC0:
            raise SystemExit('Event %d header not recognised: is this the 2048-byte track 2 ISO?' % ev)
        records, off = [], base + header_size
        for i in range(count):
            kind, pos, size = struct.unpack_from('<HHI', head, 32 + 8 * i)
            records.append((i, kind, pos, off, size))
            off += size
        if off - base - header_size != total:
            raise SystemExit('Event %d: record sizes do not add up' % ev)
        events.append((ev, base, records))
    return events


def stamp(s):
    p = s.strip().replace(',', '.').split(':')
    return sum(float(x) * 60 ** i for i, x in enumerate(reversed(p)))


def read_cues(path):
    """.srt, or a .docx holding 'mm:ss --> mm:ss' lines each followed by text"""
    if path.lower().endswith('.docx'):
        xml = zipfile.ZipFile(path).read('word/document.xml').decode('utf-8')
        text = '\n'.join(html.unescape(re.sub('<[^>]*>', '', p)) for p in xml.split('</w:p>'))
    else:
        with open(path, encoding='utf-8-sig') as f:
            text = f.read()
    cues, cur = [], None
    for line in text.splitlines():
        line = line.strip()
        if '-->' in line:
            a, b = line.split('-->')
            cur = [stamp(a), stamp(b), '']
            cues.append(cur)
        elif cur and line and not line.isdigit():
            cur[2] = (cur[2] + ' ' + line).strip()
    return cues


def assign(cues, clips):
    """Give each cue to the voice clip it overlaps most. -> (texts per clip, unplaced cues)"""
    starts, texts, lost = [c[0] for c in clips], [[] for _ in clips], 0
    for a, b, text in cues:
        a += SRT_OFFSET; b += SRT_OFFSET
        best, best_i = 0, None
        i = max(0, bisect.bisect_right(starts, a) - 1)
        while i < len(clips) and clips[i][0] < b:
            overlap = min(b, clips[i][1]) - max(a, clips[i][0])
            if overlap > best:
                best, best_i = overlap, i
            i += 1
        if best_i is None:
            lost += 1
        else:
            texts[best_i].append(text)
    return texts, lost


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('iso'); ap.add_argument('out')
    ap.add_argument('--event', type=int, help='only this event (0-176)')
    ap.add_argument('--no-audio', action='store_true')
    ap.add_argument('--cues', help='Japanese cues (voice.srt)')
    ap.add_argument('--english', help='English cues in the same order as --cues (eng.docx)')
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, 'portraits'), exist_ok=True)
    with open(a.iso, 'rb') as iso:
        md5 = hashlib.md5()
        for block in iter(lambda: iso.read(1 << 20), b''):
            md5.update(block)
        if md5.hexdigest() != MD5:
            print('note: not the untouched TurboRip image (md5 %s), continuing' % md5.hexdigest())
        events = read_events(iso)
        origin = events[0][2][0][3]
        rows, clips, clip_rows, portraits = [], [], [], {}
        for ev, base, records in events:
            if a.event is not None and ev != a.event:
                continue
            voice, face, where = 0, '', ''
            for i, kind, pos, off, size in records:
                name = ''
                iso.seek(off); data = iso.read(size)
                if kind == PORTRAIT:
                    if data not in portraits:
                        portraits[data] = 'face%03d.png' % len(portraits)
                        write_portrait(os.path.join(a.out, 'portraits', portraits[data]), data)
                    name = face = portraits[data]; where = POSITION[pos & 3]
                else:
                    if kind == VOICE:
                        name = 'event%03d_voice%03d.wav' % (ev, voice)
                        t = (off - origin) * 2 / RATE
                        clips.append((t, t + size * 2 / RATE))
                        clip_rows.append([ev, voice, face, where, '%.2f' % (size * 2 / RATE)])
                        voice += 1
                    else:
                        name = 'event%03d_bgm%d.wav' % (ev, i)
                    if not a.no_audio:
                        os.makedirs(os.path.join(a.out, 'audio'), exist_ok=True)
                        write_wav(os.path.join(a.out, 'audio', name), data)
                rows.append([ev, i, KIND.get(kind, kind), POSITION[pos & 3] if kind == PORTRAIT else '',
                             '0x%X' % off, size, name])
    def save(name, head, body):
        with open(os.path.join(a.out, name), 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.writer(f); w.writerow(head); w.writerows(body)
    save('events.csv', ['event', 'record', 'kind', 'position', 'iso_offset', 'bytes', 'file'], rows)
    print('%d records, %d voice clips, %d different portraits' % (len(rows), len(clips), len(portraits)))
    if a.cues:
        if a.event is not None:
            raise SystemExit('--cues needs all events, leave out --event')
        jp = read_cues(a.cues)
        en = read_cues(a.english) if a.english else []
        jt, lost = assign(jp, clips)
        # English cues are whole-second copies of the first Japanese ones: pair by order, not by time.
        for k, (e, j) in enumerate(zip(en, jp)):
            if abs(e[0] - int(j[0])) > 1:
                print('warning: English cue %d does not line up with the Japanese, stopping there' % (k + 1))
                en = en[:k]
                break
        et, _ = assign([[j[0], j[1], e[2]] for e, j in zip(en, jp)], clips)
        save('subtitles.csv', ['event', 'voice', 'portrait', 'position', 'seconds', 'japanese', 'english'],
             [r + [' / '.join(x), ' / '.join(y)] for r, x, y in zip(clip_rows, jt, et)])
        print('%d Japanese cues, %d outside any clip; %d clips have Japanese, %d have English'
              % (len(jp), lost, sum(map(bool, jt)), sum(map(bool, et))))


if __name__ == '__main__':
    main()
