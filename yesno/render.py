"""Run the extracted upstream canvas engine in a fresh, offline page."""

import asyncio
import base64
import json
import shutil
from pathlib import Path

from playwright.async_api import Error as BrowserError
from playwright.async_api import async_playwright

from .commands import ScriptError

HERE = Path(__file__).resolve().parent
PAGE = HERE.parent / "pages" / "yesno"


def options_for(config):
    schema = json.loads((HERE.parent / "_conf_schema.json").read_text(encoding="utf-8"))
    options = {}
    for name in ("size", "period", "fps", "rate", "quality"):
        spec = schema[name]
        value = str(config.get(name, spec["default"]))
        options[name] = value if value in spec["options"] else spec["default"]
    return options


class Renderer:
    def __init__(self, config):
        self.path = str(config.get("browser_path") or "").strip()
        self.options = options_for(config)
        self.driver = None
        self.browser = None
        self.lock = asyncio.Lock()
        self.markup = (PAGE / "index.html").read_text(encoding="utf-8").split(
            "</main>", 1
        )[0] + "</main>"
        self.engine = (PAGE / "engine.js").read_text(encoding="utf-8")
        assets = ",".join(
            (PAGE / name).read_text(encoding="utf-8")
            for name in ("yes.json", "no.json")
        )
        self.engine += "\nconst assets=[" + assets + "]"
        self.export = (HERE / "export.js").read_text(encoding="utf-8")

    async def _launch(self):
        async with self.lock:
            if self.browser and self.browser.is_connected():
                return self.browser
            if not self.driver:
                self.driver = await async_playwright().start()
            chromium = self.driver.chromium
            if self.path:
                choices = [{"executable_path": self.path}]
            else:
                choices = [{}]
                for name in (
                    "chromium",
                    "chromium-browser",
                    "google-chrome",
                    "microsoft-edge",
                ):
                    if path := shutil.which(name):
                        choices.append({"executable_path": path})
                choices.extend([{"channel": "chrome"}, {"channel": "msedge"}])
            for kwargs in choices:
                try:
                    self.browser = await chromium.launch(
                        headless=True, timeout=12000, **kwargs
                    )
                    return self.browser
                except BrowserError as exc:
                    last_error = exc
            raise ScriptError(
                "无法启动浏览器，请管理员配置 browser_path 或安装 Playwright Chromium"
            ) from last_error

    async def render(self, req):
        browser = await self._launch()
        context = await browser.new_context(offline=True, service_workers="block")
        try:
            async with asyncio.timeout(90):
                page = await context.new_page()
                await page.set_content(self.markup)
                await page.add_script_tag(content=self.engine)
                result = await page.evaluate(
                    self.export,
                    {"source": req.source, "format": req.fmt, "options": self.options},
                )
                if "error" in result:
                    raise ScriptError(result["error"][:240])
                return base64.b64decode(result["data"], validate=True)
        except TimeoutError:
            raise ScriptError("渲染超时，请降低帧率或简化脚本") from None
        finally:
            await context.close()

    async def close(self):
        async with self.lock:
            try:
                if self.browser:
                    await self.browser.close()
            finally:
                if self.driver:
                    await self.driver.stop()
                self.browser = self.driver = None
