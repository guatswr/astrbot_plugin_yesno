"""Build per-frame display lists and reproduce the editor's shared-layer cache."""

import math
import time
from dataclasses import dataclass, field

import numpy as np
import skia

from .commands import ScriptError
from .language import Interpreter, Sticker, number
from .vector import Matrix, Part, pose, rotate, scale, shift


def _unpremultiply_table():
    # Reproduce Canvas readback: unpremultiply in normalized float32 before rounding.
    value = np.arange(256, dtype=np.float32) * (1 / 255)
    inverse = np.divide(1, value, out=np.zeros_like(value), where=value != 0)
    return np.rint(np.minimum(1, inverse[:, None] * value) * 255).astype(np.uint8)


UNPREMULTIPLY = _unpremultiply_table()


def shared_nodes(root):
    seen = set()
    shared = set()
    stack = [root]
    while stack:
        node = stack.pop()
        if node in seen:
            shared.add(node)
            continue
        seen.add(node)
        stack.extend(x for x in node.args if isinstance(x, Sticker))
    return shared


def transform(node, m, t):
    op = node.op
    values = [number(x(t) if callable(x) else x) for x in node.args[1:]]
    x = values[0] if values else 0
    if op == "move":
        m = m @ shift(*values).canvas()
    elif op == "scale":
        m = m @ scale(x).canvas()
    elif op == "rotate":
        m = m @ rotate(x)
    elif op == "mirror":
        m = m @ Matrix(a=-1)
    elif op == "flip":
        m = m @ Matrix(d=-1)
    elif op == "halfturn":
        m = m @ rotate(math.pi)
    elif op == "spin":
        if not x:
            raise ScriptError("旋转周期不能为零")
        m = m @ rotate(number(math.tau * t / x))
    elif op == "delay":
        t -= x
    elif op == "speed":
        t *= x
    elif op == "reverse":
        t = -t
    elif op == "freeze":
        t = x
    else:
        raise ScriptError("未知变换")
    return m, t


@dataclass(slots=True)
class Segment:
    left: float = math.inf
    top: float = math.inf
    right: float = -math.inf
    bottom: float = -math.inf
    radius: float = 0
    uses: int = 0
    scale: float = 0
    ops: list = field(default_factory=list)
    tile: tuple | None = None

    def expand(self, left, top, right, bottom, radius):
        self.left = min(self.left, left)
        self.top = min(self.top, top)
        self.right = max(self.right, right)
        self.bottom = max(self.bottom, bottom)
        self.radius = max(self.radius, radius)

    def add(self, m, part):
        x, y = m.at(*part.center)
        r = part.radius * m.norm()
        self.expand(x - r, y - r, x + r, y + r, math.hypot(x, y) + r)
        self.ops.append((m, part))

    def include(self, m, s, child):
        if child.left == math.inf:
            return
        w, h = (child.right - child.left) / 2, (child.bottom - child.top) / 2
        x, y = m.at(child.left + w, child.top + h)
        dx, dy = abs(m.a) * w + abs(m.c) * h, abs(m.b) * w + abs(m.d) * h
        r = s * child.radius
        self.expand(
            max(x - dx, m.e - r),
            max(y - dy, m.f - r),
            min(x + dx, m.e + r),
            min(y + dy, m.f + r),
            math.hypot(m.e, m.f) + r,
        )
        child.uses += 1
        self.ops.append((m, child))


