# The complaint list of the admins: Take, Resolve and Reject.
# The super admin works on admin.html (discipline-tab), the sub admins on my-complaints.html (complaints-tab)
import pytest
from selenium.webdriver.support.ui import Select
from admin_steps import add_taken_complaint, answer_question, list_text, name_of, search
from complaint_steps import (
    add_complaint, click_on_card, open_admin_list, saved_complaints, write_note,
)

# which admin handles which category
ADMINS = [("ADMIN", "Discipline"), ("FOCAL", "Scholarship"), ("GENERAL", "General"), ("EXAM", "Exam")]


def complaint_list(portal):
    return list_text(portal, "complaints-list")


# search for one complaint and give back its buttons
def buttons_of(portal, description):
    search(portal, description)
    portal.wait(lambda: description in complaint_list(portal), f"the complaint {description}")
    return [button.text for button in portal.driver.find_elements("css selector", "#complaints-list button")]


@pytest.mark.parametrize("role, category", ADMINS)
def test_admin_sees_only_their_own_category(portal, make_user, role, category):
    for name in ["Discipline", "Scholarship", "General", "Exam"]:
        add_complaint(make_user("STUDENT"), name, f"Only for {role}: {name}")
    open_admin_list(portal, make_user(role))
    portal.wait(lambda: f"Only for {role}: {category}" in complaint_list(portal), "my own category")
    search(portal, f"Only for {role}")
    assert complaint_list(portal).count("Only for") == 1


@pytest.mark.parametrize("role, category", ADMINS)
def test_take_and_resolve(portal, make_user, role, category):
    student = make_user("STUDENT")
    admin = make_user(role)
    text = f"Please resolve this for {role}"
    add_complaint(student, category, text)
    open_admin_list(portal, admin)
    # a complaint must be taken first
    assert buttons_of(portal, text) == ["Take"]
    click_on_card(portal, text, "Take")
    portal.wait_message("You took this complaint.")
    assert buttons_of(portal, text) == ["Resolve", "Reject"]
    assert f"Taken by: {name_of(admin)}" in complaint_list(portal)

    write_note(portal, text, "The problem is solved")
    click_on_card(portal, text, "Resolve")
    portal.wait_message("Complaint resolved.")
    # a closed complaint has no buttons any more
    assert buttons_of(portal, text) == []
    assert "Resolution note: The problem is solved" in complaint_list(portal)
    assert saved_complaints(student)[0]["status"] == "RESOLVED"


@pytest.mark.parametrize("role, category", ADMINS)
def test_take_and_reject(portal, make_user, role, category):
    student = make_user("STUDENT")
    text = f"Please reject this for {role}"
    add_complaint(student, category, text)
    open_admin_list(portal, make_user(role))
    click_on_card(portal, text, "Take")
    portal.wait_message("You took this complaint.")

    # Cancel keeps the complaint open
    click_on_card(portal, text, "Reject")
    answer_question(portal, ok=False)
    assert saved_complaints(student)[0]["status"] == "IN_REVIEW"

    click_on_card(portal, text, "Reject")
    assert answer_question(portal) == "Reject this complaint? This cannot be undone."
    portal.wait_message("Complaint rejected.")
    assert buttons_of(portal, text) == []
    assert saved_complaints(student)[0]["status"] == "REJECTED"


@pytest.mark.parametrize("note", ["", "   ", "ok"])
def test_resolve_needs_a_note(portal, make_user, note):
    student = make_user("STUDENT")
    add_complaint(student, "Exam", f"Note test {len(note)}")
    open_admin_list(portal, make_user("EXAM"))
    click_on_card(portal, f"Note test {len(note)}", "Take")
    portal.wait_message("You took this complaint.")
    write_note(portal, f"Note test {len(note)}", note)
    click_on_card(portal, f"Note test {len(note)}", "Resolve")
    portal.wait_message("Write a resolution note first (at least 3 letters).")
    assert saved_complaints(student)[0]["status"] == "IN_REVIEW"


# two exam admins: what one of them took, the other can see but not close
def test_only_the_person_who_took_it_has_the_buttons(portal, make_user):
    first = make_user("EXAM")
    add_taken_complaint(portal, make_user("STUDENT"), first, "Exam", "Taken by the first admin")
    open_admin_list(portal, make_user("EXAM"))
    assert buttons_of(portal, "Taken by the first admin") == []
    assert f"Taken by: {name_of(first)}" in complaint_list(portal)


# the second admin still sees the old list with a Take button
def test_second_person_is_too_late(portal, make_user):
    student = make_user("STUDENT")
    first, second = make_user("EXAM"), make_user("EXAM")
    add_complaint(student, "Exam", "Two admins want this")
    open_admin_list(portal, second)
    assert buttons_of(portal, "Two admins want this") == ["Take"]
    second_token = portal.token()

    # the first admin takes it in another window. Both windows share one saved sign-in, so we swap it
    second_window = portal.driver.current_window_handle
    portal.driver.execute_script("localStorage.removeItem('token')")
    portal.driver.switch_to.new_window("window")
    open_admin_list(portal, first)
    click_on_card(portal, "Two admins want this", "Take")
    portal.wait_message("You took this complaint.")

    portal.driver.execute_script("localStorage.setItem('token', arguments[0])", second_token)
    portal.driver.switch_to.window(second_window)
    click_on_card(portal, "Two admins want this", "Take")
    portal.wait_message("This complaint is already taken.")
    assert buttons_of(portal, "Two admins want this") == []
    assert f"Taken by: {name_of(first)}" in complaint_list(portal)


def test_search_and_status_filter(portal, make_user):
    student = make_user("STUDENT")
    add_complaint(student, "Scholarship", "Filter test open", "PENDING")
    add_complaint(student, "Scholarship", "Filter test done", "RESOLVED")
    open_admin_list(portal, make_user("FOCAL"))
    # the name of the student finds both
    search(portal, name_of(student))
    portal.wait(lambda: complaint_list(portal).count("Filter test") == 2, "both complaints")
    Select(portal.find("status-filter")).select_by_visible_text("Resolved")
    assert "Filter test done" in complaint_list(portal)
    assert "Filter test open" not in complaint_list(portal)

    # a click on a number card does the same as the filter, and a second click shows all again
    card = portal.driver.find_element("css selector", "[data-status=PENDING]")
    card.click()
    assert "Filter test open" in complaint_list(portal)
    assert "Filter test done" not in complaint_list(portal)
    card.click()
    assert complaint_list(portal).count("Filter test") == 2


# a line on the overview of a sub admin opens that complaint in the list
def test_overview_line_opens_the_complaint(portal, make_user):
    general = make_user("GENERAL")
    add_taken_complaint(portal, make_user("STUDENT"), general, "General", "Open me from the overview")
    portal.sign_in(general)
    portal.wait_page("my-complaints.html")
    line = "//*[@id='mine-list']//button[contains(., 'Open me from the overview')]"
    portal.wait(lambda: portal.driver.find_elements("xpath", line), "the line under Taken by you")
    # the page draws the lines again every 5 seconds, so the click is done in one go
    portal.driver.execute_script("document.querySelector('#mine-list button').click()")
    portal.wait_visible("complaints-section")
    assert complaint_list(portal).count("SVP-TEST") == 1
    assert "Open me from the overview" in complaint_list(portal)
