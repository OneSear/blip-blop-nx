#!/usr/bin/env python3
"""The full-screen pictures of the widescreen option: a version 854 pixels
wide (16:9 at 480 lines) of the 640-pixel pictures whose sides can be
carried on from the picture itself. The original's 640 columns stay in the
middle word for word (columns 107 to 746), 107 generated columns on each
side; the version is appended to the picture's bank with the hotspot
moved 107 pixels right, so that it is drawn where the original is:

  inter.gfx     16 the game over (0)
  intro.gfx     36 Lara's starburst (4), 37 and 38 the red curtains (12, 13)
  end.gfx       22 Blip and Blop on the moon (5), 23 the plumber on rings
                (6), 24 the cow on the moon (10), 25 and 26 the starfield
                (12, 13)
  theend.gfx    2 the cow on the moon (1, the pixels of end.gfx 10)
  brief6_1.gfx  1 the sunset and the hill (0)

How each side is made:

  game over     the red shoulders mirrored, each column moved down so that
                their top (with its dark outline) goes on in a straight
                line at the slope of the edge's last 24 columns; the
                curtain above them the band next to the edge, not mirrored
                (mirrored streaks come in pairs) and not moved, its last
                clean row repeated down to the shoulders; the first two
                columns drawn towards the edge column (a lighter left edge
                and a darker right one of 2002 become soft streaks).
  starburst     each pixel the pixel of its ray (from the burst's centre,
                320, 160) mirrored about the picture's edge.
  curtains      mirrored (the edge column not repeated): each column of
                the pair the same, so that they still follow each other
                when they scroll.
  starfield     the other edge: the picture tiles across.
  rings         the colour of the rings at each whole distance from their
                centre (333, 276; the least spread of the colours by
                distance over the background around the plumber), carried
                on past the farthest distance sampled with the trend of
                its last 70 pixels of distance.
  moon          the starry sky mirrored, the ground translated (the band
                next to the edge: its streaks keep their direction) under
                the mirrored horizon, going from the mirror to the band
                over 6 columns next to the picture. Where a character
                stands in that band (Blip's hand and bandana, Blop's hand
                and helmet, the cow's hooves, the plumber's hand, the
                blood), the sky takes a clean column nearer the edge, and
                the ground is filled with blocks of 8 pixels of the
                picture's clean ground at about the same depth under the
                horizon, on the same half of the picture, each the one
                whose surroundings best match (least squared luminance
                differences), blended over 4 pixels.
  sunset        the sky by the rings' method around the sun (309, 166);
                the hill's top goes on along the quadratic through the
                columns where the sky meets it, moved to meet each edge,
                under the edge's dark outline, and the hill under it as the
                moon's ground (without Blip's stick or Blop's rifle).

THE END (theend.gfx 0) is not made: its gradient goes on by rows, but the
blonde's arm leaves the left edge going down, and it needs a forearm and a
hand drawn: carried on straight to the screen's edge it is a long stick.

Generated pixels are rounded to the layout of their picture and never the
colour key (one level less blue then). Deterministic: integer arithmetic,
and floating point only through +, -, *, / and round (no libm function),
so the same bytes give the same bytes on any machine. A bank that has the
wide pictures already is made again from its images before them.

Used by tools/data/fix_legacy_data.py. Run alone, it writes a PNG of each
wide picture (all, or those named bank-index, e.g. end-010):

  wide_pictures.py <data dir> <output dir> [bank-index ...]
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from briefings import bank, bank_images  # noqa: E402
from new_heroes import KEY555, KEY565, decode_lgx, encode_lgx, to8  # noqa: E402

WIDTH = 854
SIDE = (WIDTH - 640) // 2  # 107 columns on each side
SEAM = 6  # columns over which a translated side meets the picture


class Picture:
    """A 640-pixel picture of a bank, its 16-bit words decoded."""

    def __init__(self, blob):
        self.version, self.w, self.h, self.words = decode_lgx(blob)
        assert self.w == 640, self.w
        self.key = KEY565 if self.version == 0 else KEY555
        self.rgb_rows = [[self.decode(self.words[y * self.w + x]) for x in range(self.w)] for y in range(self.h)]

    def decode(self, word):
        if self.version == 0:
            return to8(word >> 11, 5), to8((word >> 5) & 63, 6), to8(word & 31, 5)
        return to8((word >> 10) & 31, 5), to8((word >> 5) & 31, 5), to8(word & 31, 5)

    def encode(self, c):
        """The layout's word nearest to an (r, g, b), never the key colour."""
        r, g, b = (min(255, max(0, int(round(v)))) for v in c)
        if self.version == 0:
            word = (round(r * 31 / 255) << 11) | (round(g * 63 / 255) << 5) | round(b * 31 / 255)
        else:
            word = (round(r * 31 / 255) << 10) | (round(g * 31 / 255) << 5) | round(b * 31 / 255)
        if word == self.key:
            word -= 1  # one level less blue
        return word

    def at(self, x, y):
        return self.rgb_rows[y][x]


