"""Basic security checks (not a full penetration test)."""
import pytest

from conftest import auth, register


@pytest.mark.xfail(strict=True, reason="BUG-004: see bug-reports/BUG-004.md")
def test_tc_sec_01_seed_endpoint_requires_auth(client):
    """TC-SEC-01: the data-seeding endpoint must not be callable anonymously."""
    r = client.post("/seed/articles")
    assert r.status_code in (401, 403, 404)


def test_tc_sec_02_password_not_returned(client):
    """TC-SEC-02: password (or its hash) is never returned in a response."""
    user = register(client, "masyarakat")
    r = client.get("/users/profile", headers=auth(user["token"]))
    assert "password" not in r.json()


def test_tc_sec_03_nosql_injection_in_login(client):
    """TC-SEC-03: login rejects a NoSQL-injection style payload."""
    r = client.post("/auth/login", json={"email": {"$ne": None}, "password": {"$ne": None}})
    assert r.status_code in (401, 422)


def test_tc_sec_04_profile_update_cannot_change_role(client):
    """TC-SEC-04: a user cannot promote themselves by sending 'role' in a profile update."""
    user = register(client, "masyarakat")
    client.put("/users/profile", json={"name": "X", "role": "pembudidaya"}, headers=auth(user["token"]))
    r = client.get("/users/profile", headers=auth(user["token"]))
    assert r.json()["role"] == "masyarakat"
