# Signing out: from every kind of page, and nothing private stays behind
import pytest
from create_test_database import find_user


def test_student_signs_out(portal, make_user):
    email = make_user("STUDENT")
    portal.sign_in(email)
    portal.wait_page("index.html")
    portal.wait_visible("logout-button")
    portal.find("logout-button").click()
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")
    assert not portal.token()
    # the token is also gone in the database, so a copy of it is worth nothing
    assert find_user(email)["auth_token"] is None


@pytest.mark.parametrize("role, page", [("ADMIN", "admin.html"), ("EXAM", "my-complaints.html")])
def test_admins_sign_out_from_the_side_menu(portal, make_user, role, page):
    email = make_user(role)
    portal.sign_in(email)
    portal.wait_page(page)
    portal.wait_visible("menu-logout-button")
    portal.find("menu-logout-button").click()
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")
    assert not portal.token()
    assert find_user(email)["auth_token"] is None


# a person who does not want to choose a new password now can sign out on that page
def test_sign_out_with_a_temporary_password(portal, make_user):
    portal.sign_in(make_user("STUDENT", temporary=True))
    portal.wait_visible("logout-button")
    portal.find("logout-button").click()
    portal.wait_visible("login-panel")
    portal.wait_message("Signed out.")
    assert not portal.find("password-panel").is_displayed()
    assert not portal.token()


def test_can_sign_in_again_after_signing_out(portal, make_user):
    email = make_user("STUDENT")
    portal.sign_in(email)
    portal.wait_page("index.html")
    portal.wait_visible("logout-button")
    portal.find("logout-button").click()
    portal.wait_page("login.html")
    portal.sign_in(email)
    portal.wait_page("index.html")


# ----- bugs that were fixed -----

# the Back button used to show the page again as it was, with the name and the lists of the person
@pytest.mark.parametrize("role, home, page, button", [
    ("STUDENT", "index.html", "index.html", "logout-button"),
    ("ADMIN", "admin.html", "users.html", "menu-logout-button"),
])
def test_back_button_after_signing_out(portal, make_user, role, home, page, button):
    portal.sign_in(make_user(role))
    portal.wait_page(home)
    portal.open(page)
    portal.wait_visible(button)
    portal.find(button).click()
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")
    portal.driver.back()
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")
