import unittest

from yesno.commands import TEMPLATES, Request, ScriptError, nesting, parse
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

    def test_spoken_nesting(self):
        phrase = "对的对的对的不对不对不对"
        self.assertEqual(parse(phrase), Request("y(y(y(n(n(no)))))", "gif"))
        self.assertEqual(parse(phrase, False), parse("yyynnn"))
        self.assertEqual(
            parse("png 对的，对的 对的、不对不对不对！"), parse("png yyynnn")
        )
        self.assertEqual(parse("apng 不对的对错的"), parse("apng nyn"))
        self.assertEqual(parse("对的不对对的"), parse("yny"))
        self.assertEqual(parse("不对Y错的n"), parse("nynn"))
        self.assertEqual(parse("不对的" * 16), parse("n" * 16))
        with self.assertRaisesRegex(ScriptError, "16 层"):
            parse("不对" * 17)

    def test_template_priority(self):
        self.assertEqual(parse("对的对的"), parse("8"))
        self.assertEqual(parse("不对不对"), parse("9"))
        self.assertEqual(parse("套娃 对的对的"), parse("yy"))
        self.assertEqual(parse("套娃 不对不对", False), parse("nn"))
        for text in ("套娃", "套娃 对的不是", "套娃 不 对", "套娃 对的abc"):
            with self.assertRaises(ScriptError):
                parse(text)

    def test_automatic_group_phrases(self):
        for phrase, short in [
            ("对的对的对的不对不对不对", "yyynnn"),
            ("对的，不对的！", "yn"),
            ("对的对的", "yy"),
            ("不对不对", "nn"),
            ("错 对、错", "nyn"),
            ("不对" * 16, "n" * 16),
        ]:
            with self.subTest(phrase=phrase):
                self.assertEqual(nesting(phrase, automatic=True), parse(short).source)
        for text in (
            "",
            "对",
            "对的！",
            "不对",
            "错的",
            "yyynnn",
            "y对的",
            "对的对的不对啊",
            "他说对的对的",
            "举牌 对对",
            "y(no)",
            "对的" * 17,
        ):
            with self.subTest(text=text):
                self.assertIsNone(nesting(text, automatic=True))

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
