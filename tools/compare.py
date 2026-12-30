"""Compare the plugin and unmodified upstream downloads in the same Chromium."""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from yesno.commands import TEMPLATES, Request
from yesno.render import Renderer


async def main(path):
    renderer = Renderer({})
    try:
        browser = await renderer._launch()
        page = await browser.new_page()
        # Stop the preview clock so PNG captures the same t=0 on either side.
        await page.add_init_script("window.requestAnimationFrame = () => 0")
        await page.goto(path.resolve().as_uri())
        assert await page.evaluate("Object.values(samples)") == list(TEMPLATES.values())
        assert await page.evaluate("cnTitles") == list(TEMPLATES)
        cases = [Request(s, "gif") for s in TEMPLATES.values()]
        cases += [Request("(y . n . y)(no)", fmt) for fmt in ("png", "apng")]
        for idx, req in enumerate(cases, 1):
            actual = await renderer.render(req)
            await page.evaluate("s => setCode(s)", req.source)
            async with page.expect_download() as event:
                await page.evaluate(
                    "fmt => (fmt==='apng'?apngButton:$(fmt)).click()", req.fmt
                )
            expected = (await (await event.value).path()).read_bytes()
            assert expected == actual, (idx, len(expected), len(actual))
            print(f"{idx:2d} {req.fmt}: identical ({len(actual)} bytes)", flush=True)
    finally:
        await renderer.close()


if __name__ == "__main__":
    asyncio.run(main(Path(sys.argv[1])))
