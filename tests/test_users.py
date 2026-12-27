# The Users page of the super admin (users.html): search, suspend, activate, reset password and delete
import pytest
from selenium.webdriver.support.ui import Select
from admin_steps import (
    add_taken_complaint, answer_question, click_on_user, list_text, name_of, open_admin_page, search, user_cards,
)
from complaint_steps import (
    add_complaint, click_on_card, open_admin_list, saved_complaints, sign_out_admin, write_note,
)
from conftest import PASSWORD
from create_test_database import find_user


# ----- who may open the page -----

@pytest.mark.parametrize("role", ["STUDENT", "FOCAL", "GENERAL", "EXAM"])
def test_only_the_super_admin_sees_the_users(portal, make_user, role):
    portal.sign_in(make_user(role))
    portal.wait_page("index.html" if role == "STUDENT" else "my-complaints.html")
    portal.open("users.html")
    portal.wait_message("Only the super admin can manage users.")
    assert not portal.find("admin-view").is_displayed()
    assert list_text(portal) == ""


# ----- the list -----

def test_card_shows_the_details_of_a_person(portal, make_user):
    student = make_user("STUDENT")
    open_admin_page(portal, make_user, "users.html")
    search(portal, student)
    portal.wait(lambda: len(user_cards(portal)) == 1, "one card")
    card = user_cards(portal)[0].text
    assert name_of(student) in card
    assert student in card
    assert "Student · " + find_user(student)["reg_no"] in card
    assert "Active" in card


# nobody can suspend or delete a super admin from this page
def test_super_admin_is_not_in_the_list(portal, make_user):
    admin = make_user("ADMIN")
    make_user("STUDENT")
    open_admin_page(portal, make_user, "users.html")
    portal.wait(lambda: user_cards(portal), "the list of users")
    search(portal, admin)
    portal.wait(lambda: list_text(portal) == "No users found.", "an empty list")


def test_search_by_name_and_registration_number(portal, make_user):
    student = make_user("STUDENT")
    open_admin_page(portal, make_user, "users.html")
    portal.wait(lambda: user_cards(portal), "the list of users")
    # capital letters must not matter
    for text in [name_of(student).upper(), find_user(student)["reg_no"].lower()]:
        search(portal, text)
        portal.wait(lambda: student in list_text(portal), f"{student} after a search for {text}")


@pytest.mark.parametrize("role, role_name", [
    ("STUDENT", "Student"), ("FOCAL", "Focal person"), ("GENERAL", "General admin"), ("EXAM", "Exam admin"),
])
def test_filter_by_role(portal, make_user, role, role_name):
    people = {each: make_user(each) for each in ["STUDENT", "FOCAL", "GENERAL", "EXAM"]}
    open_admin_page(portal, make_user, "users.html")
    portal.wait(lambda: user_cards(portal), "the list of users")
    Select(portal.find("role-filter")).select_by_visible_text(role_name)
    text = list_text(portal)
    assert people[role] in text
    for other in people:
        if other != role:
            assert people[other] not in text


# ----- suspend and activate -----

def test_suspended_person_cannot_sign_in_until_activated(portal, make_user):
    student = make_user("STUDENT")
    open_admin_page(portal, make_user, "users.html")
    click_on_user(portal, student, "Suspend")
    assert name_of(student) in answer_question(portal)
    portal.wait_message(f"{name_of(student)} is suspended.")
    assert "Suspended" in user_cards(portal)[0].text
    sign_out_admin(portal)

    portal.sign_in(student)
    portal.wait_message("Your account is suspended")
    assert not portal.token()

    open_admin_page(portal, make_user, "users.html")
    click_on_user(portal, student, "Activate")
    answer_question(portal)
    portal.wait_message(f"{name_of(student)} is active again.")
    sign_out_admin(portal)

    portal.sign_in(student)
    portal.wait_page("index.html")


def test_suspend_signs_the_person_out(portal, make_user):
    student = make_user("STUDENT")
    portal.sign_in(student)
    portal.wait_page("index.html")
    portal.wait_visible("signed-in-view")
    old_token = portal.token()
    # only this browser forgets the token. In the database the student is still signed in
    portal.driver.execute_script("localStorage.removeItem('token')")

    open_admin_page(portal, make_user, "users.html")
    click_on_user(portal, student, "Suspend")
    answer_question(portal)
    portal.wait_message("is suspended.")

    # the student's old sign-in must not open the page any more
    portal.driver.execute_script("localStorage.setItem('token', arguments[0])", old_token)
    portal.open("index.html")
    portal.wait_page("login.html")


