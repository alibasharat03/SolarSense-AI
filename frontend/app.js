const paths = {
  dashboard: "M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z",
  analysis: "M2 12h5l3-9 4 18 3-9h5",
  bot: "M12 2v4m-7 1h14q2 0 2 2v9q0 2-2 2H5q-2 0-2-2V9q0-2 2-2ZM8 12v2m8-2v2M1 12v3m22-3v3m-13 2h4",
  bell: "M18 9a6 6 0 0 0-12 0c0 5-2.5 6-2.5 8h17C20.5 15 18 14 18 9ZM10 20q2 3 4 0M12 2v1",
  help: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM9 9a3 3 0 1 1 5 2.2Q12 12.5 12 14M12 17h.01",
  info: "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM12 11v6M12 7h.01",
  calendar:
    "M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2ZM3 10h18M8 3v4m8-4v4M7 14h2m3 0h1m3 0h1M7 17h2m3 0h1",
  panel: "M5 5h14l3 12H2ZM4 11h16M10 5 9 17m5-12 1 12m-3 0v4m-5 0h10",
  bolt: "m14 2-11 12h8l-1 8 11-13h-8Z",
  warning:
    "M10.5 4a1.75 1.75 0 0 1 3 0l8.3 14a1.8 1.8 0 0 1-1.6 2.8H3.8A1.8 1.8 0 0 1 2.2 18ZM12 9v5m0 3h.01",
  database:
    "M20 6a8 3.5 0 1 1-16 0 8 3.5 0 1 1 16 0ZM4 6v12a8 3.5 0 0 0 16 0V6M4 12a8 3.5 0 0 0 16 0",
  download: "M12 3v12m-5-5 5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4",
  down: "m6 9 6 6 6-6",
  next: "m9 6 6 6-6 6",
  back: "m15 6-6 6 6 6",
  close: "m6 6 12 12m0-12L6 18",
  menu: "M3 6h18M3 12h18M3 18h18",
  list: "M8 5h13M8 12h13M8 19h13M3 5h.3M3 12h.3M3 19h.3",
  code: "m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16",
  scan: "M3 8V5q0-2 2-2h3m8 0h3q2 0 2 2v3M3 16v3q0 2 2 2h3m8 0h3q2 0 2-2v-3M6 12h3l2-4 2 8 2-4h3",
  send: "m3 4 18 8-18 8 3-8ZM6 12h15",
  refresh: "M20 11a8 8 0 1 0-2 7m2-14v7h-7",
  chart: "M4 18V9m5 9V4m6 14v-6m5 6V6",
};
const icon = (key, extra = "") =>
  `<svg class="ico ${extra}" aria-hidden="true" viewBox="0 0 24 24"><path d="${paths[key]}"/></svg>`;
const escapeHTML = (v) =>
  String(v).replace(
    /[&<>"']/g,
    (s) =>
      ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[
        s
      ],
  );
const fmt = (x, d = 0) =>
  x.toLocaleString("en-US", {
    minimumFractionDigits: d,
    maximumFractionDigits: d,
  });
const mean = (a) => a.reduce((x, y) => x + y, 0) / a.length;
const date = (s) =>
  new Date(s.slice(0, 10) + "T12:00:00").toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
  });
const select = (id, label, options, value, ic = "") =>
  `<label class="control">${ic ? icon(ic, "first") : ""}<select data-select="${id}" aria-label="${label}">${options.map(([k, v]) => `<option value="${escapeHTML(k)}" ${String(value) === String(k) ? "selected" : ""}>${escapeHTML(v)}</option>`).join("")}</select>${icon("down")}</label>`;
const dot = (c) => `<i class="dot" style="--dot:${c}"></i>`;
const status = (b) =>
  `<span class="badge ${b ? "bad" : ""}"><i class="dot"></i>${b ? "Flagged" : "Normal"}</span>`;
const brand = `<svg viewBox="0 0 40 40" aria-hidden="true"><g stroke="#f6a51f" stroke-linecap="round" stroke-width="2.6" fill="none"><path d="M20 2v4M7 7l3 3m20 0 3-3M2 18h4m28 0h4"/></g><path fill="#ffba2f" d="M10 19a10 10 0 0 1 20 0"/><path fill="#14975a" d="M6 20h28l5 15H1Z"/><path stroke="white" stroke-width="1.5" d="m15 19-2 17m12-17 2 17M2 27h36"/><path stroke="#147b50" stroke-linecap="round" stroke-width="2.3" d="M15 38h10"/></svg>SolarSense<span>AI</span>`;
const pages = [
  "Dashboard",
  "Sensor analysis",
  "AI assistant",
  "Alert center",
  "Readings",
  "How it works",
];
const symbols = ["dashboard", "analysis", "bot", "bell", "list", "help"];
const green = "#1bad70",
  orange = "#ff9e48",
  purple = "#8970e1";
