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


def show(db):
    rows = db.execute("SELECT * FROM subjects ORDER BY name").fetchall()
    if not rows:
        print("No subjects yet.")
    for name, attended, held, target in rows:
        rate = f"{100 * attended / held:.2f}%" if held else "No classes yet"
        print(f"{name} | {attended}/{held} ({rate}) | Target {target}% | "
              f"{plan(attended, held, target)}")


def number(prompt, minimum, maximum, default=None):
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        try:
            value = int(raw)
            if minimum <= value <= maximum:
                return value
        except ValueError:
            pass
        print(f"Enter a whole number from {minimum} to {maximum}.")


def menu(db):
    while True:
        print("\n1. Add or update a subject\n2. View attendance\n3. Remove a subject\n4. Exit")
        choice = input("Choice: ").strip()
        if choice == "4":
            return
        if choice == "2":
            show(db)
            continue
        if choice not in ("1", "3"):
            print("Choose 1 to 4.")
            continue

        name = input("Subject: ").strip()
        if not name:
            print("Enter a subject name.")
            continue
        row = db.execute("SELECT target FROM subjects WHERE name = ?", (name,)).fetchone()
        if choice == "1":
            held = number("Classes held: ", 0, 2**63 - 1)  # SQLite integer limit
            attended = number("Classes attended: ", 0, held)
            default = row[0] if row else 75
            target = number(f"Target % [{default}]: ", 1, 100, default)
            save(db, name, attended, held, target)
            print("Saved.")
        elif not row:
            print("Subject not found.")
        elif input(f"Remove {name}? [y/N] ").strip().lower() in ("y", "yes"):
            with db:
                db.execute("DELETE FROM subjects WHERE name = ?", (name,))
            print("Removed.")
        else:
            print("Cancelled.")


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
            show(db)
        else:
            menu(db)
    except (EOFError, KeyboardInterrupt):
        print()
    except (ValueError, OverflowError) as error:
        parser.error(str(error))
    finally:
        db.close()


if __name__ == "__main__":
    main()
