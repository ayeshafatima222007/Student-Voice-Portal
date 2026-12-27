// The small engine of the film: text reveals, real footage with a moving camera, and a clock that can jump to any frame.
const W = 1920, H = 1080;
const NAVY = "#19365B", INK = "#0F1F3D", BLUE = "#1F4FA3", PALE = "#E8F0FB", BG = "#F4F6FA", GREEN = "#2E8B57", AMBER = "#E0A030", RED = "#D0432F";
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
gsap.defaults({ ease: "power3.out", duration: .9 });
gsap.registerPlugin(CustomEase);
CustomEase.create("glide", "0.65,0,0.15,1");       // camera moves
CustomEase.create("rise", "0.16,1,0.3,1");         // things that arrive
const film = gsap.timeline({ paused: true });
let TL, sfx = [];
const at = id => TL.lines[id].start, end = id => TL.lines[id].end;
const S = id => TL.scenes[id].start, SE = id => TL.scenes[id].end;
const sound = (name, t, gain = 1) => sfx.push({ name, t: +t.toFixed(3), gain });

// make an element
function el(parent, cls, html = "", style = {}) {
  const e = document.createElement("div");
  e.className = cls; e.innerHTML = html;
  for (const [k, v] of Object.entries(style)) e.style[k] = typeof v === "number" ? v + "px" : v;
  parent.append(e);
  return e;
}

// a scene is visible only between its start and its end (they overlap a little)
function scene(id, { lead = .35, tail = .6, dark = false } = {}) {
  const s = el($("#stage"), "scene" + (dark ? " dark" : ""));
  s.id = id;
  gsap.set(s, { autoAlpha: 0 });
  const a = Math.max(0, S(id) - lead), b = SE(id) + tail;
  film.set(s, { autoAlpha: 1 }, a).set(s, { autoAlpha: 0 }, b);
  return s;
}

// a new background colour. It covers the scene before it. "rise" lifts a new sheet from below
function ground(color, t, how = "fade") {
  const g = el($("#stage"), "ground", "", { background: color });
  if (how === "rise") {
    film.fromTo(g, { clipPath: "inset(100% 0% 0% 0% round 60px 60px 0px 0px)" }, { clipPath: "inset(0% 0% 0% 0% round 0px 0px 0px 0px)", duration: .95, ease: "glide" }, t);
    sound("whoosh", t + .1, .9);
  } else film.fromTo(g, { opacity: 0 }, { opacity: 1, duration: .6, ease: "none" }, t);
}

// text whose lines rise from behind a mask. Lines are separated by "|"
function lines(parent, cls, text, style) {
  return el(parent, "lines " + cls, text.split("|").map(l => `<span class="ln"><i>${l}</i></span>`).join(""), style);
}
const show = (e, t, o = {}) => film.fromTo($$("i", e), { yPercent: 115 }, { yPercent: 0, duration: .95, ease: "rise", stagger: .09, ...o }, t);
const hide = (e, t, o = {}) => film.to($$("i", e), { yPercent: -115, duration: .4, ease: "power3.in", stagger: .03, ...o }, t);
const fadeUp = (e, t, { y = 34, ...o } = {}) => film.fromTo(e, { autoAlpha: 0, y }, { autoAlpha: 1, y: 0, duration: .8, ease: "rise", ...o }, t);
const fadeOut = (e, t, o = {}) => film.to(e, { autoAlpha: 0, y: -26, duration: .4, ease: "power2.in", ...o }, t);

// text in a fixed place that changes with the story: [[time, text], ...]
function changing(parent, cls, list, style, last) {
  list.forEach(([t, text], i) => {
    const e = lines(parent, cls, text, style);
    show(e, t);
    const out = i + 1 < list.length ? list[i + 1][0] - .42 : last;
    if (out) hide(e, out);
  });
}

// ---------- real footage ----------
const clips = {}, images = new Map();
async function loadClip(name) { clips[name] = await (await fetch(`../footage/${name}/clip.json`)).json(); }
async function getImage(src) {
  if (!images.has(src)) {
    const im = new Image(); im.src = src;
    images.set(src, im.decode().then(() => im));
    if (images.size > 26) images.delete(images.keys().next().value);
  }
  return images.get(src);
}
const players = [];
const io = p => p < .5 ? 4 * p * p * p : 1 - (-2 * p + 2) ** 3 / 2;
const arrow = new Path2D("M0 0 L0 21 L5.6 16 L9.2 24.4 L13 22.7 L9.5 14.6 L17 14.2 Z");

