# The student page (index.html): who may open it, the list, the numbers, and what an admin's work changes
import pytest
from complaint_steps import (
    add_complaint, click_on_card, open_admin_list, open_student_page, sign_out_admin,
    status_counts, student_cards, write_note,
)


# ----- who may open the page -----

def test_signed_out_goes_to_sign_in(portal):
    portal.open("index.html")
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")


@pytest.mark.parametrize("role, home", [
    ("ADMIN", "admin.html"),
    ("FOCAL", "my-complaints.html"),
    ("GENERAL", "my-complaints.html"),
    ("EXAM", "my-complaints.html"),
])
def test_admins_go_to_their_own_page(portal, make_user, role, home):
    portal.sign_in(make_user(role))
    portal.wait_page(home)
    portal.open("index.html")
    portal.wait_page(home)


# ----- what a student sees -----

def test_new_student_sees_an_empty_page(portal, make_user):
    email = make_user("STUDENT")
    open_student_page(portal, email)
    # student5@... has the name "Test Student 5"
    number = email.split("@")[0].replace("student", "")
    assert portal.find("student-name").text == f"Test Student {number}"
    assert portal.find("limit-line").text == "Open complaints: 0 of 2."
    assert status_counts(portal) == {"Pending": 0, "In Review": 0, "Resolved": 0, "Rejected": 0}
    assert portal.find("my-complaints").text == "No complaints submitted yet."


def test_numbers_match_the_complaints(portal, make_user):
    email = make_user("STUDENT")
    add_complaint(email, "General", "Complaint one", "PENDING")
    add_complaint(email, "Exam", "Complaint two", "RESOLVED")
    add_complaint(email, "Exam", "Complaint three", "RESOLVED")
    add_complaint(email, "Discipline", "Complaint four", "REJECTED")
    open_student_page(portal, email)
    assert status_counts(portal) == {"Pending": 1, "In Review": 0, "Resolved": 2, "Rejected": 1}
    assert len(student_cards(portal)) == 4


def test_newest_complaint_is_first(portal, make_user):
    email = make_user("STUDENT")
    add_complaint(email, "General", "The older complaint")
    add_complaint(email, "Exam", "The newer complaint")
    open_student_page(portal, email)
    cards = student_cards(portal)
    assert "The newer complaint" in cards[0].text
    assert "Category: Exam" in cards[0].text
    assert "The older complaint" in cards[1].text


def test_student_does_not_see_other_students(portal, make_user):
    add_complaint(make_user("STUDENT"), "General", "Private complaint of someone else")
    open_student_page(portal, make_user("STUDENT"))
    assert portal.find("my-complaints").text == "No complaints submitted yet."


# HTML in a complaint must be shown as text. It must never run
def test_html_in_a_complaint_is_only_text(portal, make_user):
    email = make_user("STUDENT")
    text = "<img src=x onerror=alert(1)> <b>bold</b>"
    add_complaint(email, "General", text)
    open_student_page(portal, email)
    assert text in student_cards(portal)[0].text
    assert portal.driver.find_elements("css selector", "#my-complaints img, #my-complaints b") == []


def test_tabs_switch_between_the_list_and_the_form(portal, make_user):
    open_student_page(portal, make_user("STUDENT"))
    portal.find("add-tab").click()
    assert portal.find("add-section").is_displayed()
    assert not portal.find("list-section").is_displayed()
    portal.find("list-tab").click()
    assert portal.find("list-section").is_displayed()
    assert not portal.find("add-section").is_displayed()


# ----- what the student sees after an admin worked on the complaint -----

# a sub admin takes and resolves it: the student sees the name, the note and the new numbers
def test_student_sees_the_resolution_note(portal, make_user):
    student = make_user("STUDENT")
    exam_admin = make_user("EXAM")
    add_complaint(student, "Exam", "My result is missing")

    open_admin_list(portal, exam_admin)
    click_on_card(portal, "My result is missing", "Take")
    portal.wait_message("You took this complaint.")
    sign_out_admin(portal)

    open_student_page(portal, student)
    card = student_cards(portal)[0].text
    assert "In Review" in card
    assert "Taken by: Test Exam" in card
    assert status_counts(portal)["In Review"] == 1
    portal.find("logout-button").click()
    portal.wait_page("login.html")

    open_admin_list(portal, exam_admin)
    write_note(portal, "My result is missing", "Your result is online now")
    click_on_card(portal, "My result is missing", "Resolve")
    portal.wait_message("Complaint resolved.")
    sign_out_admin(portal)

    open_student_page(portal, student)
    assert "Resolution note: Your result is online now" in student_cards(portal)[0].text
    assert status_counts(portal) == {"Pending": 0, "In Review": 0, "Resolved": 1, "Rejected": 0}
    assert portal.find("limit-line").text == "Open complaints: 0 of 2."
    # one notification for Take and one for Resolve
    portal.wait(lambda: "(2)" in portal.driver.find_element("css selector", ".nav-links").text, "2 unread notifications")


# the super admin rejects a Discipline complaint, and the student has room for a new one
def test_student_sees_a_rejected_complaint(portal, make_user):
    student = make_user("STUDENT")
    add_complaint(student, "Discipline", "Noise in the library")
    add_complaint(student, "General", "No water in the hostel")

    open_admin_list(portal, make_user("ADMIN"))
    click_on_card(portal, "Noise in the library", "Take")
    portal.wait_message("You took this complaint.")
    click_on_card(portal, "Noise in the library", "Reject")
    # the page asks "Reject this complaint?", so press OK
    portal.driver.switch_to.alert.accept()
    portal.wait_message("Complaint rejected.")
    sign_out_admin(portal)

    open_student_page(portal, student)
    card = student_cards(portal)[1]
    assert "Noise in the library" in card.text
    assert card.find_element("css selector", ".status").text == "Rejected"
    # the last step of the line says Rejected, not Resolved
    assert card.find_element("css selector", ".app-progress li.rejected").text == "Rejected"
    assert portal.find("limit-line").text == "Open complaints: 1 of 2."

def test_sub_admin_gets_own_menu_on_users_page(portal, make_user):
    portal.sign_in(make_user("EXAM"))
    portal.wait_page("my-complaints.html")
    portal.open("users.html")
    portal.wait_visible("complaints-tab")
    assert portal.driver.find_elements("id", "subadmins-tab") == []
    assert "subadmins.html" not in portal.find("admin-nav").get_attribute("innerHTML")
