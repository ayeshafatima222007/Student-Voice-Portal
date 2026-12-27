"""Film the real portal with a real browser (Playwright).
Every step of an action is saved as one sharp frame, together with the cursor path and the
places of important elements, so the film can move its camera to them later.
Usage: record.py <group>      Needs the portal on :8000 (API) and :5500 (pages) with DEMO data only."""
import json, os, sys, urllib.request
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE, API = "http://127.0.0.1:5500/", "http://127.0.0.1:8000/api"
CHROME = os.environ.get("CHROME", "/opt/pw-browsers/chromium-1243/chrome-linux64/chrome")
PASSWORD = "Demo12345"
FPS = 30

def call(path, body=None, token="", method=None):
    r = urllib.request.Request(API + path, json.dumps(body).encode() if body is not None else None,
                               {"content-type": "application/json", "token": token}, method=method)
    return json.load(urllib.request.urlopen(r))

def token(email):
    path = f"{ROOT}/.token-{email.split('@')[0]}"
    if os.path.exists(path): return open(path).read()
    t = call("/auth/login", {"email": email, "password": PASSWORD})["auth_token"]
    open(path, "w").write(t); return t

ease = lambda p: p * p * (3 - 2 * p)

class Clip:
    def __init__(s, browser, name, url, who=None, phone=False, start=None):
        s.name, s.t, s.frames, s.cursor, s.boxes, s.marks, s.clicks, s.keys = name, 0, [], [], {}, {}, [], []
        s.dir = f"{ROOT}/footage/{name}"; os.makedirs(s.dir, exist_ok=True)
        opts = dict(viewport={"width": 390, "height": 844}, device_scale_factor=2.5, is_mobile=True, has_touch=True) if phone \
            else dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        s.ctx = browser.new_context(timezone_id="Asia/Karachi", locale="en-GB", accept_downloads=True, **opts)
        if who: s.ctx.add_init_script(f"localStorage.getItem('token')||localStorage.setItem('token','{token(who)}')")
        s.p = s.ctx.new_page(); s.p.on("dialog", lambda d: d.accept())
        s.go(url); s.x, s.y = start or (1040, 640)
        s.cursor.append([0, s.x, s.y]); s.shot()
    def go(s, url):
        s.p.goto(SITE + url); s.p.wait_for_load_state("networkidle"); s.p.wait_for_timeout(350)
    def shot(s):
        f = f"{len(s.frames):04d}.jpg"
        s.p.screenshot(path=f"{s.dir}/{f}", type="jpeg", quality=90)
        s.frames.append([round(s.t, 3), f])
    def hold(s, sec): s.t += sec
    def mark(s, name): s.marks[name] = round(s.t, 3)
    def box(s, name, sel):
        b = (s.p.locator(sel).first if isinstance(sel, str) else sel).bounding_box()
        s.boxes[name] = [round(b[k], 1) for k in ("x", "y", "width", "height")]
    def move(s, sel, sec=.6, at=(.5, .5)):
        loc = s.p.locator(sel).first if isinstance(sel, str) else sel
        b = loc.bounding_box(); x, y = b["x"] + b["width"] * at[0], b["y"] + b["height"] * at[1]
        s.cursor.append([round(s.t, 3), s.x, s.y]); s.t += sec
        s.x, s.y = round(x, 1), round(y, 1); s.p.mouse.move(x, y); s.cursor.append([round(s.t, 3), s.x, s.y]); s.shot(); s.t += .12
        return loc
    def click(s, sel, wait=350, **k):
        s.move(sel, **k); assert 0 < s.y < s.p.viewport_size["height"], (s.name, sel, s.y); s.clicks.append(round(s.t, 3)); s.p.mouse.click(s.x, s.y)
        s.p.wait_for_load_state("networkidle"); s.p.wait_for_timeout(wait); s.t += .1; s.shot(); s.t += .25
    def type(s, text, rate=.045, step=1):
        for i in range(0, len(text), step):
            s.p.keyboard.type(text[i:i + step]); s.t += rate * step; s.keys.append(round(s.t, 3)); s.shot()
        s.t += .2
    def fill(s, sel, text, **k): s.click(sel, wait=20, **k); s.type(text, .05, 2)
    def choose(s, sel, label):
        s.click(sel, wait=20); s.p.locator(sel).first.select_option(label=label); s.p.wait_for_timeout(80); s.t += .15; s.shot(); s.t += .3
    def scroll(s, to, sec=1.0):
        a = s.p.evaluate("scrollY"); n = int(sec * FPS)
        for i in range(1, n + 1):
            s.p.evaluate(f"window.scrollTo(0,{a + (to - a) * ease(i / n)})"); s.t += 1 / FPS; s.shot()
    def scroll_to(s, sel, margin=160, sec=1.0):
        s.scroll(max(0, s.p.locator(sel).first.bounding_box()["y"] + s.p.evaluate("scrollY") - margin), sec)
    def save(s):
        json.dump(dict(length=round(s.t, 3), frames=s.frames, cursor=s.cursor, clicks=s.clicks, keys=s.keys, boxes=s.boxes, marks=s.marks),
                  open(f"{s.dir}/clip.json", "w")); print(s.name, len(s.frames), "frames", round(s.t, 1), "s", list(s.marks), flush=True); s.ctx.close()

