import asyncio
import math
import time
from collections import OrderedDict

from astrbot.api import AstrBotConfig, logger
from astrbot.api.event import AstrMessageEvent, filter
from astrbot.api.message_components import Image, Plain
from astrbot.api.star import Context, Star

from .yesno.commands import Request, ScriptError, nesting, parse
from .yesno.render import Renderer


def setting(config, key, default, low, high):
    try:
        return max(low, min(high, int(config.get(key, default))))
    except (TypeError, ValueError, OverflowError):
        return default


class GroupNestingFilter(filter.CustomFilter):
    """Check the switch before AstrBot wakes the bot for a non-command message."""

    enabled = False

    def filter(self, event: AstrMessageEvent, cfg: AstrBotConfig) -> bool:
        if not self.enabled:
            return False
        sender = event.get_sender_id()
        if sender and sender == str(event.get_self_id()):
            return False
        if any(not isinstance(part, Plain) for part in event.get_messages()):
            return False
        source = nesting(event.get_message_str().strip(), automatic=True)
        if source is None:
            return False
        event.set_extra("yesno_group_nesting", Request(source, "gif"))
        return True


class YesNoPlugin(Star):
    """发送 /举牌 帮助 查看表情制作方法。"""

    def __init__(self, context: Context, config: AstrBotConfig | None = None):
        super().__init__(context)
        config = config or {}
        self.renderer = Renderer(config)
        self.cooldown = setting(config, "cooldown", 3, 0, 300)
        self.allow_script = config.get("allow_script", True)
        # AstrBot instantiates handler filters at module registration time.
        GroupNestingFilter.enabled = config.get("auto_group_nesting", False) is True
        self.users = OrderedDict()
        self.cache = OrderedDict()
        self.cache_bytes = 0
        self.pending = {}

    def _finished(self, req, task):
        self.pending.pop(req, None)
        if task.cancelled() or task.exception():
            return
        data = task.result()
        self.cache[req] = data
        self.cache_bytes += len(data)
        while self.cache_bytes > 16 * 1024 * 1024 or len(self.cache) > 64:
            self.cache_bytes -= len(self.cache.popitem(last=False)[1])

    async def _generate(self, req, user):
        now = time.monotonic()
        remaining = self.users.get(user, 0) - now
        if remaining > 0:
            raise ScriptError(f"请等 {math.ceil(remaining)} 秒再试")
        if req not in self.cache and req not in self.pending and len(self.pending) >= 2:
            raise ScriptError("正在生成其他表情，请稍后再试")
        if self.cooldown:
            self.users[user] = now + self.cooldown
            self.users.move_to_end(user)
            while len(self.users) > 2048:
                self.users.popitem(last=False)
        if req in self.cache:
            self.cache.move_to_end(req)
            return self.cache[req]
        if req not in self.pending:
            task = asyncio.create_task(self.renderer.render(req))
            self.pending[req] = task
            task.add_done_callback(lambda t: self._finished(req, t))
        return await asyncio.shield(self.pending[req])

    async def terminate(self):
        GroupNestingFilter.enabled = False
        self.renderer.stop.set()
        tasks = list(self.pending.values())
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        self.cache.clear()
        self.cache_bytes = 0

    @filter.custom_filter(GroupNestingFilter)
    @filter.event_message_type(filter.EventMessageType.GROUP_MESSAGE)
    async def group_nesting(self, event: AstrMessageEvent):
        """群聊中直接发送中文套娃词生成 GIF。"""
        req = event.get_extra("yesno_group_nesting")
        if req is None:
            return
        try:
            data = await self._generate(
                req, (event.get_platform_id(), event.get_sender_id())
            )
        except ScriptError:
            # Rate limiting or a busy renderer should not interrupt the conversation.
            return
        except (OSError, RuntimeError, ValueError):
            logger.exception("YES/NO 群聊套娃生成失败")
            return
        yield event.chain_result([Image.fromBytes(data)])

    @filter.command("yesno", alias={"举牌"})
    async def yesno(self, event: AstrMessageEvent):
        """生成 YES/NO 表情。发送 /举牌 模板 查看所有模板。"""
        # Read the original message. The command argument parser collapses newlines.
        parts = event.get_message_str().strip().split(maxsplit=1)
        event.should_call_llm(False)
        try:
            req = parse(parts[1] if len(parts) > 1 else "", self.allow_script)
            if isinstance(req, str):
                yield event.plain_result(req)
                return
            data = await self._generate(
                req, (event.get_platform_id(), event.get_sender_id())
            )
            result = event.chain_result([Image.fromBytes(data)])
        except ScriptError as exc:
            result = event.plain_result(str(exc))
        except (OSError, RuntimeError, ValueError):
            logger.exception("YES/NO 表情生成失败")
            result = event.plain_result("表情生成失败，请稍后重试或联系管理员")
        yield result
