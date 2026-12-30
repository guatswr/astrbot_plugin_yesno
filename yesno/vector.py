"""Sample the two upstream TGS animations, retaining fractional frames and vector paths."""

import itertools
import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from struct import Struct
from typing import NamedTuple

import skia

_SIX_F32 = Struct("6f")


class Matrix(NamedTuple):
    # The six coefficients of Canvas2D's affine transform, in DOMMatrix order.
    a: float = 1
    b: float = 0
    c: float = 0
    d: float = 1
    e: float = 0
    f: float = 0

    def at(self, x, y):
        a, b, c, d, e, f = self
        return a * x + c * y + e, b * x + d * y + f

    def __matmul__(self, r):
        a, b, c, d, _, _ = self
        return Matrix(
            a * r.a + c * r.b,
            b * r.a + d * r.b,
            a * r.c + c * r.d,
            b * r.c + d * r.d,
            *self.at(r.e, r.f),
        )

    def inverse(self):
        a, b, c, d, e, f = self
        k = a * d - b * c
        return Matrix(
            d / k, -b / k, -c / k, a / k, (c * f - d * e) / k, (b * e - a * f) / k
        )

    def norm(self):
        a, b, c, d, _, _ = self
        return (math.hypot(a + d, b - c) + math.hypot(a - d, b + c)) / 2

    def skia(self):
        return skia.Matrix.MakeAll(
            self.a, self.c, self.e, self.b, self.d, self.f, 0, 0, 1
        )

    def canvas(self):
        # Canvas converts the six operands to floats before accumulating in doubles.
        return Matrix(*_SIX_F32.unpack(_SIX_F32.pack(*self)))


def shift(x, y):
    return Matrix(e=x, f=y)


def rotate(t):
    c, s = math.cos(t), math.sin(t)
    return Matrix(c, s, -s, c)


def scale(k):
    return Matrix(a=k, d=k)


def sample(prop, frame, default=None):
    if not prop:
        return default
    keys = prop["k"]
    if not prop.get("a"):
        return keys
    idx = 0
    while idx + 1 < len(keys) and keys[idx + 1]["t"] <= frame:
        idx += 1
    start = keys[idx]
    src = start["s"]
    if idx + 1 == len(keys) or start["t"] >= frame or start.get("h"):
        return src[0] if len(src) == 1 else src
    end = keys[idx + 1]
    dst = end["s"]
    fraction = (frame - start["t"]) / (end["t"] - start["t"])

    def ease(dim):
        def pick(x):
            if isinstance(x, list):
                return x[dim] if dim < len(x) else x[0]
            return x

        def bez(t, a, b):
            return 3 * t * (1 - t) * ((1 - t) * a + t * b) + t * t * t

        low, high = 0, 1
        x1, x2 = pick(start["o"]["x"]), pick(start["i"]["x"])
        for _ in range(16):
            t = (low + high) / 2
            if bez(t, x1, x2) < fraction:
                low = t
            else:
                high = t
        return bez(t, pick(start["o"]["y"]), pick(start["i"]["y"]))

    u = ease(0)
    if isinstance(src[0], dict):
        path = {"c": src[0]["c"]}
        for key in ("v", "i", "o"):
            path[key] = [
                tuple(a + (b - a) * u for a, b in zip(p, q))
                for p, q in zip(src[0][key], dst[0][key])
            ]
        return path
    values = [
        a + (b - a) * (ease(i) if i else u) for i, (a, b) in enumerate(zip(src, dst))
    ]
    return values[0] if len(values) == 1 else values


def transform(props, f):
    x, y = sample(props.get("p"), f, (0, 0))[:2]
    ax, ay = sample(props.get("a"), f, (0, 0))[:2]
    sx, sy = sample(props.get("s"), f, (100, 100))[:2]
    angle = math.radians(sample(props.get("r"), f, 0))
    offset = shift(x, y).canvas()
    stretch = Matrix(a=sx / 100, d=sy / 100).canvas()
    anchor = shift(-ax, -ay).canvas()
    if not angle:
        return (offset @ (stretch @ anchor).canvas()).canvas()
    return offset @ rotate(angle) @ stretch @ anchor


