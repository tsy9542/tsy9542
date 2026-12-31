"""A woodcock family crossing a year of GitHub contributions.

Run: python3 scripts/crossing.py calendar.json dist/
The input is GitHub's contributionCalendar object. All images are self-contained.
There are no external assets, network requests or scripts in the SVGs.
"""

import json
import math
import re
import sys
from html import escape
from pathlib import Path

# One illustration occupies a quarter of the strip. Keep the full design
# coordinates so the type and thin strokes also scale well on HiDPI screens.
WIDTH, HEIGHT = 4320, 348
SCALE = 4
SECONDS = 16
# Two short walks per apple cycle, with a rocking pause after each one.
BEAT = SECONDS / 2
WALK_TIME = 5.5
RAMP = 0.5
STEPS = (5, 8, 9)
CROSSING_SECONDS = SECONDS * 6
SPEED = WIDTH / CROSSING_SECONDS
INK = "#000"
PAPER = "#fff"
POSE = []
MOTION = []
TAU = math.tau


def n(x):
    return f"{x:.3f}".rstrip("0").rstrip(".") if abs(x) > 0.0005 else "0"


def group(content, cls="", attrs=""):
    cls = f' class="{cls}"' if cls else ""
    return f"<g{cls} {attrs}>{content}</g>"


def put(content, x=0, y=0, scale=1, angle=0):
    return group(
        content, attrs=f'transform="translate({n(x)} {n(y)}) rotate({n(angle)}) scale({n(scale)})"'
    )


def rect(x, y, w, h, color, r=0):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{r}" fill="{color}"/>'


def anim(name, frames, duration=SECONDS, prop="transform", pivot=None, delay=0):
    """Set the initial pose as a fallback in nonanimating renderers."""
    origin = f"transform-origin:{pivot[0]}px {pivot[1]}px;" if pivot else ""
    POSE.append(f".{name}{{{origin}{prop}:{frames[0][1]}}}")
    MOTION.append(f".{name}{{animation:{name} {n(duration)}s linear {n(delay)}s infinite both}}")
    keys = "".join(f"{n(100 * t)}%{{{prop}:{v}}}" for t, v in frames)
    MOTION.append(f"@keyframes {name}{{{keys}}}")


def move(x, y=0, angle=0):
    return f"translate({n(x)}px,{n(y)}px) rotate({n(angle)}deg)"


def line(text, x, y, w=8, h=13, ink=INK, stroke=0.55):
    """Each row has a fixed advance, even when the browser substitutes a font."""
    attrs = f'stroke="{ink}" stroke-width="{n(stroke)}"' if ink in (INK, PAPER) else ""
    return (
        f'<text x="{n(x)}" y="{n(y + h * 0.89)}" font-size="{n(h * 1.14)}" fill="{ink}" '
        f'textLength="{n(len(text) * w)}" lengthAdjust="spacingAndGlyphs" {attrs}>'
        f"{escape(text, quote=False)}</text>"
    )


def art(rows, left, top, w=8, h=13, ink=INK, paper=PAPER, stroke=0.55):
    """Set the type on a paper backing, leaving space around the silhouette."""
    backing, lines = "", ""
    for row, chars in enumerate(rows):
        col = len(chars) - len(chars.lstrip())
        word = chars.strip()
        if not word:
            continue
        x, y = left + col * w, top + row * h
        if paper:
            backing += rect(x - 0.7, y - 0.7, w * len(word) + 1.4, h + 1.4, paper)
        lines += line(word, x, y, w, h, ink, stroke)
    return backing, lines


