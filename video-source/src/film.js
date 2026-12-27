// The film, scene by scene. All times come from the narration (timeline.json).
const pill = (parent, text, color, bg, style) => el(parent, "", `<span class="pill" style="color:${color};background:${bg}">${text}</span>`, style);
const POINTS = [[260, 720], [520, 500], [690, 800], [980, 520], [1130, 830], [1390, 560], [1640, 780]];

function openScene() {
  const s = scene("open", { tail: .5 });
  const gate = el(s, "", `<img src="../assets/campus-gate.jpg" style="width:1920px;display:block">`, { left: 0, top: 232 });
  film.fromTo(gate, { y: 190, scale: 1.1 }, { y: 0, scale: 1, duration: 5.6, ease: "power2.out", transformOrigin: "50% 30%" }, 0);
  const words = lines(s, "center xl", "Every student|deserves to be heard.", { top: 86 });
  show(words, at("o1") - .15, { stagger: .32 });
  // three places of the campus, as three tall windows
  const t = end("o1") + .75, pics = [["cs-department.jpg", "50%"], ["cs-courtyard.jpg", "62%"], ["lecture-theatres.jpg", "58%"]];
  pics.forEach(([src, x], i) => {
    const c = el(s, "", `<img src="../assets/${src}" style="position:absolute;height:1180px;left:${-(1573 - 640) * parseFloat(x) / 100}px;top:-50px">`, { left: i * 640, top: 0, width: 641, height: 1080, overflow: "hidden" });
    film.fromTo(c, { clipPath: "inset(100% 0 0 0)" }, { clipPath: "inset(0% 0 0 0)", duration: .85, ease: "glide" }, t + i * .13);
    film.fromTo($("img", c), { scale: 1.16 }, { scale: 1, duration: 2.6, ease: "power2.out" }, t + i * .13);
  });
  sound("whoosh", t + .1); sound("whoosh", t + 1.15);
  const sheet = el(s, "", "", { left: 0, top: 0, width: W, height: H, background: "#fff" });
  film.fromTo(sheet, { clipPath: "inset(0 0 100% 0)" }, { clipPath: "inset(0 0 0% 0)", duration: .75, ease: "glide" }, t + 1.1);
  const n = at("o2") + .1;
  const logo = el(s, "", `<img src="../assets/logo.png" style="width:220px;display:block">`, { left: 850, top: 190 });
  film.fromTo(logo, { autoAlpha: 0, scale: .55, rotation: -70 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 1.4, ease: "rise" }, n - .15);
  sound("impact", n - .1);
  show(lines(s, "center", "Student Voice Portal", { top: 470, fontSize: 148, color: NAVY }), n + .15, { duration: 1.2 });
  show(lines(s, "center", "Raise your voice. Follow it until it’s resolved.", { top: 670, fontSize: 46, fontWeight: 500, letterSpacing: "-.015em", color: BLUE }), n + 1.5);
}

function problemScene() {
  ground(BG, S("problem") - .5, "rise");
  const s = scene("problem", { lead: .6 });
  changing(s, "l", [[S("problem") + .2, "Whom do I ask?"], [at("p1") + 2.9, "What happens next?"], [at("p2") + .1, "It should not disappear."], [at("p3") + .3, "A clear way to be heard."]], { left: 120, top: 120 }, SE("problem") - .25);
  // one line: lost at first, then straight
  const draw = svg(s, `<path id="lost" stroke="${BLUE}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><circle id="head" r="15" fill="${BLUE}"/>`, { left: 0, top: 0, width: W, height: H });
  const N = 240, P = POINTS;
  const wander = u => {   // a smooth curve through the points (Catmull-Rom)
    const k = Math.min(P.length - 2, Math.floor(u * (P.length - 1))), f = u * (P.length - 1) - k;
    const g = i => P[Math.max(0, Math.min(P.length - 1, i))], [a, b, c, d] = [g(k - 1), g(k), g(k + 1), g(k + 2)];
    return [0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f ** 3));
  };
  const o = { len: 0, straight: 0, dim: 0 };
  const redraw = () => {
    const pts = [];
    for (let i = 0; i <= N; i++) {
      const u = i / N * o.len, [x, y] = wander(u), k = o.straight;
      pts.push([x * (1 - k) + (360 + 1200 * u) * k, y * (1 - k) + 640 * k]);
    }
    $("#lost", draw).setAttribute("d", "M" + pts.map(q => q.map(v => v.toFixed(1)).join(" ")).join("L"));
    $("#lost", draw).setAttribute("opacity", o.dim); const h = pts[N];
    $("#head", draw).setAttribute("cx", h[0]); $("#head", draw).setAttribute("cy", h[1]); $("#head", draw).setAttribute("opacity", o.dim);
  };
  redraw();
  const a = at("p1"), b = at("p2"), c = at("p3");
  film.to(o, { dim: 1, duration: .3, onUpdate: redraw }, a - .2);
  film.fromTo(o, { len: 0 }, { len: 1, duration: 4.9, ease: "power1.inOut", onUpdate: redraw }, a - .1);
  film.to(o, { dim: .16, duration: .9, onUpdate: redraw }, b + 1.1);
  film.to(o, { dim: 1, duration: .5, onUpdate: redraw }, c - .1);
  film.to(o, { straight: 1, duration: 1.3, ease: "glide", onUpdate: redraw }, c - .1);
  sound("whoosh", c + .1);
  [["Which office?", 1, -84], ["Which form?", 2, 34], ["Which person?", 3, -84], ["Did anyone read it?", 4, 34], ["Is it solved?", 5, -84]].forEach(([w, i, dy]) => {
    const e = el(s, "body", w, { left: P[i][0] - 200, width: 400, textAlign: "center", top: P[i][1] + dy, fontSize: 34, fontWeight: 500, color: INK });
    fadeUp(e, a - .1 + 4.9 * i / 6.3); film.to(e, { autoAlpha: .12, duration: .8 }, b + 1.1); film.to(e, { autoAlpha: 0, duration: .3 }, c - .2);
  });
  [["Submitted", "Report the issue", 1.5], ["In Review", "Track its progress", 2.9], ["Resolved", "Understand the outcome", 4.1]].forEach(([w, sub, d], i) => {
    const x = 360 + 600 * i, col = i === 2 ? GREEN : BLUE;
    const dot = el(s, "", "", { left: x - 26, top: 614, width: 52, height: 52, borderRadius: "50%", background: col, border: `10px solid ${BG}`, boxShadow: `0 0 0 4px ${col}` });
    film.fromTo(dot, { scale: 0 }, { scale: 1, duration: .7, ease: "back.out(2)" }, c + d);
    sound("tick", c + d + .05);
    show(lines(s, "", w, { left: x - 300, width: 600, textAlign: "center", top: 706, fontSize: 52 }), c + d);
    fadeUp(el(s, "body", sub, { left: x - 300, width: 600, textAlign: "center", top: 782 }), c + d + .15);
  });
}

