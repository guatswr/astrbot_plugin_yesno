"""Chat syntax and numbered templates, independent of AstrBot."""

import json
import random
import re
from dataclasses import dataclass
from pathlib import Path


class ScriptError(ValueError):
    """A message safe to return to the sender."""


TEMPLATES = json.loads(
    Path(__file__).with_name("templates.json").read_text(encoding="utf-8")
)
NAMES = list(TEMPLATES)
LAYER = re.compile(r"不对的?|[对错]的?|[ynYN]")
SEPARATOR = re.compile(r"[\s,，、。！!]+")
HELP = """YES/NO · 举牌表情
/举牌 对　或　/举牌 不对
/举牌 yny　或　/举牌 对错对
/举牌 对的对的对的不对不对不对　从外到内六层
/举牌 套娃 对的对的　强制按两层解析
/举牌 随机　随机抽一款
/举牌 模板　查看全部编号
/举牌 5　或　/举牌 左右脑互搏
/举牌 源码 5　查看模板脚本
/举牌 png 5　静态图，也支持 apng"""
SCRIPT_HELP = """
/举牌 y(no)　自定义脚本
/举牌 脚本　查看语法示例"""
MANUAL = """YES/NO 脚本示例
y(no) 让笑脸举着皱眉脸
repeat(y . n, 3)(yes) 重复套娃
overlay(yface, yhand(ysign), mirror(nhand(nsign))) 双手举牌
spin(yes, 2) 每两秒旋转一圈
f(x)=y(delay(n(x),.18)); repeat(f,4)(yes)
用换行或英文分号隔开语句，最后一行返回表情。"""


@dataclass(frozen=True)
class Request:
    source: str
    fmt: str


def template(key):
    if (
        key.isascii()
        and key.isdigit()
        and len(key) <= 3
        and 1 <= int(key) <= len(NAMES)
    ):
        key = NAMES[int(key) - 1]
    if key not in TEMPLATES:
        raise ScriptError("未找到模板，请发送 /举牌 模板 查看编号")
    return key


def nesting(text: str, *, automatic: bool = False) -> str | None:
    """Read complete words from the outside in, without swallowing script syntax."""
    layers = []
    pos = 0
    while pos < len(text):
        match = LAYER.match(text, pos)
        if not match or (automatic and match[0].isascii()):
            return None
        layers.append("y" if match[0][0] in "yY对" else "n")
        if automatic and len(layers) > 16:
            return None
        pos = match.end()
        if separator := SEPARATOR.match(text, pos):
            pos = separator.end()
    if not layers or (automatic and len(layers) < 2):
        return None
    if len(layers) > 16:
        raise ScriptError("套娃简写最多 16 层")
    source = "yes" if layers.pop() == "y" else "no"
    for layer in reversed(layers):
        source = f"{layer}({source})"
    return source


def parse(text, allow_script=True):
    text = text.strip()
    if len(text) > 8010:
        raise ScriptError("消息太长，脚本最多 8000 字符")
    if text.lower() in ("", "help", "帮助", "?", "？"):
        return HELP + (SCRIPT_HELP if allow_script else "")
    if text.lower() in ("模板", "列表", "list"):
        return "发送 /举牌 编号 或名称\n" + "\n".join(
            f"{i:02}  {n}" for i, n in enumerate(NAMES, 1)
        )
    if text.lower() in ("脚本", "script"):
        return MANUAL if allow_script else "管理员已关闭自定义脚本"
    parts = text.split(maxsplit=1)
    if parts[0].lower() in ("源码", "code"):
        if len(parts) < 2:
            return "示例：/举牌 源码 5"
        key = template(parts[1])
        return f"# {key}\n{TEMPLATES[key]}"
    fmt = "gif"
    if parts[0].lower() in ("gif", "png", "apng"):
        fmt = parts[0].lower()
        text = parts[1] if len(parts) == 2 else "yes"

    if text.lower() in ("随机", "random"):
        source = random.choice(list(TEMPLATES.values()))
    elif text.startswith("套娃"):
        source = nesting(text[2:].strip())
        if source is None:
            raise ScriptError("请按从外到内的顺序输入，例如 /举牌 套娃 对的不对对的")
    # Keep the two original template names 对的对的 and 不对不对 unambiguous.
    elif text in TEMPLATES or text.isdigit():
        source = TEMPLATES[template(text)]
    elif text.lower() in ("正确", "yes", "✅", "✔"):
        source = "yes"
    elif text.lower() in ("no", "❌", "✖"):
        source = "no"
    else:
        source = nesting(text)
        if source is None:
            if not allow_script:
                raise ScriptError("管理员已关闭自定义脚本，请使用 /举牌 模板")
            source = text
    return Request(source, fmt)
