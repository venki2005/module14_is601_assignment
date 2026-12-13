import uuid
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def _create_authenticated_headers() -> dict:
    uid = uuid.uuid4().hex[:8]
    username = f"adv_user_{uid}"
    password = "StrongPassword123!"

    reg_resp = client.post(
        "/auth/register",
        json={
            "username": username,
            "email": f"{username}@example.com",
            "password": password,
            "confirm_password": password,
            "first_name": "Advanced",
            "last_name": "Tester",
        },
    )
    assert reg_resp.status_code == 201

    login_resp = client.post(
        "/auth/login",
        json={"username": username, "password": password},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_exponentiation_and_modulus_endpoints():
    headers = _create_authenticated_headers()

    # Create exponentiation: 2 ^ 5 = 32
    exp_resp = client.post(
        "/calculations",
        json={"type": "exponentiation", "inputs": [2, 5]},
        headers=headers,
    )
    assert exp_resp.status_code == 201
    exp_data = exp_resp.json()
    assert exp_data["type"] == "exponentiation"
    assert exp_data["result"] == 32.0

    # Create modulus: 29 % 6 = 5
    mod_resp = client.post(
        "/calculations",
        json={"type": "modulus", "inputs": [29, 6]},
        headers=headers,
    )
    assert mod_resp.status_code == 201
    mod_data = mod_resp.json()
    assert mod_data["type"] == "modulus"
    assert mod_data["result"] == 5.0

    # Reject modulus by zero
    zero_resp = client.post(
        "/calculations",
        json={"type": "modulus", "inputs": [29, 0]},
        headers=headers,
    )
    assert zero_resp.status_code == 422


def test_calculation_usage_stats_endpoint():
    headers = _create_authenticated_headers()

    # Empty state stats
    empty_stats = client.get("/calculations/stats", headers=headers)
    assert empty_stats.status_code == 200
    assert empty_stats.json()["total_calculations"] == 0
    assert empty_stats.json()["most_used_operation"] is None

    # Create 3 calculations: two exponentiations and one modulus
    client.post("/calculations", json={"type": "exponentiation", "inputs": [2, 3]}, headers=headers)   # 8
    client.post("/calculations", json={"type": "exponentiation", "inputs": [3, 2]}, headers=headers)   # 9
    client.post("/calculations", json={"type": "modulus", "inputs": [10, 3]}, headers=headers)         # 1

    stats_resp = client.get("/calculations/stats", headers=headers)
    assert stats_resp.status_code == 200
    stats = stats_resp.json()
    assert stats["total_calculations"] == 3
    assert stats["average_result"] == 6.0
    assert stats["average_operands"] == 2.0
    assert stats["most_used_operation"] == "exponentiation"
    assert stats["operation_counts"] == {"exponentiation": 2, "modulus": 1}