def test_cancel_changes_nothing(portal, make_user):
    student = make_user("STUDENT")
    open_admin_page(portal, make_user, "users.html")
    for button in ["Suspend", "Reset password", "Delete"]:
        before = find_user(student)
        click_on_user(portal, student, button)
        answer_question(portal, ok=False)
        assert find_user(student) == before
    assert portal.find("global-message").text == ""
    assert not portal.find("password-panel").is_displayed()


# a suspended admin cannot close the complaints they took, so the others must be able to take them
def test_suspend_gives_taken_complaints_back(portal, make_user):
    student = make_user("STUDENT")
    exam_admin = make_user("EXAM")
    add_taken_complaint(portal, student, exam_admin, "Exam", "Taken by a suspended admin")
    assert saved_complaints(student)[0]["status"] == "IN_REVIEW"

    open_admin_page(portal, make_user, "users.html")
    click_on_user(portal, exam_admin, "Suspend")
    answer_question(portal)
    portal.wait_message("is suspended.")
    complaint = saved_complaints(student)[0]
    assert complaint["status"] == "PENDING"
    assert complaint["assignee_id"] is None


# ----- reset password -----

def test_reset_password_gives_a_temporary_password(portal, make_user):
    student = make_user("STUDENT")
    open_admin_page(portal, make_user, "users.html")
    click_on_user(portal, student, "Reset password")
    answer_question(portal)
    portal.wait_visible("password-panel")
    assert portal.find("password-name").text == name_of(student)
    temporary = portal.find("temp-password").text
    assert len(temporary) == 10

    # Hide removes the password from the page, not only from the screen
    portal.find("hide-password").click()
    assert not portal.find("password-panel").is_displayed()
    assert portal.find("temp-password").get_property("textContent") == ""
    sign_out_admin(portal)

    portal.sign_in(student, PASSWORD)
    portal.wait_message("Wrong email or password.")
    portal.sign_in(student, temporary)
    # the new password is temporary, so the student must choose their own
    portal.change_password(temporary, "MyOwn12345")
    portal.wait_page("index.html")
    assert not find_user(student)["must_change_password"]


# ----- delete -----

def test_delete_keeps_the_complaints(portal, make_user):
    student = make_user("STUDENT")
    name = name_of(student)
    add_complaint(student, "Exam", "Complaint of a deleted student")
    open_admin_page(portal, make_user, "users.html")
    click_on_user(portal, student, "Delete")
    answer_question(portal)
    portal.wait_message(f"{name} was deleted. The complaint records are kept.")
    assert list_text(portal) == "No users found."
    assert find_user(student) is None
    sign_out_admin(portal)

    portal.sign_in(student)
    portal.wait_message("Wrong email or password.")

    # the exam admin still sees the complaint, only without the name
    open_admin_list(portal, make_user("EXAM"))
    portal.wait(lambda: "Complaint of a deleted student" in list_text(portal, "complaints-list"), "the complaint")
    search(portal, "Complaint of a deleted student")
    assert "Submitted by: Unknown" in list_text(portal, "complaints-list")


# the history must keep the name of the person who closed a complaint
def test_admin_who_closed_a_complaint_cannot_be_deleted(portal, make_user):
    exam_admin = make_user("EXAM")
    add_complaint(make_user("STUDENT"), "Exam", "Closed before the delete")
    open_admin_list(portal, exam_admin)
    click_on_card(portal, "Closed before the delete", "Take")
    portal.wait_message("You took this complaint.")
    write_note(portal, "Closed before the delete", "Done")
    click_on_card(portal, "Closed before the delete", "Resolve")
    portal.wait_message("Complaint resolved.")
    sign_out_admin(portal)

    open_admin_page(portal, make_user, "users.html")
    click_on_user(portal, exam_admin, "Delete")
    answer_question(portal)
    portal.wait_message("This person has closed complaints. Suspend the account instead.")
    assert find_user(exam_admin) is not None
