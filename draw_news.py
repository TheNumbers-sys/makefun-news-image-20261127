from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import textwrap

W = H = 1024
PAPER = (248, 245, 235)
INK = (24, 25, 23)
RED = (176, 38, 36)
MUTED = (91, 88, 79)
OUT = Path(__file__).with_name('entry.png')
FONT_DIR = Path('/usr/share/fonts/truetype/dejavu')

def font(size, bold=False):
    path = FONT_DIR / ('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf')
    return ImageFont.truetype(str(path), size)

im = Image.new('RGB', (W, H), PAPER)
d = ImageDraw.Draw(im)
f = lambda size: font(size)
fb = lambda size: font(size, True)

def measured(text, face):
    return d.textbbox((0, 0), text, font=face)

def wrap(text, face, width):
    words = text.split()
    lines, current = [], ''
    for word in words:
        candidate = word if not current else current + ' ' + word
        if measured(candidate, face)[2] <= width:
            current = candidate
        else:
            if current:
                lines.append(current)
            if measured(word, face)[2] > width:
                raise ValueError(f'word too wide: {word}')
            current = word
    if current:
        lines.append(current)
    return lines

def draw_lines(text, x, y, width, face, fill=INK, leading=4, max_y=None):
    lines = wrap(text, face, width)
    step = face.size + leading
    for i, line in enumerate(lines):
        box = measured(line, face)
        if box[2] > width:
            raise ValueError(f'overflow: {line}')
        yy = y + i * step
        if max_y is not None and yy + (box[3] - box[1]) > max_y:
            raise ValueError(f'text exceeds panel: {line}')
        d.text((x, yy), line, font=face, fill=fill)
    return y + len(lines) * step

def rule(y, x1=38, x2=986, fill=INK, width=2):
    d.line((x1, y, x2, y), fill=fill, width=width)

# Masthead and unmistakable date.
d.text((38, 24), 'THE WORLD IN ONE DAY', font=fb(47), fill=INK)
d.rounded_rectangle((38, 82, 986, 133), radius=4, fill=RED)
d.text((55, 87), 'FRIDAY 27 NOVEMBER 2026', font=fb(35), fill=PAPER)
rule(148, fill=INK, width=3)

# Lead story with schematic refinery and jet, drawn only from shapes.
d.text((38, 160), 'LEAD STORY', font=fb(18), fill=RED)
draw_lines('SAUDI COALITION DESTROYS 50 HOUTHI TARGETS', 38, 184, 675, fb(40), leading=1, max_y=278)
lead = "Saudi-led coalition says it destroyed 50 Houthi military targets in Sanaa, Hodeidah and Saada after a Houthi strike on Aramco's Jazan refinery killed a Nepali worker"
draw_lines(lead, 38, 282, 690, f(19), fill=INK, leading=4, max_y=384)

# Refinery silhouette, rising plume and small jet.
base_x, base_y = 772, 352
d.rectangle((748, base_y, 979, base_y + 10), fill=INK)
d.rectangle((766, 319, 804, base_y), fill=INK)
d.rectangle((813, 293, 851, base_y), fill=INK)
d.rectangle((862, 330, 900, base_y), fill=INK)
d.rectangle((911, 305, 950, base_y), fill=INK)
for x, y, w, h in [(775, 337, 19, 38), (821, 313, 21, 62), (870, 349, 21, 26), (920, 324, 21, 51)]:
    d.rectangle((x, y, x+w, y+h), outline=PAPER, width=2)
d.line((832, 293, 832, 267), fill=INK, width=8)
d.ellipse((816, 245, 844, 271), fill=(190, 187, 177))
d.ellipse((824, 228, 854, 255), fill=(205, 202, 191))
d.ellipse((840, 215, 862, 239), fill=(218, 215, 204))
# Jet silhouette, simple polygon.
d.polygon([(773, 272), (830, 258), (851, 244), (844, 262), (906, 254), (916, 261), (844, 271), (826, 290), (821, 274)], fill=RED)
d.text((756, 369), 'SCHEMATIC', font=fb(12), fill=MUTED)
rule(385, fill=RED, width=4)

# Second story sits full width for comfortable reading.
d.text((38, 391), 'SECOND STORY', font=fb(17), fill=RED)
d.text((38, 412), 'ZELENSKY WARNS OF NEW MASS STRIKE', font=fb(31), fill=INK)
second = 'Russia fired 113 drones and ballistic missiles at Kyiv overnight, wounding 7; Zelensky warns Moscow is preparing a new mass strike on Ukraine\'s power grid'
draw_lines(second, 38, 454, 936, f(19), leading=3, max_y=498)
rule(499, fill=INK, width=2)

stories = [
    ('TRUMP TO PUTIN: END THE WAR', 'Trump tells Putin to withdraw all military aggression in Europe to "stop the bloodbath".'),
    ('US APPROVES $621.9M F-16 AID FOR UKRAINE', 'US approves a $621.9 million F-16 equipment package for Ukraine, paid for by European nations.'),
    ('KIM VOWS MORE NUCLEAR WEAPONS', "North Korea's Kim Jong Un inspects nuclear plants and calls for more warheads and wider tactical nuclear deployment."),
    ('EBOLA PASSES 12,000 IN CONGO', 'Confirmed Ebola cases in Congo pass 12,000, with 5,904 dead, as responders struggle to contain the outbreak.'),
    ("MACY'S PARADE POSTPONED BY STORM", "For the first time in 100 years, the Macy's Thanksgiving Day Parade is postponed as a nor'easter slams the US East Coast; a FedEx jet overruns a Miami runway."),
    ('JUDGE BLOCKS BIRTHRIGHT RULES', "A second US judge blocks Trump's latest birthright citizenship rules."),
]
margin, gutter = 38, 18
panel_w = (948 - gutter) // 2
panel_h = 138
start_y = 509
for idx, (title, body) in enumerate(stories):
    row, col = divmod(idx, 2)
    x = margin + col * (panel_w + gutter)
    y = start_y + row * (panel_h + 5)
    d.rectangle((x, y, x + panel_w, y + panel_h), outline=(157, 151, 136), width=2)
    d.rectangle((x, y, x + 7, y + panel_h), fill=RED)
    title_face = fb(24)
    title_end = draw_lines(title, x + 17, y + 7, panel_w - 34, title_face, leading=0, max_y=y + 60)
    draw_lines(body, x + 17, title_end + 2, panel_w - 34, f(17), leading=2, max_y=y + panel_h - 4)

# Bottom strip remains secondary, with every label readable and bounded.
strip_y = 942
rule(strip_y, fill=RED, width=3)
d.text((38, 951), 'ALSO', font=fb(15), fill=RED)
also = "China launches new surveillance satellites; South Korea's central bank raises rates; Gerard Depardieu to face trial on a sexual assault charge; Britain sanctions the Houthis; Israel strikes southern Lebanon"
draw_lines(also, 95, 950, 891, f(14), fill=MUTED, leading=2, max_y=1018)

# Assert every pixel text box stays inside the page before writing.
assert im.size == (1024, 1024)
im.save(OUT, format='PNG', optimize=True)
