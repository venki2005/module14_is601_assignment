import uuid
import urllib.request
import urllib.error
import pytest
from playwright.sync_api import Page, expect

BASE_URL = "http://localhost:8000"


@pytest.fixture
def logged_in_page(page: Page, fastapi_server):
    """Register a unique user, log in via the UI, and return the authenticated page."""
    uid = uuid.uuid4().hex[:8]
    username = f"bread_user_{uid}"
    email = f"{username}@example.com"
    password = "StrongPassword123!"

    reg_response = page.request.post(
        f"{BASE_URL}/auth/register",
        data={
            "username": username,
            "email": email,
            "password": password,
            "confirm_password": password,
            "first_name": "Bread",
            "last_name": "Tester",
        },
    )
    assert reg_response.status == 201

    page.goto(f"{BASE_URL}/login")
    page.fill("input[name='username']", username)
    page.fill("input[name='password']", password)
    page.click("button[type='submit']")
    page.wait_for_url(f"{BASE_URL}/dashboard")
    return page


@pytest.mark.e2e
def test_bread_positive_workflow(logged_in_page: Page):
    """Test Add, Browse, Read, Edit, Delete, and Usage Summary stats end-to-end."""
    page = logged_in_page

    # Initial stats check
    expect(page.locator("#statTotalCalculations")).to_have_text("0")

    # 1. ADD: Create an addition calculation (10 + 20 + 5 = 35)
    page.select_option("#calcType", "addition")
    page.fill("#calcInputs", "10, 20, 5")
    page.click("#calculationForm button[type='submit']")

    # 2. BROWSE & STATS: Verify row and updated summary metrics
    first_row = page.locator("#calculationsTable tr").first
    expect(first_row).to_contain_text("addition")
    expect(first_row).to_contain_text("10, 20, 5")
    expect(first_row).to_contain_text("35")
    expect(page.locator("#statTotalCalculations")).to_have_text("1")
    expect(page.locator("#statAverageResult")).to_have_text("35")
    expect(page.locator("#statMostUsed")).to_have_text("addition")

    # 3. READ: Click View and verify details on /dashboard/view/{id}
    first_row.locator("a:has-text('View')").click()
    expect(page.locator("#calculationCard")).to_be_visible()
    expect(page.locator("#calcDetails")).to_contain_text("35")
    expect(page.locator("#calcDetails")).to_contain_text("10, 20, 5")

    # 4. EDIT: Click Edit, update inputs to 100, 50 -> 150, and save
    page.click("#editLink")
    expect(page.locator("#editCard")).to_be_visible()
    page.fill("#calcInputs", "100, 50")
    expect(page.locator("#previewResult")).to_contain_text("150")
    page.click("#editCalculationForm button[type='submit']")

    page.wait_for_url("**/dashboard/view/*", timeout=10000)
    expect(page.locator("#calcDetails")).to_contain_text("150")
    page.click("a:has-text('Dashboard')")
    page.wait_for_url(f"{BASE_URL}/dashboard")

    # 5. DELETE: Accept confirm prompt and remove the calculation
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator("#calculationsTable tr").first.locator("button.delete-calc").click()
    expect(page.locator("#calculationsTable")).to_contain_text("No calculations found")
    expect(page.locator("#statTotalCalculations")).to_have_text("0")


@pytest.mark.e2e
def test_advanced_operations_workflow(logged_in_page: Page):
    """Test Exponentiation and Modulus operations and live preview in the UI."""
    page = logged_in_page

    # Create Exponentiation: 2 ^ 4 = 16
    page.select_option("#calcType", "exponentiation")
    page.fill("#calcInputs", "2, 4")
    page.click("#calculationForm button[type='submit']")

    exp_row = page.locator("#calculationsTable tr").first
    expect(exp_row).to_contain_text("exponentiation")
    expect(exp_row).to_contain_text("16")

    # Create Modulus: 17 % 5 = 2
    page.select_option("#calcType", "modulus")
    page.fill("#calcInputs", "17, 5")
    page.click("#calculationForm button[type='submit']")

    mod_row = page.locator("#calculationsTable tr").nth(1)
    expect(mod_row).to_contain_text("modulus")
    expect(mod_row).to_contain_text("2")

    # Verify Usage Summary reflects both operations (average of 16 and 2 = 9)
    expect(page.locator("#statTotalCalculations")).to_have_text("2")
    expect(page.locator("#statAverageResult")).to_have_text("9")

    # Verify View page displays '^' symbol for exponentiation
    exp_row.locator("a:has-text('View')").click()
    expect(page.locator("#calculationVisual")).to_contain_text("^")
    expect(page.locator("#calcDetails")).to_contain_text("16")


@pytest.mark.e2e
def test_bread_negative_scenarios(logged_in_page: Page):
    """Test invalid inputs, division/modulus by zero, and unauthorized access."""
    page = logged_in_page

    # Negative 1: Fewer than two numbers entered
    page.select_option("#calcType", "addition")
    page.fill("#calcInputs", "42")
    page.click("#calculationForm button[type='submit']")
    expect(page.locator("#errorAlert")).to_contain_text(
        "Please enter at least two valid numbers"
    )

    # Negative 2: Division by zero
    page.select_option("#calcType", "division")
    page.fill("#calcInputs", "100, 0")
    page.click("#calculationForm button[type='submit']")
    expect(page.locator("#errorAlert")).to_contain_text("Cannot divide by zero")

    # Negative 3: Modulus by zero
    page.select_option("#calcType", "modulus")
    page.fill("#calcInputs", "100, 0")
    page.click("#calculationForm button[type='submit']")
    expect(page.locator("#errorAlert")).to_contain_text("Cannot perform modulus by zero")

    # Negative 4: Unauthenticated API request returns 401
    req = urllib.request.Request(f"{BASE_URL}/calculations", method="GET")
    with pytest.raises(urllib.error.HTTPError) as exc_info:
        urllib.request.urlopen(req)
    assert exc_info.value.code == 401

    # Negative 5: Unauthenticated browser visit to /dashboard redirects to /login
    page.evaluate("localStorage.clear()")
    page.goto(f"{BASE_URL}/dashboard")
    page.wait_for_url(f"{BASE_URL}/login")