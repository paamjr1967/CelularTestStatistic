"use strict";
const $ = (id) => document.getElementById(id),
  families = [
    "Means & distributions",
    "Comparisons & variance",
    "Counts & fit",
    "Ranks & signs",
    "Sequences & runs",
    "Blocks & agreement",
    "Linear models",
    "Models & diagnostics",
    "Circular data",
  ];
const el = (kind, parent, text, cls) => {
  const e = document.createElement(kind);
  if (cls) e.className = cls;
  if (text != null) e.textContent = text;
  parent.append(e);
  return e;
};
function btn(parent, text, fn) {
  const b = el("button", parent, text);
  b.onclick = fn;
  return b;
}
let selected,
  ready = false,
  busy = false,
  worker,
  token = 0,
  cache = null,
  copyText = "",
  drafts = {},
  fav = [],
  only = false,
  timer,
  pasteAction;
try {
  fav = JSON.parse(localStorage.getItem("ctsSaved") || "[]");
} catch {}
function toast(msg) {
  $("toast").textContent = msg;
  $("toast").hidden = false;
  clearTimeout(timer);
  timer = setTimeout(() => ($("toast").hidden = true), 2200);
}
function error(msg) {
  $("error").hidden = !msg;
  $("error").textContent = msg;
  if (msg) $("error").scrollIntoView({ block: "center" });
}
function update() {
  $("mode").disabled = $("places").disabled = busy;
  $("run").disabled = !ready || busy;
  $("run").textContent = busy
    ? "Calculating…"
    : ready
      ? "Calculate"
      : "Waiting for Python…";
  $("stop").hidden = !busy;
}
function boot() {
  if (worker) worker.terminate();
  ready = busy = false;
  update();
  $("restart").hidden = true;
  $("engine").textContent = "Loading Python…";
  function failed(msg) {
    ready = busy = false;
    update();
    $("engine").textContent = "Connection failed · Check internet";
    $("restart").hidden = false;
    console.warn(msg);
  }
  try {
    worker = new Worker("worker.js");
  } catch (e) {
    failed(e);
    return;
  }
  worker.onerror = (e) => failed(e.message);
  worker.onmessage = ({ data }) => {
    if (data.fatal) return failed(data.fatal);
    if (data.ready) {
      ready = true;
      $("engine").textContent = "● Python ready";
      update();
      return;
    }
    busy = false;
    update();
    if (data.token !== token) return;
    if (data.error) {
      error(data.error);
      return;
    }
    const fresh = cache === null;
    cache = data.raw;
    showResult(data);
    if (fresh) $("answer").scrollIntoView({ block: "start" });
  };
}
$("stop").onclick = () => {
  invalidate();
  boot();
};
$("restart").onclick = boot;
function invalidate() {
  ++token;
  cache = null;
  $("answer").hidden = true;
  error("");
}
function list() {
  const q = $("search").value.trim().toLowerCase(),
    f = +$("group").value;
  const area = $("list");
  area.replaceChildren();
  let last = -1;
  for (const t of menu) {
    if (
      (only && !fav.includes(t.id)) ||
      (f !== -1 && t.family !== f) ||
      (q && (/^\d+$/.test(q) ? t.id !== +q : !t.name.toLowerCase().includes(q)))
    )
      continue;
    if (t.family !== last) {
      el("div", area, families[t.family], "category");
      last = t.family;
    }
    let row = el("div", area, null, "item"),
      b = btn(row, "", () => openTest(t));
    el("b", b, String(t.id).padStart(2, "0"));
    el("span", b, t.name);
    let star = btn(row, fav.includes(t.id) ? "★" : "☆", () => {
      fav = fav.includes(t.id) ? fav.filter((x) => x !== t.id) : [...fav, t.id];
      try {
        localStorage.setItem("ctsSaved", JSON.stringify(fav));
      } catch {}
      list();
    });
    star.setAttribute("aria-label", "Save " + t.name);
    star.setAttribute("aria-pressed", fav.includes(t.id));
  }
  if (last === -1)
    el("p", area, "No matching tests. Try another name or family.");
}
families.forEach((s, i) => $("group").add(new Option(s, i)));
$("search").oninput = $("group").onchange = list;
$("stars").onclick = () => {
  only = !only;
  $("stars").classList.toggle("active", only);
  list();
};
$("help").onclick = () => $("guide").showModal();
$("dismiss").onclick = () => $("guide").close();
for (let i = 0; i <= 12; i++) $("places").add(new Option(i, i));
$("places").value = "4";
function empty(f) {
  return f.dim === 0
    ? (f.default ?? "")
    : f.dim === 1
      ? ["", "", "", ""]
      : f.dim === 2
        ? [
            ["", ""],
            ["", ""],
          ]
        : [
            [
              ["", ""],
              ["", ""],
            ],
            [
              ["", ""],
              ["", ""],
            ],
          ];
}
function fresh(useExample) {
  drafts[selected.id] = Object.fromEntries(
    selected.fields.map((f) => [
      f.key,
      useExample ? JSON.parse(JSON.stringify(f.example)) : empty(f),
    ]),
  );
  draw();
}
function openTest(t) {
  selected = t;
  $("home").hidden = true;
  $("task").hidden = false;
  $("tag").textContent = "Test " + t.id + " · " + families[t.family];
  $("title").textContent = t.name;
  $("note").textContent =
    t.note || "Enter your data or start with a worked example.";
  if (!drafts[t.id]) fresh(false);
  else draw();
  window.scrollTo(0, 0);
}
$("back").onclick = () => {
  invalidate();
  $("home").hidden = false;
  $("task").hidden = true;
  window.scrollTo(0, 0);
};
$("clear").onclick = () => fresh(false);
$("example").onclick = () => {
  fresh(true);
  toast("Synthetic example loaded");
};
function numeric(raw, label) {
  const s = String(raw).trim().replace(/−/g, "-").replace(",", ".");
  if (
    !/^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i.test(s) ||
    !Number.isFinite(Number(s))
  )
    throw Error(label + ": enter a finite number, including all cells.");
  if (Number(s) === 0 && /[1-9]/.test(s.split(/e/i)[0]))
    throw Error(label + ": value is too small to represent.");
  return Number(s);
}
function parseBlock(text, csv = false) {
  const lines = text.replace(/\r\n?/g, "\n").replace(/\n+$/, "").split("\n");
  if (!lines.length || lines.length > 20000) throw Error("Check row count.");
  const rows = lines.map((line, i) => {
    let cells = csv
      ? line.split(",")
      : line.includes("\t")
        ? line.split("\t")
        : line.includes(";")
          ? line.split(";")
          : line.trim().split(/\s+/);
    return cells.map((s, j) => {
      numeric(s, "Row " + (i + 1) + ", column " + (j + 1));
      return s.trim();
    });
  });
  if (rows.some((r) => r.length !== rows[0].length))
    throw Error("Rows must have the same length.");
  if (rows.length * rows[0].length > 20000) throw Error("Too many cells.");
  return rows;
}
function paste(label, action) {
  pasteAction = action;
  $("pasteTitle").textContent = label;
  $("pasteError").textContent = "";
  $("clip").value = "";
  $("delimiter").value = "auto";
  $("pasteBox").showModal();
  $("clip").focus();
}
$("cancel").onclick = () => $("pasteBox").close();
$("apply").onclick = () => {
  try {
    pasteAction(parseBlock($("clip").value, $("delimiter").value === "csv"));
    $("pasteBox").close();
  } catch (e) {
    $("pasteError").textContent = e.message;
  }
};
async function copy(s) {
  try {
    await navigator.clipboard.writeText(s);
    toast("Copied");
  } catch {
    const a = el("textarea", document.body);
    a.value = s;
    a.select();
    let ok = false;
    try {
      ok = document.execCommand("copy");
    } catch {}
    if (ok) {
      a.remove();
      toast("Copied");
    } else {
      a.scrollIntoView();
      toast("Select and copy the text below");
      a.onblur = () => a.remove();
    }
  }
}
function editor(parent, initial, label, set) {
  let input = el("input", parent);
  input.type = "text";
  input.inputMode = "decimal";
  input.value = initial;
  input.autocomplete = "off";
  input.spellcheck = false;
  input.setAttribute("aria-label", label);
  input.oninput = () => {
    set(input.value);
    invalidate();
  };
  input.onfocus = () => {
    active = input;
  };
  input.onkeydown = (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      next(input);
    }
  };
  return input;
}
let active;
function next(a) {
  const all = [...$("fields").querySelectorAll("input")];
  let n = all[all.indexOf(a) + 1];
  if (n) {
    n.focus();
    n.select();
  } else a.blur();
}
function pad(p) {
  const tools = el("div", p, null, "tools");
  for (let s of ["±", "E", "Next"]) {
    let b = btn(tools, s, () => {
      const a = p.contains(active) ? active : p.querySelector("input");
      a.focus();
      if (s === "Next") return next(a);
      if (s === "E") {
        if (!/e/i.test(a.value)) a.value += "e";
      } else {
        let parts = a.value.toLowerCase().split("e"),
          k = parts.length - 1;
        parts[k] = parts[k].startsWith("-")
          ? parts[k].slice(1)
          : "-" + parts[k].replace(/^\+/, "");
        a.value = parts.join("e");
      }
      a.dispatchEvent(new Event("input", { bubbles: true }));
    });
    b.onmousedown = (e) => e.preventDefault();
  }
  return tools;
}
function grid(p, rows, replace, vector, label) {
  const changeGrid = replace;
  replace = (r) => {
    if (
      [23, 39, 40, 84].includes(selected.id) &&
      (r.length !== 2 || r[0].length !== 2)
    )
      throw Error("Paste a 2 × 2 table.");
    changeGrid(r);
  };
  const wrap = el("div", p, null, "grid"),
    table = el("table", wrap),
    tr = el("tr", table);
  el("th", tr, "#");
  rows[0].forEach((_, j) => el("th", tr, vector ? "Value" : String(j + 1)));
  rows.forEach((row, i) => {
    let tr = el("tr", table);
    el("th", tr, String(i + 1));
    row.forEach((v, j) => {
      let a = editor(
        el("td", tr),
        v,
        label + " row " + (i + 1) + " column " + (j + 1),
        (s) => (row[j] = s),
      );
      a.onpaste = (e) => {
        const s = e.clipboardData.getData("text");
        if (!/[\t\n; ]/.test(s.trim())) return;
        e.preventDefault();
        try {
          let b = parseBlock(s);
          if (vector) b = b.flat().map((v) => [v]);
          if (!i && !j && rows.every((r) => r.every((x) => x === "")))
            return replace(b);
          const w = Math.max(rows[0].length, j + b[0].length),
            h = Math.max(rows.length, i + b.length);
          if (w * h > 20000) throw Error("Too many cells.");
          let out = Array.from({ length: h }, (_, y) =>
            Array.from(
              { length: w },
              (_, x) => b[y - i]?.[x - j] ?? rows[y]?.[x] ?? "",
            ),
          );
          replace(out);
        } catch (err) {
          error(err.message);
        }
      };
    });
  });
  const tools = pad(p);
  btn(tools, "Paste", () =>
    paste(label, (r) => replace(vector ? r.flat().map((x) => [x]) : r)),
  );
  btn(tools, "Copy", () => copy(rows.map((r) => r.join("\t")).join("\n")));
  if ([23, 39, 40, 84].includes(selected.id)) return;
  const more = el("div", p, null, "tools");
  btn(more, "+ Row", () => {
    replace([...rows, Array(rows[0].length).fill("")]);
    let w = document.querySelectorAll(".grid")[idx];
    w.scrollTop = w.scrollHeight;
  });
  const idx = [...document.querySelectorAll(".grid")].indexOf(wrap);
  btn(more, "− Row", () => {
    if (rows.length > 1) replace(rows.slice(0, -1));
  });
  if (!vector) {
    btn(more, "+ Col", () => {
      replace(rows.map((r) => [...r, ""]));
      let w = document.querySelectorAll(".grid")[idx];
      w.scrollLeft = w.scrollWidth;
    });
    btn(more, "− Col", () => {
      if (rows[0].length > 1) replace(rows.map((r) => r.slice(0, -1)));
    });
  }
}
function draw() {
  invalidate();
  const data = drafts[selected.id],
    area = $("fields");
  area.replaceChildren();
  for (const f of selected.fields) {
    const key = f.key,
      v = data[key],
      p = el("div", area, null, "panel");
    el("strong", p, f.label);
    function change(val) {
      data[key] = val;
      draw();
    }
    if (key === "cdf" || typeof v === "boolean") {
      let s = el("select", el("div", p, null, "entry"));
      s.setAttribute("aria-label", f.label);
      let opts =
        key === "cdf"
          ? [
              ["norm", "Standard normal"],
              ["expon", "Unit exponential"],
              ["uniform", "Uniform (0, 1)"],
            ]
          : [
              [false, key === "upper" ? "Lower" : "Lower rate"],
              [true, key === "upper" ? "Upper" : "Higher rate"],
            ];
      opts.forEach(([val, str]) => s.add(new Option(str, val)));
      s.value = String(v);
      s.onchange = () => change(key === "cdf" ? s.value : s.value === "true");
    } else if (!f.dim) {
      editor(el("div", p, null, "entry"), v, f.label, (s) => (data[key] = s));
      pad(p);
    } else if (f.dim === 1) {
      const rows = v.map((x) => [x]);
      data[key] = rows.flat();
      grid(p, rows, (r) => change(r.flat()), true, f.label);

      p.querySelectorAll("input").forEach((a, i) =>
        a.addEventListener("input", () => (data[key][i] = a.value)),
      );
    } else if (f.dim === 2) grid(p, v, change, false, f.label);
    else {
      v.forEach((m, i) => {
        let box = el("div", p, null, "sheet");
        el("small", box, "Sheet " + (i + 1));
        grid(
          box,
          m,
          (r) => change(v.map((old, j) => (i === j ? r : old))),
          false,
          "Sheet " + (i + 1),
        );
      });
      let tools = el("div", p, null, "tools");
      btn(tools, "+ Sheet", () =>
        change([...v, v[0].map((r) => r.map(() => ""))]),
      );
      btn(tools, "− Sheet", () => {
        if (v.length > 2) change(v.slice(0, -1));
      });
    }
  }
}