const RIGHT = { x: 590, y: 118, w: 1234 }, COL = 96;
const place = (p, x, y) => gsap.set(p.box, { left: x, top: y });
const slideIn = (p, t, dx = 220) => film.fromTo(p.box, { autoAlpha: 0, x: dx }, { autoAlpha: 1, x: 0, duration: 1.05, ease: "rise" }, t);
const wipeIn = (p, t) => film.fromTo(p.box, { clipPath: "inset(0 0 0 100% round 18px)" }, { clipPath: "inset(0 0 0 0% round 18px)", duration: .85, ease: "glide" }, t);

function studentScene() {
  ground(PALE, S("student") - .4, "rise");
  const s = scene("student"), a = at("s1"), b = at("s2"), c = at("s3"), d = at("s4"), e = at("s5");
  const home = footage(s, "home", 1350, [[a - .4, 0], [a + .9, 1.6], [a + 2.6, "how"], [b, 4.2]], [], { until: b + .5 });
  place(home, 285, 60);
  film.fromTo(home.box, { y: 900, rotationX: 24, transformPerspective: 1800 }, { y: 0, rotationX: 0, duration: 1.5, ease: "rise" }, S("student") - .1);
  film.to(home.box, { x: -1750, duration: .95, ease: "glide" }, b - .75); sound("whoosh", b - .7);
  const who = el(s, "who", "Student", { left: COL, top: 250 });
  fadeUp(who, b - .1); fadeOut(who, SE("student") - .3);
  changing(s, "s", [[b, "One account,|made for you"], [b + 4.5, "Your own|password at|first sign-in"], [c - .1, "Choose.|Describe.|Submit."], [d + .3, "Every one|gets a|reference ID"], [d + 4.1, "Follow it,|step by step"], [e - .1, "Two open|complaints|at a time"]], { left: COL, top: 306, fontSize: 62 }, SE("student") - .3);
  const first = footage(s, "first", RIGHT.w, [[b - .5, 0], [b + 3.7, "change"], [b + 7.3, "done"], [b + 8.4, 10]], [[0, "full"], [b + 1.4, "form", 1.2, 1.7], [b + 3.7, "panel", .9, 1.45], [b + 7.0, "full", 1]], { until: c });
  place(first, RIGHT.x, RIGHT.y); slideIn(first, b - .5, 900);
  const st = footage(s, "student", RIGHT.w, [[c - 1, 0], [c + .7, "form"], [c + 1.9, "chosen"], [c + 5.9, "typed"], [d - .1, "sent"], [d + 1.9, clips.student.marks.sent + 1], [d + 3.4, "card"]],
    [[0, "full"], [c + .7, [340, 440, 760, 460], 1.1, 1.12], [d - .2, [150, 0, 800, 500], .9, 1], [d + 3.0, "card", 1.3, 1.12]], { until: e + .4 });
  place(st, RIGHT.x, RIGHT.y); wipeIn(st, c - 1.1); sound("whoosh", c - 1.1); sound("notify", d - .05);
  const lim = footage(s, "student", RIGHT.w, [[e - 1, clips.student.marks.sent + .02], [e + 9, clips.student.marks.sent + .02]], [[0, "full"], [e - .3, [150, 0, 800, 500], 1.5, 1]]);
  place(lim, RIGHT.x, RIGHT.y); wipeIn(lim, e - .9); sound("whoosh", e - .9);
  film.set(first.box, { autoAlpha: 0 }, c + .1).set(st.box, { autoAlpha: 0 }, e + .2);
  film.to(lim.box, { y: -70, autoAlpha: 0, duration: .45, ease: "power2.in" }, SE("student") - .15);
}

