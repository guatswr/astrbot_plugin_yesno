import json
import unittest
from io import BytesIO
from pathlib import Path
from threading import Event

import numpy as np
from PIL import Image

from yesno.commands import TEMPLATES, Request, ScriptError
from yesno.render import options_for, render
from yesno.scene import Scene

CASES = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
SMALL = options_for({"size": 256, "period": 1, "fps": 10, "rate": 60})


class NativeTests(unittest.TestCase):
    def test_upstream_cameras(self):
        self.assertEqual(
            list(TEMPLATES.values()), [case["source"] for case in CASES[:16]]
        )
        for index, case in enumerate(CASES, 1):
            with self.subTest(index=index):
                scene = Scene(case["source"], options_for(case["options"]))
                np.testing.assert_allclose(scene.view, case["view"], rtol=0, atol=1e-7)
                self.assertGreater(scene.frame(0.05)[:, :, 3].max(), 0)

    def test_half_frames_and_loop(self):
        scene = Scene("y(no)", SMALL)
        start = scene.frame(0)
        np.testing.assert_array_equal(start, scene.frame(2))
        self.assertFalse(np.array_equal(start, scene.frame(1 / 120)))
        np.testing.assert_array_equal(scene.frame(-1 / 120), scene.frame(239 / 120))

    def test_scripts(self):
        for a, b in [
            ("(y . n)(yes)", "y(n(yes))"),
            ("repeat(y . n,2)(no)", "y(n(y(n(no))))"),
            ("quarter=rotate(_,pi/2)\nquarter(no)", "rotate(no,pi/2)"),
            ("delay(.2)(yes)", "delay(yes,.2)"),
            ("beat(t)=sin(pi*t); rotate(no,beat)", "rotate(no,t=>sin(pi*t))"),
            ("f(x)=n(x)\ng=f\nf=y\ng(yes)", "n(yes)"),
        ]:
            with self.subTest(source=a):
                np.testing.assert_array_equal(
                    Scene(a, SMALL).frame(0.23), Scene(b, SMALL).frame(0.23)
                )

    def test_errors_and_limits(self):
        for source in (
            "",
            "y(",
            "overlay()",
            "x=1/0",
            "yes()",
            "spin(yes,0)",
            "repeat(n,257)(yes)",
            "yes.__class__",
            "a" * 8001,
            "scale(yes,0)",
            "f(x)=f(x);f(yes)",
        ):
            with self.subTest(source=source), self.assertRaises(ScriptError):
                render(Request(source, "png"), SMALL)
        with self.assertRaisesRegex(ScriptError, "第 2 行"):
            Scene("f = y\nf(oops)", SMALL)
        stop = Event()
        stop.set()
        with self.assertRaisesRegex(ScriptError, "停止"):
            render(Request("yes", "gif"), SMALL, stop)

    def test_exports_keep_transparency_and_timing(self):
        for fmt, count in (("png", 1), ("apng", 60), ("gif", 10)):
            with self.subTest(fmt=fmt):
                data = render(Request("freeze(yes,.2)", fmt), SMALL)
                with Image.open(BytesIO(data)) as img:
                    self.assertEqual(img.size, (256, 256))
                    self.assertEqual(img.n_frames, count)
                    self.assertEqual(img.format, "GIF" if fmt == "gif" else "PNG")
                    if count > 1:
                        self.assertEqual(img.info["loop"], 0)
                    for i in range(count):
                        img.seek(i)
                        if count > 1:
                            self.assertAlmostEqual(
                                img.info["duration"], 1000 / count, places=3
                            )
                        self.assertEqual(
                            img.convert("RGBA").getchannel("A").getextrema(), (0, 255)
                        )
