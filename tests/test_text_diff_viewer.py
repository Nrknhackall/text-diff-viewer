import tempfile
import unittest
from pathlib import Path
from text_diff_viewer import compare_files, make_diff

class DiffTests(unittest.TestCase):
    def test_changed_line(self):
        d=make_diff("one\nold\n","one\nnew\n"); self.assertIn("-old",d); self.assertIn("+new",d)
    def test_identical_empty_diff(self): self.assertEqual(make_diff("same\n","same\n"),"")
    def test_context_zero(self):
        d=make_diff("a\nb\nc\n","a\nx\nc\n",context=0); self.assertNotIn("\na\n",d); self.assertIn("-b",d)
    def test_unicode(self): self.assertIn("+東京",make_diff("京都\n","東京\n"))
    def test_final_newline_difference(self): self.assertNotEqual(make_diff("tail","tail\n"),"")
    def test_file_line_ending_difference_is_preserved(self):
        with tempfile.TemporaryDirectory() as tmp:
            before=Path(tmp)/"before.txt"; after=Path(tmp)/"after.txt"
            before.write_bytes(b"line\r\n"); after.write_bytes(b"line\n")
            diff=compare_files(before,after)
            self.assertIn("-line\r\n",diff)
            self.assertIn("+line\n",diff)
    def test_context_bounds(self):
        with self.assertRaises(ValueError): make_diff("a","b",context=-1)
    def test_file_output_and_sources_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"a.txt"; b=Path(tmp)/"b.txt"; out=Path(tmp)/"diff.txt"; a.write_text("a\n",encoding="utf-8"); b.write_text("b\n",encoding="utf-8")
            original=a.read_bytes(); diff=compare_files(a,b,out); self.assertEqual(out.read_bytes().decode("utf-8"),diff); self.assertEqual(a.read_bytes(),original)
    def test_output_cannot_replace_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"a"; b=Path(tmp)/"b"; a.write_text("a"); b.write_text("b")
            with self.assertRaisesRegex(ValueError,"overwrite"): compare_files(a,b,a)
    def test_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            a=Path(tmp)/"a"; b=Path(tmp)/"b"; a.write_bytes(b"\xff"); b.write_text("ok")
            with self.assertRaisesRegex(ValueError,"UTF-8"): compare_files(a,b)
    def test_labels(self): self.assertTrue(make_diff("a\n","b\n","left.txt","right.txt").startswith("--- left.txt"))

if __name__=="__main__": unittest.main()
