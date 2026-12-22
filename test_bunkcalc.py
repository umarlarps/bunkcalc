import sqlite3
import unittest
from bunkcalc import plan, save, setup


class AttendanceTests(unittest.TestCase):
    def test_margin(self):
        self.assertEqual(plan(9, 10, 75), "Can miss 2 more classes")
        self.assertEqual(plan(3, 4, 75), "Can miss 0 more classes")

    def test_recovery(self):
        self.assertEqual(plan(18, 25, 75), "Attend the next 3 classes")
        self.assertEqual(plan(2, 4, 70), "Attend the next 3 classes")

    def test_limits(self):
        self.assertIn("unreachable", plan(1, 2, 100))
        self.assertEqual(plan(0, 0, 75), "Can miss 0 more classes")

    def test_validation(self):
        for values in [(-1, 2, 75), (4, 3, 75), (2, 2, 0), (1, 2, 101)]:
            with self.assertRaises(ValueError):
                plan(*values)

    def test_update(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        setup(db)
        save(db, "Maths", 2, 3, 75)
        save(db, " maths ", 3, 4, 80)
        with self.assertRaises(ValueError):
            save(db, " ", 1, 1, 75)
        self.assertEqual(db.execute("SELECT * FROM subjects").fetchall(),
                         [("Maths", 3, 4, 80)])