AREEBA, HINA, ADMIN = "2024cs10@student.uet.edu.pk", "general@example.com", "super.admin@example.com"
STORY = "The projector in Lab 5 turns off every few minutes during practicals."
NOTE = "The projector lamp was replaced and tested in Lab 5."

def public(b):
    c = Clip(b, "home", "home.html"); c.box("hero", ".home-banner"); c.hold(1.6); 
    c.scroll(c.p.evaluate("[...document.querySelectorAll('h2')].find(h=>/How it works/.test(h.textContent)).getBoundingClientRect().top+scrollY-110"), 1.5); c.mark("how"); c.hold(1.2); c.save()
    c = Clip(b, "first", "login.html"); c.box("form", "#login-panel"); c.mark("login")
    c.fill("#login-email", "2024cs94@student.uet.edu.pk", sec=.4); c.fill("#login-password", "Welcome2024", sec=.3); c.click("#login-form button", sec=.4, wait=700)
    c.p.wait_for_selector("#password-panel:not([hidden])"); c.shot(); c.mark("change"); c.box("panel", "#password-panel"); c.hold(.8)
    c.fill("#old-password", "Welcome2024", sec=.4); c.fill("#new-password", "MyOwnPass24", sec=.3); c.click("#password-form button", sec=.4, wait=900); c.shot(); c.mark("done"); c.hold(1); c.save()

def story(b):
    c = Clip(b, "student", "index.html", AREEBA); c.box("welcome", ".app-welcome"); c.box("tabs", ".app-tabs"); c.mark("dashboard"); c.hold(.8)
    c.click("#add-tab"); c.mark("form"); c.box("form", "#add-section"); c.choose("#complaint-category", "General"); c.mark("chosen"); c.click("#description", wait=20, at=(.2, .3)); c.type(STORY, .04)
    c.mark("typed"); c.scroll(120, .4); c.click("#complaint-form button", wait=700); c.mark("sent"); c.box("message", "#global-message"); c.box("limit", "#limit-line"); c.box("numbers", "#status-counts"); c.box("welcome2", ".app-welcome")
    c.hold(1.2); c.scroll_to(".complaint-card", 170, .9); c.mark("card"); c.box("card", ".complaint-card"); c.box("ref", ".complaint-card h3"); c.box("progress", ".complaint-card .app-progress"); c.hold(1); c.save()
    c = Clip(b, "sub", "my-complaints.html", HINA); c.box("cards", "#status-counts"); c.box("waiting", "#waiting-list"); c.box("bell", ".admin-bell"); c.box("menu", "#admin-nav nav"); c.mark("overview"); c.hold(1)
    c.click("#complaints-tab"); c.mark("list"); c.box("filters", ".admin-cards >> nth=1"); c.click("[data-status=PENDING]"); c.mark("filtered"); c.fill("#search-box", "projector"); c.mark("found"); c.box("card", ".complaint-card"); c.box("search", ".admin-search"); c.hold(.5)
    c.click(".card-actions .primary", wait=500); c.mark("pending-empty")
    c.choose("#status-filter", "All statuses"); c.mark("taken"); c.box("taken", ".complaint-card"); c.hold(.8)
    c.click(".card-actions input", wait=20); c.type(NOTE, .04); c.mark("noted"); c.click(".card-actions .primary", wait=600); c.mark("resolved"); c.box("resolved", ".complaint-card"); c.box("message", "#global-message"); c.hold(1); c.save()
    c = Clip(b, "reject", "my-complaints.html#complaints", HINA); c.p.fill("#search-box", "bikes"); c.p.wait_for_timeout(150); c.shot(); c.box("card", ".complaint-card"); c.hold(.3)
    c.click(".card-actions .danger", wait=600); c.mark("rejected"); c.box("rejected", ".complaint-card"); c.hold(1); c.save()
    c = Clip(b, "phone", "notifications.html", AREEBA, phone=True, start=(200, 600)); c.mark("bell"); c.hold(1.2); c.go("index.html"); c.t += .1; c.shot(); c.mark("home"); c.hold(.5)
    c.scroll_to(".complaint-card", 20, 1.0); c.mark("note"); c.box("note", ".app-note"); c.hold(1); c.save()
    c = Clip(b, "note", "index.html", AREEBA); c.hold(.4); c.scroll_to(".complaint-card", 150, .9); c.mark("note"); c.box("card", ".complaint-card"); c.box("note", ".app-note"); c.box("progress", ".complaint-card .app-progress"); c.hold(1); c.save()
    for who, n in [("focal@example.com", "focal"), ("exam@example.com", "exam")]: Clip(b, n, "my-complaints.html", who).save()