function values() {
  const out = {};
  for (const f of selected.fields) {
    const convert = (x, label) =>
      Array.isArray(x)
        ? x.map((y, i) => convert(y, label + " [" + (i + 1) + "]"))
        : numeric(x, label);
    let v = drafts[selected.id][f.key];
    out[f.key] =
      f.key === "cdf" || typeof v === "boolean" ? v : convert(v, f.label);
  }
  return out;
}
function submit(raw) {
  if (!ready || busy) return;
  try {
    error("");
    const fields = values();
    busy = true;
    update();
    worker.postMessage({
      token: ++token,
      id: selected.id,
      fields,
      raw,
      mode: $("mode").value,
      places: +$("places").value,
    });
  } catch (e) {
    error(e.message);
  }
}
$("run").onclick = () => {
  invalidate();
  submit(null);
};
$("places").onchange = $("mode").onchange = () => {
  $("precision").hidden = $("mode").value === "standard";
  if (cache !== null) submit(cache);
};
function showResult(data) {
  const root = $("numbers");
  root.replaceChildren();
  copyText = selected.name + "\n";
  function add(o, raw, parent = "") {
    for (let [k, v] of Object.entries(o)) {
      const name =
        parent +
        ({ p: "p-value", statistic: "Statistic", df: "Degrees of freedom" }[
          k
        ] || k.replaceAll("_", " "));
      if (v && typeof v === "object" && !Array.isArray(v)) {
        add(v, raw[k], name + " · ");
        continue;
      }
      let line = el("div", root, null, "value");
      el("small", line, name);
      const s = Array.isArray(v)
        ? v.map((x) => (Array.isArray(x) ? x.join("\t") : x)).join("\n")
        : (v ?? "Not applicable");
      el("code", line, s);
      if (k === "p" && typeof raw[k] === "number" && Number(s) !== raw[k]) {
        el("small", root, "Unrounded p = " + raw[k], "unrounded");
        copyText += "Unrounded p\t" + raw[k] + "\n";
      }
      copyText += name + "\t" + s + "\n";
    }
  }
  add(data.shown, data.raw);
  if ($("mode").value === "fixed")
    el(
      "p",
      root,
      "Compare the original p-value with your threshold. Fixed notation may hide small differences.",
    );
  $("raw").textContent = JSON.stringify(cache, null, 2);
  $("answer").hidden = false;
}
$("copyResult").onclick = () => copy(copyText);
$("save").onclick = () => {
  const file = {
    version: "1.0.0",
    id: selected.id,
    name: selected.name,
    fields: values(),
    raw: cache,
    mode: $("mode").value,
    places: +$("places").value,
  };
  const a = document.createElement("a");
  a.href = URL.createObjectURL(
    new Blob([JSON.stringify(file, null, 2)], { type: "application/json" }),
  );
  a.download = "CTS-" + selected.id + ".json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 30000);
};
list();
boot();