def color(rgb, alpha=1):
    return skia.Color(*(int(255 * v + 0.5) for v in (*rgb[:3], alpha)))


def gradient(style, f):
    p = sample(style["s"], f)
    q = sample(style["e"], f)
    stops = sample(style["g"]["k"], f)
    n = style["g"]["p"]
    alpha = stops[4 * n :]
    colors, positions = [], []
    for j in range(n):
        t, *rgb = stops[4 * j : 4 * j + 4]
        opacity = 1
        if alpha:
            k = 0
            while k + 2 < len(alpha) and alpha[k + 2] <= t:
                k += 2
            opacity = alpha[k + 1]
            if k + 2 < len(alpha):
                opacity += (alpha[k + 3] - opacity) * max(
                    0, (t - alpha[k]) / (alpha[k + 2] - alpha[k] or 1)
                )
        colors.append(color(rgb, opacity))
        positions.append(max(0, min(1, t)))
    if style["t"] == 1:
        return skia.GradientShader.MakeLinear(
            [tuple(p[:2]), tuple(q[:2])], colors, positions
        )
    return skia.GradientShader.MakeRadial(
        tuple(p[:2]), math.dist(p[:2], q[:2]), colors, positions
    )


def paint(style, f, alpha, dash):
    ink = skia.Paint(AntiAlias=True, Dither=True)
    if "g" in style:
        ink.setShader(gradient(style, f))
    else:
        ink.setColor(color(sample(style["c"], f)))
    ink.setAlphaf(alpha * sample(style.get("o"), f, 100) / 100)
    if style["ty"] in ("st", "gs"):
        ink.setStyle(skia.Paint.kStroke_Style)
        ink.setStrokeWidth(sample(style["w"], f))
        ink.setStrokeMiter(10)
        ink.setStrokeCap(skia.Paint.Cap(style.get("lc", 1) - 1))
        ink.setStrokeJoin(skia.Paint.Join(style.get("lj", 1) - 1))
        if dash:
            ink.setPathEffect(skia.DashPathEffect.Make([dash, 10000], 0))
    return ink


def hull_radius(a, b, c, d, levels=2):
    # The upstream camera uses the control hull after two de Casteljau splits.
    if not levels:
        return max(abs(a), abs(b), abs(c), abs(d))
    u, w, z = (a + b) / 2, (b + c) / 2, (c + d) / 2
    l, r = (u + w) / 2, (w + z) / 2
    h = (l + r) / 2
    return max(hull_radius(a, u, l, h, levels - 1), hull_radius(h, r, z, d, levels - 1))


@dataclass
class Part:
    center: tuple
    radius: float
    paths: list


def group(g, f, part, matrices=(), alpha=1):
    if g.get("hd"):
        return
    items = g["it"]
    props = items[-1]
    matrices = (*matrices, transform(props, f))
    alpha *= sample(props.get("o"), f, 100) / 100
    if items[0]["ty"] == "gr":
        for child in reversed(items[:-1]):
            group(child, f, part, matrices, alpha)
        return
    local = shift(-part.center[0], -part.center[1]).canvas()
    for m in matrices:
        local = local @ m
    data = sample(items[0]["ks"], f)
    vertices = data["v"]
    path = skia.Path()
    path.moveTo(*vertices[0])
    radius = 0
    for i in range(len(vertices) - 1 + int(data["c"])):
        j = (i + 1) % len(vertices)
        a, b = vertices[i], vertices[j]
        out = tuple(x + y for x, y in zip(a, data["o"][i]))
        inc = tuple(x + y for x, y in zip(b, data["i"][j]))
        path.cubicTo(*out, *inc, *b)
        radius = max(
            radius, hull_radius(*(complex(*local.at(*pt)) for pt in (a, out, inc, b)))
        )
    if data["c"]:
        path.close()
    styles = [s for s in reversed(items[1:-1]) if not s.get("hd")]
    stroke = max(
        (sample(s["w"], f) for s in styles if s["ty"] in ("st", "gs")), default=0
    )
    part.radius = max(part.radius, radius + stroke * 0.55 * local.norm())
    trim = next((s for s in styles if s["ty"] == "tm"), None)
    dash = 0
    if trim:
        q = sample(trim["e"], f) / 100
        if q <= 0:
            return
        dash = q * sum(math.dist(a, b) for a, b in itertools.pairwise(vertices))
    paints = [paint(s, f, alpha, dash) for s in styles if s["ty"] != "tm"]
    part.paths.append((tuple(m.skia() for m in matrices), path, paints))


