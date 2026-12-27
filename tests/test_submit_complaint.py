# Submitting a complaint: the form, the checks, the limit of 2 open complaints, and who receives it
import pytest
from complaint_steps import (
    add_complaint, category_names, click_on_card, open_admin_list, open_complaint_form,
    open_student_page, saved_complaints, sign_out_admin, student_cards, submit_complaint,
)


# ----- the form -----

def test_form_is_hidden_until_the_tab_is_clicked(portal, make_user):
    open_student_page(portal, make_user("STUDENT"))
    assert not portal.find("complaint-form").is_displayed()
    open_complaint_form(portal)
    assert not portal.find("list-section").is_displayed()


def test_form_shows_the_four_categories_and_the_teacher_notice(portal, make_user):
    open_student_page(portal, make_user("STUDENT"))
    open_complaint_form(portal)
    assert category_names(portal) == ["Discipline", "Scholarship", "General", "Exam"]
    # under the dropdown is the description of the chosen category
    assert portal.find("category-help").text == "Test category"
    assert "Complaints against teachers are not accepted" in portal.find("add-section").text


# ----- a complaint that is accepted -----

@pytest.mark.parametrize("category", ["Discipline", "Scholarship", "General", "Exam"])
def test_submit_in_each_category(portal, make_user, category):
    email = make_user("STUDENT")
    open_student_page(portal, email)
    submit_complaint(portal, category, f"My {category} problem")
    portal.wait_message("Complaint submitted. Ref ID: SVP-")

    # it is saved for this student, in this category
    saved = saved_complaints(email)
    assert len(saved) == 1
    assert saved[0]["category"] == category
    assert saved[0]["description"] == f"My {category} problem"
    assert saved[0]["status"] == "PENDING"
    # the message shows the same reference ID as the database
    assert saved[0]["ref_id"] in portal.find("global-message").text


def test_new_complaint_is_shown_at_once(portal, make_user):
    open_student_page(portal, make_user("STUDENT"))
    submit_complaint(portal, "Exam", "My paper was not marked")
    portal.wait_message("Complaint submitted.")
    # the page goes back to the list by itself, without a reload
    portal.wait_visible("list-section")
    assert "My paper was not marked" in student_cards(portal)[0].text
    assert "Pending" in student_cards(portal)[0].text
    assert "Open complaints: 1 of 2." in portal.find("limit-line").text


def test_form_is_empty_after_submitting(portal, make_user):
    open_student_page(portal, make_user("STUDENT"))
    submit_complaint(portal, "General", "The fan is broken")
    portal.wait_message("Complaint submitted.")
    open_complaint_form(portal)
    assert portal.find("description").get_attribute("value") == ""


def test_spaces_around_the_text_are_removed(portal, make_user):
    email = make_user("STUDENT")
    open_student_page(portal, email)
    submit_complaint(portal, "General", "   The fan is broken   ")
    portal.wait_message("Complaint submitted.")
    assert saved_complaints(email)[0]["description"] == "The fan is broken"


# ----- a complaint that is refused -----

# the browser itself stops an empty box and a text that is too short
@pytest.mark.parametrize("text", ["", "abcd"])
def test_text_that_is_too_short_is_not_sent(portal, make_user, text):
    email = make_user("STUDENT")
    open_student_page(portal, email)
    submit_complaint(portal, "General", text)
    is_valid = portal.driver.execute_script("return document.getElementById('description').checkValidity()")
    assert not is_valid
    assert portal.find("complaint-form").is_displayed()
    assert saved_complaints(email) == []


def test_only_spaces_is_refused(portal, make_user):
    email = make_user("STUDENT")
    open_student_page(portal, email)
    submit_complaint(portal, "General", "        ")
    portal.wait_message("Write at least 5 letters about your complaint.")
    assert saved_complaints(email) == []


def test_text_stops_at_2000_letters(portal, make_user):
    open_student_page(portal, make_user("STUDENT"))
    open_complaint_form(portal)
    # fill 1998 letters quickly, then type 5 more like a person
    portal.driver.execute_script("document.getElementById('description').value = 'a'.repeat(1998)")
    portal.find("description").send_keys("bbbbb")
    assert len(portal.find("description").get_attribute("value")) == 2000


# a second click must not send the complaint twice
def test_submit_button_is_off_while_waiting(portal, make_user):
    email = make_user("STUDENT")
    open_student_page(portal, email)
    open_complaint_form(portal)
    portal.type("description", "Clicked two times")
    is_off = portal.driver.execute_script("""
        const button = document.querySelector("#complaint-form button[type=submit]");
        button.click();
        const isOff = button.disabled;
        button.click();
        return isOff;
    """)
    assert is_off
    portal.wait_message("Complaint submitted.")
    assert len(saved_complaints(email)) == 1


# ----- at most 2 open complaints -----

def test_third_open_complaint_is_refused(portal, make_user):
    email = make_user("STUDENT")
    open_student_page(portal, email)
    submit_complaint(portal, "General", "First complaint")
    portal.wait_message("Complaint submitted.")
    # the second one can be in another category, the limit is for all of them together
    submit_complaint(portal, "Exam", "Second complaint")
    portal.wait(lambda: "Open complaints: 2 of 2." in portal.find("limit-line").text, "2 of 2")
    submit_complaint(portal, "General", "Third complaint")
    portal.wait_message("You already have 2 open complaints. Wait until one is resolved or rejected.")
    assert len(saved_complaints(email)) == 2
    # the text is still in the form, so the student does not have to write it again
    assert portal.find("description").get_attribute("value") == "Third complaint"


def test_closed_complaints_do_not_count(portal, make_user):
    email = make_user("STUDENT")
    add_complaint(email, "General", "Old one", "RESOLVED")
    add_complaint(email, "General", "Another old one", "REJECTED")
    add_complaint(email, "General", "Still open", "IN_REVIEW")
    open_student_page(portal, email)
    assert portal.find("limit-line").text == "Open complaints: 1 of 2."
    submit_complaint(portal, "General", "A new complaint")
    portal.wait_message("Complaint submitted.")


# ----- who receives it -----

# each complaint goes only to the admin of its category
@pytest.mark.parametrize("category, role, other_role", [
    ("Discipline", "ADMIN", "EXAM"),
    ("Scholarship", "FOCAL", "ADMIN"),
    ("General", "GENERAL", "FOCAL"),
    ("Exam", "EXAM", "GENERAL"),
])
def test_complaint_reaches_the_right_admin(portal, make_user, category, role, other_role):
    text = f"Only for the {category} admin"
    # each student has a fresh account, so the limit of 2 is never in the way
    open_student_page(portal, make_user("STUDENT"))
    submit_complaint(portal, category, text)
    portal.wait_message("Complaint submitted.")
    portal.find("logout-button").click()
    portal.wait_page("login.html")

    # the right admin sees it and can take it
    open_admin_list(portal, make_user(role))
    click_on_card(portal, text, "Take")
    portal.wait_message("You took this complaint.")
    sign_out_admin(portal)

    # another admin does not see it
    open_admin_list(portal, make_user(other_role))
    portal.wait(lambda: portal.find("complaints-list").text != "", "the list of the other admin")
    assert text not in portal.find("complaints-list").text
