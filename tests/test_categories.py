# The Categories page of the super admin (categories.html): only the description can change
import pytest
from admin_steps import open_admin_page
from complaint_steps import sign_out_admin

NAMES = ["Discipline", "Scholarship", "General", "Exam"]


def cards(portal):
    return portal.driver.find_elements("css selector", "#categories-list .complaint-card")


def open_categories(portal, make_user):
    open_admin_page(portal, make_user, "categories.html")
    portal.wait(lambda: len(cards(portal)) == 4, "the four categories")


def card_of(portal, name):
    return cards(portal)[NAMES.index(name)]


# write a new description in the box of one category and press Save description
def save_description(portal, name, text):
    box = card_of(portal, name).find_element("css selector", "textarea")
    box.clear()
    box.send_keys(text)
    card_of(portal, name).find_element("css selector", "button").click()


def saved_description(portal, make_user, name):
    portal.driver.refresh()
    portal.wait(lambda: len(cards(portal)) == 4, "the four categories")
    return card_of(portal, name).find_element("css selector", "textarea").get_property("value")


# ----- who may open the page -----

@pytest.mark.parametrize("role", ["STUDENT", "FOCAL", "GENERAL", "EXAM"])
def test_only_the_super_admin_sees_the_categories(portal, make_user, role):
    portal.sign_in(make_user(role))
    portal.wait_page("index.html" if role == "STUDENT" else "my-complaints.html")
    portal.open("categories.html")
    portal.wait_message("Only the super admin can manage categories.")
    assert not portal.find("admin-view").is_displayed()
    assert cards(portal) == []


# this page used to stay open with the admin menu and a confusing message
def test_signed_out_goes_to_sign_in(portal):
    portal.open("categories.html")
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")


# the page used to open, but then nothing on it could be saved
def test_temporary_password_must_be_changed_first(portal, make_user):
    portal.sign_in(make_user("ADMIN", temporary=True))
    portal.wait_visible("password-panel")
    portal.open("categories.html")
    portal.wait_page("login.html")
    portal.wait_visible("password-panel")


# ----- the four categories -----

# the names are fixed: no box for a name, no Add button and no Delete button
def test_four_fixed_names(portal, make_user):
    open_categories(portal, make_user)
    assert [card.find_element("css selector", "h3").text for card in cards(portal)] == NAMES
    view = portal.find("admin-view")
    assert view.find_elements("css selector", "input") == []
    assert [button.text for button in view.find_elements("css selector", "button")] == ["Save description"] * 4


def test_new_description_is_saved(portal, make_user):
    open_categories(portal, make_user)
    # spaces at the start and end are removed
    save_description(portal, "Exam", "  Marks, papers and results  ")
    portal.wait_message("Description of Exam saved.")
    assert saved_description(portal, make_user, "Exam") == "Marks, papers and results"
    # the other categories did not change
    assert card_of(portal, "General").find_element("css selector", "textarea").get_property("value") == "Test category"


def test_only_spaces_are_refused(portal, make_user):
    open_categories(portal, make_user)
    save_description(portal, "Scholarship", "     ")
    portal.wait_message("Write at least 3 characters.")
    assert saved_description(portal, make_user, "Scholarship") == "Test category"


# Chrome itself stops an empty box, so nothing is sent
def test_empty_description_is_refused(portal, make_user):
    open_categories(portal, make_user)
    save_description(portal, "Scholarship", "")
    box = card_of(portal, "Scholarship").find_element("css selector", "textarea")
    assert not portal.driver.execute_script("return arguments[0].checkValidity()", box)
    assert portal.find("global-message").text == ""
    assert saved_description(portal, make_user, "Scholarship") == "Test category"


# the box takes 500 characters and no more
def test_description_has_a_maximum_length(portal, make_user):
    open_categories(portal, make_user)
    save_description(portal, "Discipline", "a" * 510)
    portal.wait_message("Description of Discipline saved.")
    assert saved_description(portal, make_user, "Discipline") == "a" * 500


# HTML in a description must be shown as text. It must never run
def test_html_in_a_description_is_only_text(portal, make_user):
    text = "</textarea><img src=x onerror=alert(1)>"
    open_categories(portal, make_user)
    save_description(portal, "General", text)
    portal.wait_message("Description of General saved.")
    assert saved_description(portal, make_user, "General") == text
    assert portal.driver.find_elements("css selector", "#categories-list img") == []
    save_description(portal, "General", "Test category")
    portal.wait_message("Description of General saved.")
    sign_out_admin(portal)