function routingScene() {
  ground("#FFFFFF", S("routing") - .35, "rise");
  const s = scene("routing");
  show(lines(s, "m", "The category decides who receives it.", { left: 120, top: 66 }), S("routing") + .2);
  const rows = [["Discipline", "Super admin", "Ragging report"], ["Scholarship", "Focal person", "Missing payment"], ["General", "General admin", "Broken projector"], ["Exam", "Exam admin", "Recheck request"]];
  const y0 = 292, gap = 163, X = 168;
  const d = svg(s, `<path pathLength="1" d="M${X} ${y0 - 82}V${y0 + 3 * gap}" stroke="${"#CFDAEA"}" stroke-width="5" stroke-linecap="round"/>`, { left: 0, top: 0, width: W, height: H });
  drawPath($("path", d), at("r1") + .1, 1.3);
  rows.forEach(([cat, who, issue], i) => {
    const y = y0 + i * gap, t = at("r" + (i + 2)), t0 = at("r1") + .35 + i * .12;
    const left = lines(s, "", cat, { left: 250, top: y - 48, fontSize: 82 }), right = lines(s, "", who, { left: 1318, top: y - 48, fontSize: 82 });
    show(left, t0); show(right, t0 + .1);
    [left, right].forEach((e, k) => { gsap.set(e, { color: "#A9B8CE" }); film.to(e, { color: k ? BLUE : INK, duration: .35 }, t + (k ? 1.15 : -.1)); });
    const node = el(s, "", "", { left: X - 13, top: y - 13, width: 26, height: 26, borderRadius: "50%", background: "#fff", border: "5px solid #CFDAEA" });
    film.fromTo(node, { scale: 0 }, { scale: 1, duration: .5, ease: "back.out(2)" }, t0); film.to(node, { backgroundColor: BLUE, borderColor: BLUE, duration: .25 }, t - .1);
    const x1 = 250 + [400, 460, 312, 208][i] + 24, x2 = 1290;
    const track = svg(s, `<path d="M${x1} ${y}H${x2}" stroke="#DCE5F1" stroke-width="5" stroke-linecap="round"/><path pathLength="1" class="go" d="M${x1} ${y}H${x2}" stroke="${BLUE}" stroke-width="5" stroke-linecap="round"/><circle cx="${x2}" cy="${y}" r="11" fill="${BLUE}"/>`, { left: 0, top: 0, width: W, height: H });
    film.fromTo(track, { autoAlpha: 0 }, { autoAlpha: 1, duration: .5 }, t0 + .3);
    drawPath($(".go", track), t, 1.15, { ease: "glide" });
    film.fromTo($("circle", track), { scale: 0, transformOrigin: "50% 50%" }, { scale: 1, duration: .5, ease: "back.out(2.5)" }, t + 1.1);
    const ticket = el(s, "ticket", issue, { left: x1, top: y - 31 });
    film.fromTo(ticket, { autoAlpha: 0, scale: .7, x: -40 }, { autoAlpha: 1, scale: 1, x: 0, duration: .35, ease: "back.out(1.6)" }, t - .2);
    film.to(ticket, { left: x2 - 268, duration: 1.05, ease: "glide" }, t + .1);
    sound("whoosh", t, .45); sound("tick", t + 1.12);
  });
}

