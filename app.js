(function () {
  "use strict";

  const data = window.STREAK_DATA;
  if (!data) {
    document.getElementById("stats").innerHTML =
      '<div class="stat"><div class="value">!</div><div class="label">Run python3 build.py first</div></div>';
    return;
  }

  const esc = (s) =>
    String(s == null ? "" : s).replace(/[&<>"']/g, (c) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c])
    );

  // ---- Theme toggle -------------------------------------------------------
  const root = document.documentElement;
  const toggle = document.getElementById("theme-toggle");
  let theme = localStorage.getItem("streak-theme") || "dark";
  const applyTheme = (value) => {
    theme = value;
    root.setAttribute("data-theme", value);
    toggle.textContent = value === "dark" ? "☀️" : "🌙";
  };
  applyTheme(theme);
  toggle.addEventListener("click", () => {
    applyTheme(theme === "dark" ? "light" : "dark");
    localStorage.setItem("streak-theme", theme);
  });

  // ---- Stat cards ---------------------------------------------------------
  const s = data.stats;
  const cards = [
    { value: `${s.days_logged}<small> / ${data.profile.goal}</small>`, label: "Days logged" },
    { value: `🔥 ${s.current_streak}`, label: "Current streak (days)", hot: true },
    { value: String(s.longest_streak), label: "Longest streak (days)" },
    { value: `${s.total_minutes}<small> min</small>`, label: `Focused time (~${s.total_hours} h)` },
  ];
  document.getElementById("stats").innerHTML = cards
    .map(
      (c) =>
        `<div class="stat${c.hot ? " hot" : ""}"><div class="value">${c.value}</div><div class="label">${esc(c.label)}</div></div>`
    )
    .join("");

  // ---- Activity heatmap (16 weeks, Monday-first) --------------------------
  const byDate = {};
  for (const e of data.entries) byDate[e.date] = e;

  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const weeks = 16;
  // End on Sunday of the current week, then walk back 16 full weeks so
  // today's cell is always included in the final column.
  const mondayIndex = (today.getDay() + 6) % 7;
  const end = new Date(today);
  end.setDate(today.getDate() + (6 - mondayIndex));
  const start = new Date(end);
  start.setDate(end.getDate() - (weeks * 7 - 1));
  const iso = (d) =>
    `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;

  const monthNames = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  let months = "";
  let columns = "";
  let lastMonth = -1;

  for (let w = 0; w < weeks; w++) {
    const first = new Date(start);
    first.setDate(start.getDate() + w * 7);
    const m = first.getMonth();
    months += `<span>${m !== lastMonth ? monthNames[m] : ""}</span>`;
    lastMonth = m;

    let col = "";
    for (let d = 0; d < 7; d++) {
      const cur = new Date(first);
      cur.setDate(first.getDate() + d);
      if (cur > today) {
        col += '<div class="hm-cell empty"></div>';
        continue;
      }
      const key = iso(cur);
      const entry = byDate[key];
      let level = 0;
      let title = "";
      if (entry) {
        level = entry.minutes >= 120 ? 3 : entry.minutes >= 60 ? 2 : 1;
        title = `Day ${entry.day} · ${key}${entry.title ? " — " + entry.title : ""}`;
      }
      col += `<div class="hm-cell lv-${level}"${title ? ` data-title="${esc(title)}" title="${esc(title)}"` : ""}></div>`;
    }
    columns += `<div class="hm-week">${col}</div>`;
  }

  document.getElementById("heatmap").innerHTML =
    `<div class="hm-months">${months}</div>` +
    '<div class="hm-main"><div class="hm-days"><span>Mon</span><span></span><span>Wed</span><span></span><span>Fri</span><span></span><span></span></div>' +
    `<div class="hm-weeks">${columns}</div></div>`;

  // ---- Roadmap phases -----------------------------------------------------
  let foundCurrent = false;
  document.getElementById("phases").innerHTML = data.phases
    .map((p) => {
      const span = p.end - p.start + 1;
      const isCurrent = !foundCurrent && p.progress < 100;
      if (isCurrent) foundCurrent = true;
      return `<div class="phase${isCurrent ? " current" : ""}">
        <div class="phase-title">${esc(p.name)}<span>${p.logged}/${span} days</span></div>
        <div class="phase-desc">${esc(p.description)}</div>
        <div class="bar"><i style="width:${p.progress}%"></i></div>
      </div>`;
    })
    .join("");

  // ---- Recent days --------------------------------------------------------
  document.getElementById("timeline").innerHTML =
    [...data.entries]
      .reverse()
      .slice(0, 15)
      .map(
        (e) => `<div class="entry">
          <span class="entry-day">DAY ${String(e.day).padStart(3, "0")}</span>
          <div>
            <div class="entry-title">${esc(e.title || "Work logged")}</div>
            <div class="entry-meta">${esc(e.date)}${
              e.repo ? ` · <span class="chip">${esc(e.repo)}</span>` : ""
            }${e.minutes ? ` · ${e.minutes} min` : ""}</div>
          </div>
        </div>`
      )
      .join("") || '<p class="muted">No days logged yet — Day 1 starts now.</p>';

  // ---- Project cards ------------------------------------------------------
  document.getElementById("projects").innerHTML = data.projects
    .map(
      (p) => `<a class="project" href="${esc(p.url)}" target="_blank" rel="noopener">
        <div class="name">${esc(p.name)} ↗</div>
        <div class="desc">${esc(p.description)}</div>
      </a>`
    )
    .join("");
})();