const fields = [
  "Irradiation",
  "Ambient temperature (°C)",
  "Module temperature (°C)",
  "Actual AC power",
];
const keys = [
  "IRRADIATION",
  "AMBIENT_TEMPERATURE",
  "MODULE_TEMPERATURE",
  "AC_POWER",
];
const repository = "https://github.com/alibasharat03/SolarSense-AI";
const demoInputs = [0.8, 30, 45, 200];
function sparkline(values, id, color) {
  const v = values.length < 2 ? [0, 0] : values;
  const lo = Math.min(...v),
    range = Math.max(...v) - lo || 1;
  const pts = v.map((x, i) => [
    (i * 94) / (v.length - 1) + 3,
    30 - (25 * (x - lo)) / range,
  ]);
  const line = pts.reduce((s, [x, y], i) => {
    if (!i) return "M" + x + " " + y;
    const [a, b] = pts[i - 1],
      mid = (a + x) / 2;
    return s + `C${mid} ${b} ${mid} ${y} ${x} ${y}`;
  }, "");
  return `<svg aria-hidden="true" viewBox="0 0 100 42" preserveAspectRatio="none" class="spark"><defs><linearGradient id="sp${id}" x2="0" y2="1"><stop stop-color="${color}" stop-opacity=".28"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs><path d="${line}V42H3Z" fill="url(#sp${id})"/><path d="${line}" stroke="${color}" stroke-width="2.1" fill="none" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>`;
}

