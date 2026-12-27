# Small steps that test_submit_complaint.py and test_student_page.py both use
import pymysql
from selenium.webdriver.support.ui import Select
from create_test_database import TEST_DB_NAME, connect, find_user


# ----- the student -----

# sign in as a student and wait until the student page is ready
def open_student_page(portal, email):
    portal.sign_in(email)
    portal.wait_page("index.html")
    portal.wait_visible("signed-in-view")
    portal.wait(lambda: portal.find("limit-line").text != "", "the line with the open complaints")


# the form is hidden until the "Add a complaint" tab is clicked
def open_complaint_form(portal):
    portal.find("add-tab").click()
    portal.wait_visible("complaint-form")
    portal.wait(lambda: category_names(portal), "the categories in the form")


def category_names(portal):
    return [option.text for option in Select(portal.find("complaint-category")).options]


# fill in the form and press Submit complaint
def submit_complaint(portal, category, description):
    open_complaint_form(portal)
    Select(portal.find("complaint-category")).select_by_visible_text(category)
    portal.type("description", description)
    portal.press_submit("complaint-form")


# the cards in "My complaints", from top to bottom
def student_cards(portal):
    return portal.driver.find_elements("css selector", "#my-complaints .complaint-card")


# the numbers at the top, for example {"Pending": 1, "In Review": 0, "Resolved": 0, "Rejected": 0}
def status_counts(portal):
    counts = {}
    for box in portal.driver.find_elements("css selector", "#status-counts .app-number"):
        number, name = box.text.split("\n")
        counts[name] = int(number)
    return counts


# ----- the admins -----

# sign in as a sub admin or the super admin and open the list with the Take button
def open_admin_list(portal, email):
    portal.sign_in(email)
    if find_user(email)["role"] == "ADMIN":
        page, tab, section = "admin.html", "discipline-tab", "discipline-section"
    else:
        page, tab, section = "my-complaints.html", "complaints-tab", "complaints-section"
    portal.wait_page(page)
    portal.wait_visible(tab)
    portal.find(tab).click()
    portal.wait_visible(section)


# press Take, Resolve or Reject on the card with this text
def click_on_card(portal, description, button):
    path = f"//article[contains(., '{description}')]//button[text()='{button}']"
    portal.wait(lambda: portal.driver.find_elements("xpath", path), f"the button {button}")
    portal.driver.find_element("xpath", path).click()


def write_note(portal, description, note):
    path = f"//article[contains(., '{description}')]//input"
    portal.wait(lambda: portal.driver.find_elements("xpath", path), "the box for the note")
    portal.driver.find_element("xpath", path).send_keys(note)


def sign_out_admin(portal):
    portal.find("menu-logout-button").click()
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")


# ----- the test database -----

# put a complaint straight into the test database, for tests that are not about the form
def add_complaint(email, category, description, status="PENDING"):
    connection = connect(TEST_DB_NAME)
    with connection.cursor() as cursor:
        cursor.execute("SELECT COUNT(*) FROM complaints")
        ref_id = f"SVP-TEST{cursor.fetchone()[0] + 1}"
        cursor.execute(
            "INSERT INTO complaints (user_id, category_id, description, status, ref_id) "
            "SELECT %s, id, %s, %s, %s FROM complaint_categories WHERE name = %s",
            (find_user(email)["id"], description, status, ref_id, category),
        )
    connection.close()


# the complaints of one student in the test database, oldest first
def saved_complaints(email):
    connection = connect(TEST_DB_NAME)
    with connection.cursor(pymysql.cursors.DictCursor) as cursor:
        cursor.execute(
            "SELECT complaints.*, complaint_categories.name AS category FROM complaints "
            "JOIN complaint_categories ON complaint_categories.id = complaints.category_id "
            "WHERE user_id = %s ORDER BY complaints.id",
            (find_user(email)["id"],),
        )
        items = list(cursor.fetchall())
    connection.close()
    return items
