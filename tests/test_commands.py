import unittest

from yesno.commands import TEMPLATES, Request, ScriptError, parse
from yesno.render import options_for


class CommandTests(unittest.TestCase):
    def test_templates(self):
        self.assertEqual(len(TEMPLATES), 16)
        for i, (key, source) in enumerate(TEMPLATES.items(), 1):
            self.assertEqual(parse(str(i)), Request(source, "gif"))
            self.assertEqual(parse(key), parse(str(i)))
            self.assertEqual(parse(f"源码 {i}"), f"# {key}\n{source}")
        self.assertIn("16  柯里化", parse("模板"))
        self.assertIn(parse("随机").source, TEMPLATES.values())

    def test_aliases_and_formats(self):
        self.assertEqual(parse("对"), parse("yes"))
        self.assertEqual(parse("不对"), parse("no"))
        self.assertEqual(parse("png 对错对"), Request("y(n(yes))", "png"))
        self.assertEqual(parse("APNG yny"), Request("y(n(yes))", "apng"))
        self.assertEqual(parse("gif 5"), parse("左右脑互搏"))

    def test_multiline(self):
        code = "pair = y . n\nrepeat(pair, 3)(yes)"
        self.assertEqual(parse(code), Request(code, "gif"))

    def test_invalid_inputs(self):
        for text in ("0", "17", "源码 0", "y" * 17, "?" * 9000):
            with self.assertRaises(ScriptError):
                parse(text)

    def test_script_switch(self):
        self.assertEqual(parse("yny", False), parse("yny"))
        self.assertEqual(parse("5", False), parse("5"))
        with self.assertRaises(ScriptError):
            parse("gif spin(yes, 2)", False)

    def test_defaults(self):
        self.assertEqual(
            options_for({}),
            {"size": "384", "period": "2", "quality": "2", "rate": "60", "fps": "20"},
        )
        self.assertEqual(options_for({"fps": 99, "size": None}), options_for({}))
        self.assertEqual(options_for({"quality": 0})["quality"], "0")
