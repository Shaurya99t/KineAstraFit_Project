import os
import sys
import time
from pathlib import Path

# Ensure backend/ is on sys.path and use an isolated test database
BACKEND_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BACKEND_DIR))
os.environ["DATABASE_URL"] = f"sqlite:///{BACKEND_DIR / 'test_suite.db'}"
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-pytest-only")

from fastapi.testclient import TestClient  # noqa: E402
from app import app  # noqa: E402

client = TestClient(app)


def _signup_and_login(email: str, password: str = "StrongPass123!") -> dict:
    r = client.post("/signup", json={"email": email, "password": password})
    assert r.status_code in (200, 201), r.text
    r_login = client.post("/login", json={"email": email, "password": password})
    assert r_login.status_code == 200, r_login.text
    token = r_login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


def test_auth_invalid_and_unauthorized():
    r = client.post("/login", json={"email": "nobody@example.com", "password": "wrong"})
    assert r.status_code == 400
    r_unauth = client.get("/profile")
    assert r_unauth.status_code == 401


def test_core_user_flow_and_isolation():
    ts = int(time.time() * 1000)
    h1 = _signup_and_login(f"user1_{ts}@example.com")
    h2 = _signup_and_login(f"user2_{ts}@example.com")

    # Update User 1 profile
    r_prof = client.put(
        "/profile",
        headers=h1,
        json={"name": "User One", "weight": 72, "height": 175, "age": 26, "goal": "Fat Loss"},
    )
    assert r_prof.status_code == 200

    # User 2 profile should NOT see User 1's name
    r_prof2 = client.get("/profile", headers=h2)
    assert r_prof2.status_code == 200
    assert r_prof2.json().get("name") != "User One"

    # Nutrition plan respects safe calorie floor (>= 1200)
    r_nut = client.get("/nutrition-plan", headers=h1)
    assert r_nut.status_code == 200
    assert r_nut.json()["calories"] >= 1200

    # Workout progress, progression, and progress report
    for ep in ["/workout-log", "/workout-progress", "/workout-progression", "/progress-report"]:
        res = client.get(ep, headers=h1)
        assert res.status_code == 200, f"{ep} failed: {res.text}"

    # AI Chat fallback
    r_chat = client.post("/chat", headers=h1, json={"user_input": "what is today workout"})
    assert r_chat.status_code == 200
    assert "response" in r_chat.json()
