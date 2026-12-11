import unittest

from app import app
from grader import get_grade, parse_text, validate_score


class TestGrader(unittest.TestCase):
    def test_grade_boundaries(self):
        self.assertEqual(get_grade(80)[0], "A")
        self.assertEqual(get_grade(49.9)[0], "F")

    def test_invalid_scores(self):
        for bad in ("abc", -1, 101, "nan", None):
            with self.assertRaises(ValueError):
                validate_score(bad)

    def test_parse_text(self):
        results, errors = parse_text("name,score\nA,60\nB,40\nC,xx\nD", 50)
        self.assertEqual([r.passed for r in results], [True, False])
        self.assertEqual(len(errors), 2)


class TestWeb(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_check(self):
        res = self.client.post("/", data={"data": "สมชาย,85\nมานะ,49", "pass_score": "50"})
        html = res.get_data(as_text=True)
        self.assertIn("ไม่ผ่าน", html)
        self.assertIn("สมชาย", html)

    def test_escape(self):
        res = self.client.post("/", data={"data": "<script>x</script>,60", "pass_score": "50"})
        self.assertNotIn("<script>x</script>", res.get_data(as_text=True))

    def test_download(self):
        res = self.client.post("/download", data={"data": "A,60", "pass_score": "50"})
        self.assertEqual(res.mimetype, "text/csv")
        self.assertIn("A", res.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
