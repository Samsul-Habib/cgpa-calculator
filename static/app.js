// Handles the page only. All CGPA maths happens in Python (see app.py).
const config = JSON.parse(document.getElementById("config").textContent);
const STORAGE_KEY = "cgpa-courses";
const $ = (id) => document.getElementById(id);

let courses = loadCourses();
let latestRequest = 0;
let timer;

function loadCourses() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORAGE_KEY));
    const usable = Array.isArray(saved) && saved.every((c) =>
      c && typeof c.name === "string" && typeof c.grade === "string" &&
      config.levels.includes(c.level));
    if (usable) return saved;
  } catch { /* Storage is unavailable or damaged: start empty. */ }
  return [];
}

function saveCourses() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(courses));
  } catch { /* The page still works without saving. */ }
}

function render() {
  $("levels").replaceChildren(...config.levels.map((level) => {
    const section = $("level-template").content.cloneNode(true).firstElementChild;
    section.dataset.level = level;
    section.querySelector("h2").textContent = `${level} level`;
    const list = section.querySelector(".courses");
    list.append(...courses.filter((c) => c.level === level).map(createRow));

    section.querySelector(".add").addEventListener("click", () => {
      const course = { name: "", level, credits: 4, grade: "" };
      courses.push(course);
      const row = createRow(course);
      list.append(row);
      row.querySelector(".name").focus();
      changed();
    });
    return section;
  }));
}

function createRow(course) {
  const row = $("course-template").content.cloneNode(true).firstElementChild;
  const name = row.querySelector(".name");
  const credits = row.querySelector(".credits");
  const grade = row.querySelector(".grade");
  const remove = row.querySelector(".remove");

  const labelRow = () => {
    const label = course.name || "new course";
    name.title = course.name;
    credits.setAttribute("aria-label", `Credits for ${label}`);
    grade.setAttribute("aria-label", `Grade for ${label}`);
    remove.setAttribute("aria-label", `Remove ${label}`);
  };

  grade.add(new Option("Not graded", ""));
  config.grades.forEach((g) => grade.add(new Option(g, g)));

  name.value = course.name;
  credits.value = course.credits ?? "";
  // A grade outside the scale (such as I) counts as not graded.
  grade.value = config.grades.includes(course.grade) ? course.grade : "";
  labelRow();

  name.addEventListener("input", () => {
    course.name = name.value;
    labelRow();
    saveCourses();
  });
  credits.addEventListener("input", () => {
    course.credits = credits.value === "" ? null : Number(credits.value);
    changed();
  });
  grade.addEventListener("change", () => {
    course.grade = grade.value;
    changed();
  });
  remove.addEventListener("click", () => {
    const next = row.nextElementSibling || row.previousElementSibling;
    const focusTarget = next?.querySelector(".remove") ||
      row.closest(".level").querySelector(".add");
    courses = courses.filter((c) => c !== course);
    row.remove();
    focusTarget.focus();
    changed();
  });
  return row;
}

function changed() {
  saveCourses();
  clearTimeout(timer);
  timer = setTimeout(calculate, 120);
}

function showMessage(text) {
  $("message").textContent = text;
  $("message").hidden = !text;
  document.body.classList.toggle("stale", Boolean(text));
}

async function calculate() {
  const requestId = ++latestRequest;
  $("clear").disabled = courses.length === 0;
  if (document.querySelector(".credits:invalid")) {
    showMessage("Enter credits between 0.5 and 100, in steps of 0.5, for the highlighted course.");
    return;
  }
  try {
    const response = await fetch("/api/calculate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        courses: courses.map(({ level, credits, grade }) => ({ level, credits, grade })),
      }),
    });
    const result = await response.json();
    if (requestId !== latestRequest) return; // A newer change is on its way.
    if (!response.ok) {
      showMessage(result.error);
      return;
    }
    showMessage("");
    showResult(result);
  } catch {
    if (requestId === latestRequest) {
      showMessage("Can’t reach the calculator. Check that app.py is still running.");
    }
  }
}

function formatPoints(value) {
  return value === null ? "–" : value.toFixed(2);
}

function showResult({ overall, levels }) {
  $("cgpa").textContent = formatPoints(overall.cgpa);
  $("total-credits").textContent = overall.total_credits;
  const graded = courses.filter((c) => config.grades.includes(c.grade)).length;
  $("graded-count").textContent = `${graded} of ${courses.length}`;

  document.querySelectorAll(".level").forEach((section) => {
    const { cgpa, total_credits } = levels[section.dataset.level];
    section.querySelector(".level-stats").textContent =
      total_credits ? `${total_credits} credits, average ${formatPoints(cgpa)}` : "";
  });
}

$("clear").addEventListener("click", () => {
  if (!confirm("Remove all courses and start again? This can’t be undone.")) return;
  courses = [];
  try { localStorage.removeItem(STORAGE_KEY); } catch { /* Nothing was saved. */ }
  render();
  clearTimeout(timer);
  calculate();
});

// The starting theme is set in index.html: the saved choice, or the device setting.
function setTheme(theme) {
  document.documentElement.dataset.theme = theme;
  const label = theme === "dark" ? "Switch to light mode" : "Switch to dark mode";
  $("theme").textContent = theme === "dark" ? "☀️" : "🌙";
  $("theme").title = label;
  $("theme").setAttribute("aria-label", label);
}

$("theme").addEventListener("click", () => {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  setTheme(theme);
  try { localStorage.setItem("cgpa-theme", theme); } catch { /* Lasts until reload. */ }
});

setTheme(document.documentElement.dataset.theme);
render();
calculate();