function subadminScene() {
  ground(PALE, S("subadmin") - .4, "rise");
  const s = scene("subadmin"), [a, b, c, d, r, n] = ["a1", "a2", "a3", "a4", "a5", "a6"].map(at), X = 1392, w = 1234, x0 = 96, y0 = 118;
  // three sub admins, three overviews
  const k = 540 / w, spots = [110, 690, 1270], y3 = 330;
  const others = [["focal", 0], ["exam", 2]].map(([name, i]) => {
    const p = footage(s, name, 540, [[a - .6, 0]], [], { until: b + 1 });
    place(p, spots[i], y3);
    film.fromTo(p.box, { autoAlpha: 0, y: 160 }, { autoAlpha: 1, y: 0, duration: 1.1, ease: "rise" }, a - .55 + i * .12);
    film.to(p.box, { x: i ? 1000 : -900, duration: .95, ease: "glide" }, b - .95); return p;
  });
  const m = clips.sub.marks;
  const main = footage(s, "sub", w, [[a - .6, 0], [b, .6], [b + 1.1, "list"], [b + 2.5, "filtered"], [b + 4.1, "found"], [c - .7, "pending-empty"], [c + .5, "taken"], [d + .2, m.taken + 1.4], [d + 3.1, "noted"], [d + 3.9, "resolved"]],
    [[0, "full"], [b + 2.3, [254, 60, 1158, 620], 1.2, 1.06], [c + .5, "taken", 1.3, 1.35], [d + 3.7, [240, 60, 1186, 700], 1.1, 1]], { until: r + .3 });
  place(main, x0, y0); gsap.set(main.box, { transformOrigin: "0 0" });
  film.fromTo(main.box, { autoAlpha: 0, x: spots[1] - x0, y: y3 - y0 + 160, scale: k }, { autoAlpha: 1, y: y3 - y0, duration: 1.1, ease: "rise" }, a - .43);
  film.to(main.box, { x: 0, y: 0, scale: 1, duration: 1.05, ease: "glide" }, b - .95); sound("whoosh", b - .9);
  [["Focal person", "Scholarship"], ["General admin", "General"], ["Exam admin", "Exam"]].forEach(([role, cat], i) => {
    const h = lines(s, "", role, { left: spots[i], top: 178, fontSize: 54 }), g = el(s, "body", cat + " complaints", { left: spots[i], top: 252 });
    show(h, a - .3 + i * .5); fadeUp(g, a - .15 + i * .5); hide(h, b - 1); film.to(g, { autoAlpha: 0, duration: .3 }, b - 1);
  });
  const who = el(s, "who", "Sub admin", { left: X, top: 250 });
  fadeUp(who, b - .2); film.to(who, { autoAlpha: 0, duration: .3 }, n - .7);
  changing(s, "s", [[b, "Search.|Filter.|Take."], [c + .1, "One person|takes it"], [d - .1, "Closed with|a clear note"], [r - .1, "Or rejected"]], { left: X, top: 306, fontSize: 62 }, n - .7);
  // the status, as it changes
  const pills = [["Pending", "#946000", "#FFF0D5", b + 1.2], ["In Review", "#225F9B", "#D6E6FB", c + .1], ["Resolved", "#216B3F", "#D5F0DF", d + 3.9], ["Rejected", "#A52E2E", "#FFE0DE", r + .9]];
  pills.forEach(([t, col, bg, when], i) => {
    const p = pill(s, t, col, bg, { left: X, top: 560 });
    film.fromTo(p, { autoAlpha: 0, y: 26 }, { autoAlpha: 1, y: 0, duration: .55, ease: "rise" }, when);
    film.to(p, { autoAlpha: 0, y: -26, duration: .3, ease: "power2.in" }, (pills[i + 1] ? (i === 2 ? r - .5 : pills[i + 1][3]) : n - .4) - .28);
    if (i) sound("tick", when);
  });
  const rej = footage(s, "reject", w, [[r - .5, 0], [r + 1, "rejected"]], [[0, [240, 60, 1186, 700], 1, 1]], { until: n + .5 });
  place(rej, x0, y0); wipeIn(rej, r - .6); film.set(main.box, { autoAlpha: 0 }, r + .3); sound("whoosh", r - .6);
  // back to the student: the notification and the note
  const note = footage(s, "note", 1040, [[n, 0], [n + 1.6, 0.4], [n + 2.8, "note"]], [[0, "full"], [n + 2.7, [150, 130, 900, 300], 1.2, 1]]);
  place(note, 96, 175); slideIn(note, n - .6, -300); film.to(rej.box, { autoAlpha: 0, x: -200, duration: .5, ease: "power2.in" }, n - .75);
  const ph = footage(s, "phone", 340, [[n - .5, 0], [n + 1.9, 1.2], [n + 2.05, "home"], [n + 3.5, "note"]], [], { h: 736, phone: true });
  place(ph, 1000, 112); film.fromTo(ph.box, { y: 1000 }, { y: 0, duration: 1.2, ease: "rise" }, n - .45);
  sound("notify", n + .25);
  const w2 = el(s, "who", "Student", { left: 1450, top: 250 }); fadeUp(w2, n);
  changing(s, "s", [[n, "Notified at|every step"], [n + 2.8, "The outcome,|in writing"]], { left: 1450, top: 306, fontSize: 62 }, SE("subadmin") - .3);
}

function superScene() {
  ground(NAVY, S("super") - .4, "rise");
  const s = scene("super", { dark: true });
  const world = el(s, "", "", { left: 0, top: 0, width: W, height: H, transformOrigin: "0 0" });
  const w = 1240, h = 775, gx = 1400, gy = 1010, m = n => clips[n].marks, e = SE("super");
  const T = ["d1", "d2", "d3", "d4", "d5", "d6", "d7"].map(at);
  const tiles = [
    ["super", "The whole department", 0, 0, [[T[0], 0], [T[0] + 1.6, 1.4], [T[0] + 3.2, "roles"]]],
    ["discipline", "Discipline complaints", 1, 0, [[T[1] - .5, 0], [T[1] + 1.9, "taken"]]],
    ["addstudent", "Create student accounts", 2, 0, [[T[2] - .7, 0], [T[2] + 1.6, "done"]]],
    ["addsub", "Assign sub admin roles", 3, 0, [[T[3] - .5, 0], [T[3] + .3, "roles"], [T[3] + 2.6, "done"]]],
    ["users", "Suspend or reactivate", 3, 1, [[T[4] - .6, "one"], [T[4] + .7, "suspended"], [T[4] + 2.2, "active"]]],
    ["reset", "Reset a password", 2, 1, [[T[5] - .5, 0], [T[5] + .9, "done"]]],
    ["category", "Update categories", 1, 1, [[T[6] - .4, 0], [T[6] + 1.5, "typed"], [T[6] + 2.3, "done"]]],
    ["analytics", "Analytics", 0, 1, [[T[0], 0]]]];
  const zoom = { addstudent: [[0, "full"], [T[2] - .6, [380, 190, 896, 560], .7, 1], [T[2] + 1.5, "full", .6]], addsub: [[0, [380, 190, 896, 560], 1, 1], [T[3] + 2.5, "full", .7]], users: [[0, [254, 60, 760, 475], 1, 1.05]], reset: [[0, [254, 60, 800, 500], 1, 1.05]], category: [[0, [240, 60, 1186, 700], 1, 1]], discipline: [[0, "full"]] };
  const boxes = tiles.map(([name, title, cx, cy, map]) => {
    const p = footage(world, name, w, map, zoom[name] || []);
    p.box.classList.add("abs"); place(p, cx * gx, cy * gy + 90);
    const label = lines(world, "abs", title, { left: cx * gx, top: cy * gy, fontSize: 56, color: "#fff" });
    return [p.box, label];
  });
  const cam = (cx, cy, k = 1) => ({ x: 340 - cx * gx * k, y: 52 - cy * gy * k, scale: k });
  film.fromTo(world, { ...cam(0, 0), y: 900, rotationX: 30, transformPerspective: 2200 }, { ...cam(0, 0), rotationX: 0, duration: 1.7, ease: "rise" }, S("super") - .05);
  sound("impact", S("super") + .6, .7);
  boxes.forEach(([b, l], i) => {
    if (i) gsap.set([b, l], { opacity: .22 });
    if (i === 7) return;
    const t = T[i] - .85;
    if (i) {
      film.to(world, { ...cam(tiles[i][2], tiles[i][3]), duration: .95, ease: "glide" }, t); sound("whoosh", t + .05, .6);
      film.to([b, l], { opacity: 1, duration: .6 }, t + .25);
      film.to(boxes[i - 1], { opacity: .22, duration: .6 }, t + .1);
    }
  });
  const k = .322, t = end("d7") + .05;
  film.to(world, { x: (W - (3 * gx + w) * k) / 2, y: 215, scale: k, duration: 1.25, ease: "glide" }, t); sound("whoosh", t + .1);
  boxes.forEach(b => film.to(b, { opacity: 1, duration: .8 }, t + .3));
  film.to(world, { autoAlpha: 0, duration: .3 }, e + .1);
}

