# Changing a password: at the first sign-in, from the menu, and after a reset by the super admin
import pytest
from create_test_database import find_user
from conftest import PASSWORD

NEW_PASSWORD = "Changed12345"


# sign in and open Change password from the menu
def open_password_page(portal, email, home):
    portal.sign_in(email)
    portal.wait_page(home)
    portal.open("login.html#password")
    portal.wait_visible("password-panel")


def test_temporary_password_must_be_changed_first(portal, make_user):
    email = make_user("STUDENT", temporary=True)
    portal.sign_in(email)
    portal.wait_visible("password-panel")
    assert portal.find("first-time-note").is_displayed()
    portal.change_password(PASSWORD, NEW_PASSWORD)
    portal.wait_page("index.html")
    portal.wait_visible("signed-in-view")
    assert not find_user(email)["must_change_password"]


@pytest.mark.parametrize("role, home", [
    ("STUDENT", "index.html"), ("ADMIN", "admin.html"), ("GENERAL", "my-complaints.html"),
])
def test_change_password_from_the_menu(portal, make_user, role, home):
    email = make_user(role)
    open_password_page(portal, email, home)
    assert not portal.find("first-time-note").is_displayed()
    portal.change_password(PASSWORD, NEW_PASSWORD)
    portal.wait_message("Password changed.")
    # still signed in, with the new token
    portal.open(home)
    portal.wait_page(home)
    assert portal.token() == find_user(email)["auth_token"]


def test_only_the_new_password_works_afterwards(portal, make_user):
    email = make_user("STUDENT")
    open_password_page(portal, email, "index.html")
    portal.change_password(PASSWORD, NEW_PASSWORD)
    portal.wait_message("Password changed.")
    portal.find("logout-button").click()
    portal.wait_message("Signed out.")
    portal.sign_in(email, PASSWORD)
    portal.wait_message("Wrong email or password.")
    portal.sign_in(email, NEW_PASSWORD)
    portal.wait_page("index.html")


@pytest.mark.parametrize("new, message", [
    (PASSWORD, "New password must be different."),
    ("onlyletters", "A password needs at least one letter and one number."),
    ("1234567890", "A password needs at least one letter and one number."),
])
def test_bad_new_passwords_are_refused(portal, make_user, new, message):
    email = make_user("STUDENT")
    old_hash = find_user(email)["password_hash"]
    open_password_page(portal, email, "index.html")
    portal.change_password(PASSWORD, new)
    portal.wait_message(message)
    assert find_user(email)["password_hash"] == old_hash


def test_short_new_password_is_not_sent(portal, make_user):
    email = make_user("STUDENT")
    old_hash = find_user(email)["password_hash"]
    open_password_page(portal, email, "index.html")
    portal.change_password(PASSWORD, "Ab1")
    is_valid = portal.driver.execute_script("return document.getElementById('new-password').checkValidity()")
    assert not is_valid
    assert find_user(email)["password_hash"] == old_hash


# the super admin resets a password on the Users page, and the person sets their own
def test_reset_by_the_super_admin(portal, make_user):
    student = make_user("STUDENT")
    portal.sign_in(make_user("ADMIN"))
    portal.wait_page("admin.html")
    portal.open("users.html")
    portal.wait_visible("admin-view")
    portal.type("search-box", student)
    portal.wait(lambda: len(portal.driver.find_elements("css selector", "#users-list .person")) == 1, "one user")
    portal.driver.find_element("xpath", "//button[text()='Reset password']").click()
    portal.driver.switch_to.alert.accept()
    portal.wait_visible("temp-password")
    temporary = portal.find("temp-password").text
    portal.find("menu-logout-button").click()
    portal.wait_page("login.html")

    portal.sign_in(student, temporary)
    portal.change_password(temporary, NEW_PASSWORD)
    portal.wait_page("index.html")


# ----- bugs that were fixed -----

# with a temporary password these pages used to open, but nothing on them worked
@pytest.mark.parametrize("role, page", [
    ("STUDENT", "index.html"), ("EXAM", "my-complaints.html"), ("ADMIN", "admin.html"), ("ADMIN", "users.html"),
    ("ADMIN", "accounts.html"), ("ADMIN", "subadmins.html"),
])
def test_other_pages_wait_for_the_new_password(portal, make_user, role, page):
    portal.sign_in(make_user(role, temporary=True))
    portal.wait_visible("password-panel")
    portal.open(page)
    portal.wait_page("login.html")
    portal.wait_visible("password-panel")


# the message used to say "Wrong email or password.", but this form has no email
def test_wrong_current_password(portal, make_user):
    email = make_user("STUDENT")
    open_password_page(portal, email, "index.html")
    portal.change_password("Wrong12345", NEW_PASSWORD)
    portal.wait_message("Your current password is wrong.")


# a second click used to say "Wrong email or password." although the password was changed
def test_save_button_is_off_while_waiting(portal, make_user):
    open_password_page(portal, make_user("STUDENT"), "index.html")
    portal.type("old-password", PASSWORD)
    portal.type("new-password", NEW_PASSWORD)
    is_off = portal.driver.execute_script("""
        const button = document.querySelector("#password-form button[type=submit]");
        button.click();
        return button.disabled;
    """)
    assert is_off
    portal.wait_message("Password changed.")


# a password longer than 50 used to be cut to 50 without a word, so the person could not sign in with it
def test_too_long_password_is_refused_and_not_cut(portal, make_user):
    email = make_user("STUDENT")
    old_hash = find_user(email)["password_hash"]
    open_password_page(portal, email, "index.html")
    portal.change_password(PASSWORD, "Abc123" * 10)
    portal.wait_message("at most 50 characters")
    assert find_user(email)["password_hash"] == old_hash