// map = [[film time, clip time or mark], ...]      cam = [[film time, place, seconds, padding], ...]
function footage(parent, name, w, map, cam = [], { h = Math.round(w / 1.6), phone = false, cls = "", until = 1e9 } = {}) {
  const clip = clips[name], vw = phone ? 390 : 1440, vh = phone ? 844 : 900;
  const box = el(parent, "window " + (phone ? "phone " : "") + cls, "", { width: w, height: h });
  const c = document.createElement("canvas"); c.width = w; c.height = h; box.append(c);
  const m = map.map(([t, v]) => [t, typeof v === "string" ? clip.marks[v] : v]);
  const view = (place, pad = 1.25) => {
    if (place === "full") return [vw / 2, vh / 2, vw];
    const [x, y, bw, bh] = Array.isArray(place) ? place : clip.boxes[place];
    const vwid = Math.min(vw, Math.max(bw * pad, bh * pad * w / h, 300)), vhei = vwid * h / w;
    return [Math.min(vw - vwid / 2, Math.max(vwid / 2, x + bw / 2)), Math.min(vh - vhei / 2, Math.max(vhei / 2, y + bh / 2)), vwid];
  };
  const keys = cam.map(([t, place, d = 1.1, pad]) => ({ t, d, v: view(place, pad) }));
  // the clicks and key presses, in film time, for the sound
  const toFilm = ct => {
    for (let i = 1; i < m.length; i++) if (ct >= m[i - 1][1] && ct <= m[i][1] && m[i][1] > m[i - 1][1])
      return m[i - 1][0] + (ct - m[i - 1][1]) / (m[i][1] - m[i - 1][1]) * (m[i][0] - m[i - 1][0]);
    return null;
  };
  const clicks = clip.clicks.map(toFilm).filter(x => x !== null);
  clicks.forEach(t => sound("click", t, .8));
  clip.keys.map(toFilm).filter(x => x !== null).forEach((t, i) => { if (i % 2 === 0) sound("key", t, .5 + .3 * ((i * 7) % 5) / 5); });
  const p = {
    box, clicks,
    async draw(t) {
      if (t < m[0][0] - 1.6 || t > until) return;
      let ct = m[0][1];
      for (let i = 0; i < m.length; i++) {
        if (t >= m[i][0]) ct = m[i][1];
        if (i && t >= m[i - 1][0] && t < m[i][0]) ct = m[i - 1][1] + (t - m[i - 1][0]) / (m[i][0] - m[i - 1][0]) * (m[i][1] - m[i - 1][1]);
      }
      let f = clip.frames[0][1];
      for (const [ft, n] of clip.frames) { if (ft <= ct + .001) f = n; else break; }
      const im = await getImage(`../footage/${name}/${f}`);
      let v = keys.length ? keys[0].v : view("full");
      for (const k of keys.slice(1)) {
        if (t <= k.t) break;
        const q = io(Math.min(1, (t - k.t) / k.d));
        const width = Math.exp(Math.log(v[2]) * (1 - q) + Math.log(k.v[2]) * q);
        // the centre follows the width, so that a zoom feels like one move
        const r = Math.abs(k.v[2] - v[2]) > 1 ? (width - v[2]) / (k.v[2] - v[2]) : q;
        v = [v[0] + (k.v[0] - v[0]) * r, v[1] + (k.v[1] - v[1]) * r, width];
      }
      const g = c.getContext("2d"), s = im.naturalWidth / vw, z = w / v[2], hh = h / z;
      g.imageSmoothingQuality = "high";
      g.drawImage(im, (v[0] - v[2] / 2) * s, (v[1] - hh / 2) * s, v[2] * s, hh * s, 0, 0, w, h);
      if (phone || clip.cursor.length < 2) return;
      // the cursor follows the real path of the mouse
      const cs = clip.cursor;
      let a = cs[0], b = cs[0];
      for (const k of cs) { b = k; if (k[0] > ct) break; a = k; }
      const q = b[0] > a[0] ? io(Math.min(1, Math.max(0, (ct - a[0]) / (b[0] - a[0])))) : 1;
      const x = (a[1] + (b[1] - a[1]) * q - v[0] + v[2] / 2) * z, y = (a[2] + (b[2] - a[2]) * q - v[1] + hh / 2) * z;
      let press = 1;
      for (const ck of clicks) {
        const d = t - ck;
        if (d > -.08 && d < .16) press = .84;
        if (d >= 0 && d < .55) {
          g.beginPath(); g.arc(x, y, 8 + 34 * (1 - (1 - d / .55) ** 3), 0, 7);
          g.strokeStyle = `rgba(31,79,163,${.55 * (1 - d / .55)})`; g.lineWidth = 3; g.stroke();
        }
      }
      g.save(); g.translate(x, y); g.scale(1.5 * press, 1.5 * press);
      g.shadowColor = "rgba(15,31,61,.35)"; g.shadowBlur = 8; g.shadowOffsetY = 3;
      g.fillStyle = INK; g.fill(arrow); g.shadowColor = "transparent";
      g.strokeStyle = "#fff"; g.lineWidth = 1.6; g.lineJoin = "round"; g.stroke(arrow); g.restore();
    }
  };
  players.push(p);
  return p;
}

// ---------- drawings ----------
const svg = (parent, inner, style = {}, box = `0 0 ${W} ${H}`) => el(parent, "draw", `<svg viewBox="${box}" fill="none">${inner}</svg>`, style);
const drawPath = (p, t, d = 1, o = {}) => film.fromTo(p, { strokeDasharray: "1 1", strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power2.inOut", ...o }, t);
const count = (e, to, t, d = 1.1, digits = 0) => {
  const o = { v: 0 };
  e.textContent = (0).toFixed(digits);
  film.to(o, { v: to, duration: d, ease: "power2.out", onUpdate: () => { e.textContent = o.v.toFixed(digits); } }, t);
};

// ---------- captions ----------
function captions(cues) {
  cues.forEach(c => {
    const e = el($("#captions"), "cap" + (c.dark ? " light" : ""), c.text);
    gsap.set(e, { autoAlpha: 0 });
    film.set(e, { autoAlpha: 1 }, c.start).set(e, { autoAlpha: 0 }, c.end);
  });
}

window.seek = async t => { film.time(t); await Promise.all(players.map(p => p.draw(t))); };