class Wide:
    """The 854-pixel picture being made: the original's words in the
    middle, the sides set by a method."""

    def __init__(self, picture):
        self.p = picture
        self.h = picture.h
        self.words = [0] * (WIDTH * self.h)
        for y in range(self.h):
            row = picture.words[y * 640:(y + 1) * 640]
            self.words[y * WIDTH + SIDE:y * WIDTH + SIDE + 640] = row

    def set(self, x, y, word):
        """x in the original's coordinates (-107 to -1, 640 to 746)."""
        assert x < 0 or x >= 640
        self.words[y * WIDTH + SIDE + x] = word - 1 if word == self.p.key else word

    def set_rgb(self, x, y, c):
        self.set(x, y, self.p.encode(c))

    def copy(self, x, y, sx, sy):
        self.set(x, y, self.p.words[sy * 640 + sx])

    def blob(self):
        return encode_lgx(self.p.version, WIDTH, self.h, self.words)


def side_columns(side):
    """(d, x) for d = 0 .. 106 away from the picture, x the column."""
    return [(d, -1 - d if side < 0 else 640 + d) for d in range(SIDE)]


def reflect(side, d):
    """The column mirrored inside the picture, the edge column not repeated."""
    return d + 1 if side < 0 else 638 - d


# --- Methods -------------------------------------------------------------

def mirrored(p):
    out = Wide(p)
    for side in (-1, 1):
        for d, x in side_columns(side):
            for y in range(p.h):
                out.copy(x, y, reflect(side, d), y)
    return out


def wrapped(p):
    """A picture that tiles across: each side is the other edge."""
    out = Wide(p)
    for side in (-1, 1):
        for d, x in side_columns(side):
            for y in range(p.h):
                out.copy(x, y, x % 640, y)
    return out


def edge_slope(contour, side, span):
    """How much a contour (row by column) goes down per column outwards,
    over the last span columns of a side."""
    edge, inner = (0, span) if side < 0 else (639, 639 - span)
    return (contour(edge) - contour(inner)) / span


def translate(side, d):
    """The column 107 columns further in: the side is a copy of the band
    next to the edge, in the same order."""
    return 106 - d if side < 0 else 533 + d


def aligned_mirror(p, out, side, contour, slope, above=reflect, outline=2):
    """The side mirrored, each column moved up or down so that a contour
    (the first row of a shape, by column) goes on outwards in a straight
    line with this slope (rows per column), with the outline rows above
    it. Above them, the column above(side, d), not moved: its rows down
    to just above its own outline (anti-aliased), then that row again."""
    edge = 0 if side < 0 else 639
    for d, x in side_columns(side):
        target = int(round(contour(edge) + slope * (d + 1))) - outline
        column = reflect(side, d)
        shift = target - (contour(column) - outline)
        for y in range(target, p.h):
            out.copy(x, y, column, min(p.h - 1, max(0, y - shift)))
        column = above(side, d)
        for y in range(0, target):
            out.copy(x, y, column, min(y, contour(column) - outline - 4))


