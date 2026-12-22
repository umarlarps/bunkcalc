# BunkCalc

Plan attendance by subject with Python 3.10+ and built-in SQLite.

My college's 75% minimum attendance requirement inspired BunkCalc.

Run `python bunkcalc.py` to open the menu. Choose 1 to enter a subject's
current totals, 2 to view attendance, 3 to remove a subject or 4 to exit.
Press Enter at the target prompt to keep the saved percentage or use 75%
for a new subject. Removal requires confirmation.

Example after saving Maths with 25 classes held and 18 attended:

    1. Add or update a subject
    2. View attendance
    3. Remove a subject
    4. Exit
    Choice: 2
    Maths | 18/25 (72.00%) | Target 75% | Attend the next 3 classes

The optional one-line command takes attended classes first, then classes held.
It replaces the totals and defaults to 75% unless you specify a target.

    python bunkcalc.py set Maths 18 25
    python bunkcalc.py set "Computer Science" 9 10 --target 80

Run tests with `python -m unittest -v`. Data stays in bunkcalc.db beside the script.

At 18/25, attending three consecutive classes brings you to 21/28 or 75%.
The planner compares integer totals, then uses floor division for safe absences
or rounds up for required attendance. SQLite keeps one row per subject.

Assumes equally weighted classes and an exact threshold. It cannot tell how
many classes remain in the term. Check your college's attendance rules.

Developed with OpenAI Codex assistance for a student portfolio.
