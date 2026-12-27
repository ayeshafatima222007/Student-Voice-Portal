# Small steps that test_users.py, test_categories.py, test_dashboard.py and test_admin_complaints.py use
from create_test_database import find_user
from complaint_steps import add_complaint, click_on_card, open_admin_list, sign_out_admin


# sign in as a new super admin and open one of the super admin pages.
# This is an account in the test database, not the real super admin
def open_admin_page(portal, make_user, page):
    portal.sign_in(make_user("ADMIN"))
    portal.wait_page("admin.html")
    portal.open(page)
    portal.wait_visible("admin-view")


def name_of(email):
    return find_user(email)["name"]


# ----- the Users page -----

# the cards in the list of users, from top to bottom
def user_cards(portal):
    return portal.driver.find_elements("css selector", "#users-list .complaint-card")


# the text of all cards, read in one go because the page can draw the list again at any time
def list_text(portal, list_id="users-list"):
    return portal.driver.execute_script("return document.getElementById(arguments[0]).innerText", list_id)


def search(portal, text):
    portal.type("search-box", text)


# search for one person, so only their card is left, and press a button on it
def click_on_user(portal, email, button):
    search(portal, email)
    portal.wait(lambda: len(user_cards(portal)) == 1, f"only the card of {email}")
    user_cards(portal)[0].find_element("xpath", f".//button[text()='{button}']").click()


# the page asks "Are you sure?" in a small window: press OK or Cancel
def answer_question(portal, ok=True):
    question = portal.driver.switch_to.alert
    text = question.text
    if ok:
        question.accept()
    else:
        question.dismiss()
    return text


# a complaint that this admin has taken but not closed
def add_taken_complaint(portal, student, admin, category, description):
    add_complaint(student, category, description)
    open_admin_list(portal, admin)
    click_on_card(portal, description, "Take")
    portal.wait_message("You took this complaint.")
    sign_out_admin(portal)
