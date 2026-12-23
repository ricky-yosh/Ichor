"""Exercise CI rejection paths against the checked-in lock and native verdict schema."""

import unittest

import check


class Policy(unittest.TestCase):
    def test_lock(self):
        lock = (check.ROOT / "package.lock").read_text()
        check.validate_lock(lock)
        for before, after in (
            (check.PLAN["source"], "0" * 40),
            ("blake3:", "invalid:"),
            ('"pkg/verify"', '"pkg/other"'),
            ("test_only: true", "test_only: false"),
            ("test_only: true", ""),
        ):
            with self.subTest(before=before, after=after), self.assertRaises(ValueError):
                check.validate_lock(lock.replace(before, after))

    def test_incomplete_verdict(self):
        result = dict(ok=True, exit_code=0, picked=1, executed=1, passed=1,
                      failed=0, skipped=0, cached=0, refused=0, omitted=0)
        check.require_fresh(result, 1)
        for key, original in result.items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                check.require_fresh(dict(result, **{key: 1 - original}), 1)
        with self.assertRaises(ValueError):
            check.require_fresh(result, 2)
        with self.assertRaises(ValueError):
            check.require_fresh(dict(result, picked=0, executed=0, passed=0), 0)


if __name__ == "__main__":
    unittest.main()