function analyticsScene() {
  ground(BG, S("analytics") - .4, "rise");
  const s = scene("analytics"), [a, b, c, d] = ["n1", "n2", "n3", "n4"].map(at), A = DATA.analytics, days = h => h / 24;
  const who = el(s, "who", "Super admin", { left: COL, top: 250 });
  fadeUp(who, a - .4); film.to(who, { autoAlpha: 0, duration: .3 }, b - .9);
  changing(s, "s", [[a - .2, "See the|patterns"]], { left: COL, top: 306, fontSize: 62 }, b - .9);
  const win = footage(s, "analytics", RIGHT.w, [[a - .5, 0]], [[0, "full"], [a + 1.2, [254, 60, 1158, 620], 2.4, 1.02]], { until: b + .4 });
  place(win, RIGHT.x, RIGHT.y); slideIn(win, a - .7, 500); film.to(win.box, { x: 500, autoAlpha: 0, duration: .55, ease: "power3.in" }, b - .8);
  // the same numbers, drawn large
  const g = el(s, "", "", { left: 0, top: 0, width: W, height: H }), col = [120, 730, 1290], top = 130, t = b - .25;
  film.to(g, { autoAlpha: 0, y: -50, duration: .4, ease: "power2.in" }, c - .95);
  const head = (i, text, when) => show(lines(g, "abs", text, { left: col[i], top, fontSize: 38, letterSpacing: "-.02em" }), when);
  const big = (i, to, digits, unit, when) => {
    const e = el(g, "abs num", `<span>0</span><small style="font-size:38px;letter-spacing:-.01em;color:#5A6B85;margin-left:14px">${unit}</small>`, { left: col[i] - 6, top: top + 62, fontSize: 190, lineHeight: "1", whiteSpace: "nowrap" });
    fadeUp(e, when); count($("span", e), to, when, 1.3, digits);
  };
  const Y = 470, row = 96, bar = (x, y, w, color, when, d = 1) => { const e = el(g, "abs", "", { left: x, top: y, width: w, height: 14, background: color, borderRadius: 7, transformOrigin: "0 50%" }); film.fromTo(e, { scaleX: 0 }, { scaleX: 1, duration: d, ease: "rise" }, when); };
  const label = (x, y, l, r, w, when) => fadeUp(el(g, "abs", `<span>${l}</span><b style="font-weight:600">${r}</b>`, { left: x, top: y, width: w, display: "flex", justifyContent: "space-between", fontSize: 28 }), when, { y: 18 });
  head(0, "Complaints by status", t); big(0, A.total, 0, "in total", t + .1);
  [["PENDING", "Pending", AMBER], ["IN_REVIEW", "In Review", BLUE], ["RESOLVED", "Resolved", GREEN], ["REJECTED", "Rejected", RED]].forEach(([k, n, color], i) => {
    label(col[0], Y + i * row, n, A.by_status[k], 480, t + .4 + i * .12); bar(col[0], Y + 46 + i * row, 480 * A.by_status[k] / Math.max(...Object.values(A.by_status)), color, t + .5 + i * .12);
  });
  const t2 = b + 1.9; head(1, "Average time to resolve", t2); big(1, days(A.average_hours), 1, "days", t2 + .1);
  A.by_category.forEach((c, i) => { label(col[1], Y + i * row, `${c.name} <span style="color:#5A6B85">· ${c.total}</span>`, days(c.average_hours).toFixed(1) + " days", 430, t2 + .4 + i * .12); bar(col[1], Y + 46 + i * row, 430 * c.average_hours / 60, BLUE, t2 + .5 + i * .12); });
  const t3 = b + 4.1; head(2, "Work done by each admin", t3); big(2, A.resolved_count, 0, "resolved", t3 + .1);
  A.staff_work.forEach((p, i) => {
    label(col[2], Y + i * row, p.name, `${p.resolved} resolved · ${p.rejected} rejected`, 510, t3 + .4 + i * .12);
    const u = 510 / 13; let x = col[2];
    [[p.resolved, GREEN], [p.rejected, RED], [p.taken_now, BLUE]].forEach(([v, color], j) => { if (v) { bar(x, Y + 46 + i * row, v * u - 5, color, t3 + .5 + i * .12 + j * .15, .8); x += v * u; } });
  });
  fadeUp(el(g, "abs body", "Demonstration data from a test database", { left: 120, top: 874, fontSize: 23 }), t + .6);
  sound("tick", t + .1); sound("tick", t2 + .1); sound("tick", t3 + .1);
  // reports
  const w2 = el(s, "who", "Reports", { left: COL, top: 250 }); fadeUp(w2, c - .4); fadeOut(w2, SE("analytics") - .3);
  changing(s, "s", [[c - .3, "Filter by|date and|category"], [d - .1, "Print it"], [d + 1.6, "Or open it|in Excel"]], { left: COL, top: 306, fontSize: 62 }, SE("analytics") - .3);
  const rep = footage(s, "report", RIGHT.w, [[c - .6, 0], [c + .8, "dates"], [c + 2.0, "category"], [c + 2.9, "shown"], [d - .1, "print"], [d + 1.7, "csv"]], [[0, "full"], [c - .1, [254, 180, 1158, 320], 1, 1.05], [c + 2.7, [254, 130, 1158, 700], 1, 1.02]]);
  place(rep, RIGHT.x, RIGHT.y); slideIn(rep, c - .75, 700); sound("whoosh", c - .8);
  film.to(rep.box, { autoAlpha: 0, scale: .95, duration: .5 }, d + .15);
  const sheet = el(s, "sheet", `<img src="../footage/report/print.png" style="width:930px;display:block">`, { left: 640, top: 150, height: 640 });
  film.fromTo(sheet, { autoAlpha: 0, y: 150, rotation: 2 }, { autoAlpha: 1, y: 0, rotation: -2, duration: 1.1, ease: "rise" }, d + .05); sound("whoosh", d + .05, .6);
  const rows = [["", ..."ABCDEFG"], ...CSV.slice(0, 9).map((r, i) => [i + 1, ...r.slice(0, 7)])];
  const csv = el(s, "sheet", `<table class="csv">${rows.map(r => `<tr>${r.map(v => `<td>${v}</td>`).join("")}</tr>`).join("")}</table>`, { left: 800, top: 420, width: 1010 });
  film.fromTo(csv, { autoAlpha: 0, y: 150, rotation: -2 }, { autoAlpha: 1, y: 0, rotation: 1.2, duration: 1.1, ease: "rise" }, d + 1.7); sound("whoosh", d + 1.7, .6);
}

