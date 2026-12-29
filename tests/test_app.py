"""Tests for the CGPA Calculator. Run with: .env\\Scripts\\python.exe -m pytest"""

import json
import re

import pytest

from app import app, calculate


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(app, "debug", False)
    return app.test_client()


def course(credits=4, grade="S", level="Foundation"):
    return {"credits": credits, "grade": grade, "level": level}


def post(client, *courses):
    return client.post("/api/calculate", json={"courses": list(courses)})


# ---------- Calculation ----------


@pytest.mark.parametrize(
    "grade, points", [("S", 10), ("A", 9), ("B", 8), ("C", 7), ("D", 6), ("E", 4)]
)
def test_each_grade_has_the_right_points(grade, points):
    assert calculate([(4, grade)]) == {"total_credits": 4, "cgpa": points}


def test_credits_are_weighted():
    # (4 x 10 + 2 x 8) / 6 = 9.33, the README example. A plain average would be 9.
    assert calculate([(4, "S"), (2, "B")]) == {"total_credits": 6, "cgpa": 9.33}


@pytest.mark.parametrize("grade", ["", "I", "s", "F"])
def test_grades_outside_the_scale_are_skipped(grade):
    assert calculate([(4, "A"), (4, grade)]) == {"total_credits": 4, "cgpa": 9}


@pytest.mark.parametrize("entries", [[], [(4, "")]])
def test_no_graded_courses_gives_no_cgpa(entries):
    assert calculate(entries) == {"total_credits": 0, "cgpa": None}


def test_half_credits():
    # (1.5 x 10 + 1 x 7) / 2.5 = 8.8
    assert calculate([(1.5, "S"), (1, "C")]) == {"total_credits": 2.5, "cgpa": 8.8}


def test_matches_the_original_script():
    # Credits per grade from the original course list, which gave 122 and 8.56.
    entries = (
        [(4, "S")] * 8 + [(2, "S")] * 2
        + [(4, "A")] * 8 + [(3, "A")]
        + [(4, "B")] * 5 + [(2, "B")] * 2
        + [(4, "C")] * 3 + [(3, "C")]
        + [(4, "D")] * 3
    )
    assert calculate(entries) == {"total_credits": 122, "cgpa": 8.56}


# ---------- Calculation requests from the page ----------


def test_overall_and_level_results(client):
    response = post(
        client,
        course(4, "S", "Foundation"),
        course(2, "B", "Diploma"),
        course(4, "", "Diploma"),
    )
    assert response.status_code == 200
    assert response.get_json() == {
        "overall": {"total_credits": 6, "cgpa": 9.33},
        "levels": {
            "Foundation": {"total_credits": 4, "cgpa": 10},
            "Diploma": {"total_credits": 2, "cgpa": 8},
            "Degree": {"total_credits": 0, "cgpa": None},
        },
    }


def test_empty_course_list(client):
    response = post(client)
    assert response.status_code == 200
    assert response.get_json()["overall"] == {"total_credits": 0, "cgpa": None}


@pytest.mark.parametrize("credits", [0.5, 100])
def test_credit_limits_are_accepted(client, credits):
    assert post(client, course(credits)).status_code == 200


@pytest.mark.parametrize(
    "credits", [0, -1, 100.5, None, "4", True, float("nan"), float("inf")]
)
def test_invalid_credits_are_rejected(client, credits):
    response = post(client, course(credits))
    assert response.status_code == 400
    assert response.get_json()["error"]


@pytest.mark.parametrize(
    "bad_course",
    [
        course(level="Masters"),
        course(grade=None),
        course(grade=["S"]),
        {"credits": 4},
        "not a course",
    ],
)
def test_invalid_courses_are_rejected(client, bad_course):
    # One bad course rejects the request, even next to a valid one.
    assert post(client, course(), bad_course).status_code == 400


@pytest.mark.parametrize("body", ["", "not json", "[]", "{}", '{"courses": "x"}'])
def test_malformed_requests_are_rejected(client, body):
    response = client.post(
        "/api/calculate", data=body, content_type="application/json"
    )
    assert response.status_code == 400


# ---------- Page ----------


def test_page_starts_without_courses(client):
    response = client.get("/")
    assert response.status_code == 200
    html = response.get_data(as_text=True)
    config = json.loads(
        re.search(r'<script id="config"[^>]*>(.*?)</script>', html, re.S).group(1)
    )
    assert config == {
        "levels": ["Foundation", "Diploma", "Degree"],
        "grades": ["S", "A", "B", "C", "D", "E"],
    }


@pytest.mark.parametrize("name", ["app.js", "style.css"])
def test_page_files_are_served(client, name):
    assert f"/static/{name}" in client.get("/").get_data(as_text=True)
    assert client.get(f"/static/{name}").status_code == 200


# ---------- Live reload ----------


def test_live_reload_is_off_outside_debug_mode(client):
    assert client.get("/live-reload").status_code == 404
    assert "EventSource" not in client.get("/").get_data(as_text=True)


def test_live_reload_is_on_in_debug_mode(client, monkeypatch):
    monkeypatch.setattr(app, "debug", True)
    assert "EventSource" in client.get("/").get_data(as_text=True)

    response = client.get("/live-reload")
    assert response.mimetype == "text/event-stream"
    messages = response.iter_encoded()
    assert next(messages).startswith(b"retry:")
    assert next(messages).startswith(b"data: ")
    response.close()