def soften_edges(p, out, columns=2):
    """The first generated columns drawn towards the picture's edge column
    (by 2/3, then 1/3): a lighter or darker edge column of 2002 becomes a
    soft streak rather than a line."""
    for side in (-1, 1):
        edge = 0 if side < 0 else 639
        for d, x in side_columns(side)[:columns]:
            k = columns - d
            for y in range(p.h):
                a = p.at(edge, y)
                b = p.decode(out.words[y * WIDTH + SIDE + x])
                out.set_rgb(x, y, tuple((k * a[i] + (columns + 1 - k) * b[i]) / (columns + 1) for i in range(3)))


def game_over(p):
    """The red shoulders go on down outwards, mirrored; the curtain above
    them is the band next to the edge, not mirrored (a mirrored streak
    would come in pairs)."""
    def is_red(c):
        return c[0] > 100 and c[0] > 2 * c[1] + 20 and c[0] > 2 * c[2] + 20

    tops = {}

    def top(x):
        if x not in tops:
            tops[x] = next(y for y in range(60, 300) if is_red(p.at(x, y)))
        return tops[x]

    out = Wide(p)
    for side in (-1, 1):
        aligned_mirror(p, out, side, top, edge_slope(top, side, 24), above=translate)
    soften_edges(p, out)
    return out


def starburst(p, cx=320, cy=160):
    """Each side pixel takes the pixel of its ray mirrored about the
    picture's edge (the streaks run from the burst's centre)."""
    out = Wide(p)
    for side in (-1, 1):
        edge = 0 if side < 0 else 639
        for d, x in side_columns(side):
            for y in range(p.h):
                t = 2 * (edge - cx) / (x - cx) - 1
                sx = min(639, max(0, int(round(cx + t * (x - cx)))))
                sy = min(p.h - 1, max(0, int(round(cy + t * (y - cy)))))
                out.copy(x, y, sx, sy)
    return out


def radial_profile(p, cx, cy, background):
    """The mean colour of the background pixels at each whole distance from
    (cx, cy)."""
    sums = {}
    for y in range(p.h):
        for x in range(640):
            if background(x, y):
                r = math.isqrt((x - cx) ** 2 + (y - cy) ** 2)
                s = sums.setdefault(r, [0, 0, 0, 0])
                c = p.at(x, y)
                s[0] += c[0]
                s[1] += c[1]
                s[2] += c[2]
                s[3] += 1
    return {r: (s[0] / s[3], s[1] / s[3], s[2] / s[3]) for r, s in sums.items() if s[3] >= 3}


def radial_colour(profile, r, trend=70):
    """The profile's colour at distance r: beyond the farthest one sampled,
    the trend of its last pixels of distance goes on."""
    if r in profile:
        return profile[r]
    far = max(profile)
    if r < far:
        return profile[min(profile, key=lambda k: (abs(k - r), k))]
    near = [profile[k] for k in range(far - trend, far - trend + 20) if k in profile]
    last = [profile[k] for k in range(far - 20, far + 1) if k in profile]
    out = []
    for i in range(3):
        a = sum(c[i] for c in near) / len(near)
        b = sum(c[i] for c in last) / len(last)
        out.append(max(0.0, profile[far][i] + (b - a) / (trend - 10) * (r - far)))
    return tuple(out)


def radial(p, out, cx, cy, background, inside=lambda x, y: True):
    profile = radial_profile(p, cx, cy, background)
    for side in (-1, 1):
        for d, x in side_columns(side):
            for y in range(p.h):
                if inside(x, y):
                    out.set_rgb(x, y, radial_colour(profile, math.isqrt((x - cx) ** 2 + (y - cy) ** 2)))


def plumber_rings(p):
    """Rings around (333, 276), measured: the least spread of the colours
    at each distance over the background around the plumber."""
    def background(x, y):
        return (y < 55 or (x < 85 and y < 320) or (x > 560 and y < 280) or (x < 50 and y >= 320)
                or (x > 595 and y >= 340) or (285 < x < 365 and y > 430))
    out = Wide(p)
    radial(p, out, 333, 276, background)
    return out


