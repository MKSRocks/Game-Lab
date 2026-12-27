import io
import unittest
from locqa import check, cells, balanced

class Strings(unittest.TestCase):
    def codes(self, rows):
        return [x["code"] for x in check(io.StringIO("id,ja,en,limit\n"+rows))]
    def test_repeat(self):
        self.assertEqual(self.codes("x,{n}{n},{n},10"), ["TOKEN"])
    def test_reorder(self):
        self.assertEqual(self.codes("x,{n}{m},{m}{n},10"), [])
    def test_unicode(self):
        self.assertEqual(cells("a\u0301\n<b>駅</b>"), 2)
    def test_nesting(self):
        self.assertFalse(balanced("<b><i>x</b></i>"))
    def test_multiline(self):
        self.assertEqual(self.codes('x,駅,"Go,\nnow",3'), [])
    def test_key(self):
        self.assertEqual(self.codes("x,a,A,1\nx,b,B,1"), ["KEY"])
    def test_blank(self):
        self.assertEqual(self.codes("a,b,,2"), ["EMPTY"])
    def test_data(self):
        with self.assertRaises(ValueError):
            self.codes("a,b,c,bad")
    def test_schema(self):
        with self.assertRaises(ValueError):
            list(check(io.StringIO("id,en\n")))
    def test_format(self):
        self.assertEqual(self.codes("x,%1$s,%1$d,20"), ["TOKEN"])
    def test_fixtures(self):
        for name, count in [("clean",0), ("broken",5)]:
            with open(name+".csv",encoding="utf-8-sig") as f:
                self.assertEqual(len(list(check(f))), count)
