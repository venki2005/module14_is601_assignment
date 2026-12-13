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
    """Test Add, Browse, Read, Edit, and Delete end-to-end on the dashboard."""
    page = logged_in_page

    # 1. ADD: Create an addition calculation (10 + 20 + 5 = 35)
    page.select_option("#calcType", "addition")
    page.fill("#calcInputs", "10, 20, 5")
    page.click("#calculationForm button[type='submit']")

    # 2. BROWSE: Verify the new row appears in the history table
    first_row = page.locator("#calculationsTable tr").first
    expect(first_row).to_contain_text("addition")
    expect(first_row).to_contain_text("10, 20, 5")
    expect(first_row).to_contain_text("35")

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

    # Wait for redirect back to view page and verify updated result
    page.wait_for_url("**/dashboard/view/*", timeout=10000)
    expect(page.locator("#calcDetails")).to_contain_text("150")
    page.click("a:has-text('Dashboard')")
    page.wait_for_url(f"{BASE_URL}/dashboard")

    # 5. DELETE: Accept confirm prompt and remove the calculation
    page.on("dialog", lambda dialog: dialog.accept())
    page.locator("#calculationsTable tr").first.locator("button.delete-calc").click()
    expect(page.locator("#calculationsTable")).to_contain_text("No calculations found")


@pytest.mark.e2e
def test_bread_negative_scenarios(logged_in_page: Page):
    """Test invalid inputs, division by zero, and unauthorized access."""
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

    # Negative 3: Unauthenticated API request returns 401
    req = urllib.request.Request(f"{BASE_URL}/calculations", method="GET")
    with pytest.raises(urllib.error.HTTPError) as exc_info:
        urllib.request.urlopen(req)
    assert exc_info.value.code == 401

    # Negative 4: Unauthenticated browser visit to /dashboard redirects to /login
    page.evaluate("localStorage.clear()")
    page.goto(f"{BASE_URL}/dashboard")
    page.wait_for_url(f"{BASE_URL}/login")