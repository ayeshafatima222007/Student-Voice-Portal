# Signing in: the right page for each role, wrong details, blocked people and saved sign-ins
import pytest
from create_test_database import find_user
from conftest import PASSWORD


@pytest.mark.parametrize("role, page", [
    ("STUDENT", "index.html"),
    ("ADMIN", "admin.html"),
    ("FOCAL", "my-complaints.html"),
    ("GENERAL", "my-complaints.html"),
    ("EXAM", "my-complaints.html"),
])
def test_each_role_opens_its_own_page(portal, make_user, role, page):
    portal.sign_in(make_user(role))
    portal.wait_page(page)
    assert portal.token()


def test_student_sees_their_name(portal, make_user):
    email = make_user("STUDENT")
    portal.sign_in(email)
    portal.wait_page("index.html")
    portal.wait(lambda: portal.find("student-name").text == find_user(email)["name"], "the student's name")


def test_email_can_have_capital_letters(portal, make_user):
    portal.sign_in(make_user("STUDENT").upper())
    portal.wait_page("index.html")


def test_wrong_password(portal, make_user):
    portal.sign_in(make_user("STUDENT"), "Wrong12345")
    portal.wait_message("Wrong email or password.")
    assert not portal.token()
    assert portal.find("login-panel").is_displayed()


# the same message as for a wrong password, so nobody can find out which emails exist
def test_unknown_email(portal):
    portal.sign_in("nobody@student.uet.edu.pk")
    portal.wait_message("Wrong email or password.")
    assert not portal.token()


def test_empty_form_is_not_sent(portal, pages):
    portal.open("login.html")
    portal.wait_visible("login-panel")
    portal.press_submit("login-form")
    is_valid = portal.driver.execute_script("return document.getElementById('login-form').checkValidity()")
    assert not is_valid
    assert portal.find("global-message").text == ""


def test_suspended_person_cannot_sign_in(portal, make_user):
    portal.sign_in(make_user("STUDENT", active=False))
    portal.wait_message("Your account is suspended.")
    assert not portal.token()


def test_five_wrong_passwords_block_the_email(portal, make_user):
    email = make_user("STUDENT")
    portal.sign_in(email, "Wrong12345")
    portal.wait_message("Wrong email or password.")
    for _ in range(4):
        # sign_in opens the page again, so the message is a new one each time
        portal.sign_in(email, "Wrong12345")
        portal.wait_message("Wrong email or password.")
    # now even the right password is refused
    portal.sign_in(email)
    portal.wait_message("Too many wrong tries.")
    assert not portal.token()


def test_signed_in_person_does_not_see_the_form_again(portal, make_user):
    portal.sign_in(make_user("STUDENT"))
    portal.wait_page("index.html")
    portal.open("login.html")
    portal.wait_page("index.html")


@pytest.mark.parametrize("page", ["index.html", "admin.html", "my-complaints.html"])
def test_pages_need_a_sign_in(portal, page):
    portal.open(page)
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")


def test_student_cannot_open_the_admin_page(portal, make_user):
    portal.sign_in(make_user("STUDENT"))
    portal.wait_page("index.html")
    portal.open("admin.html")
    portal.wait_page("index.html")


# ----- bugs that were fixed -----

# a second click used to sign in twice. The second sign-in stopped the first one's token
def test_sign_in_button_is_off_while_waiting(portal, make_user):
    portal.open("login.html")
    portal.wait_visible("login-panel")
    portal.type("login-email", make_user("STUDENT"))
    portal.type("login-password", PASSWORD)
    is_off = portal.driver.execute_script("""
        const button = document.querySelector("#login-form button[type=submit]");
        button.click();
        return button.disabled;
    """)
    assert is_off
    portal.wait_page("index.html")


# the button must work again after a mistake
def test_can_try_again_after_a_wrong_password(portal, make_user):
    email = make_user("STUDENT")
    portal.sign_in(email, "Wrong12345")
    portal.wait_message("Wrong email or password.")
    portal.type("login-password", PASSWORD)
    portal.press_submit("login-form")
    portal.wait_page("index.html")


# when the backend is off, the page used to sign the person out without a word
@pytest.mark.parametrize("page", ["login.html", "index.html"])
def test_server_off_keeps_the_person_signed_in(portal, make_user, page):
    portal.sign_in(make_user("STUDENT"))
    portal.wait_page("index.html")
    portal.wait_visible("signed-in-view")
    token = portal.token()
    portal.driver.execute_cdp_cmd("Network.enable", {})
    portal.driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": ["*:8001/*"]})
    portal.open(page)
    portal.wait_message("Cannot reach the server.")
    assert portal.token() == token


# a sign-in that is over used to show an empty form, without saying why
def test_old_sign_in_says_why(portal, pages):
    portal.open("login.html")
    portal.driver.execute_script("localStorage.setItem('token', '1000000000-old')")
    portal.open("login.html")
    portal.wait_message("Your session has ended. Please sign in again.")
    assert not portal.token()
