# BunkCalc

Plan attendance by subject with Python 3.10+ and built-in SQLite.

    python bunkcalc.py set Maths 18 25
    python bunkcalc.py set "Computer Science" 9 10 --target 80
    python bunkcalc.py
    python -m unittest -v

Enter attended classes first, then total classes held. Each set replaces that
subject's totals and target (default 75%). Run without arguments to list subjects.
Data stays in bunkcalc.db beside the script.

At 18/25, attending three consecutive classes brings you to 21/28 or 75%.
The planner compares integer totals, then uses floor division for safe absences
or rounds up for required attendance. SQLite keeps one row per subject.

Assumes equally weighted classes and an exact threshold. It cannot tell how
many classes remain in the term. Check your college's attendance rules.

Developed with OpenAI Codex assistance for a student portfolio.