const ICON = {
  key: "M14 10a4 4 0 1 1-3.5-4 M12.500 12.500L20 20 M17 17l2-2", people: "M9 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM3 20c0-4 3-6 6-6s6 2 6 6M16 4.500a3.500 3.500 0 0 1 0 6M18 14.500c2 .8 3 2.800 3 5.500",
  lock: "M5 11h14v9H5zM8 11V8a4 4 0 0 1 8 0v3", clock: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2", change: "M4 12a8 8 0 0 1 14-5l2 2M20 4v5h-5M20 12a8 8 0 0 1-14 5l-2-2M4 20v-5h5",
  two: "M6 3h9l4 4v14H6zM9 11h7M9 15h7", person: "M12 11a3.500 3.500 0 1 0 0-7 3.500 3.500 0 0 0 0 7zM5 20c0-4 3-6 7-6s7 2 7 6", stop: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM5.700 5.700l12.600 12.600"
};

function rulesScene() {
  ground(INK, S("rules") - .4, "rise");
  const s = scene("rules", { dark: true }), [a, b, c] = ["u1", "u2", "u3"].map(at);
  const h = lines(s, "", "Rules that|keep it fair", { left: 120, top: 170, fontSize: 92 });
  show(h, S("rules") + .25); hide(h, SE("rules") - .3);
  const rest = a + .7;
  const items = [["key", "Hashed passwords", "Stored with bcrypt", b], ["people", "Role-based access", "Each role sees its own pages", b + 1.9], ["lock", "Sign-in protection", "5 wrong passwords, 10-minute block", c], ["clock", "12-hour sessions", "Then sign in again", c + 2.2],
    ["change", "Own password first", "Temporary ones must be changed", rest], ["two", "Two open complaints", "The limit for each student", rest + .45], ["person", "One responsible admin", "Only they can close it", rest + .9], ["stop", "Suspended means out", "No access until reactivated", rest + 1.35]];
  items.forEach(([ic, title, sub, t], i) => {
    const x = i < 4 ? 1290 : 750, y = 150 + (i % 4) * 190;
    const g = el(s, "", "", { left: x, top: y, width: 520, height: 150 });
    const d = svg(g, `<path pathLength="1" d="${ICON[ic]}" stroke="#9DBBEC" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>`, { position: "absolute", left: 0, top: 4, width: 58, height: 58 }, "0 0 24 24");
    drawPath($("path", d), t, .9);
    show(lines(g, "abs", title, { left: 86, top: 0, fontSize: 38, letterSpacing: "-.02em" }), t + .05);
    fadeUp(el(g, "abs body", sub, { left: 86, top: 52, fontSize: 25, whiteSpace: "nowrap" }), t + .15, { y: 16 });
    sound("tick", t + .05, .8); film.to(g, { autoAlpha: 0, y: -30, duration: .4, ease: "power2.in" }, SE("rules") - .3 + i * .02);
  });
}

