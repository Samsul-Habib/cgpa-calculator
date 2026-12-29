"""CGPA Calculator web app.

Run with:  .env\\Scripts\\python.exe app.py
Then open: http://127.0.0.1:5000

Visitors start with an empty page and add their own courses, which are saved
in their browser. Nothing is stored on the server.
"""

import math
import time
from pathlib import Path

from flask import Flask, Response, abort, jsonify, render_template, request

app = Flask(__name__)

LEVELS = ["Foundation", "Diploma", "Degree"]

# Grade Point Mapping
grade_points = {
    "S": 10,
    "A": 9,
    "B": 8,
    "C": 7,
    "D": 6,
    "E": 4,
}


def calculate(entries):
    """Credit-weighted average of grade points, for a list of (credits, grade)."""
    total_weighted_points = 0
    total_credits = 0

    for credits, grade in entries:
        if grade in grade_points:
            total_weighted_points += credits * grade_points[grade]
            total_credits += credits

    # There is no CGPA until at least one course has a grade.
    cgpa = total_weighted_points / total_credits if total_credits else None

    return {
        "total_credits": total_credits,
        "cgpa": None if cgpa is None else round(cgpa, 2),
    }


def valid_credits(value):
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
        and 0 < value <= 100
    )


@app.get("/")
def index():
    return render_template(
        "index.html",
        live_reload=app.debug,
        grade_points=grade_points,
        config={
            "levels": LEVELS,
            "grades": list(grade_points),
        },
    )


@app.post("/api/calculate")
def api_calculate():
    data = request.get_json(silent=True)
    rows = data.get("courses") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        return jsonify(error="Expected a list of courses."), 400

    for row in rows:
        if (
            not isinstance(row, dict)
            or not valid_credits(row.get("credits"))
            or not isinstance(row.get("grade"), str)
            or row.get("level") not in LEVELS
        ):
            return jsonify(error="A course has invalid details."), 400

    return jsonify(
        overall=calculate([(r["credits"], r["grade"]) for r in rows]),
        levels={
            level: calculate(
                [(r["credits"], r["grade"]) for r in rows if r["level"] == level]
            )
            for level in LEVELS
        },
    )


# Live reload, for development only: open pages refresh when a file is saved.
STARTED = time.time()  # Changes when app.py is saved, because the server restarts.


def files_version():
    root = Path(app.root_path)
    times = [
        path.stat().st_mtime
        for folder in ("templates", "static")
        for path in (root / folder).rglob("*")
    ]
    return f"{STARTED}-{max(times, default=0)}"


@app.get("/live-reload")
def live_reload():
    if not app.debug:
        abort(404)

    def stream():
        yield "retry: 500\n\n"
        while True:
            try:
                yield f"data: {files_version()}\n\n"
            except OSError:
                pass  # A file was being replaced while saving: check again.
            time.sleep(0.5)

    return Response(stream(), mimetype="text/event-stream")


if __name__ == "__main__":
    # debug=True restarts the server on save. Only for use on your own computer.
    app.run(host="127.0.0.1", port=5000, debug=True)
