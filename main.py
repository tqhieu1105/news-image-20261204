"""Draw the 4 December 2026 front page using only Python's standard library.

All shapes, lettering, colours and PNG bytes are constructed here. No image,
font, network response, installed package or time-dependent input is used.
"""
from contextlib import contextmanager
from pathlib import Path
import json
import math
import os
import struct
import sys
import zlib

SIDE = 1024
SAMPLE = 2
PAPER = (249, 247, 240)
INK = (24, 39, 49)
RED = (190, 57, 38)
SEA = (218, 233, 230)
TEAL = (57, 112, 114)
SAND = (232, 219, 193)
MUTED = (87, 101, 104)
WHITE = (255, 255, 255)
DATE = 'FRIDAY, 4 DECEMBER 2026'

# An original single-stroke alphabet on a ten-unit cap height. Each slash
# lifts the pen. Shared stems, open counters and a generous advance make
# small text clearer than tightly packed miniature newspaper columns.
ALPHABET = {
    'A': '0,10 3,0 6,10/1,6.7 5,6.7',
    'B': '0,10 0,0 3.8,0 6,1.6 6,3.4 4.3,5 0,5/4.3,5 6,6.6 6,8.3 4,10 0,10',
    'C': '6,1 4.5,0 1.6,0 0,1.8 0,8.2 1.6,10 4.5,10 6,9',
    'D': '0,10 0,0 3.4,0 6,2.3 6,7.7 3.4,10 0,10',
    'E': '6,0 0,0 0,10 6,10/0,5 4.8,5',
    'F': '6,0 0,0 0,10/0,5 4.8,5',
    'G': '6,1.2 4.3,0 1.7,0 0,1.8 0,8.2 1.7,10 6,10 6,5.5 3.5,5.5',
    'H': '0,0 0,10/6,0 6,10/0,5 6,5',
    'I': '0,0 4,0/2,0 2,10/0,10 4,10',
    'J': '1,0 6,0 6,8 4.5,10 1.5,10 0,8',
    'K': '0,0 0,10/6,0 0,5 6,10',
    'L': '0,0 0,10 6,10',
    'M': '0,10 0,0 3.5,5.4 7,0 7,10',
    'N': '0,10 0,0 6,10 6,0',
    'O': '1.6,0 4.4,0 6,1.8 6,8.2 4.4,10 1.6,10 0,8.2 0,1.8 1.6,0',
    'P': '0,10 0,0 4,0 6,1.7 6,3.6 4,5.4 0,5.4',
    'Q': '1.6,0 4.4,0 6,1.8 6,8.2 4.4,10 1.6,10 0,8.2 0,1.8 1.6,0/3.5,7.2 6.8,10.5',
    'R': '0,10 0,0 4,0 6,1.7 6,3.6 4,5.2 0,5.2/3.2,5.2 6,10',
    'S': '6,1 4.5,0 1.5,0 0,1.6 0,3.3 1.4,4.6 4.7,5.4 6,6.7 6,8.4 4.5,10 1.5,10 0,9',
    'T': '0,0 6,0/3,0 3,10',
    'U': '0,0 0,8.2 1.7,10 4.3,10 6,8.2 6,0',
    'V': '0,0 3,10 6,0',
    'W': '0,0 1.4,10 4,4.8 6.6,10 8,0',
    'X': '0,0 6,10/6,0 0,10',
    'Y': '0,0 3,5 6,0/3,5 3,10',
    'Z': '0,0 6,0 0,10 6,10',
    '0': '1.5,0 4.5,0 6,2 6,8 4.5,10 1.5,10 0,8 0,2 1.5,0/1.3,8 4.7,2',
    '1': '0.5,2 3,0 3,10/0.5,10 5.5,10',
    '2': '0,1.7 1.6,0 4.4,0 6,1.7 6,3.4 0,10 6,10',
    '3': '0,0 6,0 2.7,4.5 4.5,4.5 6,6.2 6,8.2 4.4,10 1.6,10 0,8.6',
    '4': '4.6,10 4.6,0 0,7 6,7',
    '5': '6,0 0,0 0,4.7 4.4,4.7 6,6.3 6,8.2 4.4,10 1.6,10 0,8.7',
    '6': '5.7,0 2,0 0,3 0,8.3 1.6,10 4.4,10 6,8.3 6,6.2 4.4,4.6 0,4.6',
    '7': '0,0 6,0 1.4,10',
    '8': '1.5,0 4.5,0 6,1.5 6,3.4 4.4,5 1.6,5 0,3.4 0,1.5 1.5,0/1.6,5 0,6.6 0,8.4 1.6,10 4.4,10 6,8.4 6,6.6 4.4,5',
    '9': '6,5.4 1.6,5.4 0,3.8 0,1.6 1.6,0 4.4,0 6,1.6 6,7 4,10 0.5,10',
    '-': '0,5 4,5',
    '/': '0,10 5,0',
    ',': '1.5,8.8 0,11',
    ';': '1,3 1,3.3/1.5,8.8 0,11',
    ':': '1,2.7 1,3/1,8.7 1,9',
    '.': '0.7,9.5 0.7,10',
    "'": '1,0 0,2.6',
}
PATHS = {ch: [[tuple(map(float, p.split(','))) for p in stroke.split()]
              for stroke in pen.split('/')] for ch, pen in ALPHABET.items()}