BIG_HEAD = [
    "                        .:+%@@@%+:.",
    "                      .+M@  M@  #@@%,",
    "                     .M@@@%  M@  %@@@*",
    "                     *@@@@    #M@@@@@M",
    "                     M@@@@%+:#%M@@@@@M",
    "                     #@@@#%+::+#%@@@@%",
    "                     .%@@@M%///#@@@@%",
]
BIG_BODY = [
    "                 .:=+%M@@@@@@@@@%+.",
    "             .+%M@@@@@@@@@@@@@@@@@M:",
    "           .%@@@M%#MMMMM###%@@@@@@@@*",
    " .__     .+M@@@% v %###% v %  M@@@@@M",
    "  \\@%*+*M@@@M%##MM######MM%  M@@@@@@@",
    "  .%@@M@@@M%*=+########+=*  #@@@@@@@M",
    "   '+=#M@@@@@#*:.      .-*%M@@@@@@@@*",
    "        '+%MMM@@@@@@@@@@@@@@@@@@@M+",
    "           '=%@@@@@@@@@@@@@@@@@@%:'",
    "                '*%MMMMMMMM%*'",
]
SMALL_HEAD = [
    "      .%>^\\^._",
    "     +M@@  %@@@*",
    "     %@@@M   #MM%",
    "     M@@@@#:+%M@@",
    "     +%@@@@%//@@+",
]
SMALL_BODY = [
    "    .+M@@@@@@@#.",
    "\\%+M@@@@@@@@@@@M.",
    " *@@# v ###  @@@M",
    ".+@@M%-. .-*@@@@%",
    "  '+M@@@@@@@@@M*",
    "     '*%@@@%*'",
]
APPLE = [
    "     \\  ,#@'",
    "      \\*~",
    "  .+##v##+.",
    " .#@@@@@@@#.",
    " %@@@@@@@@@%",
    " *@@@@@@@@@*",
    "  #@@@@@@@#",
    "   \"*' '*\"",
]


def drawing(rows, left, top, w=8, h=13, backing=True):
    # Bind dense runs of characters together with an undertone so the
    # feathers hold their shape even at a few device pixels per line.
    paper, letters = art(rows, left, top, w, h, paper=PAPER if backing else None, stroke=1.0)
    tone = ""
    for row, chars in enumerate(rows):
        for run in re.finditer(r"[@M]+|[#%]+", chars):
            shade = "#858585" if run[0][0] in "@M" else "#ccc"
            tone += rect(left + run.start() * w, top + row * h, len(run[0]) * w, h + 0.5, shade, 3)
    return paper + tone + letters


def neck(i):
    """Shift each row of down a fraction of the shoulder's travel. Paired
    scales weight the displacement while keeping the type upright and intact.
    """
    # fraction of shoulder travel, left edge, feathers
    if i == 0:
        top = -137
        rows = [(0.2, 0, "M@@@M%##%@@@@M"), (0.5, 20, "%M@M##M@@@@M"), (0.8, 52, "%M@@@@M%")]
    else:
        top = -72
        rows = [(0.3, -20, "%M@@%#M@@M"), (0.75, 5, "%M@@@M%")]
    collar = ""
    for j, (weight, left, text) in enumerate(rows):
        row = drawing([text], left, top + 13 * j, backing=False)
        row = group(row, attrs=f'transform="scale({1 / weight} 1)"')
        collar += group(group(row, f"neck{i}"), attrs=f'transform="scale({weight} 1)"')
    return collar


def bill(adult):
    # A fine bill that narrows toward the tip, built from three runs of type.
    width = 11.5 if adult else 9.6
    strokes = ("=====", "====", "===>") if adult else ("===", "==", "=>")
    x, result = -5, ""
    for run, height in zip(strokes, (21, 17, 13) if adult else (16, 14, 11)):
        bed = rect(x, -height * 0.38, width * len(run), height * 0.76, "#555", 3)
        result += bed + line(run, x, -height * 0.53, width, height, stroke=1.5)
        x += width * len(run) - 0.4
    return result


def plumage(i):
    adult = i == 0
    if adult:
        left, top = -22 * 8, -228
        body = drawing(BIG_BODY, left, top + 5 * 13)
        # Keep the backing inside the cheek, clear of the nape and throat.
        head = rect(-3, -216, 125, 78, PAPER, 30)
        head += drawing(BIG_HEAD, left, top, backing=False)
        head += put(bill(True), 118, -170, 1, 31)
        eye_x, eye_y, size = 47, -182, 1
    else:
        left, top = -9 * 8, -137
        body = drawing(SMALL_BODY, left, top + 3 * 13)
        feather = SMALL_HEAD if i == 1 else ["      .-\\/v:._", *SMALL_HEAD[1:]]
        head = rect(-26, -128, 80, 55, PAPER, 22)
        head += drawing(feather, left, top, backing=False)
        head += put(bill(False), 62, -95, 1, 21)
        eye_x, eye_y, size = 21, -103, 0.76
    times = [[0.12, 0.543, 0.591, 0.885], [0.225, 0.485, 0.726], [0.046, 0.335, 0.636, 0.947]][i]
    keys = [(0, "scaleY(1)")]
    for t in times:
        keys.extend(
            [
                (t - 0.003, "scaleY(1)"),
                (t, "scaleY(.08)"),
                (t + 0.004, "scaleY(.08)"),
                (t + 0.008, "scaleY(1)"),
            ]
        )
    name = "blink" + str(i)
    anim(name, keys + [(1, "scaleY(1)")])
    # A small, solid O sits high on the head, with a narrow feather margin.
    pupil = line("O", -7, -10, 14, 18, PAPER, stroke=17)
    pupil += line("O", -7, -10, 14, 18, stroke=13)
    head += put(group(pupil, name), eye_x, eye_y, size)
    return group(body, f"chest{i}") + neck(i) + group(head, f"face{i}")