function techScene() {
  ground(PALE, S("tech") - .4, "rise");
  const s = scene("tech"), a = at("t1"), b = at("t2"), L = end("t1") - a;
  show(lines(s, "m", "Under the interface", { left: 120, top: 66 }), S("tech") + .25);
  const cols = [["Browser", "HTML, CSS, JavaScript", ["Student pages", "Sub admin pages", "Super admin pages"], .8], ["FastAPI", "Python backend", ["complaints", "notifications", "analytics", "reports"], L * .42], ["SQLAlchemy", "Database models", ["User", "Complaint", "ComplaintCategory", "Notification"], L * .69], ["MySQL", "Database", ["users", "complaints", "complaint_categories", "notifications"], L * .84]];
  const x = i => 150 + i * 446, y = 300;
  const d = svg(s, cols.slice(1).map((_, i) => `<path pathLength="1" d="M${x(i)} ${y}H${x(i + 1)}" stroke="${BLUE}" stroke-width="5"/>`).join("") + `<circle id="pulse" cy="${y}" r="13" fill="#fff" stroke="${GREEN}" stroke-width="7"/>`, { left: 0, top: 0, width: W, height: H });
  cols.forEach(([n, sub, list, dt], i) => {
    const t = a + dt;
    if (i) drawPath($$("path", d)[i - 1], t - .75, .8);
    const node = el(s, "", "", { left: x(i) - 24, top: y - 24, width: 48, height: 48, borderRadius: "50%", background: BLUE, border: `9px solid ${PALE}`, boxShadow: `0 0 0 4px ${BLUE}` });
    film.fromTo(node, { scale: 0 }, { scale: 1, duration: .6, ease: "back.out(2)" }, t - .05); sound("tick", t);
    show(lines(s, "", n, { left: x(i) - 28, top: 366, fontSize: 60 }), t);
    fadeUp(el(s, "body", sub, { left: x(i) - 28, top: 446, fontWeight: 500, color: BLUE }), t + .1);
    list.forEach((w, k) => fadeUp(el(s, "body", w, { left: x(i) - 28, top: 508 + k * 44, fontSize: 26 }), t + .22 + k * .08, { y: 16 }));
  });
  // one request goes down to the database and comes back
  const pu = $("#pulse", d); gsap.set(pu, { attr: { cx: x(0) }, autoAlpha: 0 });
  const p0 = end("t1") - .3;
  film.to(pu, { autoAlpha: 1, duration: .2 }, p0).to(pu, { attr: { cx: x(3) }, duration: 1.5, ease: "glide" }, p0 + .1).to(pu, { attr: { cx: x(0) }, duration: 1.5, ease: "glide" }, p0 + 1.7).to(pu, { autoAlpha: 0, duration: .3 }, p0 + 3.3);
  const tests = ["Sign in", "Sign out", "Change password", "Submit complaint", "Student page", "Take, resolve, reject", "Dashboard", "Users", "Categories", "Account pages"];
  show(lines(s, "", "Pytest + Selenium", { left: 122, top: 742, fontSize: 44, letterSpacing: "-.025em" }), b - .1);
  const strip = el(s, "", tests.map(n => `<span style="display:inline-flex;align-items:center;gap:12px;margin-right:46px;font-size:28px;font-weight:500"><svg width="28" height="28" viewBox="0 0 24 24" fill="none"><path pathLength="1" d="M5 12.500l4.500 4.500L19 7.500" stroke="${GREEN}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>${n}</span>`).join(""), { left: 122, top: 820, whiteSpace: "nowrap" });
  film.fromTo(strip, { autoAlpha: 0 }, { autoAlpha: 1, duration: .4 }, b + .2); film.fromTo(strip, { x: 260 }, { x: -640, duration: SE("tech") - b + .6, ease: "none" }, b);
  $$("path", strip).forEach((p, i) => drawPath(p, b + .5 + i * .3, .3));
}

function brandScene() {
  ground(NAVY, S("brand") - .4, "rise");
  const s = scene("brand", { dark: true, tail: .1 }), a = at("b1"), t = S("brand");
  const logo = el(s, "", `<div style="width:250px;height:250px;border-radius:50%;background:#fff;display:grid;place-items:center"><img src="../assets/logo.png" style="width:204px"></div>`, { left: 835, top: 110 });
  film.fromTo(logo, { autoAlpha: 0, scale: .6, rotation: -50 }, { autoAlpha: 1, scale: 1, rotation: 0, duration: 1.5, ease: "rise" }, t + .1); sound("impact", t + .5);
  show(lines(s, "center", "Student Voice Portal", { top: 400, fontSize: 140 }), t + .55, { duration: 1.2 });
  show(lines(s, "center", "Raise your voice. Follow it until it’s resolved.", { top: 584, fontSize: 48, fontWeight: 500, letterSpacing: "-.015em", color: "#BFD3F5" }), a - .1);
  const d = svg(s, `<path pathLength="1" d="M660 716H1260" stroke="#5C86D3" stroke-width="4"/>`, { left: 0, top: 0, width: W, height: H });
  drawPath($("path", d), a + .3, 1.6);
  [660, 960, 1260].forEach((x, i) => { const n = el(s, "", "", { left: x - 14, top: 702, width: 28, height: 28, borderRadius: "50%", background: i === 2 ? "#5DBB86" : "#fff" }); film.fromTo(n, { scale: 0 }, { scale: 1, duration: .5, ease: "back.out(2)" }, a + .3 + i * .7); });
  fadeUp(el(s, "center body", "Developed for the Department of Computer Science, UET Lahore", { top: 786, fontSize: 30, color: "#fff" }), a + 1.2);
  fadeUp(el(s, "center body", "github.com/ayeshafatima222007/Student-Voice-Portal", { top: 838, fontSize: 25 }), a + 1.5);
  film.to(s.children, { autoAlpha: 0, y: "-=30", duration: .5, ease: "power2.in", stagger: .02 }, SE("brand") - .5);
}