// sklearn converts features to float32 before tree traversal.
export function infer(model, input) {
  const x = input.map(Math.fround);
  const power = model.coef.reduce(
    (p, c, i) => p + c * input[i],
    model.intercept,
  );
  let depth = 0;
  for (const tree of model.trees) {
    let n = tree[0];
    while (Array.isArray(n)) n = tree[x[n[0]] <= n[1] ? n[2] : n[3]];
    depth += n;
  }
  const score =
    -(2 ** (-depth / (model.normalizer * model.trees.length))) - model.offset;
  return {
    expected_ac_power: Math.max(0, Math.round(power * 100) / 100),
    actual_ac_power: input[3],
    anomaly_score: score,
    is_anomaly: score < 0,
  };
}
function search(notes, prompt) {
  const ignored = new Set([
    "what",
    "does",
    "from",
    "that",
    "when",
    "this",
    "with",
    "have",
    "about",
    "which",
    "help",
    "will",
    "should",
    "cause",
    "affect",
    "output",
    "causes",
  ]);
  const terms = new Set(
    (prompt.toLowerCase().match(/[a-z]{4,}/g) || []).filter(
      (t) => !ignored.has(t),
    ),
  );
  const matches = notes
    .map((text) => [
      text,
      [...terms].filter((t) => text.toLowerCase().includes(t.replace(/s$/, "")))
        .length,
    ])
    .filter((x) => x[1])
    .sort((a, b) => b[1] - a[1]);
  return matches.length
    ? matches
        .slice(0, 2)
        .map((x) => x[0])
        .join("\n\n")
    : "I could not find that in the solar notes. Try asking about dust, shading, module temperature or inverter faults.";
}
function exportFile(content, name, type) {
  const a = document.createElement("a"),
    url = URL.createObjectURL(new Blob([content], { type }));
  a.href = url;
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
function csv(rows) {
  return rows
    .map((r) =>
      r
        .map((value) => {
          let s = String(value ?? "");
          if (typeof value === "string" && /^\s*[=+@-]/.test(s)) s = "'" + s;
          return '"' + s.replaceAll('"', '""') + '"';
        })
        .join(","),
    )
    .join("\r\n");
}

export function mount(root, data, bridge = null) {
  const q = (sel) => root.querySelector(sel);
  const rows = data.rows.map(
    ([ts, id, ac, exp, ir, ambient, moduleTemp, bad], index) => ({
      ts,
      id,
      ac,
      exp,
      bad,
      index,
      input: [ir, ambient, moduleTemp, ac],
    }),
  );
  const dates = [...new Set(rows.map((r) => r.ts.slice(0, 10)))].sort();
  const ids = [...new Set(rows.map((r) => r.id))].sort();
  const names = (id) =>
    "Inverter " + String(ids.indexOf(id) + 1).padStart(2, "0");
  let page = data.openAssistant ? 2 : 0,
    range = "week",
    unit = "all",
    filter = "all",
    offset = 0,
    plot = "hour",
    hidden = -1,
    form = demoInputs,
    report = null,
    messages = [],
    alerts = data.alerts || [],
    busy = "",
    error = "",
    sort = "new",
    original = null;
  const local = !bridge,
    mode = data.mode || "local";
  const nav = (i) =>
    `<button data-page="${i}" class="${page === i ? "active" : ""}" ${page === i ? 'aria-current="page"' : ""}>${icon(symbols[i])}${pages[i]}${i === 3 && (!local ? alerts.length : flagged().length) ? `<span class="count">${local ? flagged().length : alerts.length}</span>` : ""}</button>`;
  const dateOptions = [
    ["week", "Jun 11 – 17, 2020"],
    ["three", "Jun 15 – 17, 2020"],
    ...[...dates].reverse().map((d) => [d, date(d) + ", 2020"]),
  ];
  const units = () =>
    select(
      "unit",
      "Filter by inverter",
      [["all", "All inverters"], ...ids.map((id) => [id, names(id)])],
      unit,
    );
  const selected = () =>
    rows.filter(
      (r) =>
        (range === "week" ||
          (range === "three"
            ? r.ts >= dates.at(-3)
            : r.ts.startsWith(range))) &&
        (unit === "all" || unit === r.id),
    );
  const flagged = () => selected().filter((r) => r.bad);
  const items = () =>
    selected()
      .filter((r) => filter === "all" || r.bad === (filter === "bad"))
      .sort((a, b) =>
        sort === "new"
          ? b.index - a.index
          : sort === "old"
            ? a.index - b.index
            : Math.abs(b.ac - b.exp) - Math.abs(a.ac - a.exp),
      );
  const exportBtn = `<button class="plain" data-do="csv">${icon("download")}Export CSV</button>`;
  const section = (heading, desc) =>
    `<h2>${heading}</h2><p class="sub">${desc}</p>`;
  const info = (v) =>
    `<button class="info" aria-label="More information" data-do="${v}">${icon("info")}</button>`;
  function shell() {
    root.innerHTML = `<div class="layout">
   <button class="veil" data-do="menu" aria-label="Close navigation"></button>
   <aside class="sidebar"><button class="brand" data-page="0" aria-label="SolarSense AI home">${brand}</button>
   <div class="eyebrow">Workspace</div><nav aria-label="Workspace">${[0, 1, 2, 3, 4].map(nav).join("")}</nav>
   <div class="eyebrow">Resources</div><nav aria-label="Resources">${nav(5)}<a href="${repository}" target="_blank" rel="noopener">${icon("code")}GitHub</a></nav>
   <div class="sideEnd"><div class="dataMode"><b>${icon("database")}Historical data</b>Explore readings from June 2020. No live equipment is connected.</div>
   <div class="sideFoot">${mode === "gemini" ? "Gemini configured" : local ? "Interactive demo" : mode === "offline" ? "Services unavailable" : "Local ML & search"}</div></div></aside>
   <main><header><button class="menu square" data-do="menu" aria-label="Open navigation">${icon("menu")}</button><h1>${pages[page]}</h1>
   ${[0, 4].includes(page) || (page === 3 && local) ? select("range", "Historical period", dateOptions, range, "calendar") : ""}
   <button class="square" aria-label="View alerts" data-page="3">${icon("bell")}${(local ? flagged() : alerts).length ? "<i></i>" : ""}</button>
   <button class="plant" data-do="plant">${icon("panel")}Plant 1</button></header>
   <div class="content"><div id="view"></div><footer><span>SolarSense AI &nbsp;·&nbsp; Plant 1 historical simulation</span><a href="${repository}" target="_blank" rel="noopener">Project on GitHub</a></footer></div>
   </main><dialog aria-labelledby="popup"></dialog></div>`;
    q("#view").innerHTML = [
      dashboard,
      analysis,
      assistant,
      alertsView,
      readings,
      help,
    ][page]();
    if (page === 0) drawChart();
    if (page === 2) {
      const el = q(".messages");
      el.scrollTop = el.scrollHeight;
    }
  }
  function dashboard() {
    const a = selected(),
      bad = a.filter((r) => r.bad).length,
      n = a.length;
    const groups = Object.values(
      Object.groupBy(a, (r) =>
        range === "three" || range === "week"
          ? r.ts.slice(0, 13)
          : r.ts.slice(0, 16),
      ),
    );
    const sample = groups.filter(
      (_, i) => i % Math.max(1, Math.floor(groups.length / 14)) === 0,
    );
    const daily = Object.values(Object.groupBy(a, (r) => r.ts.slice(0, 10)));
    const byInverter = Object.values(Object.groupBy(a, (r) => r.id));
    const inputSeries = daily.length > 1 ? daily : groups;
    const outputSeries = byInverter.length > 1 ? byInverter : sample;
    const values = [
      [
        "Sensor readings",
        fmt(n),
        "Daylight records",
        "analysis",
        "#159e66",
        "#e4f7ed",
        inputSeries.map((g) => g.length),
        "records",
      ],
      [
        "Avg. AC power",
        fmt(mean(a.map((r) => r.ac)), 1),
        "Dataset units",
        "bolt",
        "#4c88e9",
        "#e9f2ff",
        sample.map((g) => mean(g.map((r) => r.ac))),
        "power",
      ],
      [
        "Flagged readings",
        fmt(bad),
        fmt((bad / n) * 100, 2) + "% of readings",
        "warning",
        "#ef8b32",
        "#fff1df",
        inputSeries.map((g) => g.filter((r) => r.bad).length),
        "flagged",
      ],
      [
        "Inverters",
        new Set(a.map((r) => r.id)).size,
        "In selection",
        "panel",
        "#9265da",
        "#f2ecff",
        outputSeries.map((g) => mean(g.map((r) => r.ac))),
        "inverters",
      ],
    ];
    return `<section class="hero"><img class="scene" alt="" src="${data.art || "./solar.svg"}"><h2>Solar plant overview</h2><p>Track power generation and investigate unusual readings.</p><button class="btn" data-page="1">${icon("scan")}Analyze reading</button></section>
   <div class="kpis">${values.map(([name, value, sub, ic, color, tint, series, action], i) => `<button class="kpi" data-do="${action}" style="--tint:${tint};--accent:${color}"><span>${icon(ic)}${name}</span><strong>${value}</strong><small>${sub}</small>${sparkline(series, i, color)}</button>`).join("")}</div>
   <div class="charts"><section class="card trend"><div class="row"><h2>Power generation</h2>${select(
     "plot",
     "Group chart by",
     [
       ["hour", "Time of day"],
       ["day", "By date"],
     ],
     plot,
   )}</div>
   <div class="legend">${["Actual power", "Expected power"].map((v, i) => `<button data-line="${i}" aria-pressed="${hidden !== i}">${dot(i ? purple : green)}${v}</button>`).join("")}${info("power")}</div>
   <div class="graph" tabindex="0" role="img" aria-label="Mean AC power by ${plot === "hour" ? "time of day" : "day"}. Use left and right keys to inspect values."></div></section>
   <section class="card"><div class="row"><h2>Reading health</h2>${info("health")}</div>
   <div class="ring"><svg viewBox="0 0 120 120" aria-hidden="true"><circle cx="60" cy="60" r="50" fill="none" stroke="${green}" stroke-width="12"/><circle cx="60" cy="60" r="50" fill="none" stroke="${orange}" pathLength="100" stroke-width="12" stroke-dasharray="${(100 * bad) / n} 100"/></svg>
   <div class="ringLabel"><strong>${fmt(100 * (1 - bad / n), 1)}%</strong><small>Normal</small></div></div>
   <div class="breakdown"><button data-do="normal">${dot(green)}Normal <b>${fmt(n - bad)}</b></button><button data-do="flagged">${dot(orange)}Flagged <b>${fmt(bad)}</b></button></div></section></div>
   <section class="card"><div class="row"><h2>Recent readings</h2><div class="actions">${units()}${exportBtn}<button class="link" data-do="records">View all</button></div></div>${table(items().slice(0, 5))}</section>`;
  }
  function drawChart() {
    const graph = q(".graph"),
      a = selected(),
      byDay = plot === "day";
    const groups = Object.entries(
      Object.groupBy(a, (r) =>
        byDay ? r.ts.slice(0, 10) : r.ts.slice(11, 16),
      ),
    ).sort(([x], [y]) => x.localeCompare(y));
    const labels = groups.map(([t]) => (byDay ? date(t) : t));
    const series = ["ac", "exp"].map((k) =>
      groups.map(([, g]) => mean(g.map((r) => r[k]))),
    );
    const mx = Math.max(...series.flat()),
      step = Math.max(25, Math.ceil(mx / 4 / 50) * 50);
    const left = 46,
      right = 14,
      top = 10,
      bottom = 29;
    const x = (i) =>
        labels.length === 1 ? 50 : (100 * i) / (labels.length - 1),
      y = (v) => 100 - (25 * v) / step;
    let svg = "",
      axes = "";
    for (let i = 0; i <= 4; i++) {
      svg += `<path d="M0 ${i * 25}h100" stroke="#e4ebea" stroke-dasharray="4 4" vector-effect="non-scaling-stroke"/>`;
      axes += `<span class="axis" style="right:calc(100% - 35px);top:calc(${i * 25}% + ${top - ((top + bottom) * i) / 4}px);transform:translateY(-50%)">${fmt((4 - i) * step)}</span>`;
    }
    const ticks = Math.min(root.clientWidth < 540 ? 4 : 7, labels.length);
    for (let i = 0; i < ticks; i++) {
      const idx =
          ticks === 1 ? 0 : Math.round(((labels.length - 1) * i) / (ticks - 1)),
        pct = x(idx) / 100;
      axes += `<span class="axis" style="left:calc(${100 * pct}% + ${left - pct * (left + right)}px);bottom:0;transform:translateX(-50%)">${labels[idx]}</span>`;
    }
    series.forEach((values, j) => {
      if (j === hidden) return;
      let line = "M0 " + y(values[0]);
      for (let i = 1; i < values.length; i++) {
        const mid = (x(i - 1) + x(i)) / 2;
        line += `C${mid} ${y(values[i - 1])} ${mid} ${y(values[i])} ${x(i)} ${y(values[i])}`;
      }
      if (values.length === 1) line = `M0 ${y(values[0])}H100`;
      if (j === 0)
        svg += `<defs><linearGradient id="wash" x2="0" y2="1"><stop stop-color="${green}" stop-opacity=".21"/><stop offset="1" stop-color="${green}" stop-opacity=".01"/></linearGradient></defs><path d="${line}V100H0Z" fill="url(#wash)"/>`;
      svg += `<path d="${line}" fill="none" stroke="${j ? purple : green}" stroke-width="2.6" ${j ? 'stroke-dasharray="6 5"' : ""} stroke-linecap="round" vector-effect="non-scaling-stroke"/>`;
    });
    graph.innerHTML =
      axes +
      `<svg viewBox="0 0 100 100" preserveAspectRatio="none" style="left:${left}px;top:${top}px;width:calc(100% - ${left + right}px);height:calc(100% - ${top + bottom}px)">${svg}<path id="guide" stroke="#879e96" vector-effect="non-scaling-stroke"/></svg><div class="tooltip" hidden></div>`;
    const tip = q(".tooltip"),
      guide = q("#guide");
    let cursor = 0;
    function highlight(index) {
      cursor = Math.max(0, Math.min(labels.length - 1, index));
      const pos = left + (x(cursor) * (graph.clientWidth - left - right)) / 100;
      guide.setAttribute("d", `M${x(cursor)} 0v100`);
      tip.style.left =
        Math.max(
          0,
          Math.min(
            graph.clientWidth - 154,
            pos > graph.clientWidth * 0.55 ? pos - 157 : pos + 10,
          ),
        ) + "px";
      tip.innerHTML =
        `<b>${labels[cursor]}</b>` +
        series
          .map((s, i) =>
            hidden === i
              ? ""
              : `<br>${i ? "Expected" : "Actual"} &nbsp;${fmt(s[cursor], 2)}`,
          )
          .join("");
      tip.hidden = false;
    }
    graph.onpointermove = (e) =>
      highlight(
        Math.round(
          ((labels.length - 1) *
            (e.clientX - graph.getBoundingClientRect().left - left)) /
            (graph.clientWidth - left - right),
        ),
      );
    graph.onpointerleave = graph.onblur = () => {
      guide.removeAttribute("d");
      tip.hidden = true;
    };
    graph.onkeydown = (e) => {
      if (["ArrowLeft", "ArrowRight"].includes(e.key)) {
        e.preventDefault();
        highlight(cursor + (e.key === "ArrowLeft" ? -1 : 1));
      }
    };
  }
  function table(list) {
    if (!list.length)
      return '<div class="empty">No matching readings. Change the date, inverter or status filter.</div>';
    return `<div class="scroll"><table><thead><tr><th>Date & time</th><th>Inverter</th><th>Actual power</th><th>Expected</th><th>Status</th><th></th></tr></thead><tbody>${list.map((r) => `<tr><td>${date(r.ts)} · ${r.ts.slice(11, 16)}</td><td title="${escapeHTML(r.id)}">${names(r.id)}</td><td>${fmt(r.ac, 2)}</td><td>${fmt(r.exp, 2)}</td><td>${status(r.bad)}</td><td><button class="link" data-index="${r.index}">Inspect</button></td></tr>`).join("")}</tbody></table></div>`;
  }
  function paged(list) {
    const end = Math.min(offset + 10, list.length);
    return (
      table(list) +
      (list.length
        ? `<div class="row pagination"><span class="muted">${fmt(offset + 1)}–${fmt(end)} of ${fmt(list.length)} readings</span><div class="actions"><button class="square" data-do="prev" aria-label="Previous page" ${offset === 0 ? "disabled" : ""}>${icon("back")}</button><button class="square" data-do="next" aria-label="Next page" ${end === list.length ? "disabled" : ""}>${icon("next")}</button></div></div>`
        : "")
    );
  }
  const sortOptions = () =>
    select(
      "sort",
      "Sort readings",
      [
        ["new", "Newest first"],
        ["old", "Oldest first"],
        ["gap", "Largest power gap"],
      ],
      sort,
    );
  function readings() {
    return `<div class="card"><div class="row">${section("Reading history", "Compare actual and expected AC power in the original dataset units.")}${exportBtn}</div><div class="actions space">${units()}${select(
      "filter",
      "Reading status",
      [
        ["all", "All statuses"],
        ["bad", "Flagged"],
        ["normal", "Normal"],
      ],
      filter,
    )}${sortOptions()}<button class="link" data-do="reset">Reset filters</button></div>${paged(items())}</div>`;
  }
  function alertsView() {
    if (local)
      return `<section class="card">${section("Flagged readings", "This demo shows historical outliers. A flag calls for a closer look and does not confirm a fault.")}<div class="actions space">${units()}${sortOptions()}${exportBtn}</div>${paged(items().filter((r) => r.bad))}</section>`;
    return `<section class="card"><div class="row">${section("Monitoring alerts", "Saved by n8n when monitoring detects an outlier. Updates every 15 seconds.")}<div class="actions"><button class="plain" data-do="refresh">${icon("refresh")}Refresh</button>${exportBtn}</div></div>
  ${error ? notice(error) : ""}${!alerts.length ? '<div class="empty">No alerts saved yet. Manual analyses do not create alerts.</div>' : ""}
  ${[...alerts]
    .reverse()
    .slice(0, 50)
    .map(
      (a) =>
        `<details><summary>${escapeHTML(a.status)} · ${escapeHTML(new Date(a.timestamp).toLocaleString())}</summary><p class="sub">Score ${fmt(a.anomaly_score, 6)}</p><p class="prose">${escapeHTML(a.message)}</p></details>`,
    )
    .join(
      "",
    )}${alerts.length > 50 ? '<p class="sub">Showing 50 recent alerts. Export for the complete history.</p>' : ""}</section>`;
  }
  const notice = (s) => `<p class="caution" role="status">${escapeHTML(s)}</p>`;
  const measurement = (title, v) =>
    `<div><small>${title}</small><b>${v}</b></div>`;
  function analysis() {
    const model = report?.model;
    return `<div class="card">${section("Analyze a sensor reading", "Enter daylight measurements or choose a sample. Use the irradiation and AC power scale from the historical dataset.")}
   <div class="quick"><button class="plain" data-do="sample">Low power sample</button><button class="plain" data-do="typical">Normal sample</button><button class="link" data-page="4">Browse readings</button></div></div>
   <div class="grid2"><section class="card"><h2>Sensor inputs</h2><form id="reading">
   <div class="formGrid">${fields.map((f, i) => `<label class="field">${f}<input name="${i}" type="number" step="any" required min="${i === 0 ? 0.000000001 : i === 3 ? 0 : -1e9}" max="1000000000" value="${Number(form[i])}"></label>`).join("")}</div>
   <button class="btn" ${busy ? "disabled" : ""}>${icon("scan")}${busy ? "Working…" : "Analyze reading"}</button></form><p class="muted space">${mode === "gemini" ? (local ? "Analysis runs locally. Choose Ask Gemini to send this result and your measurements to Google." : "Measurements are sent to Gemini. Use demo data only.") : "Results use the project’s trained regression and Isolation Forest models."}</p></section>
   <section class="card" aria-live="polite"><div class="row"><h2>Performance report</h2>${model ? status(model.is_anomaly) : ""}</div>
    ${
      model
        ? `<div class="result">${measurement("Actual AC power", fmt(model.actual_ac_power, 2))}${measurement("Expected AC power", fmt(model.expected_ac_power, 2))}${measurement("Power difference", fmt(model.actual_ac_power - model.expected_ac_power, 2))}${measurement("Anomaly score", model.anomaly_score.toPrecision(5))}</div>
    <p class="muted">A negative score means this reading stands out from the training data.</p>`
        : ""
    }
    ${report?.text ? `<p class="prose">${escapeHTML(report.text)}</p><button class="plain" data-do="report">${icon("download")}Download report</button>` : ""}
    ${local && mode === "gemini" && model ? '<button class="btn space" data-do="explain">Ask Gemini about this result</button>' : ""}
    ${error ? notice(error) : ""}${!report && !error ? `<div class="empty">${icon("chart")}<p>${busy ? "Comparing measurements with the trained models…" : "Submit a reading to see the predicted power and anomaly score."}</p></div>` : ""}</section></div>`;
  }
  function assistant() {
    const gemini = mode === "gemini";
    const intro = gemini
      ? local
        ? "Gemini uses the six solar project notes. Your question and up to six recent messages go to Google. Use demo data only."
        : "Gemini can use ML tools and search your solar notes. Recent messages are shared with Google."
      : mode === "signin"
        ? "Search six notes locally, or sign in to ask Gemini."
        : "Local search is active. Gemini needs a server key. Search the six solar troubleshooting notes below.";
    return `<div class="card"><div class="row"><div>${section(gemini ? "Ask Gemini" : "Solar knowledge search", intro)}</div><button data-do="clear" class="plain" ${busy ? "disabled" : ""}>Clear chat</button></div>
  ${mode === "signin" ? '<a class="btn space" target="_top" href="/signin-with-chatgpt?return_to=%2F%23assistant">Sign in for Gemini</a>' : ""}
  <div class="quick">${["How does shading affect output?", "What can cause low power?", "Does high temperature matter?"].map((s) => `<button class="plain" data-question="${s}">${s}</button>`).join("")}</div>
  ${local && gemini ? `<details><summary>Solar notes cited by Gemini</summary><ol class="prose">${data.notes.map((note) => `<li>${escapeHTML(note)}</li>`).join("")}</ol></details>` : ""}
  <div class="messages" aria-live="polite">${messages.map((m) => `<div class="message ${m.role === "user" ? "mine" : ""}">${escapeHTML(m.content)}</div>`).join("") || `<div class="empty">${icon("bot")}<p>Choose a question above or type your own.</p></div>`}${busy ? `<div class="message">${gemini ? "Waiting for Gemini…" : "Searching…"}</div>` : ""}</div>
  ${error ? notice(error) : ""}<form class="ask" id="ask"><input name="question" maxlength="4000" placeholder="Ask about solar performance…" aria-label="Your question" required><button class="btn" ${busy ? "disabled" : ""}>${icon("send")}Send</button></form></div>`;
  }
  function help() {
    return `<section class="card">${section("Understanding your plant", "SolarSense replays real historical measurements from 22 inverters. The evaluation period runs from June 11 to June 17, 2020.")}
  ${[
    [
      "How to read the dashboard",
      "Select a date above. The power chart averages inverter readings at each time of day. Choose By date to compare daily means. Select a legend item to hide one series. The inverter filter in Recent readings applies to the entire dashboard.",
    ],
    [
      "Actual and expected power",
      "Actual AC power comes from the measured output. A linear regression predicts expected power from irradiation, ambient temperature and module temperature. The source data does not establish a physical power unit.",
    ],
    [
      "What does flagged mean?",
      "An Isolation Forest compares all four measurements with historical patterns. An unusual combination can be flagged even when power is high. Check the conditions and sensor logs before drawing conclusions.",
    ],
    [
      "How do I investigate?",
      "Open a flagged row, inspect its measurements, then choose Analyze reading. The report shows the gap between actual and expected power. Try changing one input to compare results.",
    ],
    [
      "Where do alerts come from?",
      local
        ? "This public demo uses stored historical flags. The full project uses n8n to fetch sensor readings, check for anomalies and save monitoring alerts in FastAPI."
        : "The n8n workflow saves monitoring outliers. Manual analyses stay separate from saved alerts.",
    ],
    [
      "What does the assistant use?",
      mode === "gemini"
        ? local
          ? "Gemini uses six solar notes and the questions you send. Use Ask Gemini after a prediction to include the result."
          : "Gemini, LangGraph and a vector index of the project notes."
        : "Local search uses the six solar troubleshooting notes. It does not call Gemini.",
    ],
  ]
    .map(
      ([title, desc], i) =>
        `<details ${i === 0 ? "open" : ""}><summary>${title}</summary><p class="prose">${desc}</p></details>`,
    )
    .join("")}</section>`;
  }
  function dialog(title, body) {
    const d = q("dialog");
    d.innerHTML = `<div class="row"><h2 id="popup">${title}</h2><button class="square" data-do="close" aria-label="Close">${icon("close")}</button></div><div class="modalBody">${body}</div>`;
    d.showModal();
    d.onclick = (e) => {
      if (e.target === d && e.clientX < d.getBoundingClientRect().left)
        d.close();
    };
  }
  function inspect(r) {
    original = r;
    dialog(
      names(r.id),
      `<p class="muted">${escapeHTML(r.id)} · ${date(r.ts)}, 2020 · ${r.ts.slice(11, 16)}</p><div class="result">${fields.map((f, i) => measurement(f, fmt(r.input[i], i ? 2 : 5))).join("")}</div><div class="row"><span>Expected AC power &nbsp;<b>${fmt(r.exp, 2)}</b></span>${status(r.bad)}</div><button class="btn space" data-do="reuse">${icon("scan")}Analyze reading</button>`,
    );
  }
  function navigate(n) {
    page = n;
    offset = 0;
    filter = "all";
    sort = "new";
    error = "";
    shell();
    root.scrollIntoView({ block: "start" });
    if (page === 3 && !local && !busy) request("alerts", {});
  }
  function download() {
    if (page === 3 && !local) {
      exportFile(
        csv([
          ["Status", "Time", "Score", "Message"],
          ...alerts.map((a) => [
            a.status,
            a.timestamp,
            a.anomaly_score,
            a.message,
          ]),
        ]),
        "solar-alerts.csv",
        "text/csv",
      );
      return;
    }
    const list = page === 3 ? items().filter((r) => r.bad) : items();
    exportFile(
      csv([
        [
          "DATE_TIME",
          "INVERTER_ID",
          "IRRADIATION",
          "AMBIENT_TEMPERATURE",
          "MODULE_TEMPERATURE",
          "AC_POWER",
          "EXPECTED_AC_POWER",
          "ANOMALY",
          "POWER_RESIDUAL",
        ],
        ...list.map((r) => [
          r.ts,
          r.id,
          ...r.input,
          r.exp,
          r.bad,
          r.ac - r.exp,
        ]),
      ]),
      "solar-readings.csv",
      "text/csv",
    );
  }
  function request(kind, payload) {
    if (busy) return;
    busy = kind;
    error = "";
    if (kind !== "alerts") shell();
    bridge({ kind, payload, nonce: Date.now() });
  }
  async function askHosted(question, history) {
    busy = "ask";
    shell();
    let text;
    try {
      const response = await fetch("./api/assistant", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, history }),
        signal: AbortSignal.timeout(30000),
      });
      if (!response.ok) {
        error =
          response.status === 429
            ? "Gemini is busy. Try again in a minute."
            : response.status === 401
              ? "Sign in again to use Gemini."
              : "Gemini is unavailable.";
        const failure = await response.json().catch(() => null);
        if (
          response.status === 502 &&
          /^[a-z0-9 ]{2,64}$/.test(failure?.reason || "")
        )
          error = "Gemini is unavailable (" + failure.reason + ").";
        throw Error();
      }
      const reply = await response.json();
      if (typeof reply.text !== "string" || !reply.text.trim()) throw Error();
      text = reply.text;
    } catch {
      error ||= "Could not reach Gemini.";
      text =
        "Local notes (Gemini unavailable)\n\n" + search(data.notes, question);
    } finally {
      busy = "";
    }
    messages.push({ role: "assistant", content: text });
    shell();
  }
  function ask(question) {
    if (busy || !question.trim()) return;
    const history = messages
      .slice(-6)
      .map(({ role, content }) => ({ role, content: content.slice(0, 1500) }));
    messages.push({ role: "user", content: question.trim() });
    messages = messages.slice(-49);
    error = "";
    if (local && mode === "gemini") return askHosted(question.trim(), history);
    if (local) {
      messages.push({
        role: "assistant",
        content: search(data.notes, question),
      });
      shell();
    } else request("ask", { question: question.trim() });
  }
  function analyze() {
    report = null;
    error = "";
    if (local) {
      const m = infer(data, form),
        res = m.actual_ac_power - m.expected_ac_power;
      const text = `Actual power was ${fmt(Math.abs(res), 2)} units ${res < 0 ? "below" : "above"} the prediction. ${m.is_anomaly ? "This combination is unusual. Review sensor readings, shading and inverter logs before assuming equipment failure." : "The model did not flag these conditions. This does not rule out a fault."}`;
      report = { model: m, text };
      shell();
    } else
      request("analyze", Object.fromEntries(keys.map((k, i) => [k, form[i]])));
  }
  root.oninput = (e) => {
    if (e.target.form?.id === "reading") {
      form = [...form];
      form[Number(e.target.name)] = Number(e.target.value);
      if (report) {
        report = null;
        const panel = q('[aria-live="polite"]');
        panel.innerHTML =
          '<h2>Performance report</h2><div class="empty">Measurements changed. Run the analysis again to update the report.</div>';
      }
    }
  };
  root.onsubmit = (e) => {
    e.preventDefault();
    if (busy) return;
    const fd = new FormData(e.target);
    if (e.target.id === "reading") {
      form = keys.map((k, i) => Number(fd.get(String(i))));
      analyze();
    } else if (e.target.id === "ask") ask(String(fd.get("question") || ""));
  };
  root.onchange = (e) => {
    const { value, dataset } = e.target;
    if (!dataset.select) return;
    if (dataset.select === "unit") unit = value;
    if (dataset.select === "range") range = value;
    if (dataset.select === "plot") plot = value;
    if (dataset.select === "filter") filter = value;
    if (dataset.select === "sort") sort = value;
    offset = 0;
    shell();
  };
  root.onclick = (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    const d = btn.dataset;
    if (d.page != null) {
      navigate(+d.page);
      return;
    }
    if (d.index != null) {
      inspect(rows[+d.index]);
      return;
    }
    if (d.question) {
      ask(d.question);
      return;
    }
    if (d.line != null) {
      hidden = hidden === +d.line ? -1 : +d.line;
      shell();
      return;
    }
    switch (d.do) {
      case "menu":
        q(".layout").classList.toggle("opened");
        return;
      case "records":
        navigate(4);
        return;
      case "normal":
      case "flagged":
        navigate(4);
        filter = d.do === "flagged" ? "bad" : "normal";
        break;
      case "csv":
        download();
        return;
      case "report":
        exportFile(
          [
            ...fields.map((f, i) => f + ": " + form[i]),
            JSON.stringify(report.model, null, 2),
            report.text,
          ].join("\n"),
          "solar-analysis.txt",
          "text/plain",
        );
        return;
      case "prev":
        offset = Math.max(0, offset - 10);
        break;
      case "next":
        offset += 10;
        break;
      case "reset":
        filter = unit = "all";
        sort = "new";
        range = "week";
        offset = 0;
        break;
      case "refresh":
        request("alerts", {});
        return;
      case "close":
        q("dialog").close();
        return;
      case "reuse":
        form = [...original.input];
        report = null;
        navigate(1);
        return;
      case "sample":
      case "typical":
        form =
          d.do === "sample"
            ? demoInputs
            : [...rows.find((r) => !r.bad && r.ac > 600).input];
        report = null;
        error = "";
        break;
      case "explain":
        if (busy || !local || mode !== "gemini" || !report?.model) return;
        navigate(2);
        ask(
          "Explain the power gap and suggest checks. " +
            "Actual AC power is " +
            report.model.actual_ac_power +
            " versus " +
            report.model.expected_ac_power +
            " expected (dataset units). " +
            "Irradiation is " +
            form[0] +
            ", ambient temperature " +
            form[1] +
            " °C and module temperature " +
            form[2] +
            " °C. " +
            "The model " +
            (report.model.is_anomaly ? "flagged" : "did not flag") +
            " this reading (score " +
            report.model.anomaly_score.toPrecision(5) +
            ").",
        );
        return;
      case "clear":
        if (busy) return;
        messages = [];
        error = "";
        if (!local && !busy) {
          request("clear", {});
          return;
        }
        break;
      case "inverters":
        dialog(
          "Select an inverter",
          `<p class="prose">Filter all dashboard metrics and charts by inverter.</p>${units()}`,
        );
        return;
      case "plant":
        dialog(
          "Solar plant 1",
          '<p class="prose">Historical simulation · June 2020</p><p class="prose">Plant 1 includes 22 inverters and 7,722 daylight readings from the model evaluation period. No equipment controls are connected.</p><button data-page="5" class="btn">How it works</button>',
        );
        return;
      case "power":
        dialog(
          "AC power",
          '<p class="prose">Actual power is the measured inverter output. Expected power is the model prediction. The chart shows averages across selected readings in the original dataset units.</p><p class="prose">Use the legend to show or hide a series. Hover, touch, or use the left and right keys on the chart for values.</p>',
        );
        return;
      case "health":
        dialog(
          "Reading health",
          '<p class="prose">The percentage is the share of selected readings classified as normal by Isolation Forest. A flagged reading is an unusual combination of temperature, irradiation and AC output, not a confirmed equipment failure.</p><button class="btn" data-do="flagged">Inspect flagged readings</button>',
        );
        return;
      default:
        return;
    }
    shell();
  };
  root.onkeydown = (e) => {
    if (e.key === "Escape") q(".layout").classList.remove("opened");
  };
  shell();
  return {
    current: () => page,
    refresh() {
      if (page === 3 && !busy && !q("dialog")?.open) request("alerts", {});
    },
    receive(r) {
      if (!r || r.kind !== busy) return;
      busy = "";
      error = r.error || "";
      if (r.kind === "analyze") report = r.report || null;
      if (r.kind === "ask" && r.text)
        messages.push({ role: "assistant", content: r.text });
      if (r.kind === "alerts" && r.alerts) {
        if (JSON.stringify(r.alerts) === JSON.stringify(alerts) && !error)
          return;
        alerts = r.alerts;
      }
      shell();
    },
  };
}
