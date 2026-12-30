"""Small expression interpreter for the YES/NO language. No Python evaluation."""

import math
import operator
import re
from dataclasses import dataclass

from .commands import ScriptError

NAME = r"[A-Za-z_][A-Za-z_0-9]*"
TOKEN = re.compile(rf"=>|{NAME}|\d+\.?\d*|\.\d+|\S")
DEFINITION = re.compile(rf"({NAME})\s*(?:\(([^()]*)\))?\s*=(?!>)")
PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2, ".": 3}
MATH = {"+": operator.add, "-": operator.sub, "*": operator.mul, "/": operator.truediv}
HOLE = object()


@dataclass(frozen=True, slots=True, eq=False)
class Sticker:
    op: str
    args: tuple = ()


def number(x):
    if not isinstance(x, (int, float)) or not math.isfinite(x) or abs(x) >= 1e7:
        raise ScriptError("需要绝对值小于 10000000 的有限数值")
    return x


def sticker(x):
    if not isinstance(x, Sticker):
        raise ScriptError("需要一个表情，请检查参数或最后一行")
    return x


def function(f):
    if not callable(f):
        raise ScriptError("需要一个函数，例如 y 或 n")
    return f


class Interpreter:
    def __init__(self):
        self.remaining = 50000
        self.line = 0

    def spend(self):
        self.remaining -= 1
        if self.remaining < 0:
            raise ScriptError("计算过于复杂，请减少重复和嵌套")

    def curry(self, arity, fn, bound=()):
        def call(*args):
            self.spend()
            it = iter(args)
            slots = tuple(next(it, HOLE) if x is HOLE else x for x in bound) + tuple(it)
            if len(slots) > arity:
                raise ScriptError("函数参数过多")
            if len(slots) < arity or any(x is HOLE for x in slots):
                return self.curry(arity, fn, slots)
            return fn(*slots)

        return call

    def compose(self, f, g):
        function(f)
        function(g)
        return self.curry(1, lambda x: f(g(x)))

    def repeat(self, f, count, x):
        function(f)
        if not 0 <= number(count) <= 256 or int(count) != count:
            raise ScriptError("重复次数必须是 0 到 256 的整数")
        for _ in range(int(count)):
            self.spend()
            x = f(x)
        return x

    def transform(self, op, target, *params):
        if callable(target):
            return self.curry(1, lambda x: self.transform(op, target(x), *params))
        return Sticker(op, (sticker(target), *params))

    def builtins(self):
        def overlay(*layers):
            if not layers:
                raise ScriptError("overlay 至少需要一层")
            return Sticker("overlay", tuple(map(sticker, layers)))

        def install_parts(prefix):
            face = Sticker(prefix + "face")
            arm = self.curry(1, lambda x: Sticker(prefix + "hand", (sticker(x),)))
            ring = self.curry(1, lambda x: Sticker(prefix + "ring", (sticker(x),)))
            sign = Sticker(prefix + "sign")
            env.update(
                {
                    prefix + "face": face,
                    prefix + "hand": arm,
                    prefix + "sign": sign,
                    prefix + "ring": ring,
                    prefix: self.curry(1, lambda x: overlay(face, arm(ring(x)))),
                    "yes" if prefix == "y" else "no": overlay(face, arm(sign)),
                }
            )

        env = {
            "pi": math.pi,
            "_": HOLE,
            "overlay": overlay,
            "combine": self.curry(3, lambda f, h, s: overlay(f, function(h)(s))),
            "repeat": self.curry(3, self.repeat),
            "compose": self.curry(3, lambda f, g, x: self.compose(f, g)(x)),
        }
        for name, fn in [("sin", math.sin), ("cos", math.cos), ("abs", abs)]:
            env[name] = self.curry(1, lambda x, fn=fn: fn(number(x)))
        for op in (
            "mirror",
            "flip",
            "halfturn",
            "reverse",
            "rotate",
            "scale",
            "spin",
            "move",
            "delay",
            "freeze",
            "speed",
        ):
            arity = (
                1
                if op in ("mirror", "flip", "halfturn", "reverse")
                else 3
                if op == "move"
                else 2
            )
            env[op] = self.curry(arity, lambda *a, op=op: self.transform(op, *a))
        delay = env["delay"]
        env["delay"] = lambda *a: (
            delay(HOLE, *a)
            if len(a) == 1 and isinstance(a[0], (float, int))
            else delay(*a)
        )
        env["orbit"] = env["rotate"]
        env["invert"] = env["halfturn"]
        install_parts("y")
        install_parts("n")
        return env

    def take(self, token):
        if self.tokens[self.pos] == token:
            self.pos += 1
            return True
        return False

    def need(self, token):
        if not self.take(token):
            raise ScriptError(f"缺少 {token}")

    def binary(self, op, a, b):
        if op == ".":
            return self.compose(a, b)
        if op == "/" and number(b) == 0:
            raise ScriptError("除数不能为零")
        return number(MATH[op](number(a), number(b)))

    def expression(self, minimum=0):
        """Parse into closures so time functions can be sampled on each frame."""
        token = self.tokens[self.pos]
        self.pos += 1
        if token == "(":
            result = self.expression()
            self.need(")")
        elif token in ("+", "-"):
            operand = self.expression(3)

            def result(env):
                return number(operand(env)) * (-1 if token == "-" else 1)
        elif token and (token[0].isdigit() or token.startswith(".") and len(token) > 1):
            value = number(float(token))

            def result(env):
                return value
        elif re.fullmatch(NAME, token):
            if self.take("=>"):
                body = self.expression()
                return lambda env: self.curry(1, lambda x: body({**env, token: x}))

            def result(env):
                if token not in env:
                    raise ScriptError(f"未定义的名称「{token}」")
                return env[token]
        else:
            raise ScriptError(f"无法识别「{token}」" if token else "缺少表达式")

        while self.take("("):
            args = []
            if not self.take(")"):
                args.append(self.expression())
                while self.take(","):
                    args.append(self.expression())
                self.need(")")

            def result(env, callee=result, args=args):
                return function(callee(env))(*(a(env) for a in args))

        while (level := PRECEDENCE.get(self.tokens[self.pos], 0)) > minimum:
            op = self.tokens[self.pos]
            self.pos += 1
            rhs = self.expression(level - 1 if op == "." else level)

            def result(env, left=result, right=rhs, op=op):
                return self.binary(op, left(env), right(env))

        return result

    def define(self, args, body, env):
        names = [x.strip() for x in args.split(",")] if args.strip() else []
        if len(set(names)) != len(names) or any(
            not re.fullmatch(NAME, n) for n in names
        ):
            raise ScriptError("函数参数名无效或重复")
        return self.curry(len(names), lambda *xs: body({**env, **dict(zip(names, xs))}))

    def compile(self, source):
        try:
            return self._compile(source)
        except ScriptError as exc:
            if not self.line:
                raise
            raise ScriptError(f"第 {self.line} 行 · {exc}") from None

    def _compile(self, source):
        if len(source) > 8000:
            raise ScriptError("脚本最多 8000 字符")
        env = self.builtins()
        output = None
        for self.line, raw in enumerate(source.splitlines(), 1):
            for part in raw.partition("#")[0].split(";"):
                s = part.strip()
                if not s:
                    continue
                definition = DEFINITION.match(s)
                if definition:
                    s = s[definition.end() :]
                self.tokens = TOKEN.findall(s) + [""]
                self.pos = 0
                expr = self.expression()
                if token := self.tokens[self.pos]:
                    raise ScriptError(f"多余的符号「{token}」")
                if definition and definition[2] is not None:
                    output = self.define(definition[2], expr, env)
                else:
                    output = expr(env)
                if definition:
                    env = {**env, definition[1]: output}
        return sticker(output)