def gait(seconds, i):
    """Return the distance in walking bouts and an independent rocking phase.
    The two chicks each wait a moment before following the bird ahead.
    """
    bout, local = divmod(seconds - 0.2 * i, BEAT)
    # Integrate a trapezoidal speed profile. The head eases to a full stop,
    # while the body keeps rocking twice over the same pair of planted feet.
    if local < RAMP:
        travel = local**2 / (2 * RAMP)
    elif local < WALK_TIME - RAMP:
        travel = local - RAMP / 2
    elif local < WALK_TIME:
        travel = WALK_TIME - RAMP - (WALK_TIME - local) ** 2 / (2 * RAMP)
    else:
        travel = WALK_TIME - RAMP
    if local < WALK_TIME:
        swings = STEPS[i] * local / WALK_TIME
    else:
        swings = 2 * (local - WALK_TIME) / (BEAT - WALK_TIME)
    return bout + travel / (WALK_TIME - RAMP), TAU * swings


def offset(seconds, bouts):
    # The outer layer advances at a constant rate so fading tracks stay put.
    # Cancel that advance while a bird is resting.
    return SPEED * (BEAT * bouts - seconds)


def locomotion(i):
    """Advance over fixed tiles. A planted foot moves back in local coordinates
    at the family's forward speed, keeping the toes still on the ground.
    Only the torso rocks with each step.
    """
    adult = i == 0
    baseline = [280, 263, 294][i]
    scale = [1, 1.08, 0.93][i]
    stride = SPEED * BEAT / (scale * STEPS[i])
    # Let the adult rock back without brushing the following chick's bill.
    origin = [780, 411, 165][i]
    pivot = (0, -100 if adult else -55)
    keys = {k: [] for k in ("bird", "chest", "neck", "footL", "footR", "shinL", "shinR")}
    prints = []
    previous = None
    frames = SECONDS * 20
    for sample in range(frames + 1):
        t = sample / frames
        seconds = t * SECONDS
        bouts, phase = gait(seconds, i)
        x = offset(seconds, bouts)
        # Stop halfway through double support so neither foot is in the air.
        progress = STEPS[i] * bouts + 0.025
        # Ease backwards as the foot plants, then swing through a little faster
        # as the other foot passes. The bill stays level throughout the stride.
        rock = -math.sin(phase - 0.22 * math.sin(phase))
        hop = 0
        if i:
            for when in [0.168, 0.629] if i == 1 else [0.106, 0.25, 0.282, 0.556, 0.842]:
                hop += (6 + 2 * i) * max(0, 1 - ((t - when) / 0.013) ** 2)
        # The last chick leaves a faint track. Sample the end of each
        # stance once, alternating sides and skipping the airborne steps.
        stance = math.floor(progress - 0.05)
        if i == 2 and previous is not None and stance > previous and not hop:
            side = 1 if int(progress) % 2 else -1
            lift_x = x + scale * ((-0.52 - progress % 1) * stride + side * 6 + 10)
            prints.append((t, lift_x, side))
        previous = stance
        dx = (35 if adult else 18) * rock
        dy = (3.5 if adult else 2.5) * math.cos(phase) - hop
        pitch = (4.5 if adult else 5) * rock
        keys["bird"].append((t, move(x / scale)))
        keys["chest"].append((t, move(dx, dy, pitch)))
        keys["neck"].append((t, f"translateX({n(dx)}px)"))
        # Rotate both hip joints with the torso before solving for the legs.
        radians = math.radians(pitch)
        c, s = math.cos(radians), math.sin(radians)
        for side in ("L", "R"):
            near = side == "L"
            step = (progress + int(near)) % 2
            lift = max(0, (step - 1.05) / 0.95)
            toe = math.sin(math.pi * lift)
            advance = lift * lift * (3 - 2 * lift)
            xf = (0.48 - step + 2 * advance) * stride + (-7 if near else 5)
            yf = (0 if near else -4) - (18 if adult else 12) * toe - hop
            angle = 32 * math.sin(lift * TAU) * toe + hop * 0.5
            u = -11 if near else 8
            v = (-59 if adult else -38) - pivot[1]
            hipx = dx + u * c - v * s
            hipy = dy + pivot[1] + u * s + v * c
            length = math.hypot(xf - hipx, yf - hipy)
            tilt = -math.degrees(math.atan2(xf - hipx, yf - hipy))
            keys["shin" + side].append((t, move(hipx, hipy, tilt) + f" scaleY({n(length / 50)})"))
            keys["foot" + side].append((t, move(xf, yf, angle)))
    for name, sequence in keys.items():
        anim(name + str(i), sequence, pivot=pivot if name == "chest" else None)
    return origin, baseline, scale, prints


