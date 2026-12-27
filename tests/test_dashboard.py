# The Overview of the super admin (admin.html): the numbers, the table, the roles and the side menu
import pytest
from admin_steps import list_text, name_of
from complaint_steps import add_complaint, click_on_card, open_admin_list

STATUSES = ["Pending", "In Review", "Resolved", "Rejected"]


def open_dashboard(portal, admin):
    portal.sign_in(admin)
    portal.wait_page("admin.html")
    wait_numbers(portal)


def wait_numbers(portal):
    portal.wait(lambda: table_rows(portal) and portal.find("role-holders").text, "the numbers of the overview")


# the four cards at the top, for example {"Pending": 3, "In Review": 0, "Resolved": 1, "Rejected": 0}.
# The numbers are read in one go, because the page draws them again every 5 seconds
def number_cards(portal):
    cards = portal.driver.execute_script("""
        return [...document.querySelectorAll("#status-counts .admin-card span")]
            .map(card => [card.lastChild.textContent, card.querySelector("strong").textContent]);
    """)
    return {name: int(number) for name, number in cards}


# the table, for example {"Exam": [1, 0, 0, 0, 1]}: Pending, In Review, Resolved, Rejected and Total
def table_rows(portal):
    rows = portal.driver.execute_script("""
        return [...document.querySelectorAll("#complaint-counts tr")].slice(1)
            .map(row => [...row.cells].map(cell => cell.textContent.trim()));
    """)
    return {row[0]: [int(number) for number in row[1:]] for row in rows}


# ----- who may open the page -----

def test_signed_out_goes_to_sign_in(portal):
    portal.open("admin.html")
    portal.wait_page("login.html")
    portal.wait_visible("login-panel")


@pytest.mark.parametrize("role, home", [
    ("STUDENT", "index.html"),
    ("FOCAL", "my-complaints.html"),
    ("GENERAL", "my-complaints.html"),
    ("EXAM", "my-complaints.html"),
])
def test_others_go_to_their_own_page(portal, make_user, role, home):
    portal.sign_in(make_user(role))
    portal.wait_page(home)
    portal.open("admin.html")
    portal.wait_page(home)


# ----- the numbers -----

def test_new_complaints_are_counted(portal, make_user):
    admin = make_user("ADMIN")
    student = make_user("STUDENT")
    open_dashboard(portal, admin)
    cards, rows = number_cards(portal), table_rows(portal)

    add_complaint(student, "Exam", "Counted one", "PENDING")
    add_complaint(student, "Exam", "Counted two", "RESOLVED")
    add_complaint(student, "Scholarship", "Counted three", "REJECTED")
    portal.driver.refresh()
    wait_numbers(portal)

    cards["Pending"] += 1
    cards["Resolved"] += 1
    cards["Rejected"] += 1
    rows["Exam"] = [a + b for a, b in zip(rows["Exam"], [1, 0, 1, 0, 2])]
    rows["Scholarship"] = [a + b for a, b in zip(rows["Scholarship"], [0, 0, 0, 1, 1])]
    assert number_cards(portal) == cards
    assert table_rows(portal) == rows


def test_table_and_cards_agree(portal, make_user):
    add_complaint(make_user("STUDENT"), "General", "One more complaint")
    open_dashboard(portal, make_user("ADMIN"))
    cards, rows = number_cards(portal), table_rows(portal)
    assert list(rows) == ["Discipline", "Scholarship", "General", "Exam"]
    for row in rows.values():
        assert sum(row[:4]) == row[4]
    for place, status in enumerate(STATUSES):
        assert sum(row[place] for row in rows.values()) == cards[status]
    assert portal.find("total-line").text == f"All complaints: {sum(cards.values())}"


# the page asks for new numbers every 5 seconds, so nobody has to press F5
def test_numbers_change_without_a_refresh(portal, make_user):
    open_dashboard(portal, make_user("ADMIN"))
    before = number_cards(portal)["Pending"]
    add_complaint(make_user("STUDENT"), "Exam", "Sent while the page is open")
    portal.wait(lambda: number_cards(portal)["Pending"] == before + 1, "one more Pending complaint")


def test_take_moves_a_complaint_to_in_review(portal, make_user):
    admin = make_user("ADMIN")
    add_complaint(make_user("STUDENT"), "Discipline", "Counted after Take")
    open_admin_list(portal, admin)
    before = number_cards(portal)
    click_on_card(portal, "Counted after Take", "Take")
    portal.wait_message("You took this complaint.")
    portal.find("overview-tab").click()
    portal.wait_visible("overview-section")
    portal.wait(lambda: number_cards(portal)["In Review"] == before["In Review"] + 1, "one more In Review complaint")
    assert number_cards(portal)["Pending"] == before["Pending"] - 1


# ----- who holds each role -----

def test_role_holders_are_shown(portal, make_user):
    focal = make_user("FOCAL")
    exam = make_user("EXAM", active=False)
    student = make_user("STUDENT")
    admin = make_user("ADMIN")
    open_dashboard(portal, admin)
    lines = {line.split(")")[0]: line for line in portal.driver.execute_script(
        "return [...document.querySelectorAll('#role-holders p')].map(line => line.textContent)")}
    assert name_of(focal) in lines["Focal person (Scholarship"]
    assert name_of(exam) + " (suspended)" in lines["Exam admin (Exam"]
    assert name_of(admin) in lines["Super admin (Discipline"]
    assert name_of(student) not in list_text(portal, "role-holders")


# ----- the side menu -----

@pytest.mark.parametrize("page, words", [
    ("analytics.html", "Analytics"),
    ("reports.html", "Reports"),
    ("notifications.html", "Notifications"),
    ("users.html", "Users"),
    ("accounts.html", "Student accounts"),
    ("subadmins.html", "Sub admin accounts"),
    ("categories.html", "Categories"),
])
def test_menu_opens_every_page(portal, make_user, page, words):
    open_dashboard(portal, make_user("ADMIN"))
    portal.driver.find_element("css selector", f"#admin-nav a[href='{page}']").click()
    portal.wait_page(page)
    portal.wait(lambda: portal.find("page-name").text == words, f"the name {words} in the top bar")
    # the open page is marked, and the way back to the overview is there
    portal.wait(lambda: portal.driver.find_elements("css selector", "#admin-nav a.active"), "the marked link")
    assert portal.driver.find_element("css selector", "#admin-nav a.active").get_attribute("href").endswith(page)
    portal.find("overview-tab").click()
    portal.wait_page("admin.html")


def test_sign_out_from_the_menu(portal, make_user):
    open_dashboard(portal, make_user("ADMIN"))
    portal.find("menu-logout-button").click()
    portal.wait_page("login.html")
    assert not portal.token()
