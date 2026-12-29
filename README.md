# CGPA Calculator

A simple web page that works out your CGPA from your courses, credits and grades. Add your courses and the result updates right away.

It runs on your own computer, and your grades stay there.

## What you can do

- Add your courses with their credits and grades
- See your CGPA, total credits and the average for each level (Foundation, Diploma and Degree)
- Change any grade or credit value to see how it affects your CGPA
- Rename or remove courses
- Mark a course as "Not graded" to leave it out
- Start again from an empty page with **Clear all**
- Switch between light and dark mode

## First-time setup

You need [Python](https://www.python.org/downloads/) installed on Windows.

**If this folder already has a `.env` folder that works, skip to the next section.**

Otherwise, open a terminal in this folder and run these two commands:

```powershell
python -m venv .env
.env\Scripts\python.exe -m pip install -r requirements.txt
```

## Start the calculator

1. Open a terminal in this folder and run:

   ```powershell
   .env\Scripts\python.exe app.py
   ```

2. Open **http://127.0.0.1:5000** in your browser.

3. Under the right level, click **Add course**, then enter its name, credits and grade.

4. When you are finished, press `Ctrl + C` in the terminal to stop it.

## Changing the code

Keep the calculator running while you edit. When you save a file, the open page refreshes by itself within a few seconds, and your courses stay in place.

If you save `app.py` with a mistake in it, the calculator may stop. Fix the mistake and start it again.

To check that everything still works after a change, run the tests:

```powershell
.env\Scripts\python.exe -m pip install -r requirements-dev.txt
.env\Scripts\python.exe -m pytest
```

The first command is only needed once.

## How the CGPA is calculated

Each grade is worth a number of points:

| Grade | S | A | B | C | D | E |
|---|---|---|---|---|---|---|
| **Points** | 10 | 9 | 8 | 7 | 6 | 4 |

1. For each course, multiply its credits by its grade points.
2. Add up the results for all courses.
3. Divide by the total number of credits.

**Example:** a 4-credit course with an S and a 2-credit course with a B

> (4 × 10 + 2 × 8) ÷ (4 + 2) = 56 ÷ 6 = **9.33**

Courses without a grade are not counted. For a repeated course, enter only the final grade.

## Your courses are saved

Your courses are saved in your browser, so they are still there next time. Each person who opens the page in their own browser starts with an empty page and sees only their own courses.

**Clear all** removes everything, and this cannot be undone.

## If something goes wrong

| Problem | What to do |
|---|---|
| The page does not open | Check that the terminal is still open and the calculator is running. |
| "Can't reach the calculator" appears | The calculator has stopped. Start it again, then refresh the page. |
| A credits box turns red | Enter a number from 0.5 to 100, in steps of 0.5. |
| Your courses are missing | Use the same browser as before. Clearing your browser data also removes saved courses. |

## What is in this folder

| Name | Purpose |
|---|---|
| `app.py` | Starts the calculator and does the calculation |
| `templates` and `static` | How the page looks and behaves |
| `requirements.txt` | What needs to be installed |