class Scene:
    def __init__(self, source, options, stop=None):
        self.stop = stop
        self.options = {k: int(v) for k, v in options.items()}
        self.deadline = time.monotonic() + 90
        self.interpreter = Interpreter()
        self.root = self.interpreter.compile(source)
        self.shared = shared_nodes(self.root)
        rate = self.options["rate"]
        box = Segment()
        for i in range(self.options["period"] * rate):
            frame = self.plan(i / rate)
            box.expand(frame.left, frame.top, frame.right, frame.bottom, 0)
        if not math.isfinite(box.left):
            raise ScriptError("画面为空，请检查缩放比例或添加表情")
        self.view = (box.left, box.top, box.right, box.bottom)
        self.size = self.options["size"]
        self.zoom = (
            self.size * 0.925 / max(box.right - box.left, box.bottom - box.top, 0.01)
        )

    def check(self):
        if self.budget < 0:
            raise ScriptError("单帧超过 10000 次操作，请减少图层")
        if (10000 - self.budget) % 64 == 0:
            if self.stop and self.stop.is_set():
                raise ScriptError("渲染已停止")
            if time.monotonic() > self.deadline:
                raise ScriptError("渲染超时，请简化脚本或缩短时长")

    def plan(self, t):
        self.memo = {}
        self.post = []
        self.budget = 10000
        self.interpreter.remaining = 50000
        self.check()
        return self.segment(self.root, t)

    def segment(self, node, t):
        target = Segment()
        self.draw(target, node, Matrix(), t)
        self.post.append(target)
        return target

    def visit(self, target, node, m, t):
        self.budget -= 1
        self.check()
        s = m.norm()
        if s < 0.0001:
            return
        if not math.isfinite(s + t) or s > 1e5 or abs(m.e) + abs(m.f) > 1e6:
            raise ScriptError("变换或时间超出范围")
        if node not in self.shared:
            self.draw(target, node, m, t)
            return
        key = (node, t)
        if key not in self.memo:
            self.memo[key] = self.segment(node, t)
        target.include(m, s, self.memo[key])

    def draw(self, target, node, m, t):
        op, args = node.op, node.args
        if op == "overlay":
            for layer in args:
                self.visit(target, layer, m, t)
        elif op[0] in ("y", "n"):
            f = (math.floor(t * 120 + 0.5) % 240) / 2
            p = pose(op[0], f)
            if op.endswith("hand"):
                board = m @ p.board
                target.add(board, p.stick)
                self.visit(target, args[0], board @ p.disc, t)
                target.add(m @ p.hand, p.grip)
            elif op.endswith("face"):
                target.add(m, p.face)
            elif op.endswith("sign"):
                target.add(m, p.sign)
            else:
                target.add(m, p.ring)
                child = args[0]
                m = m @ scale(0.787).canvas()
                anchor = child
                while anchor.op == "overlay":
                    anchor = anchor.args[0]
                if anchor.op.endswith("face"):
                    x, y = pose(anchor.op[0], f).face.center
                    m = m @ shift(-x, -y).canvas()
                self.visit(target, child, m, t)
        else:
            self.visit(target, args[0], *transform(node, m, t))

    def replay(self, canvas, segment):
        for matrix, op in segment.ops:
            self.budget -= 1
            self.check()
            canvas.save()
            canvas.concat(matrix.skia())
            if isinstance(op, Part):
                for matrices, path, paints in op.paths:
                    canvas.save()
                    for m in matrices:
                        canvas.concat(m)
                    for paint in paints:
                        canvas.drawPath(path, paint)
                    canvas.restore()
            elif canvas.getTotalMatrix().getMaxScale() * op.radius >= 0.25:
                if op.tile:
                    image, rect = op.tile
                    canvas.drawImageRect(
                        image, rect, skia.SamplingOptions(skia.FilterMode.kLinear)
                    )
                else:
                    self.replay(canvas, op)
            canvas.restore()

    def cache_tiles(self):
        for seg in reversed(self.post):
            for m, op in seg.ops:
                if isinstance(op, Segment):
                    op.scale = max(op.scale, seg.scale * m.norm())
        pixels = 128 * 1024 * 1024 // 4
        count = 0
        for seg in self.post:
            if seg.uses < 2 or seg.scale * seg.radius < 0.25:
                continue
            w, h = seg.right - seg.left, seg.bottom - seg.top
            q = min(self.options["quality"] * seg.scale, 2040 / max(w, h, 0.001))
            width, height = [math.ceil((v * q + 8) / 32) * 32 for v in (w, h)]
            if pixels < width * height or count >= 256:
                continue
            pixels -= width * height
            count += 1
            surface = skia.Surface(width, height)
            canvas = surface.getCanvas()
            x, y = seg.left - 4 / q, seg.top - 4 / q
            canvas.setMatrix(Matrix(a=q, d=q, e=-x * q, f=-y * q).skia())
            self.replay(canvas, seg)
            seg.tile = (
                surface.makeImageSnapshot(),
                skia.Rect.MakeXYWH(x, y, width / q, height / q),
            )

    def frame(self, t):
        root = self.plan(t)
        root.scale = self.zoom
        self.budget = 10000
        if self.options["quality"]:
            self.cache_tiles()
        surface = skia.Surface(self.size, self.size)
        canvas = surface.getCanvas()
        left, top, right, bottom = self.view
        canvas.translate(self.size / 2, self.size / 2)
        canvas.scale(self.zoom, self.zoom)
        canvas.translate(-(right + left) / 2, -(bottom + top) / 2)
        self.replay(canvas, root)
        rgba = surface.makeImageSnapshot().toarray(
            colorType=skia.ColorType.kRGBA_8888_ColorType,
            alphaType=skia.AlphaType.kPremul_AlphaType,
        )
        mask = (rgba[:, :, 3] > 0) & (rgba[:, :, 3] < 255)
        edge = rgba[mask]
        rgba[mask, :3] = UNPREMULTIPLY[edge[:, 3:], edge[:, :3]]
        return rgba
