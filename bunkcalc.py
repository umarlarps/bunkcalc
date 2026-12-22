import argparse
from pathlib import Path
import sqlite3


def plan(attended, held, target):
    if not 0 <= attended <= held or not 1 <= target <= 100:
        raise ValueError("Require 0 <= attended <= held and target from 1 to 100.")
    # Compare percentages as integers so a rounded display never decides eligibility.
    margin = 100 * attended - target * held
    if margin >= 0:
        return f"Can miss {margin // target} more classes"
    if target == 100:
        return "100% is unreachable after an absence"
    gain = 100 - target
    needed = (-margin + gain - 1) // gain
    return f"Attend the next {needed} classes"


def save(db, subject, attended, held, target):
    subject = subject.strip()
    if not subject:
        raise ValueError("Enter a subject name.")
    plan(attended, held, target)
    with db:
        db.execute("""INSERT INTO subjects VALUES (?, ?, ?, ?)
                      ON CONFLICT(name) DO UPDATE SET
                      attended=excluded.attended, held=excluded.held,
                      target=excluded.target""", (subject, attended, held, target))


def setup(db):
    db.execute("""CREATE TABLE IF NOT EXISTS subjects (
        name TEXT PRIMARY KEY COLLATE NOCASE, attended INTEGER,
        held INTEGER, target INTEGER)""")


def main():
    parser = argparse.ArgumentParser(description="Show attendance or set subject totals.")
    commands = parser.add_subparsers()
    update = commands.add_parser("set", help="Replace one subject's totals")
    update.add_argument("subject")
    update.add_argument("attended", type=int)
    update.add_argument("held", type=int)
    update.add_argument("--target", type=int, default=75)
    args = parser.parse_args()
    db = sqlite3.connect(Path(__file__).with_suffix(".db"))
    try:
        setup(db)
        if hasattr(args, "subject"):
            save(db, args.subject, args.attended, args.held, args.target)
        rows = db.execute("SELECT * FROM subjects ORDER BY name").fetchall()
        if not rows:
            print("Try python bunkcalc.py set Maths 18 25")
        for name, attended, held, target in rows:
            rate = f"{100 * attended / held:.2f}%" if held else "No classes yet"
            print(f"{name} | {attended}/{held} ({rate}) | Target {target}% | "
                  f"{plan(attended, held, target)}")
    except (ValueError, OverflowError) as error:
        parser.error(str(error))
    finally:
        db.close()


if __name__ == "__main__":
    main()
