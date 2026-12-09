import tempfile
import unittest
import warnings
from pathlib import Path

from pipeline.script_parser import ScriptError, load_characters, parse_script

ROOT = Path(__file__).resolve().parents[2]


class ScriptParserTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.script = Path(self.temp.name) / "script.txt"
        self.characters = load_characters(
            ROOT / "config/characters.yaml", ROOT / "episodes/ep000_sample/meta.json")
        self.host, self.guest = list(self.characters)[:2]

    def parse(self, text, check=True):
        self.script.write_text(text, encoding="utf-8")
        return parse_script(self.script, self.characters, check_slides=check)

    def test_dialogue_defaults_and_nested_quotes(self):
        lines = self.parse(f'{self.host}「「AI」の話です」\n{self.guest}「はい！」{{笑顔}}')
        self.assertEqual(lines[0], dict(line=1, speaker=self.host, text="「AI」の話です", expression="通常", slide=None))
        self.assertEqual(lines[1]["expression"], "笑顔")

    def test_slide_inheritance_switch_and_line_numbers(self):
        slides = self.script.parent / "slides"
        slides.mkdir()
        for number in ("01", "03"):
            (slides / f"{number}.png").touch()
        lines = self.parse(f'# comment\n\n[スライド: 1]\n{self.host}「一」\n{self.guest}「二」\n[スライド: 03]\n{self.host}「三」')
        self.assertEqual([line["slide"] for line in lines], ["01", "01", "03"])
        self.assertEqual([line["line"] for line in lines], [4, 5, 7])

    def test_v2_screen_display_and_motion(self):
        pages = self.script.parent / "pages"
        pages.mkdir()
        (pages / "01.html").touch()
        lines = self.parse(f'[画面: 1]\n[表示]\n{self.host}「はい」{{通常|ぴょん}}\n'
                           f'{self.guest}「うん」{{通常|うんうん}}')
        self.assertEqual([line["slide"] for line in lines], ["01", "01"])
        self.assertEqual([line["line"] for line in lines], [3, 4])
        self.assertEqual([line["expression"] for line in lines], ["通常", "通常"])
        for motion in ("ぴょん", "びくっ", "うんうん", "かしげ", "ずいっ", "しょんぼり"):
            with self.subTest(motion=motion):
                self.assertEqual(self.parse(f'{self.host}「はい」{{通常|{motion}}}')[0]["expression"], "通常")
        with self.assertRaisesRegex(ScriptError, "未定義の動き"):
            self.parse(f'{self.host}「はい」{{通常|回転}}')
        with self.assertRaisesRegex(ScriptError, r"pages/03.html"):
            self.parse(f'[画面: 03]\n{self.host}「はい」')
        self.assertEqual(self.parse(f'[画面: 03]\n{self.host}「はい」', check=False)[0]["slide"], "03")

    def test_missing_slide_and_opt_out(self):
        text = f'[スライド: 03]\n{self.host}「はい」'
        with self.assertRaisesRegex(ScriptError, r"script.txt:1:.*03.png"):
            self.parse(text)
        self.assertEqual(self.parse(text, check=False)[0]["slide"], "03")

    def test_invalid_rows_report_source_line(self):
        for invalid in ['先生「はい」', f'{self.host}「はい」{{未定義}}', f'{self.host}「」',
                        f'{self.host}「 」', f'{self.host}「はい」{{笑顔}}余分', '[スライド: ../1]',
                        '[スライド: 0]', '[スライド: abc]', f'{self.host}: はい',
                        f'{self.host}「はい」{{}}', f'{self.host}「はい']:
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ScriptError, r"script.txt:2:"):
                self.parse('# comment\n' + invalid)

    def test_null_expression_assets_are_valid(self):
        self.characters[self.host]["expressions"]["驚き"] = None
        self.assertEqual(self.parse(f'{self.host}「え！」{{驚き}}')[0]["expression"], "驚き")

    def test_long_dialogue_warns_without_truncation(self):
        for length in (40, 41):
            text = "あ" * length
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always")
                result = self.parse(f'{self.host}「{text}」')
            self.assertEqual(result[0]["text"], text)
            self.assertEqual(len(caught), int(length > 40))
            if caught:
                self.assertIn("script.txt:1:", str(caught[0].message))

    def test_bom_crlf_comments(self):
        lines = self.parse(f'\ufeff # コメント\r\n\r\n  {self.host}「はい」  \r\n')
        self.assertEqual(lines[0]["line"], 3)

    def test_empty_script_fails(self):
        with self.assertRaisesRegex(ScriptError, r"script.txt:1:"):
            self.parse('# comment\n')

    def test_sample_cast_loads_all_five_speakers(self):
        self.assertEqual([character["role"] for character in self.characters.values()],
                         ["host", "guest", "guest", "guest", "guest"])
        lines = self.parse("\n".join(f'{speaker}「はい」' for speaker in self.characters))
        self.assertEqual([line["speaker"] for line in lines], list(self.characters))


if __name__ == "__main__":
    unittest.main()