def admin1(b):
    c = Clip(b, "super", "admin.html", ADMIN); c.box("banner", ".admin-banner"); c.box("cards", "#status-counts"); c.box("table", "#complaint-counts"); c.box("circle", "#status-circle"); c.box("menu", "#admin-nav nav"); c.hold(1.4); c.scroll(400, 1.0); c.mark("roles"); c.hold(.6); c.save()
    c = Clip(b, "discipline", "admin.html#discipline", ADMIN); c.box("cards", ".admin-cards >> nth=1"); c.click("[data-status=PENDING]"); c.box("card", ".complaint-card"); c.click(".card-actions .primary", wait=500); c.mark("taken"); c.hold(.5); c.save()
    c = Clip(b, "addstudent", "accounts.html", ADMIN); c.p.click("#add-tab"); c.p.wait_for_timeout(200); c.shot(); c.box("form", "#add-section")
    for f, v in [("#add-name", "Fahad Saleem"), ("#add-regno", "2024-CS-101"), ("#add-email", "2024cs101@student.uet.edu.pk"), ("#add-password", "Welcome2024")]: c.click(f, wait=10, sec=.2); c.type(v, .02, 2)
    c.click("#add-section form button", wait=700, sec=.3); c.mark("done"); c.box("message", "#global-message"); c.hold(.8); c.save()

def admin2(b):
    c = Clip(b, "addsub", "subadmins.html", ADMIN); c.p.click("#add-tab"); c.p.wait_for_timeout(200); c.p.fill("#add-name", "Nida Akram"); c.p.fill("#add-email", "exam2@example.com"); c.p.fill("#add-password", "Welcome2024"); c.shot(); c.box("form", "#add-section")
    c.click("#add-role", wait=10, sec=.4); c.mark("roles")
    for i in range(3): c.p.locator("#add-role").select_option(index=i); c.t += .35; c.shot(); c.t += .25
    c.box("role", "#add-role"); c.click("#add-section form button", wait=700, sec=.4); c.mark("done"); c.hold(.8); c.save()
    c = Clip(b, "users", "users.html", ADMIN); c.mark("all"); c.box("list", "#users-list"); c.hold(.5); c.p.fill("#search-box", "Rayyan"); c.p.wait_for_timeout(150); c.t += .1; c.shot(); c.box("card", ".complaint-card"); c.mark("one"); c.hold(.3)
    c.click(c.p.locator(".card-actions button", has_text="Suspend"), wait=500); c.mark("suspended"); c.hold(.7); c.click(c.p.locator(".card-actions button", has_text="Activate"), wait=500); c.mark("active"); c.hold(.8); c.save()
    c = Clip(b, "reset", "users.html", ADMIN); c.p.fill("#search-box", "Hamza"); c.p.wait_for_timeout(150); c.shot(); c.box("card", ".complaint-card"); c.hold(.2); c.click(c.p.locator(".card-actions button", has_text="Reset"), wait=600); c.mark("done"); c.box("panel", "#password-panel"); c.hold(.8); c.save()
    c = Clip(b, "category", "categories.html", ADMIN); t = c.p.locator("[id^=description-]").nth(2); c.box("card", c.p.locator("#categories-list > *").nth(2)); c.click(t, wait=20, at=(.7, .5)); c.p.keyboard.press("Control+End"); c.type(", and sports", .05); c.mark("typed")
    c.click(c.p.locator("#categories-list > *").nth(2).locator("button"), wait=600); c.mark("done"); c.hold(.8); c.save()

def data(b):
    c = Clip(b, "analytics", "analytics.html", ADMIN); c.box("stats", "#status-boxes"); c.box("category", "#category-table"); c.box("staff", "#staff-table"); c.hold(1); c.save()
    c = Clip(b, "report", "reports.html", ADMIN); c.box("form", "#report-form"); c.hold(.3); c.click("#start-date", wait=10, sec=.4, at=(.2, .7)); c.p.fill("#start-date", c.p.evaluate("toDateText(new Date(Date.now()-21*864e5))")); c.t += .2; c.shot(); c.mark("dates"); c.hold(.4)
    c.choose("#report-category", "General"); c.mark("category"); c.click("#report-form button", wait=600); c.mark("shown"); c.box("result", "#report-result"); c.hold(1)
    c.move("button:has-text(\"Print\")", sec=.5); c.mark("print"); c.hold(.6)
    with c.p.expect_download() as d: c.click("text=Download CSV", wait=200)
    d.value.save_as(f"{ROOT}/footage/report/report.csv"); c.mark("csv"); c.hold(.6)
    c.p.emulate_media(media="print"); c.p.set_viewport_size({"width": 1060, "height": 750}); c.p.wait_for_timeout(200); c.p.screenshot(path=f"{c.dir}/print.png"); c.save()
    json.dump({k: call(p, token=token(ADMIN)) for k, p in [("analytics", "/analytics"), ("dashboard", "/dashboard")]}, open(f"{ROOT}/footage/data.json", "w"), indent=1)

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox", "--font-render-hinting=none"])
    for g in sys.argv[1:]: globals()[g](b)
