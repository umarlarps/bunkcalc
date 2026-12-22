import sqlite3
import unittest
from unittest.mock import patch
from bunkcalc import menu, plan, save, setup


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

    def test_menu_validation_and_update(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        setup(db)
        answers = ["9", "1", " ", "1", "Maths", "abc", "-1", "10", "11", "8",
                   "0", "101", "80", "1", "maths", "12", "9", "", "2", "4"]
        with patch("builtins.input", side_effect=answers), patch("builtins.print") as output:
            menu(db)
        output.assert_any_call("Maths | 9/12 (75.00%) | Target 80% | Attend the next 3 classes")

    def test_menu_removal(self):
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        setup(db)
        answers = ["1", "Maths", "25", "18", "", "3", "Maths", "", "2",
                   "3", " maths ", "y", "3", "Maths", "2", "4"]
        with patch("builtins.input", side_effect=answers), patch("builtins.print") as output:
            menu(db)
        output.assert_any_call("Maths | 18/25 (72.00%) | Target 75% | Attend the next 3 classes")
        output.assert_any_call("Subject not found.")
        output.assert_any_call("No subjects yet.")
