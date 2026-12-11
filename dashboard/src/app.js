/* Rice price ranking dashboard: client-side rendering of saved values only.
   Every number shown comes from the JSON block written by build_dashboard.py.
   The only arithmetic here is formatting, filtering, sorting and counting rows. */
(function () {
  "use strict";
  var D = JSON.parse(document.getElementById("data").textContent);
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var f3 = function (v) { return Number(v).toFixed(3); };
  var sg3 = function (v) { return (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(3); };
  var pct = function (v) { return (v > 0 ? "+" : v < 0 ? "−" : "") + Math.abs(v).toFixed(2) + "%"; };
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var MONTHS_L = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
  var mlab = function (ym) { var p = ym.split("-"); return MONTHS[+p[1] - 1] + " " + p[0]; };
  var mlong = function (ym) { var p = ym.split("-"); return MONTHS_L[+p[1] - 1] + " " + p[0]; };
  var BASE = { last: "Same as last month (persistence)", seasonal: "Seasonal naive", random: "Realised random list (one fixed list of 8)" };
  var BASE_SHORT = { last: "Same as last month", seasonal: "Seasonal naive", random: "Random list" };
  var NOTMET = '<span class="badge b-notmet" title="Pre-registered top-8 success criterion (BSC2) not met in B1 or B2">Not met</span>';
  var K_NOTE = "k = 8 is a research setting, not NFA capacity.";
  var SCORE_NOTE = "Ranking scores order provinces by relative risk. They are not calibrated probabilities (not calibrated above about 0.20).";
  var kind = {
    obs: '<span class="badge b-obs">Observed result · B1/B2</span>',
    sens: '<span class="badge b-sens">Sensitivity analysis</span>',
    demo: '<span class="badge b-demo">Demonstration · not evaluated</span>',
    eda: '<span class="badge b-eda">Data description</span>',
    diag: '<span class="badge b-diag">Diagnostic</span>',
    expl: '<span class="badge b-sens">Exploratory · 7 events</span>'
  };
  var src = function (paths, extra) {
    var list = [].concat(paths).map(function (p) { return "<code>" + esc(p) + "</code>"; }).join(", ");
    return '<p class="panel-src">Source: ' + list + (extra ? ". " + extra : "") + "</p>";
  };
  var attr = function () { return '<p class="panel-src">' + esc(D.attribution) + "</p>"; };

  /* ---------------- frame ---------------- */
  $("#paperTitle").textContent = D.title;
  $("#roleLine").textContent = D.role;
  $("#footAttr").textContent = D.attribution + " Licence: " + D.licence + ".";
  var M = D.demo.meta;
  $("#chipData").innerHTML = "<div><dt>Data through</dt><dd>" + mlong(M.latest_month) + "</dd></div><div><dt>Demonstration target</dt><dd>" + mlong(M.target_month) + "</dd></div><div><dt>Provinces ranked</dt><dd>79</dd></div>";

  var ICON = {
    overview: '<svg viewBox="0 0 24 24"><rect x="3" y="3" width="7" height="9" rx="2"/><rect x="14" y="3" width="7" height="5" rx="2"/><rect x="14" y="12" width="7" height="9" rx="2"/><rect x="3" y="16" width="7" height="5" rx="2"/></svg>',
    demo: '<svg viewBox="0 0 24 24"><path d="M8 6h12M8 12h12M8 18h12"/><path d="M3.5 6h.01M3.5 12h.01M3.5 18h.01" stroke-width="3"/></svg>',
    evaluation: '<svg viewBox="0 0 24 24"><path d="M3 20h18"/><path d="M4 16l5-6 4 3 7-8"/></svg>',
    provinces: '<svg viewBox="0 0 24 24"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    prices: '<svg viewBox="0 0 24 24"><path d="M12 3v18"/><path d="M16.5 7.5c0-1.7-2-3-4.5-3s-4.5 1.3-4.5 3 2 2.6 4.5 3 4.5 1.3 4.5 3-2 3-4.5 3-4.5-1.3-4.5-3"/></svg>',
    about: '<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5h.01" stroke-width="2.4"/></svg>'
  };
  var VIEWS = [
    { id: "overview", label: "Overview" },
    { id: "demo", label: "Latest ranking" },
    { id: "evaluation", label: "Evaluation" },
    { id: "provinces", label: "Errors by province" },
    { id: "prices", label: "Price data" },
    { id: "about", label: "Method & sources" }
  ];
  $("#nav").innerHTML = VIEWS.map(function (v) {
    return '<li><a href="#' + v.id + '" data-view="' + v.id + '">' + ICON[v.id] + "<span>" + esc(v.label) + "</span></a></li>";
  }).join("");

  /* ---------------- theme ---------------- */
  var tbtn = $("#themeToggle");
  function paintToggle() {
    var t = document.documentElement.getAttribute("data-theme");
    var next = t === "dark" ? "light" : "dark";
    tbtn.querySelector(".tt-label").textContent = t === "dark" ? "Dark" : "Light";
    tbtn.setAttribute("aria-label", "Theme: " + t + ". Switch to " + next + " theme");
    tbtn.setAttribute("title", "Switch to " + next + " theme");
  }
  tbtn.addEventListener("click", function () {
    var t = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", t);
    try { localStorage.setItem("rice-dash-theme", t); } catch (e) {}
    paintToggle();
  });
  if (window.matchMedia) {
    var mq = matchMedia("(prefers-color-scheme: dark)");
    var onSys = function (e) {
      var saved = null; try { saved = localStorage.getItem("rice-dash-theme"); } catch (x) {}
      if (!saved) { document.documentElement.setAttribute("data-theme", e.matches ? "dark" : "light"); paintToggle(); }
    };
    if (mq.addEventListener) mq.addEventListener("change", onSys); else if (mq.addListener) mq.addListener(onSys);
  }
  paintToggle();

  /* ---------------- chart helpers (SVG) ---------------- */
  var SERIES_STYLE = {
    model: { cls: "s-model", dash: "", w: 2.6, halo: true },
    last: { cls: "s-last", dash: "7 4", w: 1.8 },
    seasonal: { cls: "s-seas", dash: "1.5 3.5", w: 2.2 },
    random: { cls: "s-rand", dash: "10 3 2 3", w: 1.8 }
  };
  function legend(keys, names) {
    return '<ul class="legend" aria-hidden="true">' + keys.map(function (k) {
      var st = SERIES_STYLE[k];
      return '<li><svg viewBox="0 0 30 10">' + (st.halo ? '<line x1="2" x2="28" y1="5" y2="5" class="s-halo"/>' : "") +
        '<line x1="2" x2="28" y1="5" y2="5" class="' + st.cls + '" stroke-width="' + st.w + '" stroke-dasharray="' + st.dash + '"/></svg>' + esc(names[k]) + "</li>";
    }).join("") + "</ul>";
  }
  var uid = 0;
  /* opts: labels[], series:[{key,name,values}], yMin, yMax, yStep, yFmt, ref:{v,label}, shade:[bool], tickEvery, aria, readout(i), marker */
  function chartW(host) { var w = Math.round(host.getBoundingClientRect().width) || 720; return Math.max(300, Math.min(720, w)); }
  function lineChart(host, o) {
    var W = chartW(host), narrow = W < 520, H = o.h || 280, L = 44, R = 18, T = 14, B = 34;
    var n = o.labels.length, id = "ch" + (++uid);
    var xs = function (i) { return L + (n === 1 ? 0 : i * (W - L - R) / (n - 1)); };
    var ys = function (v) { return T + (1 - (v - o.yMin) / (o.yMax - o.yMin)) * (H - T - B); };
    var s = ['<svg viewBox="0 0 ' + W + " " + H + '" role="img" tabindex="0" aria-labelledby="' + id + 't" aria-describedby="' + id + 'h"><title id="' + id + 't">' + esc(o.aria) + "</title>"];
    if (o.shade) {
      var bw = (W - L - R) / Math.max(1, n - 1);
      o.shade.forEach(function (on, i) { if (on) s.push('<rect class="ch-shade" x="' + (xs(i) - bw / 2).toFixed(1) + '" y="' + T + '" width="' + bw.toFixed(1) + '" height="' + (H - T - B) + '"/>'); });
    }
    for (var g = o.yMin; g <= o.yMax + 1e-9; g += o.yStep) {
      s.push('<line class="ch-grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + ys(g).toFixed(1) + '" y2="' + ys(g).toFixed(1) + '"/>');
      s.push('<text class="ch-axis" x="' + (L - 7) + '" y="' + (ys(g) + 4).toFixed(1) + '" text-anchor="end">' + o.yFmt(g) + "</text>");
    }
    o.labels.forEach(function (lab, i) {
      if (i % ((o.tickEvery || 1) * (narrow ? 2 : 1)) === 0 || (i === n - 1 && !narrow)) s.push('<text class="ch-axis" x="' + xs(i).toFixed(1) + '" y="' + (H - B + 18) + '" text-anchor="middle">' + esc(lab) + "</text>");
    });
    if (o.ref) {
      s.push('<line class="ch-ref" x1="' + L + '" x2="' + (W - R) + '" y1="' + ys(o.ref.v).toFixed(1) + '" y2="' + ys(o.ref.v).toFixed(1) + '"/>');
      s.push('<text class="ch-axis" x="' + (L + 6) + '" y="' + (ys(o.ref.v) - 5).toFixed(1) + '" text-anchor="start" paint-order="stroke" stroke="var(--surface)" stroke-width="3">'  + esc(o.ref.label) + "</text>");
    }
    o.series.slice().reverse().forEach(function (se) {
      var st = SERIES_STYLE[se.key] || SERIES_STYLE.model;
      var d = se.values.map(function (v, i) { return (i ? "L" : "M") + xs(i).toFixed(1) + "," + ys(v).toFixed(1); }).join(" ");
      if (st.halo) s.push('<path class="s-halo" d="' + d + '"/>');
      s.push('<path class="' + st.cls + '" fill="none" stroke-width="' + st.w + '" stroke-dasharray="' + st.dash + '" stroke-linejoin="round" d="' + d + '"/>');
      if (n <= 40) se.values.forEach(function (v, i) { s.push('<circle class="ch-dot ' + st.cls + '" cx="' + xs(i).toFixed(1) + '" cy="' + ys(v).toFixed(1) + '" r="' + (st.halo ? 3.6 : 2.6) + '"/>'); });
    });
    s.push('<line class="ch-guide" id="' + id + 'g" x1="0" x2="0" y1="' + T + '" y2="' + (H - B) + '" visibility="hidden"/>');
    s.push('<rect x="' + L + '" y="' + T + '" width="' + (W - L - R) + '" height="' + (H - T - B) + '" fill="transparent" class="hit"/>');
    s.push("</svg>");
    host.innerHTML = '<figure class="chart">' + (o.legendKeys ? legend(o.legendKeys, o.legendNames) : "") + s.join("") +
      '<p class="readout" id="' + id + 'r" aria-live="polite">' + esc(o.idle || "Point at the chart, or focus it and use the arrow keys, to read values.") + "</p>" +
      '<p class="chart-help" id="' + id + 'h">' + esc(o.help || "") + "</p></figure>";
    var svg = host.querySelector("svg"), guide = host.querySelector("#" + id + "g"), out = host.querySelector("#" + id + "r");
    var cur = o.marker != null ? o.marker : -1;
    function show(i) {
      cur = Math.max(0, Math.min(n - 1, i));
      guide.setAttribute("x1", xs(cur)); guide.setAttribute("x2", xs(cur)); guide.setAttribute("visibility", "visible");
      out.innerHTML = o.readout(cur);
      if (o.onMove) o.onMove(cur);
    }
    svg.addEventListener("mousemove", function (e) {
      var r = svg.getBoundingClientRect(); var x = (e.clientX - r.left) * W / r.width;
      show(Math.round((x - L) / ((W - L - R) / Math.max(1, n - 1))));
    });
    svg.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === "ArrowUp") { show(cur < 0 ? 0 : cur + 1); e.preventDefault(); }
      else if (e.key === "ArrowLeft" || e.key === "ArrowDown") { show(cur < 0 ? n - 1 : cur - 1); e.preventDefault(); }
      else if (e.key === "Home") { show(0); e.preventDefault(); }
      else if (e.key === "End") { show(n - 1); e.preventDefault(); }
    });
    svg.addEventListener("focus", function () { if (cur < 0) show(n - 1); });
    if (o.marker != null) show(o.marker);
    return { show: show };
  }
  function barChart(host, o) {
    var W = chartW(host), H = o.h || 240, L = 44, R = 12, T = 14, B = 32, n = o.values.length, id = "ch" + (++uid);
    var bw = (W - L - R) / n;
    var ys = function (v) { return T + (1 - (v - o.yMin) / (o.yMax - o.yMin)) * (H - T - B); };
    var s = ['<svg viewBox="0 0 ' + W + " " + H + '" role="img" tabindex="0" aria-labelledby="' + id + 't" aria-describedby="' + id + 'h"><title id="' + id + 't">' + esc(o.aria) + "</title>"];
    for (var g = o.yMin; g <= o.yMax + 1e-9; g += o.yStep) {
      s.push('<line class="ch-grid" x1="' + L + '" x2="' + (W - R) + '" y1="' + ys(g).toFixed(1) + '" y2="' + ys(g).toFixed(1) + '"/>');
      s.push('<text class="ch-axis" x="' + (L - 7) + '" y="' + (ys(g) + 4).toFixed(1) + '" text-anchor="end">' + o.yFmt(g) + "</text>");
    }
    o.values.forEach(function (v, i) {
      var y0 = ys(0), y1 = ys(v), x = L + i * bw + bw * 0.18;
      s.push('<rect class="ch-bar' + (v < 0 ? " neg" : "") + (o.hl && o.hl(i) ? " hl" : "") + '" x="' + x.toFixed(1) + '" y="' + Math.min(y0, y1).toFixed(1) + '" width="' + (bw * 0.64).toFixed(1) + '" height="' + Math.max(1, Math.abs(y1 - y0)).toFixed(1) + '" rx="5"/>');
      if (W >= 520 || i % 2 === 0) s.push('<text class="ch-axis" x="' + (L + i * bw + bw / 2).toFixed(1) + '" y="' + (H - B + 18) + '" text-anchor="middle">' + esc(o.labels[i]) + "</text>");
    });
    s.push('<rect id="' + id + 'g" class="ch-guide" fill="none" x="0" y="' + T + '" width="' + bw.toFixed(1) + '" height="' + (H - T - B) + '" visibility="hidden"/>');
    s.push("</svg>");
    host.innerHTML = '<figure class="chart">' + s.join("") + '<p class="readout" id="' + id + 'r" aria-live="polite">Point at a bar, or focus the chart and use the arrow keys.</p><p class="chart-help" id="' + id + 'h">' + esc(o.help || "") + "</p></figure>";
    var svg = host.querySelector("svg"), guide = host.querySelector("#" + id + "g"), out = host.querySelector("#" + id + "r"), cur = -1;
    function show(i) { cur = Math.max(0, Math.min(n - 1, i)); guide.setAttribute("x", L + cur * bw); guide.setAttribute("visibility", "visible"); out.innerHTML = o.readout(cur); }
    svg.addEventListener("mousemove", function (e) { var r = svg.getBoundingClientRect(); show(Math.floor(((e.clientX - r.left) * W / r.width - L) / bw)); });
    svg.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") { show(cur + 1); e.preventDefault(); } else if (e.key === "ArrowLeft") { show(cur < 0 ? n - 1 : cur - 1); e.preventDefault(); }
    });
    svg.addEventListener("focus", function () { if (cur < 0) show(0); });
  }
  function intervalSvg(lo, hi, d, min, max) {
    var W = 120, x = function (v) { return 4 + (v - min) / (max - min) * (W - 8); };
    return '<svg class="int" viewBox="0 0 120 14" aria-hidden="true"><line x1="' + x(0) + '" x2="' + x(0) + '" y1="0" y2="14" stroke="var(--axis)" stroke-dasharray="2 2"/>' +
      '<line x1="' + x(lo) + '" x2="' + x(hi) + '" y1="7" y2="7" stroke="var(--ink)" stroke-width="2"/>' +
      '<circle cx="' + x(d) + '" cy="7" r="3.5" fill="' + (lo > 0 ? "var(--ink)" : "var(--surface)") + '" stroke="var(--ink)" stroke-width="1.5"/></svg>';
  }

  /* sortable table */
  function sortTable(host, cols, rows, opt) {
    opt = opt || {};
    var state = { key: opt.sortKey || cols[0].key, dir: opt.sortDir || 1 };
    function render() {
      var data = rows.slice().sort(function (a, b) {
        var c = cols.filter(function (x) { return x.key === state.key; })[0];
        var va = c.sortVal ? c.sortVal(a) : a[state.key], vb = c.sortVal ? c.sortVal(b) : b[state.key];
        return (va > vb ? 1 : va < vb ? -1 : 0) * state.dir || (a._tie || 0) - (b._tie || 0);
      });
      var head = cols.map(function (c) {
        var s = c.key === state.key ? (state.dir === 1 ? "ascending" : "descending") : "none";
        return '<th scope="col" class="' + (c.num ? "n" : "") + '" aria-sort="' + s + '"><button type="button" data-k="' + c.key + '">' + esc(c.label) + "</button></th>";
      }).join("");
      var body = data.length ? data.map(function (r) {
        return (opt.rowOpen ? opt.rowOpen(r) : "<tr>") + cols.map(function (c) {
          return '<td class="' + (c.num ? "n" : "") + (c.cls ? " " + c.cls : "") + '" data-label="' + plain(c.label) + '">' + (c.fmt ? c.fmt(r) : esc(r[c.key])) + "</td>";
        }).join("") + "</tr>" + (opt.after ? opt.after(r, data) : "");
      }).join("") : '<tr><td class="empty" colspan="' + cols.length + '">No provinces match these filters.</td></tr>';
      var sortSel = '<label class="field sort-sm">Sort by<select data-sortsel>' + cols.map(function (c) {
          return ['1', '-1'].map(function (d) { var v = c.key + "|" + d; return '<option value="' + v + '"' + (c.key === state.key && String(state.dir) === d ? " selected" : "") + ">" + esc(c.label) + (d === "1" ? (c.num ? " (default order)" : " (A–Z)") : " (reversed)") + "</option>"; }).join("");
        }).join("") + "</select></label>";
      host.innerHTML = sortSel + '<div class="table-wrap ' + (opt.tall ? "tall" : "") + '"><table class="rt' + (opt.cardClass ? " " + opt.cardClass : "") + '">' + (opt.caption ? "<caption>" + opt.caption + "</caption>" : "") + "<thead><tr>" + head + "</tr></thead><tbody>" + body + "</tbody></table></div>";
      host.querySelectorAll("thead button").forEach(function (b) {
        b.addEventListener("click", function () {
          var k = b.getAttribute("data-k");
          if (state.key === k) state.dir = -state.dir; else { state.key = k; state.dir = 1; }
          render(); host.querySelector('thead button[data-k="' + k + '"]').focus();
        });
      });
      var ss = host.querySelector("[data-sortsel]");
      ss.addEventListener("change", function () { var v = ss.value.split("|"); state.key = v[0]; state.dir = +v[1]; render(); host.querySelector("[data-sortsel]").focus(); });
      if (opt.onRender) opt.onRender(host);
    }
    render();
    return { setRows: function (r) { rows = r; render(); } };
  }
  var plain = function (h) { return String(h).replace(/<[^>]*>/g, "").replace(/"/g, "&quot;"); };
  function simpleTable(heads, rows, caption, numCols) {
    numCols = numCols || [];
    return '<div class="table-wrap"><table class="rt">' + (caption ? "<caption>" + caption + "</caption>" : "") + "<thead><tr>" +
      heads.map(function (h, i) { return '<th scope="col" class="' + (numCols.indexOf(i) >= 0 ? "n" : "") + '">' + h + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (r) { return "<tr>" + r.map(function (c, i) { return '<td class="' + (numCols.indexOf(i) >= 0 ? "n" : "") + '" data-label="' + plain(heads[i]) + '">' + c + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div>";
  }
  function seg(name, options, value) {
    return '<div class="seg" role="group" aria-label="' + esc(name) + '">' + options.map(function (o) {
      return '<button type="button" data-v="' + o[0] + '" aria-pressed="' + (o[0] === value) + '">' + esc(o[1]) + "</button>";
    }).join("") + "</div>";
  }
  function bindSeg(root, fn) {
    root.querySelectorAll(".seg button").forEach(function (b) {
      b.addEventListener("click", function () {
        b.parentNode.querySelectorAll("button").forEach(function (x) { x.setAttribute("aria-pressed", x === b); });
        fn(b.getAttribute("data-v"));
      });
    });
  }

  /* common derived values (counting only) */
  var B = D.blocks, E = D.errors;
  var both = function (p, k) { return E.B1[p][k] + E.B2[p][k]; };
  var hitsPerList = function (b, h) { return B[b][h].precision * 8; };

  /* ================= VIEWS ================= */
  var render = {};

  /* ---------- Overview ---------- */
  render.overview = function (main) {
    var b1 = B.B1.h1, b2 = B.B2.h1;
    function blockCard(b, s) {
      var tb = simpleTable(["Baseline", "Baseline precision", "Difference", "95% interval"], s.baselines.map(function (x) { return [esc(x.name), f3(x.precision), sg3(x.diff), "[" + sg3(x.lo) + ", " + sg3(x.hi) + "]"]; }),
        "Model minus each baseline, precision@8, with the 95% month-block bootstrap interval (seed 20261210).", [1, 2, 3]);
      return '<section class="panel" aria-labelledby="ov-' + b + '"><div class="panel-head"><h2 id="ov-' + b + '">' + esc(B[b].label) + "</h2>" + kind.obs + "</div>" +
        '<div class="row" style="display:flex;align-items:baseline;gap:12px;flex-wrap:wrap"><span class="big-v">' + f3(s.precision) + '</span><span class="muted">mean precision@8 · about ' + hitsPerList(b, "h1").toFixed(1) + " of 8 listed provinces correct</span> " + NOTMET + "</div>" +
        '<div style="margin-top:12px">' + tb + "</div>" +
        '<p class="panel-note">Mean average precision over the whole ranking: <b>' + f3(s.ap) + "</b>" + (s.ap_intervals.every(function (a) { return a.lo > 0; }) ? ", above every baseline with every AP-difference interval above zero" : "") + " (whole-ranking evidence, not the top-8 criterion). Verdict under DSC3: <b>" + esc(s.dsc3.verdict) + "</b>. Month with no hit in the top 8: " + s.no_hit.map(mlong).join(", ") + ".</p>" +
        src(s.src_months, "Headline and intervals: chapters/scripts/outputs/stageC2_scoring.txt lines " + s.line_headline + "–" + s.line_ap) + "</section>";
    }
    var nat = D.eda.national, nlast = nat[nat.length - 1];
    main.innerHTML =
      '<div class="page-head"><div><h1 id="view-title" tabindex="-1">Overview</h1><p class="lede">Saved results of a frozen study that ranks 79 provinces each month by how likely they are to be among the 8 largest next-month rises in regular-milled rice retail price. Observed evaluation results (B1, B2), the December 2026 demonstration and the price data description are kept in separate views.</p></div><div class="kinds">' + kind.obs + kind.demo + kind.eda + "</div></div>" +
      '<div class="grid g-4">' +
        '<div class="stat stat-yellow"><span class="k">Latest data month</span><span class="v">' + mlong(M.latest_month) + '</span><span class="s">PSA table updated 1 Dec 2026 · file downloaded 9 Dec 2026 · next scheduled update 4 Jan 2027</span></div>' +
        '<div class="stat stat-ink"><span class="k">Forecast (target) month of the demonstration</span><span class="v">' + mlong(M.target_month) + '</span><span class="s">Horizon ' + M.horizon + " month · nonbinding demonstration, not evaluated</span></div>" +
        '<div class="stat"><span class="k">Top-8 success criterion (BSC2)</span><div class="row"><span class="v">0 <small>of 2 blocks</small></span>' + NOTMET + '</div><span class="s">Not met in B1 or B2. Both blocks are descriptive only (DSC3).</span></div>' +
        '<div class="stat"><span class="k">List size k</span><span class="v">8 <small>of 79 provinces</small></span><span class="s">' + K_NOTE + "</span></div>" +
      "</div>" +
      '<h2 class="section-title">Observed results <span class="muted small" style="font-weight:500">horizon 1, k = 8, 12 months per block</span></h2>' +
      '<div class="grid g-2">' + blockCard("B1", b1) + blockCard("B2", b2) + "</div>" +
      '<div class="grid g-2" style="margin-top:16px">' +
        '<section class="panel" aria-labelledby="ov-nat"><div class="panel-head"><h2 id="ov-nat">National average price, regular-milled rice</h2>' + kind.eda + '</div><div id="ovNat"></div>' +
          '<p class="panel-note">PSA\'s own national average (₱/kg), January 2018 to ' + mlong(nlast.m) + ". It rose from ₱40.29 in November 2025 to ₱51.51 in April 2026. This is a data description; the model ranks provinces, not the national price.</p>" + src(D.raw.path, "row “Philippines”, RICE, REGULAR-MILLED, 1 KG") + attr() + "</section>" +
        '<section class="panel" aria-labelledby="ov-read"><div class="panel-head"><h2 id="ov-read">How to read this dashboard</h2></div>' +
          '<dl class="kv" style="grid-template-columns:1fr">' +
          "<dt>Ranking score</dt><dd style=\"text-align:left;font-weight:500\">" + SCORE_NOTE + "</dd>" +
          "<dt>Top 8</dt><dd style=\"text-align:left;font-weight:500\">The 8 highest-scoring provinces. " + K_NOTE + "</dd>" +
          "<dt>Precision@8</dt><dd style=\"text-align:left;font-weight:500\">Share of the 8 listed provinces that were among the month's 8 largest rises. A random list of 8 from 79 is expected to score 0.101.</dd>" +
          "<dt>Use</dt><dd style=\"text-align:left;font-weight:500\">A list for staff to look at first when reviewing release areas, checked against local knowledge. It does not decide, trigger or size any NFA release.</dd>" +
          "</dl>" +
          '<div class="callout callout-ink" style="margin-top:14px"><h3>Latest ranking: ' + mlong(M.target_month) + '</h3><p>Target ' + mlong(M.target_month) + ", data through " + mlong(M.latest_month) + '. A one-month nonbinding demonstration made with frozen settings; not evaluated. Three inputs are unverified: the duty rate in force, the policy flags in force, and possible November revisions. <a href="#demo">Open the list</a>.</p></div>' +
        "</section></div>";
    lineChart($("#ovNat"), {
      labels: nat.map(function (x) { return x.m.slice(0, 4); }), series: [{ key: "model", values: nat.map(function (x) { return x.p; }) }],
      yMin: 30, yMax: 55, yStep: 5, yFmt: function (v) { return "₱" + v; }, tickEvery: 12, h: 240,
      aria: "Line chart of the national average retail price of regular-milled rice, January 2018 to November 2026, in pesos per kilogram.",
      help: "Monthly values from the PSA table. Focus the chart and use the arrow keys to step through months.",
      readout: function (i) { return "<b>" + mlong(nat[i].m) + "</b>: ₱" + nat[i].p.toFixed(2) + " per kg"; }
    });
  };

  /* ---------- December 2026 demonstration ---------- */
  render.demo = function (main) {
    var rows = D.demo.rows, regions = Array.from(new Set(rows.map(function (r) { return r.region; }))).sort();
    var maxScore = rows[0].score;
    var nc = D.never_caught;
    var b1 = B.B1.h1, b2 = B.B2.h1;
    var lostList = function (s) { return ["last", "seasonal", "random"].map(function (k) { return "<li><b>" + esc(BASE_SHORT[k]) + ":</b> " + (s.lost[k].length ? s.lost[k].map(mlab).join(", ") : "none") + "</li>"; }).join(""); };
    main.innerHTML =
      '<div class="page-head"><div><h1 id="view-title" tabindex="-1">Latest ranking</h1><p class="view-month"><b>' + mlong(M.target_month) + '</b> target month · demonstration</p><p class="lede">All 79 provinces ordered by ranking score for the target month ' + mlong(M.target_month) + ", using data through " + mlong(M.latest_month) + ". This list was made once with frozen settings. It has not been evaluated, it is not a deployment, and it does not allocate rice or authorise any release.</p></div><div class=\"kinds\">" + kind.demo + "</div></div>" +
      '<section class="panel status" aria-labelledby="dm-status"><div class="panel-head"><h2 id="dm-status">Status of this list</h2></div>' +
        '<div class="context-strip" role="list">' +
          '<span role="listitem"><b>Target month</b> ' + mlong(M.target_month) + "</span>" +
          '<span role="listitem"><b>Data through</b> ' + mlong(M.latest_month) + "</span>" +
          '<span role="listitem"><b>Horizon</b> ' + M.horizon + " month</span>" +
          '<span role="listitem"><b>Model</b> logistic regression, C = ' + M.C + " (frozen)</span>" +
        "</div>" +
        '<div class="status-grid">' +
          '<div class="st st-ink"><span class="st-k">What this is</span><b>Nonbinding demonstration</b><span>Made once with frozen settings and not evaluated. Not a deployment; it does not allocate rice or authorise a release.</span></div>' +
          '<div class="st"><span class="st-k">Evaluation finding</span><b>Top-8 success criterion</b><span class="st-badge">' + NOTMET + '</span><span>Not met in B1 or B2; both blocks descriptive only. Read the list with the past-misses panel below it.</span></div>' +
          '<div class="st"><span class="st-k">Unverified inputs</span><b>3 open checks</b><span>Duty rate in force on 1 Dec 2026 · policy flags in force · November 2026 revisions.</span></div>' +
          '<div class="st"><span class="st-k">Reading the scores</span><b>An order, not a probability</b><span>Ranks 8 and 9 differ by about 0.0001, so the top-8 cut-off is not meaningful at that level.</span></div>' +
        "</div>" +
        '<details class="more"><summary>Details: what is unverified, and limits that apply to this list</summary><div class="details-body grid g-2">' +
          '<div><h3>Unverified inputs</h3><ul class="small">' +
            "<li><b>Duty rate.</b> EO 105 lists 15% from 1 January 2026, to be adjusted within 15–35% only upon DA certification that trigger prices are reached. No DA certification or later rate issuance was found or opened, so the rate in force on 1 December 2026 is not verified, and EO 62's rate is not assumed to continue.</li>" +
            "<li><b>Policy flags in force.</b> The list carries R2, R3 and R5 forward, as the frozen code does. For R3 (food security emergency) no lifting circular appeared in the National Administrative Register as of 11 December 2026; only the DA can confirm it is still in force.</li>" +
            "<li><b>November revisions.</b> OpenSTAT showed an update on 1 December 2026; the file used was downloaded on 9 December. Whether any November value changed in between is unknown.</li>" +
          "</ul></div>" +
          '<div><h3>Study limitations that apply</h3><ul class="small">' +
            "<li><b>One month only.</b> A single list says nothing about accuracy until December 2026 prices are known (next PSA update scheduled 4 January 2027). Its outcome is not scored here.</li>" +
            "<li><b>k = 8 is a research setting,</b> not NFA capacity.</li>" +
            "<li><b>Blind spots.</b> BARMM provinces, Guimaras, Catanduanes and Aurora were never caught in either block, and none is in this top 8.</li>" +
            "<li><b>No claim about price impact.</b> A better list is not shown to lower prices.</li>" +
          "</ul>" +
          '<h3 style="margin-top:12px">Run record</h3><dl class="kv"><dt>Forecast date</dt><dd>1 Dec 2026</dd><dt>Training rows</dt><dd>' + M.n_train_rows.toLocaleString("en-US") + "</dd><dt>Training target months</dt><dd>" + esc(M.train_target_months.replace("..", " to ")) + "</dd><dt>Features</dt><dd>" + M.features.length + " (13 frozen + flags R1–R5)</dd><dt>Flags on</dt><dd>" + M.flags_on.map(function (f) { return f.split("_")[0]; }).join(", ") + "</dd></dl></div>" +
        "</div>" + src([D.demo.src_md, D.demo.src_meta, "chapters/14_full_paper.md"], "Appendix C item 20 and section 5.4") + "</details>" +
      "</section>" +
      '<div class="grid g-main" style="margin-top:16px">' +
        '<section class="panel" aria-labelledby="dm-list"><div class="panel-head"><h2 id="dm-list">Ranked provinces</h2><span class="count" id="dmCount" aria-live="polite"></span></div>' +
          '<div class="controls">' +
            '<label class="field">Search province<input type="search" id="dmQ" placeholder="e.g. Isabela" autocomplete="off"></label>' +
            '<label class="field">Region (as listed by PSA)<select id="dmRegion"><option value="">All regions</option>' + regions.map(function (r) { return "<option>" + esc(r) + "</option>"; }).join("") + "</select></label>" +
            '<label class="field">Group<select id="dmGroup"><option value="">All provinces</option><option value="never">Never caught in B1 or B2</option><option value="barmm">BARMM</option><option value="flat">Long flat-run provinces</option></select></label>' +
            '<label class="check"><input type="checkbox" id="dmTop">Top 8 only</label>' +
            '<label class="check"><input type="checkbox" id="dmExt">Extreme November change</label>' +
          "</div>" +
          '<div id="dmTable"></div>' +
          '<p class="panel-note">' + SCORE_NOTE + " Nov MoM % is each province's month-on-month price change in November 2026; the detail panel adds October and September. The extreme flag marks a November change that is extreme by the frozen median/MAD rule, in either direction. Select a row (click, or Enter when focused) for details.</p>" +
          src([D.demo.src, D.demo.src_meta, D.demo.src_md], "Region from the row nesting of " + D.raw.name) + attr() +
        "</section>" +
        '<div class="stack sticky-col">' +
          '<section class="panel detail" aria-labelledby="dm-det-h" id="dmDetail" tabindex="-1"></section>' +
        "</div>" +
      "</div>" +
          '<section class="panel misses" aria-labelledby="dm-err" style="margin-top:24px"><div class="panel-head"><h2 id="dm-err">Past misses to read alongside the list</h2>' + kind.obs + "</div>" +
            '<p class="small muted">Where the same model missed in the observed evaluation blocks B1 and B2 (horizon 1, k = 8). Read these with the list above.</p>' +
            '<div class="miss-grid"><div class="miss-col">' +
            '<h3>Never caught in either block</h3><ul class="pill-list">' + nc.filter(function (p) { return ["Guimaras", "Catanduanes", "Aurora", "Basilan", "Lanao del Sur", "Maguindanao", "Tawi-Tawi"].indexOf(p) >= 0; }).map(function (p) { return '<li class="hot">' + esc(p) + "</li>"; }).join("") + "</ul>" +
            '<p class="small muted" style="margin-top:6px">The four BARMM provinces, Guimaras, Catanduanes and Aurora were among the largest rises in some months but were never caught. In total ' + nc.length + ' provinces had at least one large rise and were never caught. Across both blocks the most missed were: ' + esc(D.most_missed_both) + ".</p>" +
            '<h3 style="margin-top:20px">Months with no hit in the top 8</h3><ul class="pill-list"><li>' + mlong(b1.no_hit[0]) + " (B1)</li><li>" + mlong(b2.no_hit[0]) + " (B2)</li></ul>" +
            '<h3 style="margin-top:20px">Months the model lost to a baseline</h3><p class="small"><b>B1</b></p><ul class="small" style="margin:2px 0 6px;padding-left:18px">' + lostList(b1) + '</ul><p class="small"><b>B2</b></p><ul class="small" style="margin:2px 0;padding-left:18px">' + lostList(b2) + "</ul>" +
            '</div><div class="miss-col"><div id="dmErrTable"></div></div></div>' +
            src(["chapters/scripts/outputs/stageC2_errors_by_province_B1_primary_h1.csv", "chapters/scripts/outputs/stageC2_errors_by_province_B2_primary_h1.csv", "chapters/scripts/outputs/stageC2_months_B1_h1.csv", "chapters/scripts/outputs/stageC2_months_B2_h1.csv", "chapters/scripts/outputs/stageC4_derived.txt"]) +
          "</section>";

    var sel = rows[0].province;
    function detail(p) {
      var r = rows.filter(function (x) { return x.province === p; })[0], e1 = E.B1[p], e2 = E.B2[p];
      $("#dmDetail").innerHTML =
        '<div class="panel-head"><h2 id="dm-det-h">Province detail</h2>' + kind.demo + "</div>" +
        "<h3>" + esc(p) + '</h3><p class="small muted">' + mlong(M.target_month) + " demonstration · data through " + mlong(M.latest_month) + '</p><div class="meta"><span class="badge b-tag">' + esc(r.region) + "</span>" + (r.top8 ? '<span class="badge b-top8">Top 8</span>' : "") + (r.barmm ? '<span class="badge b-tag">BARMM</span>' : "") + (r.flat_run ? '<span class="badge b-tag">Long flat-run</span>' : "") + (r.never_caught ? '<span class="badge b-notmet" style="font-size:12px">Never caught in B1/B2</span>' : "") + "</div>" +
        '<dl class="kv"><dt>Rank, December 2026 demonstration</dt><dd>' + r.rank + ' of 79</dd><dt>Ranking score (not a probability)</dt><dd>' + r.score.toFixed(4) + "</dd><dt>Extreme November change</dt><dd>" + (r.extreme ? "Yes" : "No") + "</dd><dt>Trailing-run feature</dt><dd>" + r.trail_run + "</dd></dl>" +
        '<div class="mini-bars" aria-label="Latest month-on-month changes"><div><b>' + pct(r.mom3) + "</b><span>Sep 2026</span></div><div><b>" + pct(r.mom2) + "</b><span>Oct 2026</span></div><div><b>" + pct(r.mom1) + "</b><span>Nov 2026</span></div></div>" +
        '<h3 style="margin-top:14px">Track record in the evaluation blocks</h3>' +
        simpleTable(["", "B1", "B2"], [
          ["Months among the 8 largest rises", e1.positives, e2.positives],
          ["Months on the model's list", e1.listed, e2.listed],
          ["Caught (listed and a large rise)", e1.caught, e2.caught],
          ["Missed", e1.missed, e2.missed],
          ["False alarms", e1.false_alarms, e2.false_alarms]
        ], null, [1, 2]) +
        '<p class="small muted" style="margin-top:8px">Observed counts, horizon 1, k = 8. The demonstration rank above is a separate, unevaluated output.</p>';
    }
    var errTop = Object.keys(E.B1).map(function (p) { return { p: p, pos: both(p, "positives"), caught: both(p, "caught"), missed: both(p, "missed") }; })
      .filter(function (x) { return x.pos > 0; }).sort(function (a, b) { return b.missed - a.missed || a.caught - b.caught || (a.p < b.p ? -1 : 1); }).slice(0, 10);
    $("#dmErrTable").innerHTML = simpleTable(["Province", "Large rises", "Caught", "Missed"], errTop.map(function (x) { return [esc(x.p), x.pos, x.caught, x.missed]; }), "Most-missed provinces, B1 and B2 added (top 10 by misses)", [1, 2, 3]);

    var cols = [
      { key: "rank", label: "Rank", num: true, cls: "c-rank", fmt: function (r) { return "<b>" + r.rank + "</b>"; } },
      { key: "province", label: "Province", cls: "c-prov", fmt: function (r) { return '<div class="prov-cell"><b>' + esc(r.province) + "</b> " + (r.top8 ? '<span class="badge b-top8">Top 8</span>' : "") + '<div class="small muted">' + esc(r.region) + "</div></div>"; } },
      { key: "score", label: "Ranking score", num: true, sortVal: function (r) { return -r.score; }, fmt: function (r) { return '<div class="scorebar"><i style="width:' + (r.score / maxScore * 90).toFixed(1) + 'px"></i><span>' + r.score.toFixed(4) + "</span></div>"; } },
      { key: "mom1", label: "Nov MoM %", num: true, fmt: function (r) { return pct(r.mom1); } },
      { key: "extreme", label: "Flags", sortVal: function (r) { return (r.extreme ? 0 : 1) + (r.never_caught ? 0 : 2); }, fmt: function (r) {
        return '<div class="flags">' + (r.extreme ? '<span class="badge b-tag">Extreme</span>' : "") + (r.never_caught ? '<span class="badge b-tag">Never caught</span>' : "") + (r.barmm ? '<span class="badge b-tag">BARMM</span>' : "") + "</div>"; } }
    ];
    var tbl = sortTable($("#dmTable"), cols, rows, {
      tall: true, cardClass: "rank-cards", caption: "79 provinces · December 2026 demonstration · sort by any column",
      rowOpen: function (r) { return '<tr tabindex="0" data-p="' + esc(r.province) + '" class="' + (r.top8 ? "is-top8 " : "") + (r.province === sel ? "is-sel" : "") + '" aria-label="' + esc(r.province) + ", rank " + r.rank + ', show details">'; },
      after: function (r, data) { return r.rank === 8 && data.some(function (x) { return x.rank === 9; }) && data.indexOf(r) < data.length - 1 && data[data.indexOf(r) + 1].rank === 9 ? '<tr class="cut"><td colspan="5" data-label="">End of the top 8 · k = 8 is a research setting, not NFA capacity · ranks 8 and 9 differ by about 0.0001</td></tr>' : ""; },
      onRender: function (host) {
        host.querySelectorAll("tbody tr[data-p]").forEach(function (tr) {
          var go = function () { sel = tr.getAttribute("data-p"); host.querySelectorAll("tr.is-sel").forEach(function (x) { x.classList.remove("is-sel"); }); tr.classList.add("is-sel"); detail(sel);
            if (window.matchMedia && matchMedia("(max-width: 1180px)").matches) { var d = $("#dmDetail"); d.scrollIntoView({ block: "start" }); d.focus({ preventScroll: true }); } };
          tr.addEventListener("click", go);
          tr.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { go(); e.preventDefault(); } });
        });
      }
    });
    function apply() {
      var q = $("#dmQ").value.trim().toLowerCase(), rg = $("#dmRegion").value, g = $("#dmGroup").value, t8 = $("#dmTop").checked, ex = $("#dmExt").checked;
      var f = rows.filter(function (r) {
        return (!q || r.province.toLowerCase().indexOf(q) >= 0) && (!rg || r.region === rg) && (!t8 || r.top8) && (!ex || r.extreme) &&
          (!g || (g === "never" && r.never_caught) || (g === "barmm" && r.barmm) || (g === "flat" && r.flat_run));
      });
      tbl.setRows(f);
      $("#dmCount").textContent = "Showing " + f.length + " of 79 provinces";
    }
    ["#dmQ", "#dmRegion", "#dmGroup", "#dmTop", "#dmExt"].forEach(function (s) { $(s).addEventListener("input", apply); $(s).addEventListener("change", apply); });
    apply(); detail(sel);
  };

  /* ---------- Evaluation ---------- */
  var evalState = { b: "B1", h: "h1", k: 8 };
  render.evaluation = function (main) {
    main.innerHTML =
      '<div class="page-head"><div><h1 id="view-title" tabindex="-1">Evaluation</h1><p class="lede">Observed results from the two pre-registered evaluation blocks, each 12 months, scored once with frozen settings. Horizon 1 is the primary result; horizon 2 is a sensitivity analysis.</p></div></div>' +
      '<div class="controls" role="group" aria-label="Evaluation filters">' +
        '<div class="field">Block' + seg("Evaluation block", [["B1", "B1 · Dec 2023–Nov 2024"], ["B2", "B2 · Dec 2025–Nov 2026"]], evalState.b) + "</div>" +
        '<div class="field">Horizon' + seg("Forecast horizon", [["h1", "1 month ahead (primary)"], ["h2", "2 months ahead (sensitivity)"]], evalState.h) + "</div>" +
      "</div><div id=\"evBody\"></div>";
    bindSeg(main, function (v) { if (v === "B1" || v === "B2") evalState.b = v; else evalState.h = v; draw(); });
    function draw() {
      var b = evalState.b, h = evalState.h, s = B[b][h], isP = h === "h1";
      var bestAp = s.ap_intervals;
      var KIND = isP ? kind.obs : kind.sens;
      var verdictBadge = s.bsc2.met ? '<span class="badge b-met">Met in this sensitivity run</span>' : NOTMET;
      var body = $("#evBody");
      var ivMin = Math.min.apply(null, s.baselines.map(function (x) { return x.lo; }).concat([-0.1])), ivMax = Math.max.apply(null, s.baselines.map(function (x) { return x.hi; }).concat([0.3]));
      body.innerHTML =
        (isP ? "" : '<div class="callout callout-warn" role="note"><h3>Sensitivity analysis, not the primary result</h3><p>Horizon 2 ranks provinces for the month after next. ' + (b === "B2" ? "B2 at horizon 2 selected C = 10.0. " : "") + (b === "B1" ? "B1 at horizon 2 meets the top-8 rule and reads as inferential under DSC3 only as a sensitivity result; the pre-registered primary verdict (horizon 1) is unchanged: not met." : "The pre-registered primary verdict (horizon 1) is unchanged: not met.") + "</p></div>") +
        '<div class="grid g-4" style="margin-top:' + (isP ? 0 : 16) + 'px">' +
          '<div class="stat stat-yellow"><div class="row"><span class="k">Mean precision@8</span>' + (isP ? NOTMET : "") + '</div><span class="v">' + f3(s.precision) + '</span><span class="s">Top-8 criterion (BSC2): ' + (s.bsc2.met ? "met in this sensitivity run" : "not met") + ". Baselines: " + s.baselines.map(function (x) { return f3(x.precision); }).join(" / ") + "</span></div>" +
          '<div class="stat stat-ink"><span class="k">Mean hits per list of 8</span><span class="v">' + hitsPerList(b, h).toFixed(1) + '</span><span class="s">precision × 8 · ' + K_NOTE + "</span></div>" +
          '<div class="stat"><span class="k">Lift over the random expectation 0.101</span><span class="v">' + sg3(s.lift) + '</span><span class="s">Noise floor at k = 8: ' + f3(s.dsc3.null95) + " (null 95th percentile)</span></div>" +
          '<div class="stat"><span class="k">Mean average precision (whole ranking)</span><span class="v">' + f3(s.ap) + '</span><span class="s">Base rate ' + f3(s.base_rate) + ". Whole-ranking evidence, not the top-8 criterion.</span></div>" +
        "</div>" +
        '<section class="panel" style="margin-top:16px" aria-labelledby="ev-base"><div class="panel-head"><h2 id="ev-base">Model against each baseline</h2>' + KIND + "</div>" +
          '<div class="verdict" style="margin-bottom:12px">' + verdictBadge + "<p><b>Verdict (" + b + ", " + (isP ? "horizon 1" : "horizon 2") + "):</b> BSC2 " + (s.bsc2.met ? "met" : "not met") + "; DSC3 " + esc(s.dsc3.verdict) + ". The interval against the best baseline (" + esc(s.dsc3.best) + ") is [" + sg3(s.dsc3.lo) + ", " + sg3(s.dsc3.hi) + "] and " + (s.dsc3.excludes0 ? "excludes" : "includes") + " zero.</p></div>" +
          simpleTable(["Baseline", "Baseline precision@8", "Model − baseline", "95% interval", "Interval", "Months won / tied / lost", "Baseline AP", "AP difference interval"],
            s.baselines.map(function (x, i) {
              var ap = bestAp[i];
              return [esc(x.name), f3(x.precision), sg3(x.diff), "[" + sg3(x.lo) + ", " + sg3(x.hi) + "]", intervalSvg(x.lo, x.hi, x.diff, ivMin, ivMax), x.won + " / " + x.tied + " / " + x.lost, f3(x.ap), "[" + sg3(ap.lo) + ", " + sg3(ap.hi) + "]"];
            }), "Per-block month-block bootstrap, 95%, pre-registered seed 20261210. Filled dot: interval above zero; open dot: interval includes zero.", [1, 2, 3, 6]) +
          '<p class="panel-note">The realised random list is one fixed list of 8 provinces used in every month (expected precision 0.101); in B2 it scored 0.146, which makes the comparison strict. Mean precision of the model in broad-rise months: ' + f3(s.broad.model) + " (" + s.broad.n + " months); calm months: " + f3(s.calm.model) + " (" + s.calm.n + " months).</p>" +
          src("chapters/scripts/outputs/stageC2_scoring.txt", "lines " + s.baselines[0].line + "–" + s.line_ap) +
        "</section>" +
        '<div class="grid g-2" style="margin-top:16px">' +
          '<section class="panel" aria-labelledby="ev-month"><div class="panel-head"><h2 id="ev-month">Month by month</h2>' + KIND + '</div><div id="evMonth"></div>' +
            '<details class="tv"><summary>Table view</summary><div id="evMonthTable"></div></details>' +
            '<p class="panel-note">Month with no hit: ' + s.no_hit.map(mlong).join(", ") + ". Months lost to a baseline: " + ["last", "seasonal", "random"].map(function (k) { return BASE_SHORT[k] + " " + (s.lost[k].length ? s.lost[k].map(mlab).join(", ") : "none"); }).join("; ") + ".</p>" +
            src(s.src_months) + attr() + "</section>" +
          '<section class="panel" aria-labelledby="ev-k"><div class="panel-head"><h2 id="ev-k">List size (the k curve)</h2>' + KIND + "</div>" +
            '<div class="range"><label for="kRange" class="small" style="font-weight:700">List size k (8–37)</label><input type="range" id="kRange" min="8" max="37" step="1" value="' + evalState.k + '"><output id="kOut" for="kRange">' + evalState.k + "</output></div>" +
            '<div id="kStats" class="grid g-2" style="margin:10px 0"></div><div id="evK"></div>' +
            '<p class="panel-note">Point estimates at other k are dependent comparisons on the same 12 months and are not used for any success criterion. The model was above each baseline at ' + s.kcurve_summary.above_last + " of " + s.kcurve_summary.of + " k values; mean precision across k " + f3(s.kcurve_summary.mean_across_k) + "; smallest margin over the best baseline " + sg3(s.smallest_margin.margin) + " at k = " + s.smallest_margin.k + ". " + K_NOTE + "</p>" +
            (s.dc07.length ? '<div class="callout" style="margin-top:10px"><h3>DC 07 list comparison (B2 only)</h3>' + simpleTable(["k", "Model", "DC 07 list", "Difference interval", "Won / tied / lost"], s.dc07.map(function (d) { return [d.k, f3(d.model), f3(d.dc07), "[" + sg3(d.lo) + ", " + sg3(d.hi) + "]", d.won + " / " + d.tied + " / " + d.lost]; }), null, [0, 1, 2]) + '<p class="small muted" style="margin-top:6px">The k = 37 mapping to DC 07 is the researchers\' interpretation, not an agency clarification [VERIFY].</p></div>' : "") +
            src([s.src_k, "chapters/scripts/outputs/stageC4_derived.txt"]) + "</section>" +
        "</div>" +
        '<div class="grid g-2" style="margin-top:16px">' +
          '<section class="panel" aria-labelledby="ev-fam"><div class="panel-head"><h3 id="ev-fam">Other model families (scored once, comparison only)</h3>' + KIND + "</div>" +
            simpleTable(["Family", "Settings", "Precision@8", "Mean AP"], s.families.map(function (f) { return [esc(f.family.replace(/_/g, " ")), "<code>" + esc(f.settings) + "</code>", f3(f.precision), f3(f.ap)]; }), "Selection used tuning folds only; these rows did not choose the model.", [2, 3]) +
            src("chapters/scripts/outputs/stageC2_scoring.txt", "lines " + s.families[0].line + "–" + s.families[s.families.length - 1].line) + "</section>" +
          '<section class="panel" aria-labelledby="ev-seed"><div class="panel-head"><h3 id="ev-seed">Bootstrap seed check</h3>' + kind.diag + "</div>" +
            simpleTable(["Comparison", "Interval, seed 20261210", "Lower end range", "Upper end range", "Excludes 0"], D.seed.filter(function (x) { return x.block === b; }).map(function (x) {
              return [esc(x.name), "[" + sg3(x.lo) + ", " + sg3(x.hi) + "]", sg3(x.lo_min) + " to " + sg3(x.lo_max), sg3(x.hi_min) + " to " + sg3(x.hi_max), x.excl + " of " + x.of + " seeds"];
            }), b + ", horizon 1, k = 8, 50 seeds. Diagnostic only; the pre-registered seed is 20261210.", []) +
            src("chapters/scripts/outputs/stageG_bootstrap_seed_check.txt") + "</section>" +
        "</div>" +
        '<section class="panel" style="margin-top:16px" aria-labelledby="ev-t2"><div class="panel-head"><h3 id="ev-t2">Task 2: onset of broad rises (horizon 1)</h3>' + kind.expl + "</div>" +
          '<p class="small" style="margin-bottom:10px">Does a month with a broad rise across provinces follow? Counts only, no intervals; based on 7 events across B1 and B2. Persistence caught continuations; no method anticipated an onset.</p>' +
          simpleTable(["Method", "B1 hits / misses / false alarms / correct calm", "B2 hits / misses / false alarms / correct calm"], [["persistence", "Persistence"], ["never", "Never warn"], ["lr_alarm_baserate", "Logistic, alarm at base rate"], ["lr_alarm_05", "Logistic, alarm at 0.5"]].map(function (m) {
            var c1 = D.task2.B1.counts[m[0]], c2 = D.task2.B2.counts[m[0]];
            return [m[1], c1.hits + " / " + c1.misses + " / " + c1.false_alarms + " / " + c1.calm, c2.hits + " / " + c2.misses + " / " + c2.false_alarms + " / " + c2.calm];
          }), "Counted from the saved monthly rows (2 events in B1, 5 in B2).", []) +
          src(["chapters/scripts/outputs/stageC2_task2_B1_h1_primary.csv", "chapters/scripts/outputs/stageC2_task2_B2_h1_primary.csv"]) + "</section>" +
        '<details class="more panel" style="margin-top:16px"><summary>Sensitivity checks for ' + b + " (items 1–13, horizon 1, model fixed)</summary>" +
          '<div style="margin-top:10px">' + simpleTable(["Item", "Model", "Same as last month", "Seasonal naive", "Random list", "Months won vs last month", "Province-months excluded"], D.sens[b].map(function (r) {
            return r.note ? [esc(r.item), "", "", "", "", "", ""] : [esc(r.item), f3(r.model), f3(r.last), f3(r.seasonal), f3(r.random), r.won == null ? "—" : r.won + "/12", r.excluded == null ? "—" : r.excluded];
          }), "Mean precision@8 under each check. Items marked EX-POST are hindsight checks never used for selection.", [1, 2, 3, 4, 6]) + "</div>" +
          '<p class="panel-note">Pooled 24 months (option C, supplementary), horizon 1: ' + D.pooled.filter(function (p) { return p.h === "h1"; }).map(function (p) { return esc(p.name) + " " + sg3(p.diff) + " [" + sg3(p.lo) + ", " + sg3(p.hi) + "]"; }).join("; ") + ".</p>" +
          src(["chapters/scripts/outputs/stageC3_sensitivity.txt", "chapters/scripts/outputs/stageC2_scoring.txt"]) + "</details>";

      var mo = s.months;
      lineChart($("#evMonth"), {
        labels: mo.map(function (m) { return mlab(m.tau).replace(" 20", " '"); }), tickEvery: 2,
        series: [{ key: "model", values: mo.map(function (m) { return m.precision; }) }, { key: "last", values: mo.map(function (m) { return m.last; }) }, { key: "seasonal", values: mo.map(function (m) { return m.seasonal; }) }, { key: "random", values: mo.map(function (m) { return m.random; }) }],
        legendKeys: ["model", "last", "seasonal", "random"], legendNames: { model: "Model (logistic regression)", last: BASE_SHORT.last, seasonal: BASE_SHORT.seasonal, random: BASE_SHORT.random },
        yMin: 0, yMax: 0.6, yStep: 0.1, yFmt: function (v) { return v.toFixed(1); }, ref: { v: 8 / 79, label: "random expectation 0.101" },
        shade: mo.map(function (m) { return m.broad; }),
        aria: "Monthly precision at 8 for " + b + (isP ? ", horizon 1" : ", horizon 2") + ": the model and three baselines over 12 months.",
        help: "Shaded columns are broad-rise months. Precision@8 = hits ÷ 8. Focus the chart and use the arrow keys to step through months.",
        readout: function (i) { var m = mo[i]; return "<b>" + mlong(m.tau) + "</b>" + (m.broad ? " (broad rise)" : "") + ": model " + f3(m.precision) + " (" + m.hits + " of 8) · last month " + f3(m.last) + " · seasonal " + f3(m.seasonal) + " · random " + f3(m.random) + " · AP " + f3(m.ap); }
      });
      $("#evMonthTable").innerHTML = simpleTable(["Month", "Type", "Hits of 8", "Model", "Same as last month", "Seasonal naive", "Random list", "Model AP"],
        mo.map(function (m) { return [mlab(m.tau), m.broad ? "broad rise" : "calm", m.hits, f3(m.precision), f3(m.last), f3(m.seasonal), f3(m.random), f3(m.ap)]; }), null, [2, 3, 4, 5, 6, 7]);
      var kc = s.kcurve;
      var kchart = lineChart($("#evK"), {
        labels: kc.map(function (r) { return String(r.k); }), tickEvery: 4,
        series: [{ key: "model", values: kc.map(function (r) { return r.model; }) }, { key: "last", values: kc.map(function (r) { return r.last; }) }, { key: "seasonal", values: kc.map(function (r) { return r.seasonal; }) }, { key: "random", values: kc.map(function (r) { return r.random; }) }],
        legendKeys: ["model", "last", "seasonal", "random"], legendNames: { model: "Model", last: BASE_SHORT.last, seasonal: BASE_SHORT.seasonal, random: BASE_SHORT.random },
        yMin: 0, yMax: 0.6, yStep: 0.1, yFmt: function (v) { return v.toFixed(1); }, marker: evalState.k - 8,
        aria: "Mean precision at list sizes 8 to 37 for " + b + ", model and three baselines.",
        help: "Use the slider or the arrow keys on the chart to choose k.",
        readout: function (i) { var r = kc[i]; return "<b>k = " + r.k + "</b>: model " + f3(r.model) + " · last month " + f3(r.last) + " · seasonal " + f3(r.seasonal) + " · random " + f3(r.random); },
        onMove: function (i) { setK(kc[i].k, true); }
      });
      function setK(k, fromChart) {
        evalState.k = k; var r = kc[k - 8];
        $("#kRange").value = k; $("#kOut").textContent = k;
        $("#kStats").innerHTML = '<div class="stat" style="min-height:0;padding:12px 14px"><span class="k">Model precision at k = ' + k + '</span><span class="v" style="font-size:30px">' + f3(r.model) + "</span></div>" +
          '<div class="stat" style="min-height:0;padding:12px 14px"><span class="k">Best baseline at k = ' + k + '</span><span class="v" style="font-size:30px">' + f3(Math.max(r.last, r.seasonal, r.random)) + "</span></div>";
        if (!fromChart) kchart.show(k - 8);
      }
      $("#kRange").addEventListener("input", function (e) { setK(+e.target.value); });
      setK(evalState.k, true);
    }
    draw();
  };

  /* ---------- Errors by province ---------- */
  render.provinces = function (main) {
    var view = "both";
    main.innerHTML =
      '<div class="page-head"><div><h1 id="view-title" tabindex="-1">Errors by province</h1><p class="lede">For each province, how often it was among the month\'s 8 largest rises and whether the model\'s top 8 caught it, in the observed blocks (horizon 1, k = 8). This table travels with any ranked list.</p></div><div class="kinds">' + kind.obs + "</div></div>" +
      '<div class="grid g-4" id="pvStats"></div>' +
      '<section class="panel" style="margin-top:16px" aria-labelledby="pv-t"><div class="panel-head"><h2 id="pv-t">All 79 provinces</h2><span class="count" id="pvCount" aria-live="polite"></span></div>' +
        '<div class="controls"><div class="field">Block' + seg("Block", [["both", "B1 + B2"], ["B1", "B1"], ["B2", "B2"]], view) + "</div>" +
          '<label class="field">Search province<input type="search" id="pvQ" autocomplete="off"></label>' +
          '<label class="field">Group<select id="pvG"><option value="">All provinces</option><option value="never">Never caught (had a large rise)</option><option value="barmm">BARMM</option><option value="flat">Long flat-run provinces</option><option value="other">All others</option></select></label></div>' +
        '<div id="pvTable"></div>' +
        '<p class="panel-note">Large rise = among the 8 largest month-on-month rises of that month. Caught = listed in the model\'s top 8 that month. False alarm = listed but not a large rise. Cluster numbers are per block (k-means on training-period behaviour) and are not comparable across blocks.</p>' +
        src(["chapters/scripts/outputs/stageC2_errors_by_province_B1_primary_h1.csv", "chapters/scripts/outputs/stageC2_errors_by_province_B2_primary_h1.csv"]) + attr() + "</section>" +
      '<div class="grid g-2" style="margin-top:16px">' + ["B1", "B2"].map(function (b) {
        var s = B[b].h1;
        return '<section class="panel" aria-labelledby="pv-s' + b + '"><div class="panel-head"><h3 id="pv-s' + b + '">' + esc(B[b].label) + " · summary as printed</h3>" + kind.obs + '</div><ul class="small" style="margin:0;padding-left:18px">' + s.error_lines.map(function (l) { return "<li>" + esc(l.text) + "</li>"; }).join("") + "</ul>" +
          '<p class="small muted" style="margin-top:8px">k-means silhouettes: ' + s.silhouette.map(function (x) { return "c = " + x.c + ": " + f3(x.s); }).join("; ") + "; chosen c = " + s.chosen_c + ".</p>" +
          src("chapters/scripts/outputs/stageC2_scoring.txt", "lines " + s.error_lines[0].line + "–" + s.error_lines[s.error_lines.length - 1].line) + "</section>";
      }).join("") + "</div>";
    var cols = [
      { key: "p", label: "Province", fmt: function (r) { return "<b>" + esc(r.p) + "</b>" + (r.never ? ' <span class="badge b-notmet" style="font-size:12px">Never caught</span>' : ""); } },
      { key: "pos", label: "Large rises", num: true, sortVal: function (r) { return -r.pos; } },
      { key: "caught", label: "Caught", num: true, sortVal: function (r) { return -r.caught; } },
      { key: "missed", label: "Missed", num: true, sortVal: function (r) { return -r.missed; } },
      { key: "listed", label: "Months listed", num: true, sortVal: function (r) { return -r.listed; } },
      { key: "fa", label: "False alarms", num: true, sortVal: function (r) { return -r.fa; } },
      { key: "cluster", label: "Cluster", fmt: function (r) { return esc(r.cluster); } },
      { key: "groups", label: "Group", fmt: function (r) { return '<div class="flags">' + (r.barmm ? '<span class="badge b-tag">BARMM</span>' : "") + (r.flat ? '<span class="badge b-tag">Long flat-run</span>' : "") + "</div>"; } }
    ];
    function build() {
      return Object.keys(E.B1).map(function (p) {
        var g = function (k) { return view === "both" ? both(p, k) : E[view][p][k]; };
        return { p: p, pos: g("positives"), caught: g("caught"), missed: g("missed"), listed: g("listed"), fa: g("false_alarms"),
          cluster: view === "both" ? "B1: " + E.B1[p].cluster + " · B2: " + E.B2[p].cluster : String(E[view][p].cluster),
          barmm: E.B1[p].barmm, flat: E.B1[p].flat_run, never: g("caught") === 0 && g("positives") > 0 };
      });
    }
    var tbl = sortTable($("#pvTable"), cols, [], { tall: true, sortKey: "missed", caption: "Sort by any column. Counts are months in the selected block(s)." });
    function stats(rows) {
      var sum = function (k, f) { return rows.filter(f || function () { return true; }).reduce(function (a, r) { return a + r[k]; }, 0); };
      var barm = function (r) { return r.barmm; };
      $("#pvStats").innerHTML =
        '<div class="stat stat-yellow"><span class="k">Large rises caught</span><span class="v">' + sum("caught") + " <small>of " + sum("pos") + '</small></span><span class="s">' + (view === "both" ? "B1 + B2" : view) + " · 8 large rises per month × 12 months per block</span></div>" +
        '<div class="stat stat-ink"><span class="k">BARMM large rises caught</span><span class="v">' + sum("caught", barm) + " <small>of " + sum("pos", barm) + '</small></span><span class="s">Basilan, Lanao del Sur, Maguindanao, Tawi-Tawi; never listed</span></div>' +
        '<div class="stat"><span class="k">Provinces never caught</span><span class="v">' + rows.filter(function (r) { return r.never; }).length + '</span><span class="s">had at least one large rise, never caught</span></div>' +
        '<div class="stat"><span class="k">Provinces never listed</span><span class="v">' + rows.filter(function (r) { return r.listed === 0; }).length + '</span><span class="s">of 79 in ' + (view === "both" ? "both blocks" : view) + "</span></div>";
    }
    function apply() {
      var q = $("#pvQ").value.trim().toLowerCase(), g = $("#pvG").value, all = build();
      var f = all.filter(function (r) { return (!q || r.p.toLowerCase().indexOf(q) >= 0) && (!g || (g === "never" && r.never) || (g === "barmm" && r.barmm) || (g === "flat" && r.flat) || (g === "other" && !r.barmm && !r.flat)); });
      stats(all); tbl.setRows(f); $("#pvCount").textContent = "Showing " + f.length + " of 79 provinces";
    }
    bindSeg(main, function (v) { view = v; apply(); });
    $("#pvQ").addEventListener("input", apply); $("#pvG").addEventListener("change", apply);
    apply();
  };

  /* ---------- Price data (EDA) ---------- */
  render.prices = function (main) {
    var nat = D.eda.national, t = D.eda.table, cal = D.eda.calendar, bm = D.eda.broad_months;
    main.innerHTML =
      '<div class="page-head"><div><h1 id="view-title" tabindex="-1">Price data</h1><p class="lede">A description of the PSA regular-milled rice retail price data behind the study: 79 provinces, January 2018 to November 2026. Nothing on this page is a model output.</p></div><div class="kinds">' + kind.eda + "</div></div>" +
      '<div class="grid g-4">' +
        '<div class="stat stat-yellow"><span class="k">National average, ' + mlong(nat[nat.length - 1].m) + '</span><span class="v">₱' + nat[nat.length - 1].p.toFixed(2) + '</span><span class="s">per kg, PSA national row</span></div>' +
        '<div class="stat stat-ink"><span class="k">Rise, Nov 2025 → Apr 2026</span><span class="v">₱40.29 → ₱51.51</span><span class="s">national average, per kg</span></div>' +
        '<div class="stat"><span class="k">Province-months</span><span class="v">8,453</span><span class="s">107 months × 79 provinces; no missing price</span></div>' +
        '<div class="stat"><span class="k">Broad-rise months (whole file)</span><span class="v">' + bm.length + '</span><span class="s">share of provinces rising ≥ 3.17% above 0.225</span></div>' +
      "</div>" +
      '<section class="panel" style="margin-top:16px" aria-labelledby="pr-nat"><div class="panel-head"><h2 id="pr-nat">National average retail price, regular-milled rice</h2>' + kind.eda + '</div><div id="prNat"></div>' +
        '<details class="tv"><summary>Table view (' + nat.length + " months)</summary>" + simpleTable(["Month", "₱ per kg"], nat.map(function (x) { return [mlab(x.m), x.p.toFixed(2)]; }), null, [1]) + "</details>" +
        '<p class="panel-note">Broad-rise months in the whole file (description only, computed after scoring): ' + bm.map(mlab).join(", ") + ". Shaded columns mark them.</p>" +
        src([D.raw.path, "chapters/scripts/outputs/stageC4_derived.txt"], "PSA national row and RQ2 description") + attr() + "</section>" +
      '<div class="grid g-2" style="margin-top:16px">' +
        '<section class="panel" aria-labelledby="pr-cal"><div class="panel-head"><h2 id="pr-cal">Average month-on-month change by calendar month</h2>' + kind.eda + '</div><div id="prCal"></div>' +
          '<details class="tv"><summary>Table view</summary>' + simpleTable(["Month", "Mean %", "Median %", "SD", "Province-months"], cal.map(function (c) { return [MONTHS_L[c.m - 1], c.mean.toFixed(3), c.median.toFixed(3), c.sd.toFixed(3), c.n]; }), null, [1, 2, 3, 4]) + "</details>" +
          src("submission/build_scripts/eda_stats.txt", "section “MoM by calendar month”") + attr() + "</section>" +
        '<section class="panel" aria-labelledby="pr-yr"><div class="panel-head"><h2 id="pr-yr">Price and monthly change by year</h2>' + kind.eda + "</div>" +
          simpleTable(["Year", "Price mean", "Price median", "Price SD", "Price min–max", "MoM mean", "MoM median", "MoM SD", "MoM min–max", "Zero MoM (%)"], t.slice(1).map(function (r) { return r.map(function (c) { return esc(String(c).replace(/\*\*/g, "")); }); }), "Price in ₱/kg; month-on-month (MoM) change in %; across all 79 provinces. Submission Table 2.", [1, 2, 3, 4, 5, 6, 7, 8, 9]) +
          src("submission/build_scripts/table_eda.json") + attr() + "</section>" +
      "</div>";
    var bmSet = {}; bm.forEach(function (m) { bmSet[m] = 1; });
    lineChart($("#prNat"), {
      labels: nat.map(function (x) { return x.m.slice(0, 4); }), tickEvery: 12, series: [{ key: "model", values: nat.map(function (x) { return x.p; }) }],
      shade: nat.map(function (x) { return !!bmSet[x.m]; }),
      yMin: 30, yMax: 55, yStep: 5, yFmt: function (v) { return "₱" + v; }, h: 300,
      aria: "Line chart of the national average retail price of regular-milled rice by month, January 2018 to November 2026, with broad-rise months shaded.",
      help: "Focus the chart and use the arrow keys, Home and End to step through months.",
      readout: function (i) { return "<b>" + mlong(nat[i].m) + "</b>: ₱" + nat[i].p.toFixed(2) + " per kg" + (bmSet[nat[i].m] ? " · broad-rise month" : ""); }
    });
    barChart($("#prCal"), {
      values: cal.map(function (c) { return c.mean; }), labels: cal.map(function (c) { return MONTHS[c.m - 1]; }),
      yMin: -1.5, yMax: 2, yStep: 0.5, yFmt: function (v) { return v.toFixed(1) + "%"; }, hl: function (i) { return cal[i].m === 12; },
      aria: "Bar chart of the mean month-on-month price change by calendar month, all years and provinces.",
      help: "December, the demonstration's target month, is highlighted. Means pool all years 2018–2026; they describe the data and are not a forecast.",
      readout: function (i) { var c = cal[i]; return "<b>" + MONTHS_L[c.m - 1] + "</b>: mean " + c.mean.toFixed(3) + "%, median " + c.median.toFixed(3) + "%, SD " + c.sd.toFixed(3) + " (" + c.n + " province-months)"; }
    });
  };

  /* ---------- About ---------- */
  render.about = function (main) {
    var FIND = [
      "<b>Top-8 criterion not met</b> (BSC2) in B1 or B2; both blocks are descriptive only (DSC3).",
      "<b>Whole-ranking evidence:</b> mean average precision was above every baseline in both blocks.",
      "<b>Blind spots:</b> the four BARMM provinces, Guimaras, Catanduanes and Aurora were never caught in either block."
    ];
    var LIM_MAIN = [
      "<b>Scores are not calibrated probabilities</b> (not calibrated above about 0.20). They order provinces by relative risk.",
      "<b>Small evidence base.</b> 12 months per block, with the month as the unit of evidence; intervals are approximate and the noise floor is 0.055 at k = 8.",
      "<b>The random baseline is one fixed list</b> of 8 provinces used in every month; in B2 it scored 0.146 against an expected 0.101.",
      "<b>No claim about price impact.</b> There are no release records.",
      "<b>Data caveats.</b> Possible revisions to past values; how PSA's two collection rounds are combined; the Maguindanao row after 2022; Quirino's April 2026 rise; the 9 December 2026 download date is only an upper bound on release dates."
    ];
    var LIM_MORE = [
      "<b>The blocks differ in kind.</b> B1 continues the 2023–24 surge; B2 contains the start of a new surge (5 broad-rise months).",
      "<b>Scoring approval did not follow the pre-registered step (deviation 1).</b> The written group approval was not given before scoring; scoring ran on the researchers' own Gate B checks.",
      "<b>Earlier sightings of evaluation-period values</b> could not be undone; no Stage C decision used B1 or B2 values.",
      "<b>Many comparisons, no correction.</b> Read any single secondary interval that excludes zero with this in mind.",
      "<b>National features cannot reorder provinces by themselves</b> in an additive model; regime flags were nearly unused in B1.",
      "<b>The later-block plan (B3) cannot run as written</b> and has not been run; the January 2027 list is blocked as coded."
    ];
    var OPEN = [
      ["Latest ranking", "Duty rate in force on 1 December 2026; whether the food security emergency (R3) is still in force; November revisions between 1 and 9 December."],
      ["Evaluation", "The k = 37 mapping to DC 07 is the researchers' interpretation, not an agency clarification."],
      ["List size", "NFA capacity, the minimum useful margin and the 95% level have no source [NO BASIS FOUND]."],
      ["Price data", "First release date of each month; revisions; how the two collection rounds are combined; Maguindanao row coverage; cause of Quirino's April 2026 rise."]
    ];
    main.innerHTML =
      '<div class="page-head"><div><h1 id="view-title" tabindex="-1">Method &amp; sources</h1><p class="lede">What the numbers mean, what this page cannot tell you, and the file behind every value.</p></div></div>' +
      '<div class="grid g-2">' +
        '<section class="panel" aria-labelledby="ab-what"><div class="panel-head"><h2 id="ab-what">What the ranking is</h2></div>' +
          '<dl class="kv" style="grid-template-columns:1fr">' +
            '<dt>Question</dt><dd style="text-align:left;font-weight:500">Which provinces are most likely to be among the 8 largest month-on-month rises in regular-milled rice retail price next month?</dd>' +
            '<dt>Model</dt><dd style="text-align:left;font-weight:500">Logistic regression (C = 0.01, frozen), 13 price features plus policy flags, refit each month on all published months. No fitted model is saved; this dashboard does not refit or rescore.</dd>' +
            '<dt>Ranking score</dt><dd style="text-align:left;font-weight:500">' + SCORE_NOTE + "</dd>" +
            '<dt>k = 8</dt><dd style="text-align:left;font-weight:500">' + K_NOTE + " NFA's actual capacity was not found [NO BASIS FOUND].</dd>" +
            '<dt>Baselines</dt><dd style="text-align:left;font-weight:500">Same as last month (persistence); seasonal naive; realised random list (one fixed list of 8; expected precision 0.101).</dd>' +
            '<dt>Intended use</dt><dd style="text-align:left;font-weight:500">' + esc(D.role) + " Staff would check listed provinces against local prices, stock and LGU participation. The list never decides how much rice to send and never triggers a release.</dd>" +
          "</dl></section>" +
        '<section class="panel" aria-labelledby="ab-kinds"><div class="panel-head"><h2 id="ab-kinds">Kinds of content on this page</h2></div>' +
          simpleTable(["Label", "Meaning", "Where"], [
            [kind.obs, "Pre-registered evaluation, scored once on 12 months per block", "Overview, Evaluation, Errors by province"],
            [kind.sens, "Horizon 2, other model families, sensitivity items; not the primary result", "Evaluation"],
            [kind.demo, "December 2026 list made once with frozen settings; no outcome yet", "Latest ranking"],
            [kind.eda, "Description of the PSA price data; not a model output", "Overview, Price data"],
            [kind.diag, "Checks on the method (bootstrap seeds)", "Evaluation"],
            [kind.expl, "Task 2 counts, no intervals", "Evaluation"]], null, []) + "</section>" +

      "</div>" +
      '<div class="grid g-2" style="margin-top:16px">' +
        '<section class="panel" aria-labelledby="ab-find"><div class="panel-head"><h2 id="ab-find">Evaluation findings</h2>' + kind.obs + '</div><ul class="lim">' + FIND.map(function (l) { return "<li>" + l + "</li>"; }).join("") + "</ul>" + src("chapters/scripts/outputs/stageC2_scoring.txt") + "</section>" +
        '<section class="panel" aria-labelledby="ab-lim"><div class="panel-head"><h2 id="ab-lim">Study limitations</h2></div><ul class="lim">' + LIM_MAIN.map(function (l) { return "<li>" + l + "</li>"; }).join("") + "</ul>" +
          '<details class="more"><summary>' + LIM_MORE.length + ' more limitations</summary><ul class="lim" style="margin-top:8px">' + LIM_MORE.map(function (l) { return "<li>" + l + "</li>"; }).join("") + "</ul></details>" +
          src("chapters/14_full_paper.md", "section 5.4") + "</section>" +
      "</div>" +
      '<section class="panel" style="margin-top:16px" aria-labelledby="ab-ver"><div class="panel-head"><h2 id="ab-ver">Unverified items that affect these views</h2></div>' +
        '<p class="small muted" style="margin-bottom:10px">Only the open items that bear on what this dashboard shows. None changes a saved result. The full register is Appendix C of the paper.</p>' +
        simpleTable(["View", "Not yet verified"], OPEN.map(function (o) { return ["<b>" + esc(o[0]) + "</b>", esc(o[1])]; }), null, []) +
        '<p class="small" style="margin-top:10px">' + esc(D.attribution) + " Licence: " + esc(D.licence) + ". Raw file <code>" + esc(D.raw.name) + "</code> matches the frozen pre-registration (SHA-256 <code>" + esc(D.raw.sha256.slice(0, 12)) + "…</code>).</p>" +
        src(["chapters/14_full_paper.md", "chapters/21_stageL_review_report.md"], "Appendix C; section 6") + "</section>" +
      '<section class="panel" style="margin-top:16px" aria-labelledby="ab-src"><div class="panel-head"><h2 id="ab-src">Source files read by this build</h2></div>' +
        simpleTable(["File (relative to the project root)", "SHA-256 at build time", "Used for"], D.sources.map(function (s) { return ["<code>" + esc(s.path) + "</code>", '<code title="' + s.sha256 + '">' + s.sha256.slice(0, 16) + "…</code>", esc(s.views.join("; "))]; }), "Files with “synthetic” in the name are pipeline tests and are not read.", []) +
        '<p class="panel-note">Rebuild with <code>python -I dashboard/build_dashboard.py</code>. The build fails if any counted or averaged value differs from the value printed in the saved text outputs, or if the raw data hash differs from the pre-registration.</p></section>';
  };

  /* ---------------- router ---------------- */
  var main = $("#main"), current = null;
  function route() {
    var id = (location.hash || "#overview").slice(1);
    if (!render[id]) id = "overview";
    document.querySelectorAll("#nav a").forEach(function (a) { if (a.getAttribute("data-view") === id) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current"); });
    var label = VIEWS.filter(function (v) { return v.id === id; })[0].label;
    document.title = label + " · " + D.title;
    var first = current === null;
    current = id;
    render[id](main);
    if (!first) { var h = $("#view-title"); if (h) h.focus({ preventScroll: false }); window.scrollTo(0, 0); }
  }
  window.addEventListener("hashchange", route);
  var bucket = function () { var w = window.innerWidth; return w < 520 ? 0 : w < 860 ? 1 : 2; }, lastB = bucket(), rt = null;
  window.addEventListener("resize", function () { clearTimeout(rt); rt = setTimeout(function () { var b = bucket(); if (b !== lastB) { lastB = b; render[current](main); } }, 200); });
  route();
})();