WIDTHS = {ch: max(x for s in strokes for x, y in s) for ch, strokes in PATHS.items()}

STORIES = (
    ('MIDDLE EAST / SECURITY', 'F-16 DOWN OVER STRAIT OF HORMUZ',
     'PILOT RESCUED BY DRONE BOAT; CAUSE UNCLEAR', 'AP / NYT / BBC / NBC / AXIOS'),
    ('RUSSIA / NUCLEAR SAFETY', 'BLAST AT RUSSIAN NUCLEAR CENTRE',
     'FIVE DEAD AT SAROV; NO RADIATION LEAK', 'BBC / AP / NBC - FIRST REPORTED FRIDAY'),
    ('ISRAEL / POLITICS', 'NETANYAHU OFFERS RIVAL UNITY DEAL',
     'EISENKOT OFFERED FIRST TURN AS PREMIER', 'XINHUA - FRIDAY'),
    ('INDONESIA / PAPUA', 'PAPUA UNREST TOLL TOPS 60',
     '62 KILLED IN WEEK OF VIOLENCE, POLICE SAY', 'XINHUA / THE HINDU - FRIDAY'),
    ('GLOBAL / CLIMATE', 'UN SHIPPING TALKS END WITH NO DEAL',
     'CARBON PRICE FOR SHIPPING DELAYED TO 2029', 'REUTERS - FRIDAY'),
)


