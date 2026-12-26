/* Airknot: a tiny playable level for the site (ten planes). Plain JS, no dependencies.
   Rules as in the game: tap a plane; it flies straight ahead and can leave only if nothing is in its way
   up to the edge of the board. Hitting another trail costs an attempt (three per level). */
(function () {
  "use strict";
  var LEVEL = {"W":7,"H":9,"planes":[{"cells":[[4,3],[4,2],[3,2],[3,1]],"d":"S"},{"cells":[[1,7],[2,7],[2,6],[3,6],[4,6]],"d":"W"},{"cells":[[6,3],[6,4],[5,4],[5,3]],"d":"N"},{"cells":[[2,3],[2,4],[2,5],[3,5],[4,5],[5,5]],"d":"N"},{"cells":[[6,6],[5,6],[5,7],[5,8]],"d":"E"},{"cells":[[0,7],[0,8],[1,8],[2,8]],"d":"N"},{"cells":[[2,1],[2,2],[1,2],[0,2],[0,1]],"d":"N"},{"cells":[[3,0],[2,0],[1,0],[1,1]],"d":"E"},{"cells":[[4,0],[4,1],[5,1],[6,1]],"d":"N"},{"cells":[[3,8],[3,7],[4,7]],"d":"S"}]};
  var C = 36, W = LEVEL.W, H = LEVEL.H, VW = W * C, VH = H * C, ATT = 3;
  var COLORS = ["#1f3a60", "#2a62c9", "#1d8a99", "#51688f"], WARN = "#e3a13b";
  var DIRS = { N: [0, -1], E: [1, 0], S: [0, 1], W: [-1, 0] }, ANG = { N: 0, E: 90, S: 180, W: 270 };
  var PLANE = "M0 -20C1.9 -20 2.6 -17 2.6 -14L2.6 -5L18 3L18 6.5L2.6 2.5L2.4 11L7 14.500L7 17L0 15.500L-7 17L-7 14.500L-2.4 11L-2.6 2.5L-18 6.5L-18 3L-2.6 -5L-2.6 -14C-2.6 -17 -1.9 -20 0 -20Z";
  var RM = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var NS = "http://www.w3.org/2000/svg";

  function el(name, attrs, parent) {
    var e = document.createElementNS(NS, name);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e); return e;
  }
  function ctr(c) { return [(c[0] + 0.5) * C, (c[1] + 0.5) * C]; }
  function f(n) { return n.toFixed(1); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function ease(t) { return t * t * (3 - 2 * t); }

  // polyline helpers (arc-length parameter)
  function lengths(pts) { var L = [0]; for (var i = 1; i < pts.length; i++) L.push(L[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); return L; }
  function at(pts, L, u) {
    u = clamp(u, 0, L[L.length - 1]);
    for (var i = 1; i < pts.length; i++) if (u <= L[i]) {
      var t = (u - L[i - 1]) / ((L[i] - L[i - 1]) || 1);
      return [pts[i - 1][0] + (pts[i][0] - pts[i - 1][0]) * t, pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * t];
    }
    return pts[pts.length - 1];
  }
  function slice(pts, L, u0, u1) {
    var out = [at(pts, L, u0)];
    for (var i = 1; i < pts.length - 1; i++) if (L[i] > u0 && L[i] < u1) out.push(pts[i]);
    out.push(at(pts, L, u1)); return out;
  }
  function rounded(pts, r) {
    if (pts.length < 2) return "";
    var d = "M" + f(pts[0][0]) + " " + f(pts[0][1]);
    for (var i = 1; i < pts.length - 1; i++) {
      var a = pts[i - 1], b = pts[i], c = pts[i + 1];
      var la = Math.hypot(b[0] - a[0], b[1] - a[1]), lc = Math.hypot(c[0] - b[0], c[1] - b[1]);
      var ra = Math.min(r, la / 2), rc = Math.min(r, lc / 2);
      var p1 = [b[0] + (a[0] - b[0]) * ra / la, b[1] + (a[1] - b[1]) * ra / la];
      var p2 = [b[0] + (c[0] - b[0]) * rc / lc, b[1] + (c[1] - b[1]) * rc / lc];
      d += "L" + f(p1[0]) + " " + f(p1[1]) + "Q" + f(b[0]) + " " + f(b[1]) + " " + f(p2[0]) + " " + f(p2[1]);
    }
    var e = pts[pts.length - 1]; return d + "L" + f(e[0]) + " " + f(e[1]);
  }

  function init(root) {
    var boardBox = root.querySelector(".akd__board"), attBox = root.querySelector(".akd__att"), leftEl = root.querySelector(".akd__left"),
        msg = root.querySelector(".akd__msg"), overBox = root.querySelector(".akd__over"), hintBtn = root.querySelector("[data-akd-hint]"),
        restartBtn = root.querySelector("[data-akd-restart]");
    var svg = el("svg", { viewBox: "0 0 " + VW + " " + VH, class: "akd__svg", role: "group", "aria-label": "Airknot practice level: ten planes" }, boardBox);
    var defs = el("defs", {}, svg);
    var clip = el("clipPath", { id: "akc" + Math.random().toString(36).slice(2, 7) }, defs);
    el("rect", { x: 0, y: 0, width: VW, height: VH, rx: 16 }, clip);
    var bg = el("g", { "clip-path": "url(#" + clip.id + ")" }, svg);
    var grad = el("linearGradient", { id: clip.id + "g", x1: 0, y1: 0, x2: 0, y2: 1 }, defs);
    el("stop", { offset: 0, "stop-color": "#f7f9fd" }, grad); el("stop", { offset: 1, "stop-color": "#e4eaf4" }, grad);
    el("rect", { x: 0, y: 0, width: VW, height: VH, fill: "url(#" + grad.id + ")" }, bg);
    for (var x = 1; x < W; x++) el("line", { x1: x * C, y1: 0, x2: x * C, y2: VH, stroke: "#25406b", "stroke-opacity": ".07" }, bg);
    for (var y = 1; y < H; y++) el("line", { x1: 0, y1: y * C, x2: VW, y2: y * C, stroke: "#25406b", "stroke-opacity": ".07" }, bg);
    var layer = el("g", {}, bg);

    var planes = LEVEL.planes.map(function (p, i) {
      var cells = p.cells, n = cells.length, dir = DIRS[p.d], head = cells[0];
      var rayCells = 0, cx = head[0], cy = head[1];
      while (true) { cx += dir[0]; cy += dir[1]; if (cx < 0 || cy < 0 || cx >= W || cy >= H) break; rayCells++; }
      var body = cells.slice().reverse().map(ctr), h = ctr(head);
      var edge = (rayCells + 0.5) * C, smax = edge + (n - 1) * C + 0.7 * C;
      var path = body.concat([[h[0] + dir[0] * smax, h[1] + dir[1] * smax]]);
      var L = lengths(path), u0 = (n - 1) * C, color = COLORS[i % COLORS.length];
      var g = el("g", { class: "akd__pl", tabindex: 0, role: "button", "aria-label": "Plane " + (i + 1) + ", heading " + ({ N: "north", E: "east", S: "south", W: "west" })[p.d] }, layer);
      var halo = el("circle", { class: "akd__halo", r: C * 0.62 }, g);
      var trail = el("path", { class: "akd__trail", fill: "none", "stroke-width": C * 0.26, "stroke-linecap": "round", "stroke-linejoin": "round" }, g);
      var shadow = el("path", { d: PLANE, class: "akd__shadow" }, g);
      var glyph = el("path", { d: PLANE, class: "akd__glyph", stroke: "#fff", "stroke-width": 1.4, "stroke-linejoin": "round" }, g);
      var hit = el("path", { class: "akd__hit", fill: "none", "stroke-width": C * 0.95, "stroke-linecap": "round", "stroke-linejoin": "round", d: rounded(slice(path, L, 0, u0), 10) }, g);
      g.style.setProperty("--c", color);
      return { i: i, cells: cells, n: n, d: p.d, dir: dir, rayCells: rayCells, edge: edge, smax: smax, path: path, L: L, u0: u0, gone: false, g: g, trail: trail, glyph: glyph, shadow: shadow, halo: halo, hit: hit, color: color };
    });

    var attempts, busy, over, mistakes, owner;
    function draw(p, s, fade) {
      var pts = slice(p.path, p.L, s, p.u0 + s);
      p.trail.setAttribute("d", rounded(pts, 11));
      var h = at(p.path, p.L, p.u0 + s), sc = (0.82 + 0.3 * fade);
      var tr = "translate(" + f(h[0]) + " " + f(h[1]) + ") rotate(" + ANG[p.d] + ") scale(" + sc.toFixed(3) + ")";
      p.glyph.setAttribute("transform", tr);
      p.shadow.setAttribute("transform", "translate(" + f(h[0] + 3 + fade * 7) + " " + f(h[1] + 4 + fade * 9) + ") rotate(" + ANG[p.d] + ") scale(" + sc.toFixed(3) + ")");
      p.glyph.style.opacity = 1 - fade; p.shadow.style.opacity = (1 - fade) * 0.18;
    }
    function blockerOf(p) {
      var cx = p.cells[0][0], cy = p.cells[0][1];
      for (var k = 1; ; k++) {
        cx += p.dir[0]; cy += p.dir[1];
        if (cx < 0 || cy < 0 || cx >= W || cy >= H) return null;
        var o = owner[cx + "," + cy]; if (o !== undefined && !planes[o].gone) return { plane: planes[o], k: k };
      }
    }
    function indexOwners() { owner = {}; planes.forEach(function (p) { p.cells.forEach(function (c) { owner[c[0] + "," + c[1]] = p.i; }); }); }
    function left() { return planes.filter(function (p) { return !p.gone; }).length; }
    function say(t) { msg.textContent = t; }
    function showAttempts() {
      attBox.innerHTML = "";
      for (var a = 0; a < ATT; a++) {
        var s = el("svg", { viewBox: "-20 -22 40 42", width: 18, height: 19, class: a < attempts ? "" : "is-lost", "aria-hidden": "true" }, attBox);
        el("path", { d: PLANE, transform: "rotate(45)" }, s);
      }
      attBox.setAttribute("aria-label", attempts + " attempts left");
    }
    function showLeft() { var n = left(); leftEl.textContent = n + (n === 1 ? " plane left" : " planes left"); }
    function animate(dur, step, done) {
      if (RM) { step(1); done(); return; }
      var t0 = null;
      (function frame(ts) { if (t0 === null) t0 = ts; var t = clamp((ts - t0) / dur, 0, 1); step(t); if (t < 1) requestAnimationFrame(frame); else done(); })(performance.now());
    }
    function overlay(title, text, label) {
      overBox.innerHTML = "";
      var b = document.createElement("div"); b.className = "akd__card";
      var h = document.createElement("strong"); h.textContent = title; var p = document.createElement("span"); p.textContent = text;
      var btn = document.createElement("button"); btn.type = "button"; btn.className = "akd__btn akd__btn--on"; btn.textContent = label; btn.addEventListener("click", reset);
      b.appendChild(h); b.appendChild(p); b.appendChild(btn); overBox.appendChild(b); overBox.hidden = false; btn.focus({ preventScroll: true });
    }
    function tap(p) {
      if (busy || over || p.gone) return;
      clearHints(); busy = true;
      var bl = blockerOf(p);
      if (!bl) {
        say("Clear. Off it goes.");
        p.g.classList.add("is-flying"); layer.appendChild(p.g);
        var dur = clamp(p.smax / 0.62, 380, 900);
        animate(dur, function (t) {
          var s = p.smax * (t * t * 0.55 + t * 0.45);
          draw(p, s, clamp((s - p.edge + 0.25 * C) / (0.9 * C), 0, 1));
        }, function () {
          p.gone = true; p.g.style.display = "none"; showLeft(); busy = false;
          if (left() === 0) { over = true; say(mistakes ? "Sky cleared with " + mistakes + (mistakes === 1 ? " mistake." : " mistakes.") : "Sky cleared. No mistakes."); overlay("Sky cleared", mistakes ? mistakes + (mistakes === 1 ? " mistake" : " mistakes") + ". Can you do it clean?" : "Not a single collision.", "Play again"); }
          else say(left() + (left() === 1 ? " plane" : " planes") + " to go. Find the right order.");
        });
      } else {
        var reach = (bl.k - 1) * C + 0.42 * C, b = bl.plane;
        attempts--; mistakes++; showAttempts();
        animate(RM ? 1 : 520, function (t) {
          var s = t < 0.45 ? reach * ease(t / 0.45) : reach * (1 - ease((t - 0.45) / 0.55));
          draw(p, s, 0);
        }, function () {
          draw(p, 0, 0);
          p.g.classList.add("is-warn"); b.g.classList.add("is-warn");
          say("Blocked. Another plane is in the way.");
          setTimeout(function () {
            p.g.classList.remove("is-warn"); b.g.classList.remove("is-warn"); busy = false;
            if (attempts <= 0) { over = true; say("Out of attempts."); overlay("Out of attempts", "A plane can only leave when nothing is in its way.", "Try again"); }
          }, RM ? 700 : 1100);
        });
      }
    }
    function freeOnes() { return planes.filter(function (p) { return !p.gone && !blockerOf(p); }); }
    function clearHints() { planes.forEach(function (p) { p.g.classList.remove("is-hint"); }); }
    function hint() {
      if (busy || over) return; clearHints();
      var fr = freeOnes(); if (!fr.length) return;
      fr[0].g.classList.add("is-hint"); say("This one can leave.");
      setTimeout(clearHints, 2200);
    }
    function reset() {
      indexOwners(); attempts = ATT; busy = false; over = false; mistakes = 0;
      overBox.hidden = true; overBox.innerHTML = "";
      planes.forEach(function (p) { p.gone = false; p.g.style.display = ""; p.g.classList.remove("is-warn", "is-hint", "is-flying"); draw(p, 0, 0); });
      // restore stacking order
      planes.forEach(function (p) { layer.appendChild(p.g); });
      showAttempts(); showLeft(); say("Tap a plane. It flies straight ahead, if nothing is in its way.");
    }
    planes.forEach(function (p) {
      p.g.addEventListener("click", function () { tap(p); });
      p.g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); tap(p); } });
    });
    hintBtn.addEventListener("click", hint); restartBtn.addEventListener("click", reset);
    root.__akd = { planes: planes, tap: function (i) { tap(planes[i]); }, state: function () { return { attempts: attempts, left: left(), over: over, busy: busy }; } };
    reset();
  }

  document.querySelectorAll("[data-akd]").forEach(init);
})();