ASSETS = Path(__file__).resolve().parents[1] / "pages" / "yesno"
DATA = {
    key: json.loads((ASSETS / name).read_text(encoding="utf-8"))["layers"]
    for key, name in (("y", "yes.json"), ("n", "no.json"))
}
BASE = (scale(1 / 169).canvas() @ shift(-198, -288)).canvas()


@dataclass
class Pose:
    hand: Matrix
    board: Matrix
    disc: Matrix
    face: Part
    grip: Part
    stick: Part
    ring: Part
    sign: Part


@lru_cache(maxsize=480)
def pose(prefix, f):
    layers = DATA[prefix]
    yes = prefix == "y"
    hand = layers[0]
    palm, board = (hand["shapes"] if yes else hand["shapes"][0]["it"])[:2]
    pieces = board["it"]
    h = BASE @ transform(hand["ks"], f)
    if not yes:
        h = h @ transform(hand["shapes"][0]["it"][-1], f)
    b = h @ transform(pieces[-1], f)
    disc = pieces[2]["it"]
    right, bottom, left, top = (complex(*p) for p in sample(disc[0]["ks"], f)["v"])
    x, y, mid = (right - left) / 2, (bottom - top) / 2, (left + right) / 2
    a = (
        transform(disc[-1], f)
        @ Matrix(x.real, x.imag, y.real, y.imag, mid.real, mid.imag)
        @ rotate(math.radians(-0.268 if yes else 8.8))
    )

    def layer_matrix(layer):
        m = transform(layer["ks"], f)
        while layer.get("parent"):
            layer = next(item for item in layers if item["ind"] == layer["parent"])
            m = transform(layer["ks"], f) @ m
        return m

    head = next(layer for layer in layers if layer["nm"] == "HEAD")
    center = BASE @ layer_matrix(head) @ transform(head["shapes"][0]["it"][-1], f)
    face = Part((center.e, center.f), 0, [])
    for layer in reversed(layers[1:]):
        if layer["ty"] == 4 and layer["ip"] <= f < layer["op"] and not layer.get("hd"):
            for g in reversed(layer["shapes"]):
                group(
                    g,
                    f,
                    face,
                    (BASE, layer_matrix(layer)),
                    sample(layer["ks"].get("o"), f, 100) / 100,
                )
    grip = Part(tuple(sample(palm["it"][-1]["p"], f)[:2]), 0, [])
    group(palm, f, grip)
    stick = Part((-3, 105), 0, [])
    group(pieces[3], f, stick)
    ring = Part((0, 0), 0, [])
    for i in (4, 2, 1) if yes else (2, 1):
        group(pieces[i], f, ring, (a.inverse(),))
    sign = Part((0, 0), ring.radius, ring.paths.copy())
    group(pieces[0], f, sign, (a.inverse(),))
    ring.radius = sign.radius
    return Pose(h.canvas(), b.canvas(), a.canvas(), face, grip, stick, ring, sign)
