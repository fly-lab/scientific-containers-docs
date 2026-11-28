"""Run: uv run --project pipeline python -m unittest discover -s pipeline/tests"""
import unittest

from scdoc.common import TAG_RE
from scdoc.ledger import frozen_digest


class TagGrammar(unittest.TestCase):
    def test_valid(self):
        for t in ["2026.4-auto-r1", "cp2k2026.2-r1", "mmpbsa1.7.1-r1", "2026.4-cp2k2026.2-r1", "26.0-vinacarb-r1", "2-cuda12.8-r1", "10-avx2-r1"]:
            self.assertTrue(TAG_RE.match(t), t)

    def test_invalid(self):
        for t in ["latest", "26.0", "dev", "26.0-r1-rc1", "v1.0-r1", "2026.4-auto"]:
            self.assertFalse(TAG_RE.match(t), t)


class Freeze(unittest.TestCase):
    base = {"line": "x", "tag": "1-r1", "status": "published", "superseded_by": None, "n": 1}

    def test_status_and_superseded_by_may_change(self):
        a = dict(self.base)
        b = dict(self.base, status="superseded", superseded_by="1-r2")
        self.assertEqual(frozen_digest(a), frozen_digest(b))

    def test_other_changes_detected(self):
        self.assertNotEqual(frozen_digest(self.base), frozen_digest(dict(self.base, n=2)))


if __name__ == "__main__":
    unittest.main()
