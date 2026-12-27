# pytest reads this file by itself. It prepares everything the tests need:
#   1. the test database (complaint_test_db)
#   2. its own backend on port 8001, which uses the test database
#   3. its own pages on port 5501, which call the backend on port 8001
#   4. a new Chrome window for each test
# Your normal backend (8000), your pages (5500) and complaint_db are not used.
import itertools
import os
import subprocess
import sys
import threading
import time
import urllib.request
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from create_test_database import BACKEND_FOLDER, TEST_DB_NAME, add_user, create_test_database

FRONTEND_FOLDER = BACKEND_FOLDER.parent / "frontend"
API_PORT = 8001
PAGES_PORT = 5501
SITE = f"http://127.0.0.1:{PAGES_PORT}"
PASSWORD = "Test12345"


# ----- the backend and the pages -----

def backend_answers():
    try:
        urllib.request.urlopen(f"http://127.0.0.1:{API_PORT}/", timeout=2)
        return True
    except OSError:
        return False


@pytest.fixture(scope="session")
def backend():
    # an old backend on this port could use another database, so we do not test with it
    if backend_answers():
        pytest.exit(f"Something already runs on port {API_PORT}. Close it and run the tests again.", 1)
    create_test_database()
    settings = {**os.environ, "DB_NAME": TEST_DB_NAME, "FRONTEND_ORIGINS": SITE}
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(API_PORT), "--log-level", "warning"],
        cwd=BACKEND_FOLDER, env=settings,
    )
    for _ in range(60):
        if backend_answers() or process.poll() is not None:
            break
        time.sleep(0.5)
    if not backend_answers():
        process.kill()
        pytest.exit("The test backend did not start. Read the error above.", 1)
    yield
    process.terminate()
    process.wait()


# serves the frontend folder. Only api.js is changed on the way: it gets the port of the test backend
class PagesHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] != "/js/api.js":
            return super().do_GET()
        text = (FRONTEND_FOLDER / "js" / "api.js").read_text(encoding="utf-8")
        body = text.replace("127.0.0.1:8000", f"127.0.0.1:{API_PORT}").encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/javascript")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@pytest.fixture(scope="session")
def pages():
    # if api.js has another address, the tests could reach the real backend, so stop here
    if "127.0.0.1:8000" not in (FRONTEND_FOLDER / "js" / "api.js").read_text(encoding="utf-8"):
        pytest.exit("API_URL in frontend/js/api.js is not http://127.0.0.1:8000/api, so the tests cannot run.", 1)
    server = ThreadingHTTPServer(("127.0.0.1", PAGES_PORT), partial(PagesHandler, directory=str(FRONTEND_FOLDER)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield
    server.shutdown()


# ----- the browser -----

# what a person does on the pages, in simple steps
class Portal:
    def __init__(self, driver):
        self.driver = driver

    def open(self, page):
        self.driver.get(f"{SITE}/{page}")

    def find(self, element_id):
        return self.driver.find_element(By.ID, element_id)

    # wait until check() is true, at most 10 seconds
    def wait(self, check, what):
        WebDriverWait(self.driver, 10).until(lambda driver: check(), f"Waited 10 seconds for: {what}")

    def wait_visible(self, element_id):
        self.wait(lambda: self.find(element_id).is_displayed(), f"#{element_id} on the page")

    def wait_page(self, page):
        self.wait(lambda: self.driver.current_url.split("#")[0].endswith("/" + page), f"the page {page}")

    def wait_message(self, text):
        self.wait(lambda: text in self.find("global-message").text, f'the message "{text}"')

    # empty the box, then type
    def type(self, element_id, text):
        box = self.find(element_id)
        box.clear()
        box.send_keys(text)

    def press_submit(self, form_id):
        self.find(form_id).find_element(By.CSS_SELECTOR, "button[type=submit]").click()

    def token(self):
        return self.driver.execute_script("return localStorage.getItem('token')")

    # fill the sign-in form and press Sign in
    def sign_in(self, email, password=PASSWORD):
        self.open("login.html")
        self.wait_visible("login-panel")
        self.type("login-email", email)
        self.type("login-password", password)
        self.press_submit("login-form")

    # fill the Change password form and press Save
    def change_password(self, old, new):
        self.wait_visible("password-panel")
        self.type("old-password", old)
        self.type("new-password", new)
        self.press_submit("password-form")


@pytest.fixture
def portal(backend, pages):
    options = webdriver.ChromeOptions()
    # to watch the tests, set SHOW_BROWSER=1 before you run them
    if os.getenv("SHOW_BROWSER") != "1":
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    # on Linux as root (for example in a container) Chrome needs this
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        options.add_argument("--no-sandbox")
    # no "Save password?" and "Change your password" windows over the page
    options.add_experimental_option("prefs", {
        "credentials_enable_service": False,
        "profile.password_manager_enabled": False,
        "profile.password_manager_leak_detection": False,
    })
    driver = webdriver.Chrome(options=options)
    yield Portal(driver)
    driver.quit()


# ----- the accounts -----

# 1, 2, 3, ... so every account has its own email
user_numbers = itertools.count(1)


# make_user("STUDENT") adds a new person to the test database and gives back their email
@pytest.fixture
def make_user(backend):
    def make(role, temporary=False, active=True):
        number = next(user_numbers)
        end = "@student.uet.edu.pk" if role == "STUDENT" else "@test.example"
        email = f"{role.lower()}{number}{end}"
        reg_no = f"TEST-{number}" if role == "STUDENT" else None
        add_user(role, f"Test {role.title()} {number}", email, PASSWORD, reg_no, temporary, active)
        return email
    return make