def footprints(prints):
    """Cancel the forward motion so each print fades on its original tile."""
    if not prints:
        return ""
    fade_seconds = 3.5
    lifetime = fade_seconds / SECONDS
    travel = SPEED * fade_seconds
    MOTION.append(
        f"@keyframes print{{0%{{transform:translateX(0);opacity:.67}}"
        f"{100 * lifetime}%,100%{{transform:translateX(-{n(travel)}px);opacity:0}}}}"
        f".print{{animation:print {SECONDS}s linear infinite}}"
    )
    track = ""
    for t, x, side in prints:
        mark = put(line("Y", -10, -12, 20, 23, stroke=1.7), x, 6 * side, 1, 90 + side * 15)
        track += group(mark, "print", f'opacity="0" style="animation-delay:{n((t - 1) * SECONDS)}s"')
    return track


def bird(i):
    x, y, scale, prints = locomotion(i)
    shin = "".join(art(["|"] * 4, -6, 0, 12, 12.5, stroke=3.4))
    toes = put(
        line("\\_", -4, -7, 14, 11, stroke=3.4) + put(line("_", 0, -6, 19, 10, stroke=3.8), 2, 1, 1, -19),
        scale=0.79 if i else 1,
    )
    shadow = "  .-=----==---=-. " if i else " .:-====-=========-====-:. "
    layers = [line(shadow, -4 * len(shadow), 1, 8, 13, "#919191")]
    for side in ("R", "L"):
        layers.append(group(shin, "shin" + side + str(i)))
        layers.append(group(toes, "foot" + side + str(i)))
    layers.append(plumage(i))
    trail = put(footprints(prints), x, y) if prints else ""
    return trail + put(group("".join(layers), "bird" + str(i)), x, y, scale)


def road(calendar):
    """A fixed year, one week per column, with Sunday on the far curb."""
    weeks = [
        {d["weekday"]: d["contributionLevel"] for d in week["contributionDays"]}
        for week in calendar["weeks"]
    ]
    levels = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]
    symbols = ["..", "::", "++", "##", "@@", "--"]
    colors = ["#bbb", "#777", "#555", "#333", "#fff", "#ccc"]
    paint = ["#eaeaea", "#cecece", "#b0b0b0", "#939393", "#555", "#f6f6f6"]
    bounds = [165, 185, 207, 231, 257, 284, 313, 345]
    rows = ""
    pitch = WIDTH / len(weeks)
    for row in range(7):
        top, bottom = bounds[row : row + 2]
        y = (top + bottom) * 0.5
        band = ""
        for col, week in enumerate(weeks):
            # Empty dates form zebra stripes. Never paint over a contribution.
            level = levels.index(week.get(row, "NONE"))
            if level == 0 and (col * 9 / len(weeks)) % 1 < 0.47:
                level = 5
            x = col * pitch
            width, height = pitch - 5, bottom - top - 5
            band += rect(x + 2.5, top + 2.5, width, height, paint[level], 5)
            band += line(
                symbols[level],
                x + pitch * 0.31,
                y - height * 0.37,
                pitch * 0.19,
                height * 0.74,
                colors[level],
            )
        rows += group(band, attrs=f'id="day{row}"')
    return group(rows, attrs='id="calendar"')