class Obstacles:
    """Characters near an edge that the sides must not copy: rectangles
    (x0, y0, x1, y1, inclusive)."""

    def __init__(self, rects):
        self.rects = rects

    def inside(self, x, y):
        return any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for r in self.rects)

    def column(self, side, d, y):
        """The mirrored column of d, or when an obstacle is there, a column
        of the clean span between it and the edge, going back and forth."""
        x = reflect(side, d)
        if not self.inside(x, y):
            return x
        span = 0
        while not self.inside(reflect(side, span), y):
            span += 1
        assert span >= 8, "clean span too short at row %d" % y
        k = d % (2 * span)
        return reflect(side, k if k < span else 2 * span - 1 - k)

    def mask(self, p, near, grow=3):
        """The pixels of the rectangles that near(c) rejects (the
        characters), grown by `grow` pixels (their anti-aliased
        outlines)."""
        core = [(x, y) for x0, y0, x1, y1 in self.rects for y in range(y0, min(p.h - 1, y1) + 1)
                for x in range(x0, min(639, x1) + 1) if not near(p.at(x, y))]
        mask = set()
        for x, y in core:
            for dy in range(-grow, grow + 1):
                for dx in range(-grow, grow + 1):
                    if 0 <= x + dx < 640 and 0 <= y + dy < p.h:
                        mask.add((x + dx, y + dy))
        return mask


def line(x0, y0, x1, y1):
    return lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def quadratic_fit(points):
    """The least-squares y = a + b u + c u^2 (u = x - 320) through
    [(x, y)]."""
    sums = [[0.0] * 3 for _ in range(3)]
    rhs = [0.0] * 3
    for x, y in points:
        v = x - 320.0
        u = [1.0, v, v * v]
        for i in range(3):
            rhs[i] += u[i] * y
            for j in range(3):
                sums[i][j] += u[i] * u[j]
    m = [row[:] + [rhs[i]] for i, row in enumerate(sums)]
    for i in range(3):  # Gauss-Jordan
        k = max(range(i, 3), key=lambda r: abs(m[r][i]))
        m[i], m[k] = m[k], m[i]
        for r in range(3):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [m[r][j] - f * m[i][j] for j in range(4)]
    a, b, c = (m[i][3] / m[i][i] for i in range(3))
    return lambda x: a + b * (x - 320.0) + c * (x - 320.0) * (x - 320.0)


def luminance(c):
    return (2 * c[0] + 5 * c[1] + c[2]) // 8


