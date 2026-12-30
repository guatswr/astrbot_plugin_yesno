"""Render YES/NO on CPU with no external processes or network access."""

import asyncio
import json
from pathlib import Path
from threading import Event

from . import encode
from .commands import Request, ScriptError
from .scene import Scene


def options_for(config):
    path = Path(__file__).resolve().parents[1] / "_conf_schema.json"
    schema = json.loads(path.read_text(encoding="utf-8"))
    options = {}
    for name in ("size", "period", "fps", "rate", "quality"):
        spec = schema[name]
        value = str(config.get(name, spec["default"]))
        options[name] = value if value in spec["options"] else spec["default"]
    return options


def render(req: Request, options, stop=None):
    try:
        scene = Scene(req.source, options, stop)
        rate = int(options["fps" if req.fmt == "gif" else "rate"])
        count = 1 if req.fmt == "png" else int(options["period"]) * rate
        frames = (scene.frame(i / rate) for i in range(count))
        if req.fmt == "gif":
            return encode.gif(frames, rate)
        return encode.png(frames, scene.size, count, rate)
    except RecursionError:
        raise ScriptError("脚本嵌套过深，请减少层数") from None
    except (OverflowError, ZeroDivisionError):
        raise ScriptError("变换或数值超出范围") from None


class Renderer:
    def __init__(self, config):
        self.options = options_for(config)
        self.stop = Event()

    async def render(self, req):
        return await asyncio.to_thread(render, req, self.options, self.stop)