def crossing(family):
    """Wrap at the edges while the apple is offscreen, at 62 seconds.
    The nearby copies show only the portions beyond either end of the road.
    """
    # The edge falls between the chicks and just beyond the adult's bill
    # on consecutive stops, keeping all three faces in view as they rock.
    lead = 34
    start_pose = 1132
    start = start_pose - SPEED * lead
    POSE.append(f".walk{{transform:translateX({n(start_pose)}px)}}")
    MOTION.append(
        f".walk{{animation:walk {CROSSING_SECONDS}s linear -{lead}s infinite}}"
        f"@keyframes walk{{from{{transform:translateX({start}px)}}"
        f"to{{transform:translateX({start + WIDTH}px)}}}}"
    )
    flock = group(family, attrs='id="family"')
    flock += f'<use xlink:href="#family" x="{-WIDTH}"/><use xlink:href="#family" x="{WIDTH}"/>'
    return group(flock + inversion(), "walk")


def inversion():
    """Each independently drawn fruit is a white difference layer. As it
    passes the camera, every pixel behind it swaps ink and paper. Two such
    passes return to the initial polarity without a cut or a strobe.
    """
    # x, y and rotation are timed to the two chicks' little jumps.
    first = [
        (0, 314, 62, 0.62, -15),
        (0.6, 276, 64, 0.62, -42),
        (1.03, 225, 73, 0.58, -35),
        (1.43, 194, 96, 0.56, -5),
        (1.7, 172, 141, 0.54, 5),
        (1.89, 230, 79, 0.55, 30),
        (2.12, 301, 49, 0.56, 78),
        (2.26, 341, 44, 0.57, 113),
        (2.46, 397, 52, 0.58, 148),
        (2.69, 440, 86, 0.59, 188),
        (2.92, 516, 45, 0.68, 228),
        (3.12, 550, 43, 0.81, 269),
        (3.4, 591, 87, 1.46, 309),
        (3.64, 588, 130, 2.77, 345),
        (3.86, 551, 166, 5.06, 373),
        (4.1, 522, 176, 10.8, 404),
        (4.39, 504, 181, 23, 438),
        (4.89, 504, 181, 184, 450),
        (13.98, 504, 181, 184, 450),
        (13.981, 378, -90, 0.55, 86),
        (14.6, 378, -90, 0.55, 86),
        (15.15, 355, 1, 0.59, 40),
        (15.65, 336, 55, 0.62, 2),
        (16, 314, 62, 0.62, -15),
    ]
    second = [
        (0, 279, -77, 0.6, 38),
        (7.72, 279, -77, 0.6, 38),
        (8.21, 253, 26, 0.59, -3),
        (8.6, 229, 85, 0.54, -15),
        (8.89, 184, 141, 0.55, -23),
        (9.15, 253, 76, 0.55, 9),
        (9.39, 299, 52, 0.57, 58),
        (9.68, 353, 47, 0.58, 113),
        (9.92, 402, 59, 0.6, 155),
        (10.06, 428, 86, 0.61, 191),
        (10.25, 473, 50, 0.61, 218),
        (10.6, 539, 38, 0.62, 287),
        (10.92, 565, 64, 0.74, 340),
        (11.17, 585, 104, 1.25, 369),
        (11.47, 552, 140, 2.9, 411),
        (11.82, 541, 159, 6.2, 468),
        (12.16, 540, 177, 12, 522),
        (12.51, 537, 181, 23, 558),
        (13.01, 537, 181, 184, 561),
        (13.98, 537, 181, 184, 561),
        (13.981, 279, -77, 0.6, 38),
        (16, 279, -77, 0.6, 38),
    ]
    # Split the return outside the visible area. Never interpolate between
    # the two oversized end poses and the offscreen starting poses.
    layers = ""
    for name, poses in (("appleA", first), ("appleB", second)):
        # Only the last part of each wipe expands to the full width.
        # Keep the layer shallow to avoid rasterizing a huge offscreen fruit.
        frames = []
        for t, x, y, s, angle in poses:
            # Follow each chick on the way down to its crown.
            x += offset(t, gait(t, 2 if x < 320 else 1)[0])
            stretch = max(1, s / 23)
            pose = f"translate({n(x)}px,{y}px) scaleX({stretch}) rotate({angle}deg) scale({min(s, 23)})"
            frames.append((t / SECONDS, pose))
        anim(name, frames)
        _, letters = art(APPLE, -54, -55, 8.5, 13.5, PAPER, None)
        # Leave a notch between the two lobes when the fruit fills the screen.
        blocks = "".join(
            rect(-54 + col * 8.5 - 0.7, -55 + row * 13.5 - 0.7, 9.9, 14.9, PAPER)
            for row, line_text in enumerate(APPLE)
            for col, char in enumerate(line_text)
            if char != " "
        )
        start, end = (3.25, 3.53) if name == "appleA" else (11.04, 11.31)
        anim(
            name + "fill",
            [
                (0, "0"),
                (start / SECONDS, "0"),
                (end / SECONDS, "1"),
                (13.98 / SECONDS, "1"),
                (14 / SECONDS, "0"),
                (1, "0"),
            ],
            prop="opacity",
        )
        layers += group(group(blocks, name + "fill") + group(letters, name + "type"), name + " negative")
        anim(
            name + "type",
            [
                (0, "1"),
                (end / SECONDS, "1"),
                ((end + 0.05) / SECONDS, "0"),
                (13.98 / SECONDS, "0"),
                (14 / SECONDS, "1"),
                (1, "1"),
            ],
            prop="opacity",
        )
    return layers