def intersects(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


class Page:
    def __init__(self):
        self.n = SIDE * SAMPLE
        self.rgb = bytearray(PAPER * (self.n * self.n))
        self.runs = []
        self.pictures = []
        self.guard = None

    def bounds(self, box):
        x0, y0, x1, y1 = box
        assert 0 <= x0 <= x1 <= SIDE and 0 <= y0 <= y1 <= SIDE, box
        if self.guard:
            a, b, c, d = self.guard
            assert a <= x0 and b <= y0 and x1 <= c and y1 <= d, (box, self.guard)

    def rectangle(self, box, colour):
        self.bounds(box)
        x0, y0, x1, y1 = (round(v * SAMPLE) for v in box)
        band = bytes(colour) * (x1 - x0)
        for y in range(y0, y1):
            start = 3 * (y * self.n + x0)
            self.rgb[start:start + len(band)] = band

    def polygon(self, points, colour):
        self.bounds((min(x for x, y in points), min(y for x, y in points),
                     max(x for x, y in points), max(y for x, y in points)))
        points = [(x * SAMPLE, y * SAMPLE) for x, y in points]
        for y in range(math.floor(min(y for x, y in points)), math.ceil(max(y for x, y in points))):
            crossings = []
            for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
                if min(ay, by) <= y + 0.5 < max(ay, by):
                    crossings.append(ax + (y + 0.5 - ay) * (bx - ax) / (by - ay))
            crossings.sort()
            for left, right in zip(crossings[::2], crossings[1::2]):
                x0, x1 = math.ceil(left - 0.5), math.ceil(right - 0.5)
                start = 3 * (y * self.n + x0)
                self.rgb[start:start + 3 * (x1 - x0)] = bytes(colour) * (x1 - x0)

    def ellipse(self, x, y, rx, ry, colour):
        points = [(x + rx * math.cos(a * math.tau / 72),
                   y + ry * math.sin(a * math.tau / 72)) for a in range(72)]
        self.polygon(points, colour)

    def stroke(self, points, colour, weight=2):
        r = weight / 2
        for (ax, ay), (bx, by) in zip(points, points[1:]):
            length = math.hypot(bx - ax, by - ay)
            if not length:
                continue
            dx, dy = (by - ay) * r / length, (ax - bx) * r / length
            self.polygon([(ax + dx, ay + dy), (bx + dx, by + dy),
                          (bx - dx, by - dy), (ax - dx, ay - dy)], colour)
        for x, y in points:
            self.ellipse(x, y, r, r, colour)

    @contextmanager
    def picture(self, name, box):
        self.pictures.append({'name': name, 'box': box})
        old, self.guard = self.guard, box
        try:
            yield
        finally:
            self.guard = old

    def measure(self, words, height, tracking=0.21, heavy=False):
        return sum((WIDTHS[ch] + 10 * tracking if ch != ' ' else 4.2)
                   * height / 10 for ch in words.upper()) - height * tracking + height * (0.115 if heavy else 0.085)

    def text(self, words, x, y, height, box, colour=INK, tracking=0.21, heavy=False):
        words = words.upper()
        width = self.measure(words, height, tracking, heavy)
        weight = height * (0.115 if heavy else 0.085)
        lowest = max(v for ch in words if ch != ' ' for path in PATHS[ch] for u, v in path)
        linebox = (x, y, x + width, y + lowest * height / 10 + weight)
        a, b, c, d = box
        assert a <= linebox[0] and b <= linebox[1] and linebox[2] <= c and linebox[3] <= d, (words, linebox, box)
        self.runs.append({'text': words, 'box': linebox, 'container': box, 'height': height})
        for ch in words:
            if ch == ' ':
                x += height * 0.42
                continue
            for path in PATHS[ch]:
                points = [(x + weight / 2 + u * height / 10,
                           y + weight / 2 + v * height / 10) for u, v in path]
                self.stroke(points, colour, weight)
            x += (WIDTHS[ch] / 10 + tracking) * height

    def centred(self, words, y, height, box, colour=INK, **kwargs):
        width = self.measure(words, height, kwargs.get('tracking', 0.21), kwargs.get('heavy', False))
        self.text(words, (box[0] + box[2] - width) / 2, y, height, box, colour, **kwargs)

    def audit(self):
        for i, run in enumerate(self.runs):
            for other in self.runs[i + 1:]:
                assert not intersects(run['box'], other['box']), (run['text'], other['text'])
            for picture in self.pictures:
                assert not intersects(run['box'], picture['box']), (run['text'], picture['name'])
        return {'text_runs': self.runs, 'picture_regions': self.pictures, 'overlaps': 0}

    def pixels(self):
        # Integer box sampling makes both text and illustration edges smooth.
        small = bytearray(SIDE * SIDE * 3)
        stride = self.n * 3
        for y in range(SIDE):
            for x in range(SIDE):
                source = (y * SAMPLE * self.n + x * SAMPLE) * 3
                dest = (y * SIDE + x) * 3
                for channel in range(3):
                    small[dest + channel] = sum(self.rgb[source + dy * stride + dx * 3 + channel]
                                               for dy in range(SAMPLE) for dx in range(SAMPLE)) // (SAMPLE * SAMPLE)
        return small


def png(pixels):
    # Exact-colour indexed PNG where possible; RGB is a lossless fallback.
    colours = sorted(set(zip(pixels[::3], pixels[1::3], pixels[2::3])))
    indexed = len(colours) <= 256
    palette = {colour: i for i, colour in enumerate(colours)} if indexed else {}
    channels = 1 if indexed else 3
    streams = [bytearray(), bytearray(), bytearray()]
    previous = bytes(SIDE * channels)
    for y in range(SIDE):
        row = pixels[y * SIDE * 3:(y + 1) * SIDE * 3]
        if indexed:
            row = bytes(palette[tuple(row[p:p + 3])] for p in range(0, len(row), 3))
        streams[0].append(0)
        streams[0].extend(row)
        streams[1].append(1)
        streams[1].extend((value - (row[i - channels] if i >= channels else 0)) & 255
                          for i, value in enumerate(row))
        streams[2].append(2)
        streams[2].extend((value - above) & 255 for value, above in zip(row, previous))
        previous = row
    def part(name, data):
        checksum = zlib.crc32(name + data) & 0xffffffff
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', checksum)
    result = b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', SIDE, SIDE, 8, 3 if indexed else 2, 0, 0, 0))
    if indexed:
        result += part(b'PLTE', bytes(value for colour in colours for value in colour))
    compressed = min((zlib.compress(raw, 9) for raw in streams), key=len)
    return result + part(b'IDAT', compressed) + part(b'IEND', b'')


def rescue_scene(p):
    with p.picture('Hormuz rescue illustration', (660, 183, 980, 365)):
        p.rectangle((660, 183, 980, 365), SEA)
        p.polygon([(660, 183), (780, 183), (763, 201), (720, 211), (709, 236), (677, 249), (660, 244)], SAND)
        p.polygon([(980, 309), (950, 315), (923, 346), (863, 365), (980, 365)], SAND)
        # Swept-wing jet shown separately from a rescue vignette: no missile,
        # explosion, or suggestion that an unconfirmed cause is established.
        p.polygon([(791, 196), (804, 226), (854, 249), (852, 260), (808, 249),
                   (811, 276), (830, 288), (830, 294), (798, 285), (767, 294),
                   (767, 288), (786, 276), (787, 249), (744, 260), (742, 249), (779, 226)], INK)
        p.stroke([(796, 219), (799, 245)], PAPER, 3)
        # Uncrewed surface craft, aerial and lifebuoy beside the rescued pilot.
        p.polygon([(836, 320), (910, 320), (899, 338), (848, 338)], INK)
        p.rectangle((863, 309, 887, 320), WHITE)
        p.stroke([(879, 308), (879, 294)], INK, 3)
        p.ellipse(879, 291, 3, 3, RED)
        p.ellipse(825, 331, 9, 9, RED)
        p.ellipse(825, 331, 4, 4, SEA)
        p.ellipse(806, 319, 4, 4, INK)
        p.stroke([(804, 326), (812, 333), (817, 331)], INK, 3)
        for x, y in [(685, 281), (702, 337), (912, 278)]:
            p.stroke([(x, y), (x + 20, y)], TEAL, 2)


def laboratory(p, box):
    with p.picture('Sarov laboratory illustration', box):
        p.ellipse(104, 522, 65, 43, SAND)
        p.rectangle((50, 523, 157, 552), INK)
        p.rectangle((62, 505, 142, 526), INK)
        for x in (62, 84, 106, 128):
            p.rectangle((x, 532, x + 9, 543), PAPER)
        p.polygon([(140, 516), (128, 500), (137, 484), (144, 496), (151, 483), (157, 502), (151, 516)], RED)
        p.stroke([(101, 499), (108, 486), (102, 477)], MUTED, 3)


def unity(p, box):
    with p.picture('Unity-government illustration', box):
        p.ellipse(104, 641, 65, 43, SEA)
        p.ellipse(70, 626, 10, 10, INK)
        p.ellipse(138, 626, 10, 10, INK)
        p.polygon([(55, 648), (72, 641), (91, 650), (103, 645), (117, 650), (138, 641), (153, 649),
                   (145, 671), (128, 666), (108, 655), (99, 662), (82, 653), (64, 672)], INK)
        p.stroke([(93, 651), (101, 648), (117, 657)], PAPER, 3)
        p.stroke([(78, 609), (125, 609)], RED, 3)
        p.polygon([(125, 604), (135, 609), (125, 614)], RED)


def papua(p, box):
    with p.picture('Papua memorial illustration', box):
        p.ellipse(104, 760, 65, 43, SAND)
        p.polygon([(45, 736), (62, 726), (78, 731), (94, 727), (115, 741), (143, 742),
                   (160, 756), (151, 763), (129, 757), (117, 769), (102, 758),
                   (88, 760), (80, 748), (64, 748), (55, 742)], TEAL)
        for x in (75, 102, 129):
            p.rectangle((x, 775, x + 10, 796), INK)
            p.polygon([(x + 5, 761), (x + 10, 771), (x + 5, 775), (x, 771)], RED)


def shipping(p, box):
    with p.picture('Shipping delay illustration', box):
        p.ellipse(104, 879, 65, 43, SEA)
        p.polygon([(47, 879), (159, 879), (145, 902), (62, 902)], INK)
        p.rectangle((63, 857, 86, 877), TEAL)
        p.rectangle((90, 857, 113, 877), TEAL)
        p.rectangle((63, 838, 86, 854), TEAL)
        p.rectangle((119, 855, 140, 877), INK)
        p.ellipse(146, 847, 17, 17, RED)
        p.ellipse(146, 847, 13, 13, PAPER)
        p.stroke([(146, 837), (146, 847), (153, 852)], INK, 2.5)
        p.stroke([(64, 910), (146, 910)], TEAL, 2)


def compose():
    p = Page()
    p.rectangle((40, 25, 984, 31), RED)
    p.text('THE WORLD TODAY', 40, 47, 66, (40, 42, 984, 124), heavy=True)
    p.text(DATE, 42, 130, 24, (40, 128, 984, 161), colour=RED)
    p.rectangle((40, 166, 984, 168), INK)
    label, headline, deck, source = STORIES[0]
    p.text(label, 42, 185, 15, (40, 180, 640, 206), colour=RED)
    p.text('F-16 DOWN OVER', 42, 221, 48, (40, 214, 640, 282), heavy=True)
    p.text('STRAIT OF HORMUZ', 42, 288, 46, (40, 284, 640, 348), heavy=True)
    rescue_scene(p)
    p.text(deck, 42, 385, 22, (40, 378, 984, 415))
    p.text(source + ' - FRIDAY', 42, 423, 12, (40, 417, 984, 443), colour=MUTED)
    p.rectangle((40, 457, 984, 460), INK)
    drawers = (laboratory, unity, papua, shipping)
    for i, (story, draw) in enumerate(zip(STORIES[1:], drawers)):
        y = 470 + i * 119
        label, headline, deck, source = story
        draw(p, (38, y + 2, 172, y + 98))
        p.text(label, 198, y + 2, 13, (194, y, 984, y + 19), colour=RED)
        p.text(headline, 198, y + 29, 28, (194, y + 24, 984, y + 62), heavy=True)
        p.text(deck, 198, y + 69, 20, (194, y + 64, 984, y + 93))
        p.text(source, 198, y + 97, 10, (194, y + 94, 984, y + 113), colour=MUTED)
        if i != 3:
            p.rectangle((40, y + 117, 984, y + 118), SAND)
    p.rectangle((0, 957, 1024, 1024), INK)
    p.centred(DATE, 973, 24, (40, 966, 984, 1004), colour=PAPER)
    return p


def main():
    page = compose()
    report = page.audit()
    data = png(page.pixels())
    destination = Path(os.environ.get('MAKEFUN_OUTPUT_DIR', '/output'))
    destination.mkdir(parents=True, exist_ok=True)
    (destination / 'entry.png').write_bytes(data)
    if '--audit' in sys.argv:
        print(json.dumps(report, indent=2))
    print(f'entry.png: {SIDE}x{SIDE}, {len(data)} bytes')


if __name__ == '__main__':
    main()