function teamScene() {
  const s = scene("team", { dark: true, lead: 0, tail: 0 }), t = S("team"), e = SE("team"), mid = t + 7.6;
  const names = ["Ayesha Fatima", "Luqman Butt", "Uswa Nawaz", "Tasbiha Shahbaz", "Fareena Zafar"];
  const h = lines(s, "center", "THE TEAM BEHIND THE PROJECT", { top: 120, fontSize: 40, letterSpacing: ".01em", color: "#9DBBEC" });
  show(h, t + .1); hide(h, mid - .1);
  names.forEach((n, i) => {
    const y = i ? 404 + (i - 1) * 124 : 214, l = lines(s, "center", n, { top: y, fontSize: i ? 88 : 104 });
    show(l, t + .5 + i * .42, { duration: 1.2 }); hide(l, mid + i * .04); sound("tick", t + .6 + i * .42, .5);
  });
  const lead = el(s, "center body", "Team Lead", { top: 336, fontSize: 32, fontWeight: 600, color: "#9DBBEC" });
  fadeUp(lead, t + .95); film.to(lead, { autoAlpha: 0, duration: .3 }, mid);
  // the closing composition
  const m = mid + .3;
  sound("impact", m, .9);
  show(lines(s, "", "STUDENT|VOICE|PORTAL", { left: 200, top: 292, fontSize: 132, letterSpacing: "-.035em" }), m, { duration: 1.2 });
  fadeUp(el(s, "body", "Developed by the SVP Team", { left: 206, top: 738, fontSize: 34, color: "#BFD3F5" }), m + .4);
  const d = svg(s, `<path pathLength="1" d="M1010 300V780" stroke="#5C86D3" stroke-width="3"/>`, { left: 0, top: 0, width: W, height: H }); drawPath($("path", d), m + .1, 1.1);
  names.forEach((n, i) => show(lines(s, "", n + (i ? "" : ` <span style="color:#9DBBEC;font-weight:500">(Team Lead)</span>`), { left: 1080, top: 290 + i * 66, fontSize: 48, letterSpacing: "-.02em" }), m + .25 + i * .08));
  fadeUp(el(s, "body", "Department of Computer Science<br>University of Engineering and Technology, Lahore", { left: 1082, top: 686, fontSize: 28, color: "#fff" }), m + .8);
  film.fromTo("#black", { autoAlpha: 0 }, { autoAlpha: 1, duration: 1.1, ease: "power1.in" }, e - 1.25);
}

// long lines become two or three captions, cut where a person would breathe
function makeCues() {
  const cues = [];
  for (const [id, l] of Object.entries(TL.lines)) {
    let parts = [l.text];
    if (l.text.length > 84) {
      parts = []; let cur = "";
      for (const w of l.text.split(" ")) {
        cur += (cur ? " " : "") + w;
        const left = l.text.length - parts.join(" ").length - cur.length;
        if ((/[.,]$/.test(w) && cur.length > 34 && left > 16) || (cur.length > 76 && left > 16)) { parts.push(cur); cur = ""; }
      }
      if (cur) parts.push(cur);
    }
    const sum = parts.join("").length; let t = l.start;
    const sc = Object.entries(TL.scenes).find(([, v]) => l.start >= v.start && l.start < v.end)[0];
    parts.forEach((p, i) => { const e = t + (l.end - l.start) * p.length / sum; cues.push({ start: +(t - (i ? 0 : .08)).toFixed(3), end: +(e + (i === parts.length - 1 ? .3 : 0)).toFixed(3), text: p, dark: ["super", "rules", "brand"].includes(sc) }); t = e; });
  }
  cues.forEach((c, i) => { if (cues[i + 1]) c.end = Math.min(c.end, cues[i + 1].start); });
  return cues;
}

let DATA, CSV;
window.ready = (async () => {
  TL = await (await fetch("timeline.json")).json();
  DATA = await (await fetch("../footage/data.json")).json();
  CSV = (await (await fetch("../footage/report/report.csv")).text()).replace(/^\ufeff/, "").trim().split("\r\n").map(r => r.slice(1, -1).split('","'));
  await Promise.all(["home", "first", "student", "sub", "reject", "note", "phone", "focal", "exam", "super", "discipline", "addstudent", "addsub", "users", "reset", "category", "analytics", "report"].map(loadClip));
  await Promise.all(["500 20px Display", "600 20px Display", "700 20px Display", "400 20px Text", "500 20px Text", "600 20px Text"].map(f => document.fonts.load(f)));
  openScene(); problemScene(); studentScene(); routingScene(); subadminScene(); superScene(); analyticsScene(); rulesScene(); techScene(); brandScene(); teamScene();
  window.cues = makeCues(); captions(window.cues.filter(c => c.start > SE("open") && c.start < S("brand")));   // the opening and the ending show their words large already
  film.set({}, {}, TL.duration);
  await Promise.all([...document.images].map(i => i.decode()));
  window.sfx = sfx; window.duration = TL.duration;
  await seek(0);
  return true;
})();
// open the page with ?play to watch it live
if (location.search.includes("play")) ready.then(() => { const t0 = performance.now() - (+new URLSearchParams(location.search).get("t") || 0) * 1000; (async function go() { await seek((performance.now() - t0) / 1000); requestAnimationFrame(go); })(); });