def glints():
    # A small glint echoes the star in the profile wordmark.
    sparkles = ""
    for j, (x, y, scale) in enumerate(
        [
            (-1495, 94, 0.56),
            (-1308, 49, 0.92),
            (-1093, 119, 0.67),
            (-919, 80, 0.7),
            (-727, 106, 0.68),
            (-594, 29, 0.82),
            (-470, 100, 0.96),
            (-187, 60, 0.58),
            (53, 100, 0.78),
            (97, 63, 0.43),
            (270, 105, 0.53),
            (387, 45, 0.56),
            (589, 76, 0.92),
            (628, 46, 0.38),
            (927, 65, 0.62),
            (1005, 132, 0.87),
            (1040, 67, 0.38),
            (1210, 126, 0.81),
            (1358, 51, 0.68),
            (1589, 88, 0.74),
            (1742, 105, 0.74),
            (1934, 39, 0.84),
            (2120, 125, 0.56),
            (2252, 81, 0.88),
            (2557, 45, 0.78),
        ]
    ):
        name = f"spark{j}"
        anim(
            name,
            [
                (0, "scale(.12)"),
                (0.28, "scale(.36)"),
                (0.48, "scale(1)"),
                (0.74, "scale(.20)"),
                (1, "scale(.12)"),
            ],
            duration=4 if j % 2 else 3.2,
            delay=-0.64 * j,
        )
        shape = line("+*."[j % 3], -4, -7, 14, 19)
        sparkles += put(group(shape, name), x, y, scale * 1.55)
    return sparkles


def render(calendar, night=False, still=False):
    POSE.clear()
    MOTION.clear()
    weeks = calendar["weeks"]
    if not 52 <= len(weeks) <= 54 or sum(len(w["contributionDays"]) for w in weeks) < 360:
        raise ValueError("Expected a full year of contribution data.")
    street = road(calendar)
    background = rect(0, 0, WIDTH, HEIGHT, PAPER)
    family = "".join(bird(i) for i in (1, 0, 2))
    scene = background + put(glints(), WIDTH / 2 - 540) + street + crossing(family)
    if night:
        scene += group(rect(0, 0, WIDTH, HEIGHT, PAPER), "negative")
    # Hide both full-screen difference layers together once they cancel out.
    # This also keeps Safari from interpolating the snap-back between frames.
    MOTION.append(
        "@keyframes reset{0%,87.2%,88%,100%{visibility:visible}87.21%,87.99%{visibility:hidden}}"
        ".appleA{animation-name:appleA,reset}.appleB{animation-name:appleB,reset}"
    )
    POSE.append(
        ".negative{display:none}@supports (mix-blend-mode:difference){"
        ".negative{display:inline;mix-blend-mode:difference}}"
    )
    style = "".join(POSE)
    if not still:
        style += "@media (prefers-reduced-motion:no-preference){" + "".join(MOTION) + "}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{WIDTH // SCALE}" height="{HEIGHT // SCALE}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        'font-family="ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace" '
        'font-weight="bold" text-rendering="geometricPrecision" xml:space="preserve" stroke-linejoin="round">'
        "<title>Woodcock crossing</title>"
        "<desc>An ASCII woodcock and two chicks rock across seven rows of contribution tiles, one column per week.</desc>"
        f"<style>{style}</style>"
        f"{scene}</svg>\n"
    )


if __name__ == "__main__":
    calendar = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    out.mkdir(exist_ok=True, parents=True)
    for dark in (False, True):
        for still in (False, True):
            name = "woodcock" + ("-dark" if dark else "") + ("-still" if still else "") + ".svg"
            (out / name).write_text(render(calendar, dark, still), encoding="utf-8")
