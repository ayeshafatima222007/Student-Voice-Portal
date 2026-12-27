# The pages where the super admin adds and edits accounts: accounts.html and subadmins.html
import pytest
from create_test_database import find_user
from conftest import PASSWORD


# sign in as a super admin and open one of the account pages
def open_as_admin(portal, make_user, page):
    portal.sign_in(make_user("ADMIN"))
    portal.wait_page("admin.html")
    portal.open(page)
    portal.wait_visible("admin-view")


# click Edit on the card of one person
def click_edit(portal, email):
    button = f"//article[contains(., '{email}')]//button[text()='Edit']"
    portal.wait(lambda: portal.driver.find_elements("xpath", button), f"the card of {email}")
    portal.driver.find_element("xpath", button).click()
    portal.wait_visible("edit-panel")


def test_new_student_can_sign_in(portal, make_user):
    email = "new.student@student.uet.edu.pk"
    open_as_admin(portal, make_user, "accounts.html")
    portal.find("add-tab").click()
    portal.type("add-name", "New Student")
    portal.type("add-regno", "NEW-1")
    portal.type("add-email", email)
    portal.type("add-password", PASSWORD)
    portal.press_submit("add-form")
    portal.wait_message("Account created for New Student.")
    portal.find("menu-logout-button").click()
    portal.wait_page("login.html")
    portal.sign_in(email)
    # the password from the admin is temporary, so it must be changed first
    portal.wait_visible("password-panel")


def test_new_sub_admin_can_sign_in(portal, make_user):
    email = "new.exam@test.example"
    open_as_admin(portal, make_user, "subadmins.html")
    portal.find("add-tab").click()
    portal.type("add-name", "New Exam Admin")
    portal.type("add-email", email)
    portal.type("add-password", PASSWORD)
    portal.find("add-role").find_element("css selector", "option[value=EXAM]").click()
    portal.press_submit("add-form")
    portal.wait_message("Account created for New Exam Admin.")
    assert find_user(email)["role"] == "EXAM"
    portal.find("menu-logout-button").click()
    portal.wait_page("login.html")
    portal.sign_in(email)
    portal.wait_visible("password-panel")


def test_same_email_twice_is_refused(portal, make_user):
    email = make_user("STUDENT")
    open_as_admin(portal, make_user, "accounts.html")
    portal.find("add-tab").click()
    portal.type("add-name", "Second Student")
    portal.type("add-regno", "SECOND-1")
    portal.type("add-email", email)
    portal.type("add-password", PASSWORD)
    portal.press_submit("add-form")
    portal.wait_message("This email is already used.")


def test_edit_a_student(portal, make_user):
    email = make_user("STUDENT")
    open_as_admin(portal, make_user, "accounts.html")
    click_edit(portal, email)
    portal.type("edit-name", "Changed Name")
    portal.press_submit("edit-form")
    portal.wait_message("Changes saved.")
    assert find_user(email)["name"] == "Changed Name"


# ----- bugs that were fixed -----

# the page always sends the email too, and that used to sign the sub admin out
def test_new_name_does_not_sign_the_sub_admin_out(portal, make_user):
    email = make_user("EXAM")
    portal.sign_in(email)
    portal.wait_page("my-complaints.html")
    token = portal.token()
    portal.driver.execute_script("localStorage.removeItem('token')")

    open_as_admin(portal, make_user, "subadmins.html")
    click_edit(portal, email)
    portal.type("edit-name", "Changed Name")
    portal.press_submit("edit-form")
    portal.wait_message("Changes saved.")
    assert find_user(email)["name"] == "Changed Name"
    assert find_user(email)["auth_token"] == token


# these pages used to stay open with the admin menu and a confusing message
@pytest.mark.parametrize("page", ["accounts.html", "subadmins.html", "users.html"])
def test_account_pages_need_a_sign_in(portal, page):
    portal.open(page)
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")


# a second click used to say "This email is already used." although the account was made
@pytest.mark.parametrize("page", ["accounts.html", "subadmins.html"])
def test_create_button_is_off_while_waiting(portal, make_user, page):
    open_as_admin(portal, make_user, page)
    portal.find("add-tab").click()
    portal.type("add-name", "One Click")
    if page == "accounts.html":
        portal.type("add-regno", "ONE-1")
        portal.type("add-email", "one.click@student.uet.edu.pk")
    else:
        portal.type("add-email", "one.click@test.example")
    portal.type("add-password", PASSWORD)
    is_off = portal.driver.execute_script("""
        const button = document.querySelector("#add-form button[type=submit]");
        button.click();
        return button.disabled;
    """)
    assert is_off
    portal.wait_message("Account created for One Click.")