class Patches:
    """Fills unknown pixels of a side's ground with blocks of the picture's
    own clean ground: for each block, the window of clean ground at about
    the same depth under the ground's top line, on the same half of the
    picture (the textures run from its middle), away from the windows
    already used when it can (no repeated pattern), that best matches the
    known pixels around it (least sum of squared luminance differences)."""

    BLOCK = 8
    MARGIN = 4

    def __init__(self, p, top, mask, character):
        self.p = p
        self.top = top
        w, h = 640, p.h
        self.lum = [[luminance(p.at(x, y)) for x in range(w)] for y in range(h)]
        # Not in a window: above the top, the masked obstacles, a character
        # (character(c)) with its outline (grown by 3 pixels).
        bad = [[1 if (y < top(x) + 3 or (x, y) in mask) else 0 for x in range(w)] for y in range(h)]
        for y in range(h):
            for x in range(w):
                if character(p.at(x, y)):
                    for yy in range(max(0, y - 3), min(h, y + 4)):
                        for xx in range(max(0, x - 3), min(w, x + 4)):
                            bad[yy][xx] = 1
        self.sums = [[0] * (w + 1) for _ in range(h + 1)]
        for y in range(h):
            run = 0
            for x in range(w):
                run += bad[y][x]
                self.sums[y + 1][x + 1] = self.sums[y][x + 1] + run

    def clean(self, x, y, n):
        s = self.sums
        return s[y + n][x + n] - s[y][x + n] - s[y + n][x] + s[y][x] == 0

    def best(self, known, depth, side, used):
        n = self.BLOCK + 2 * self.MARGIN
        apart = n // 2
        for avoid in (True, False):
            for reach in (8, 16, 32, 64, 128):
                best = None
                for sx in (range(0, 320 - n + 1, 2) if side < 0 else range(320, 640 - n + 1, 2)):
                    first = int(round(self.top(sx + n // 2) + depth)) - n // 2
                    for sy in range(max(0, first - reach), min(self.p.h - n, first + reach) + 1, 2):
                        if not self.clean(sx, sy, n):
                            continue
                        if avoid and any(abs(sx - ux) < apart and abs(sy - uy) < apart for ux, uy in used):
                            continue
                        cost = 0
                        for dx, dy, v in known:
                            e = self.lum[sy + dy][sx + dx] - v
                            cost += e * e
                        if best is None or cost < best[0]:
                            best = (cost, sx, sy)
                if best is not None:
                    return best[1], best[2]
        raise AssertionError("no clean ground at depth %d" % depth)


def extend_ground(p, out, top, top_out, near, character, obstacles, above):
    """The sides of a picture whose lower part is a textured ground under a
    top line: top(x) in the picture, top_out(side, d) in the sides. Above
    the line, above(side, d, y) gives the colour (sky, outline). Under it,
    the band next to the edge (translate(): the texture keeps its
    direction), each column moved to keep its depth under the line; where
    that would copy a character (an obstacle's pixel that near(c)
    rejects), patches of clean ground (Patches). Next to the picture the
    ground goes over SEAM columns from the mirror (which meets it) to the
    band."""
    mask = obstacles.mask(p, near)
    patches = Patches(p, top, mask, character)
    n, b, m = patches.BLOCK + 2 * patches.MARGIN, patches.BLOCK, patches.MARGIN
    for side in (-1, 1):
        # The side as columns i = 0 .. 106 from left to right, d their
        # distance from the picture.
        ext = [[None] * SIDE for _ in range(p.h)]
        tops = []
        for i in range(SIDE):
            d = SIDE - 1 - i if side < 0 else i
            t = int(round(top_out(side, d)))
            tops.append(t)
            column = translate(side, d)
            for y in range(p.h):
                if y < t:
                    ext[y][i] = above(side, d, y)
                    continue
                sy = min(p.h - 1, max(0, y - t + int(round(top(column)))))
                c = p.at(column, sy)
                if (column, sy) not in mask and near(c):
                    ext[y][i] = c
        filled = [[False] * SIDE for _ in range(p.h)]
        used = []

        def known_at(i, y):
            if not 0 <= y < p.h:
                return None
            if 0 <= i < SIDE:
                return ext[y][i] if y >= tops[i] else None
            x = i - SIDE if side < 0 else 640 + i - SIDE
            if 0 <= x < 640 and (x, y) not in mask and y >= top(x):
                return p.at(x, y)
            return None

        columns = range(SIDE - b, -b, -b) if side < 0 else range(0, SIDE, b)
        for by in range(0, p.h, b):
            for bi in columns:
                cells = [(i, y) for y in range(by, min(p.h, by + b)) for i in range(max(0, bi), min(SIDE, bi + b))
                         if ext[y][i] is None]
                if not cells:
                    continue
                known = []
                for dy in range(0, n, 2):
                    for dx in range(0, n, 2):
                        c = known_at(bi - m + dx, by - m + dy)
                        if c is not None:
                            known.append((dx, dy, luminance(c)))
                centre = min(SIDE - 1, max(0, bi + b // 2))
                sx, sy = patches.best(known, by + b // 2 - tops[centre], side, used)
                used.append((sx, sy))
                for i, y in cells:
                    ext[y][i] = p.at(sx + i - bi + m, sy + y - by + m)
                    filled[y][i] = True
                # The window's margin blended into the ground around the
                # block (the generated ground only).
                for dy in range(n):
                    for dx in range(n):
                        i, y = bi - m + dx, by - m + dy
                        if not (0 <= i < SIDE and 0 <= y < p.h) or filled[y][i] or y < tops[i] \
                                or ext[y][i] is None:
                            continue
                        edge = min(dx, dy, n - 1 - dx, n - 1 - dy)
                        if edge >= m:
                            continue
                        k = edge + 1
                        c = p.at(sx + dx, sy + dy)
                        o = ext[y][i]
                        ext[y][i] = tuple((k * c[j] + (m + 1 - k) * o[j]) / (m + 1) for j in range(3))
        for d in range(SEAM):
            i = SIDE - 1 - d if side < 0 else d
            mirror = reflect(side, d)
            for y in range(tops[i], p.h):
                sy = min(p.h - 1, max(0, y - tops[i] + int(round(top(mirror)))))
                c = p.at(mirror, sy)
                if (mirror, sy) not in mask and near(c):
                    o = ext[y][i]
                    ext[y][i] = tuple(((SEAM - d) * c[j] + (d + 1) * o[j]) / (SEAM + 1) for j in range(3))
        for i in range(SIDE):
            x = i - SIDE if side < 0 else 640 + i
            for y in range(p.h):
                c = ext[y][i]
                if isinstance(c, int):
                    out.set(x, y, c)
                else:
                    out.set_rgb(x, y, c)


def moon_ground(c):
    """A pixel of the moon's ground: a grey, neither black nor white."""
    return max(c) - min(c) < 28 and max(c) >= 35 and min(c) <= 215


def moon_character(c):
    """A colour, a white or a black: a character or its outline."""
    return max(c) - min(c) >= 28 or min(c) > 215 or max(c) < 24


def moon(p, fit, obstacles):
    """The starry sky mirrored (its glow goes on; where a character is, a
    clean column near the edge instead), the ground extended under the
    mirrored horizon (extend_ground)."""
    rows = []
    mask = obstacles.mask(p, moon_ground)
    for x in range(640):
        # The first ground row (3 grey pixels running down) near the line.
        guess = int(round(fit(x)))
        found = guess
        for y in range(max(1, guess - 12), min(p.h - 3, guess + 12)):
            if all(moon_ground(p.at(x, y + k)) and (x, y + k) not in mask for k in range(3)) \
                    and not moon_ground(p.at(x, y - 1)):
                found = y
                break
        rows.append(found)
    out = Wide(p)
    extend_ground(p, out, lambda x: rows[x], lambda side, d: rows[reflect(side, d)], moon_ground, moon_character,
                  obstacles, lambda side, d, y: p.words[y * 640 + obstacles.column(side, d, y)])
    return out


def moon_band(p):
    """Blip and Blop on the moon (shown in a band of 264 rows): without
    Blip's hand and bandana (left) or Blop's hand and helmet (right)."""
    return moon(p, line(0, 111, 639, 97), Obstacles([(46, 142, 112, 214), (526, 48, 594, 106), (518, 84, 624, 170)]))


def cow_on_moon(p):
    """The cow on the moon: without its hooves, the plumber's hand and the
    blood near the edges."""
    return moon(p, line(0, 285, 639, 272), Obstacles([(20, 366, 112, 444), (96, 398, 130, 479), (522, 392, 614, 446),
                                                      (504, 440, 580, 479)]))


def sunset(p):
    """brief6_1: the orange sky of the sun (around (309, 166), measured as
    for the rings) and the green hill. The hill's top, a dome, goes on
    outwards along the quadratic through the columns where the sky meets
    it, moved to meet each edge, under the edge's dark outline; the hill
    is extended under it (extend_ground) without Blip's stick or Blop's
    rifle."""
    def skyish(c):
        return c[0] > 200 and c[2] < 70 and 60 < c[1] < 250

    def green(c):
        return c[1] > c[0] + 12 and c[1] >= c[2]

    tops = {}
    for x in range(640):
        for y in range(260, 420):
            if skyish(p.at(x, y - 1)) and not skyish(p.at(x, y)):
                if all(green(p.at(x, y + k)) for k in range(2, 6)):
                    tops[x] = y
                break
    fit = quadratic_fit(sorted(tops.items()))
    meet = {-1: tops[0] - fit(0), 1: tops[639] - fit(639)}
    outlines = {}
    for side, edge in ((-1, 0), (1, 639)):
        y, outlines[side] = tops[edge], []
        while not green(p.at(edge, y)):
            outlines[side].append(p.words[y * 640 + edge])
            y += 1
    profile = radial_profile(p, 309, 166, lambda x, y: y < tops.get(x, fit(x)) - 2 and skyish(p.at(x, y)))

    def top_out(side, d):
        x = -1 - d if side < 0 else 640 + d
        return fit(x) + meet[side] + len(outlines[side])

    def above(side, d, y):
        x = -1 - d if side < 0 else 640 + d
        line_top = int(round(top_out(side, d))) - len(outlines[side])
        if y >= line_top:
            return outlines[side][y - line_top]
        return radial_colour(profile, math.isqrt((x - 309) ** 2 + (y - 166) ** 2))

    out = Wide(p)
    extend_ground(p, out, lambda x: tops.get(x, fit(x)) + 2, top_out, green, lambda c: not green(c) and
                  not skyish(c), Obstacles([(36, 290, 68, 362), (570, 250, 638, 360)]), above)
    soften_edges(p, out)
    return out


PICTURES = [
    ("inter", 16, [(0, game_over)]),
    ("intro", 36, [(4, starburst), (12, mirrored), (13, mirrored)]),
    ("end", 22, [(5, moon_band), (6, plumber_rings), (10, cow_on_moon), (12, wrapped), (13, wrapped)]),
    ("theend", 2, [(1, cow_on_moon)]),
    ("brief6_1", 1, [(0, sunset)]),
]


def make(blob, method, cache={}):
    """The wide picture of an LGX blob (the same pixels are made once),
    checked: the original's words in the middle, no key colour around."""
    if (blob, method) not in cache:
        p = Picture(blob)
        wide = method(p)
        for y in range(p.h):
            row = wide.words[y * WIDTH:(y + 1) * WIDTH]
            assert row[SIDE:SIDE + 640] == p.words[y * 640:(y + 1) * 640], "middle changed"
            assert p.key not in row[:SIDE] + row[SIDE + 640:], "key colour made"
        cache[(blob, method)] = (p, wide)
    return cache[(blob, method)]


def new_files(read):
    """{name: bytes} of the five banks with their wide pictures; read(name)
    gives a 2002 file (a bank may have its wide pictures already)."""
    out = {}
    for name, kept, pictures in PICTURES:
        images = bank_images(read("data/%s.gfx" % name))[:kept]
        assert len(images) == kept, name
        for index, method in pictures:
            hx, hy, blob = images[index]
            images.append((hx + SIDE, hy, make(blob, method)[1].blob()))
        out["data/%s.gfx" % name] = bank(images)
    return out


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    data, out_dir = sys.argv[1], sys.argv[2]
    only = sys.argv[3:]
    import pngrgba  # noqa: E402

    def read(name):
        with open(os.path.join(data, os.path.basename(name)), "rb") as f:
            return f.read()

    for name, kept, pictures in PICTURES:
        images = bank_images(read("data/%s.gfx" % name))
        for index, method in pictures:
            tag = "%s-%03d" % (name, index)
            if only and tag not in only:
                continue
            p, wide = make(images[index][2], method)
            rows = [[p.decode(wide.words[y * WIDTH + x]) + (255,) for x in range(WIDTH)] for y in range(p.h)]
            path = os.path.join(out_dir, tag + "-wide.png")
            pngrgba.write(path, WIDTH, p.h, rows)
            print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
